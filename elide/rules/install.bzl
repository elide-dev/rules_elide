# SPDX-License-Identifier: Apache-2.0
"""Explicit workspace dependency installation with the selected Elide toolchain."""

load("@bazel_skylib//lib:shell.bzl", "shell")
load("//elide/private:compile_common.bzl", "TOOLCHAIN_TYPE")

def _impl(ctx):
    tool = ctx.toolchains[TOOLCHAIN_TYPE].elide_info
    project = ctx.file.project
    if not project.is_source or project.short_path.startswith("../") or project.basename != "elide.pkl":
        fail("project must be a workspace elide.pkl")
    ecosystems = ctx.attr.ecosystems
    if [e for e in ecosystems if e not in ["maven", "npm", "pypi"]]:
        fail("Expected maven, npm or pypi")
    extra = ["--relock"] if ctx.attr.relock else []
    for f in ctx.files.data:
        if not f.is_source or f.short_path.startswith("../"):
            fail("Expected workspace project inputs")
        extra.extend(["--data", shell.quote(f.short_path)])
    launcher = ctx.actions.declare_file(ctx.label.name + ".sh")
    ctx.actions.write(
        output = launcher,
        is_executable = True,
        content = """#!/bin/sh
set -eu
: "${{BUILD_WORKSPACE_DIRECTORY:?Use bazel run}}"
exec {driver} "$PWD"/{binary} {project} {ecosystems} {pom} {extra} "$@"
""".format(
            driver = shell.quote(ctx.executable._driver.short_path),
            binary = shell.quote(tool.binary.short_path),
            project = shell.quote(project.short_path),
            extra = " ".join(extra),
            pom = "--scanner-pom" if ctx.attr.scanner_pom else "",
            ecosystems = shell.quote(",".join(ecosystems)),
        ),
    )
    runfiles = ctx.runfiles(files = [project, ctx.executable._driver] + ctx.files.data, transitive_files = tool.python_tool_files)
    return [DefaultInfo(executable = launcher, runfiles = runfiles.merge(ctx.attr._driver[DefaultInfo].default_runfiles))]

elide_install = rule(
    implementation = _impl,
    executable = True,
    doc = "Run Elide's dependency installers explicitly with bazel run. Writes locks beside the project. Requires Elide 1.7 and the Python overlay for PyPI.",
    attrs = {
        "data": attr.label_list(allow_files = True, doc = "Additional project files for relocking, such as imported catalogs and workspace manifests. Root package.json and pyproject.toml are included automatically for the selected ecosystems."),
        "ecosystems": attr.string_list(default = ["maven"], allow_empty = False, doc = "Select maven, npm and/or pypi."),
        "project": attr.label(allow_single_file = True, mandatory = True, doc = "Workspace elide.pkl in the directory to update."),
        "relock": attr.bool(doc = "Resolve a clean copy of the declared manifests and publish only the regenerated locks and exports."),
        "scanner_pom": attr.bool(doc = "Also export elide-maven/pom.xml for dependency scanners."),
        "_driver": attr.label(default = "//elide/private/install:install", cfg = "exec", executable = True),
    },
    toolchains = [TOOLCHAIN_TYPE],
)

def _lock_test_impl(ctx):
    tool = ctx.toolchains[TOOLCHAIN_TYPE].elide_info
    if ctx.file.project.basename != "elide.pkl":
        fail("Expected elide.pkl")
    inputs = [ctx.file.project, ctx.file.lock, ctx.file.catalog, ctx.file.maven_install] + ctx.files.data
    driver = ctx.executable._verify
    args = [shell.quote(f.short_path) for f in [driver, tool.binary] + inputs]
    if ctx.file.scanner_pom:
        inputs.append(ctx.file.scanner_pom)
        args.extend(["--scanner-pom", shell.quote(ctx.file.scanner_pom.short_path)])
    script = ctx.actions.declare_file(ctx.label.name + ".sh")
    ctx.actions.write(
        output = script,
        content = "#!/bin/sh\nset -eu\nexec " + " ".join(args) + "\n",
        is_executable = True,
    )
    runfiles = ctx.runfiles(files = [driver, tool.binary] + inputs, transitive_files = tool.compile_tool_files)
    return [DefaultInfo(executable = script, runfiles = runfiles.merge(ctx.attr._verify[DefaultInfo].default_runfiles))]

elide_maven_lock_test = rule(
    implementation = _lock_test_impl,
    doc = "Verify the committed Maven catalog and rules_jvm_external v4 lock against Elide's binary lock without installing packages.",
    test = True,
    attrs = {
        "catalog": attr.label(mandatory = True, allow_single_file = True, doc = "Direct Maven catalog."),
        "data": attr.label_list(allow_files = True, doc = "Additional manifest inputs beneath the project directory."),
        "lock": attr.label(mandatory = True, allow_single_file = True, doc = "Elide binary lock."),
        "maven_install": attr.label(mandatory = True, allow_single_file = True, doc = "rules_jvm_external v4 lock."),
        "project": attr.label(mandatory = True, allow_single_file = True, doc = "Workspace project manifest."),
        "scanner_pom": attr.label(allow_single_file = True, doc = "Optional generated Maven scanner inventory."),
        "_verify": attr.label(default = "//elide/private/install:verify", cfg = "exec", executable = True),
    },
    toolchains = [TOOLCHAIN_TYPE],
)

def _sbom_impl(ctx):
    tool = ctx.toolchains[TOOLCHAIN_TYPE].elide_info
    if ctx.file.project.basename != "elide.pkl":
        fail("Expected elide.pkl")
    out = ctx.actions.declare_file(ctx.label.name + "." + ctx.attr.format + ".json")
    args = ctx.actions.args()
    args.add("--sbom", ctx.attr.format)
    args.add_all([tool.binary, ctx.file.project, ctx.file.lock, out] + ctx.files.data)
    ctx.actions.run(
        executable = ctx.executable._verify,
        inputs = depset([ctx.file.project, ctx.file.lock] + ctx.files.data, transitive = [tool.compile_tool_files]),
        outputs = [out],
        arguments = [args],
        mnemonic = "ElideSbom",
        execution_requirements = {"block-network": "1"},
    )
    return [DefaultInfo(files = depset([out])), OutputGroupInfo(elide_sbom = depset([out]))]

elide_sbom = rule(
    implementation = _sbom_impl,
    doc = "Export an Elide project lock inventory as CycloneDX or SPDX JSON without installing packages.",
    attrs = {
        "data": attr.label_list(allow_files = True, doc = "Additional manifest inputs beneath the project directory."),
        "format": attr.string(default = "cyclonedx", values = ["cyclonedx", "spdx"], doc = "JSON inventory format."),
        "lock": attr.label(mandatory = True, allow_single_file = True, doc = "Elide binary lock."),
        "project": attr.label(mandatory = True, allow_single_file = True, doc = "Workspace project manifest."),
        "_verify": attr.label(default = "//elide/private/install:verify", cfg = "exec", executable = True),
    },
    toolchains = [TOOLCHAIN_TYPE],
)
