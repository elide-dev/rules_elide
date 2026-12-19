# SPDX-License-Identifier: Apache-2.0
"""JS and TypeScript source graphs, bundling, programs and tests with Elide."""

load("@bazel_skylib//lib:shell.bzl", "shell")
load("//elide:providers.bzl", "ElideWebInfo")
load("//elide/private:compile_common.bzl", "TOOLCHAIN_TYPE")

_SOURCES = [".js", ".mjs", ".cjs", ".ts", ".mts", ".cts", ".tsx", ".jsx"]

def _inputs(ctx):
    return depset(
        ctx.files.srcs + ctx.files.data + ctx.files.npm,
        transitive = [dep[ElideWebInfo].files for dep in ctx.attr.deps],
    )

def _coverage(ctx):
    return coverage_common.instrumented_files_info(ctx, source_attributes = ["srcs"], dependency_attributes = ["deps"])

def _library(ctx):
    files = _inputs(ctx)
    return [DefaultInfo(files = files), ElideWebInfo(files = files), _coverage(ctx)]

_COMMON = {
    "data": attr.label_list(allow_files = True, doc = "Declared project files, including tsconfig.json and assets."),
    "deps": attr.label_list(providers = [ElideWebInfo], doc = "Elide JS or TypeScript source libraries."),
    "npm": attr.label_list(doc = "Linked rules_js node_modules package targets."),
    "srcs": attr.label_list(allow_files = _SOURCES, doc = "Direct JavaScript or TypeScript sources."),
}

elide_js_library = rule(
    implementation = _library,
    attrs = _COMMON,
    provides = [ElideWebInfo],
    doc = "Collect a JS/TS source graph without invoking a compiler.",
)

def _plan(ctx, inputs, mode, entries, options):
    manifest = ctx.actions.declare_file(ctx.label.name + ".web.json")
    paths = {}
    for f in inputs.to_list():
        if f.short_path.startswith("../") or f.short_path in paths:
            fail("Expected unique workspace inputs, got " + f.short_path)
        paths[f.short_path] = f.path if mode == "bundle" else f.short_path
    ctx.actions.write(manifest, json.encode({
        "entries": [f.short_path for f in entries],
        "files": paths,
        "mode": mode,
        "options": options,
    }))
    return manifest

def _bundle(ctx):
    tool = ctx.toolchains[TOOLCHAIN_TYPE].elide_info
    entries = [ctx.file.entry_point]
    inputs = depset(entries, transitive = [_inputs(ctx)])
    options = ["--format=" + ctx.attr.format, "--platform=" + ctx.attr.platform, "--sourcemap=" + ctx.attr.sourcemap, "--minify" if ctx.attr.minify else "--no-minify"]
    formats = [ctx.attr.format] + ctx.attr.additional_formats
    if any([f not in ["esm", "cjs", "iife"] for f in formats]) or len(depset(formats).to_list()) != len(formats):
        fail("Expected distinct esm, cjs or iife formats")
    if ctx.attr.library:
        options.append("--lib")
        options.extend(["--format=" + f for f in ctx.attr.additional_formats])
        if "iife" in formats and not ctx.attr.global_name:
            fail("An IIFE library requires global_name")
        if ctx.attr.global_name:
            options.append("--name=" + ctx.attr.global_name)
        if ctx.attr.declarations:
            if ctx.file.entry_point.extension not in ["ts", "tsx", "mts", "cts"]:
                fail("Declaration output requires a TypeScript entry point")
            options.append("--types")
    elif ctx.attr.additional_formats or ctx.attr.global_name or ctx.attr.declarations:
        fail("additional_formats, global_name and declarations require library = True")
    options.extend(["--external=" + name for name in ctx.attr.external])
    options.extend(["--define=" + key + "=" + ctx.attr.defines[key] for key in sorted(ctx.attr.defines)])
    manifest = _plan(ctx, inputs, "bundle", entries, options)
    output = ctx.actions.declare_directory(ctx.label.name + ".dist")
    ctx.actions.run(
        executable = ctx.attr._driver[DefaultInfo].files_to_run,
        inputs = depset([manifest], transitive = [inputs, tool.web_tool_files]),
        arguments = [tool.binary.path, manifest.path, output.path],
        outputs = [output],
        mnemonic = "ElideBundle",
        progress_message = "Bundling %{label}",
    )
    return [DefaultInfo(files = depset([output])), OutputGroupInfo(elide_bundle = depset([output]))]

_DRIVER = attr.label(default = "//elide/private/web:driver", executable = True, cfg = "exec")
_ENTRY = attr.label(mandatory = True, allow_single_file = _SOURCES, doc = "Program entry source.")

elide_js_bundle = rule(
    implementation = _bundle,
    attrs = dict(
        _COMMON,
        entry_point = _ENTRY,
        _driver = _DRIVER,
        library = attr.bool(doc = "Bundle a library, leaving package dependencies as imports."),
        additional_formats = attr.string_list(doc = "Extra library formats alongside format. Choose distinct esm, cjs or iife values."),
        global_name = attr.string(doc = "Global name for an IIFE library."),
        declarations = attr.bool(doc = "Emit TypeScript .d.ts files for a library. This does not check types."),
        format = attr.string(values = ["esm", "cjs", "iife"], default = "esm", doc = "Output module format."),
        platform = attr.string(values = ["browser", "node", "neutral"], default = "browser", doc = "Import resolution platform."),
        minify = attr.bool(default = True, doc = "Minify the output."),
        sourcemap = attr.string(values = ["none", "inline", "external", "hidden"], default = "none", doc = "Source map mode."),
        external = attr.string_list(doc = "Imports to leave unbundled."),
        defines = attr.string_dict(doc = "Global substitutions expressed as JavaScript."),
    ),
    toolchains = [TOOLCHAIN_TYPE],
    doc = "Bundle JS or TypeScript with the Elide distribution. Returns a directory containing the bundle and optional source map.",
)

def _program(ctx):
    tool = ctx.toolchains[TOOLCHAIN_TYPE].elide_info
    test = not hasattr(ctx.file, "entry_point")
    entries = ctx.files.srcs if test else [ctx.file.entry_point]
    if not entries:
        fail("Expected at least one test source")
    inputs = depset(entries, transitive = [_inputs(ctx)])
    manifest = _plan(ctx, inputs, "test" if test else "run", entries, [])
    launcher = ctx.actions.declare_file(ctx.label.name + ".sh")
    files = [ctx.executable._driver, tool.binary, manifest]
    ctx.actions.write(
        launcher,
        "#!/bin/sh\nset -eu\nexec " + " ".join([shell.quote(f.short_path) for f in files]) + ' "$@"\n',
        is_executable = True,
    )
    runfiles = ctx.runfiles(files = files, transitive_files = depset(transitive = [inputs, tool.web_tool_files]))
    return [DefaultInfo(executable = launcher, runfiles = runfiles.merge(ctx.attr._driver[DefaultInfo].default_runfiles)), _coverage(ctx)]

elide_js_binary = rule(
    implementation = _program,
    attrs = dict(_COMMON, entry_point = _ENTRY, _driver = _DRIVER),
    executable = True,
    toolchains = [TOOLCHAIN_TYPE],
    doc = "Run a JavaScript or TypeScript entry point under Elide with declared inputs.",
)

elide_js_test = rule(
    implementation = _program,
    attrs = dict(_COMMON, _driver = _DRIVER),
    test = True,
    toolchains = [TOOLCHAIN_TYPE],
    doc = "Run JS/TS tests under Elide, publish JUnit XML and record LCOV when coverage is enabled.",
)
