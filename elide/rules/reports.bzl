# SPDX-License-Identifier: Apache-2.0
"""Read-only static analysis and offline reports."""

load("@bazel_skylib//lib:shell.bzl", "shell")
load("//elide:providers.bzl", "ElideAnalysisInfo", "ElideReportInfo")
load("//elide/private:compile_common.bzl", "TOOLCHAIN_TYPE", "compile_classpath")

_LANGUAGES = {"java": "java", "js": "javascript", "kt": "kotlin", "ts": "typescript"}

def _register_check(ctx, stem, srcs, data, only, fail_on, classpath, category):
    tool = ctx.toolchains[TOOLCHAIN_TYPE].elide_info
    languages = sorted({_LANGUAGES[src.extension]: True for src in srcs})
    if not srcs:
        fail("No checkable sources")
    if "java" in languages and "kotlin" in languages:
        fail("Check Java and Kotlin in separate targets")
    if not only or [c for c in only if c not in ["fmt", "lint", "types"]]:
        fail("only requires one or more of fmt, lint, types")
    if "types" in only and ("javascript" in languages or "typescript" in languages):
        fail("rc.2 supports JavaScript and TypeScript fmt and lint only")
    sarif = ctx.actions.declare_file(stem + ".sarif")
    status = ctx.actions.declare_file(stem + ".status")
    args = ctx.actions.args()
    junit = ctx.actions.declare_file(stem + ".junit.xml") if category == "check" else None
    if junit:
        args.add("--junit", junit)
    args.add("--binary", tool.binary)
    args.add("--sarif", sarif)
    args.add("--status", status)
    args.add("--lang", ",".join(languages))
    args.add("--only", ",".join(only))
    args.add("--fail-on", fail_on)
    args.add("--label", str(ctx.label).removeprefix("@@"))
    if category == "types":
        args.add("--jvm")
        args.add_all(classpath, before_each = "--jar")
    args.use_param_file("@%s")
    args.set_param_file_format("multiline")
    paths = {}
    for flag, inputs in [("--src", srcs), ("--data", data)]:
        for f in inputs:
            if f.is_directory or f.short_path.startswith("../") or f.short_path in paths:
                fail("Expected distinct workspace files, got " + f.short_path)
            paths[f.short_path] = True
            args.add(flag, f)
            args.add(f.short_path)
    files = [classpath]
    if "java" in languages or "kotlin" in languages:
        files.append(tool.compile_tool_files)
    if "javascript" in languages or "typescript" in languages:
        files.append(tool.web_tool_files)
    ctx.actions.run(
        executable = ctx.attr._driver[DefaultInfo].files_to_run,
        arguments = [args],
        inputs = depset(srcs + data, transitive = files),
        outputs = [sarif, status] + ([junit] if junit else []),
        mnemonic = {"check": "ElideCheck", "fmt": "ElideFormatCheck", "lint": "ElideLint", "types": "ElideTypeCheck"}[category],
        progress_message = "Elide " + category + " %{label}",
    )
    return ElideReportInfo(sarif = sarif, status = status, junit = junit)

def _check_impl(ctx):
    info = _register_check(ctx, ctx.label.name, ctx.files.srcs, ctx.files.data, ctx.attr.only, ctx.attr.fail_on, depset(), "check")
    return [
        DefaultInfo(files = depset([info.sarif])),
        OutputGroupInfo(elide_junit = depset([info.junit]), sarif = depset([info.sarif]), elide_sarif = depset([info.sarif]), status = depset([info.status])),
        info,
    ]

elide_check = rule(
    implementation = _check_impl,
    doc = "Run Elide check once. Findings produce SARIF. Use elide_check_test to enforce the threshold.",
    attrs = {
        "data": attr.label_list(allow_files = True, doc = "Additional project files, such as analyzer configuration."),
        "fail_on": attr.string(default = "error", values = ["error", "warning"], doc = "Lowest severity that fails the companion test."),
        "only": attr.string_list(default = ["fmt", "lint"], doc = "Check categories. types is opt-in for self-contained Java or Kotlin."),
        "srcs": attr.label_list(allow_files = [".java", ".kt", ".js", ".ts"], mandatory = True, allow_empty = False, doc = "Workspace sources to check without modification."),
        "_driver": attr.label(default = "//elide/private/reports:check", cfg = "exec", executable = True),
    },
    toolchains = [TOOLCHAIN_TYPE],
    provides = [ElideReportInfo],
)

_CATEGORIES = ["fmt", "lint", "types"]

def _edges(ctx, name):
    value = getattr(ctx.rule.attr, name, [])
    return value if type(value) == "list" else []

def _aspect_impl(target, ctx):
    # Never analyze tools, external repositories, or the report rules themselves.
    if ctx.label.workspace_name or ElideReportInfo in target:
        # The aspect advertises ElideAnalysisInfo, so a skipped target still returns an empty one:
        # returning nothing fails analysis of targets with external or report dependencies.
        empty = {category: depset() for category in _CATEGORIES}
        return [ElideAnalysisInfo(direct = empty, transitive = empty, sources = [])]
    deps = _edges(ctx, "deps") + _edges(ctx, "exports")
    children = [dep[ElideAnalysisInfo] for dep in deps if ElideAnalysisInfo in dep]
    sources = []
    if "no-elide-check" not in getattr(ctx.rule.attr, "tags", []):
        sources = [
            f
            for f in depset(getattr(ctx.rule.files, "srcs", []) + getattr(ctx.rule.files, "entry_point", [])).to_list()
            if f.is_source and f.extension in _LANGUAGES and not f.short_path.startswith("../")
        ]
    config = [
        f
        for f in getattr(ctx.rule.files, "data", [])
        if not f.is_directory and not f.short_path.startswith("../") and f.basename in [
            ".editorconfig",
            ".oxlintrc.json",
            ".oxfmtrc.json",
            ".oxfmtrc.jsonc",
            "tsconfig.json",
            "jsconfig.json",
            "package.json",
            "elide.pkl",
            "detekt.yml",
            "detekt.yaml",
        ]
    ]
    direct = {}
    transitive = {}
    groups = {}
    for category in _CATEGORIES:
        outputs = []

        # Do not mix JVM compilers or let one language hide a skipped engine.
        for language in sorted({_LANGUAGES[f.extension]: True for f in sources}):
            subset = [f for f in sources if _LANGUAGES[f.extension] == language]
            if category == "types" and language not in ["java", "kotlin"]:
                continue
            stem = ctx.label.name + ".elide/" + language + "." + category
            cp = compile_classpath(deps) if category == "types" else depset()
            info = _register_check(ctx, stem, subset, config, [category], "error", cp, category)
            outputs.append(info.sarif)
        direct[category] = depset(outputs)
        transitive[category] = depset(outputs, transitive = [c.transitive[category] for c in children])
        groups["elide_" + category] = direct[category]
        groups["elide_" + category + "_transitive"] = transitive[category]
    groups["elide_check"] = depset(transitive = [direct["fmt"], direct["lint"]])
    groups["elide_sarif"] = depset(transitive = [transitive["fmt"], transitive["lint"]])
    return [
        ElideAnalysisInfo(direct = direct, transitive = transitive, sources = sources),
        OutputGroupInfo(**groups),
    ]

elide_check_aspect = aspect(
    implementation = _aspect_impl,
    attr_aspects = ["deps", "exports"],
    attrs = {
        "_driver": attr.label(default = "//elide/private/reports:check", cfg = "exec", executable = True),
    },
    toolchains = [TOOLCHAIN_TYPE],
    provides = [ElideAnalysisInfo],
    doc = "Expose direct and transitive formatting, lint and JVM type checks as lazy output groups.",
)

def _analysis_impl(ctx):
    sources = []
    for dep in ctx.attr.targets:
        info = dep[ElideAnalysisInfo]
        selected = info.transitive if ctx.attr.transitive else info.direct
        for category in ctx.attr.only:
            if category not in selected:
                fail("Unknown check category " + category)
            if not selected[category]:
                fail("No eligible {} sources for {}".format(category, dep.label))
            sources.append(selected[category])
    reports = depset(transitive = sources)
    sarif = ctx.actions.declare_file(ctx.label.name + ".sarif")
    status = ctx.actions.declare_file(ctx.label.name + ".status")
    junit = ctx.actions.declare_file(ctx.label.name + ".junit.xml")
    args = ctx.actions.args()
    args.add("--junit", junit)
    args.add("--sarif", sarif)
    args.add("--status", status)
    args.add("--fail-on", ctx.attr.fail_on)
    if ctx.file.baseline:
        args.add("--baseline", ctx.file.baseline)
    args.add_all(reports, before_each = "--merge")
    args.use_param_file("@%s")
    args.set_param_file_format("multiline")
    ctx.actions.run(
        executable = ctx.attr._driver[DefaultInfo].files_to_run,
        inputs = depset(ctx.files.baseline, transitive = [reports]),
        outputs = [sarif, status, junit],
        arguments = [args],
        mnemonic = "ElideMergeSarif",
        progress_message = "Combining SARIF for %{label}",
    )
    return [
        DefaultInfo(files = depset([sarif])),
        ElideReportInfo(sarif = sarif, status = status, junit = junit),
        OutputGroupInfo(elide_junit = depset([junit]), sarif = depset([sarif]), status = depset([status]), elide_sarif = reports),
    ]

elide_analysis_report = rule(
    implementation = _analysis_impl,
    doc = "Check existing targets and merge their SARIF runs. Shared dependencies are included once.",
    attrs = {
        "baseline": attr.label(allow_single_file = [".sarif"], doc = "Prior rules_elide report with fingerprints. Only new findings count against the test threshold."),
        "fail_on": attr.string(default = "error", values = ["warning", "error"], doc = "Lowest failing severity. Changing this only re-evaluates the aggregate."),
        "only": attr.string_list(default = ["fmt", "lint"], allow_empty = False, doc = "Categories to collect. types uses the JVM compile classpath."),
        "targets": attr.label_list(mandatory = True, allow_empty = False, aspects = [elide_check_aspect], providers = [ElideAnalysisInfo], doc = "Targets with supported workspace sources."),
        "transitive": attr.bool(default = False, doc = "Include deps and exports recursively."),
        "_driver": attr.label(default = "//elide/private/reports:check", cfg = "exec", executable = True),
    },
    provides = [ElideReportInfo],
)

def _check_test_impl(ctx):
    info = ctx.attr.check[ElideReportInfo]
    junit = getattr(info, "junit", None)
    script = ctx.actions.declare_file(ctx.label.name + ".sh")
    ctx.actions.write(
        output = script,
        content = """#!/bin/sh
set -eu
if [ -n "${{TEST_UNDECLARED_OUTPUTS_DIR:-}}" ]; then
    cp {sarif} "$TEST_UNDECLARED_OUTPUTS_DIR/check.sarif"
fi
if [ -n "${{XML_OUTPUT_FILE:-}}" ]; then
    {copy_junit}
fi
read -r status < {status}
if [ "$status" != 0 ]; then
    cat {sarif} >&2
    exit 1
fi
""".format(copy_junit = 'cp {} "$XML_OUTPUT_FILE"'.format(shell.quote(junit.short_path)) if junit else ":", status = shell.quote(info.status.short_path), sarif = shell.quote(info.sarif.short_path)),
        is_executable = True,
    )
    return [DefaultInfo(executable = script, runfiles = ctx.runfiles(files = [info.sarif, info.status] + ([junit] if junit else [])))]

elide_check_test = rule(
    implementation = _check_test_impl,
    doc = "Fail on the recorded verdict of an elide_check target without rerunning the analyzer.",
    attrs = {"check": attr.label(mandatory = True, providers = [ElideReportInfo], doc = "Check to enforce.")},
    test = True,
)

def _html_impl(ctx):
    output = ctx.actions.declare_file(ctx.label.name + ".html")
    inputs = []
    args = ctx.actions.args()
    args.add("--output", output)
    for kind in ["check", "build", "tests", "coverage"]:
        files = getattr(ctx.files, kind)
        inputs.extend(files)
        args.add_all(files, before_each = "--" + kind)
    if not inputs:
        fail("Provide at least one report input")
    ctx.actions.run(
        executable = ctx.attr._renderer[DefaultInfo].files_to_run,
        arguments = [args],
        inputs = inputs,
        outputs = [output],
        mnemonic = "ElideHtmlReport",
        progress_message = "Rendering Elide reports for %{label}",
    )
    return [DefaultInfo(files = depset([output])), OutputGroupInfo(elide_html = depset([output]))]

elide_html_report = rule(
    implementation = _html_impl,
    doc = "Render one offline HTML file from declared machine-readable reports without rerunning their producers.",
    attrs = {
        "build": attr.label_list(allow_files = [".sarif"], doc = "Build SARIF files."),
        "check": attr.label_list(allow_files = [".sarif"], doc = "elide_check targets or SARIF files."),
        "coverage": attr.label_list(allow_files = [".lcov", ".info", ".dat"], doc = "LCOV line coverage files."),
        "tests": attr.label_list(allow_files = [".xml"], doc = "JUnit XML files."),
        "_renderer": attr.label(default = "//elide/private/reports:render", cfg = "exec", executable = True),
    },
)
