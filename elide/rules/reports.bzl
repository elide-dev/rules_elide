# SPDX-License-Identifier: Apache-2.0
"""Read-only static analysis and offline reports."""

load("@bazel_skylib//lib:shell.bzl", "shell")
load("//elide:providers.bzl", "ElideReportInfo")
load("//elide/private:compile_common.bzl", "TOOLCHAIN_TYPE")

_LANGUAGES = {"java": "java", "js": "javascript", "kt": "kotlin", "ts": "typescript"}

def _check_impl(ctx):
    tool = ctx.toolchains[TOOLCHAIN_TYPE].elide_info
    languages = sorted({_LANGUAGES[src.extension]: True for src in ctx.files.srcs})
    if "java" in languages and "kotlin" in languages:
        fail("Check Java and Kotlin in separate targets")
    if not ctx.attr.only or [c for c in ctx.attr.only if c not in ["fmt", "lint", "types"]]:
        fail("only requires one or more of fmt, lint, types")
    if "types" in ctx.attr.only and ("javascript" in languages or "typescript" in languages):
        fail("rc.2 supports JavaScript and TypeScript fmt and lint only")
    sarif = ctx.actions.declare_file(ctx.label.name + ".sarif")
    status = ctx.actions.declare_file(ctx.label.name + ".status")
    args = ctx.actions.args()
    args.add("--binary", tool.binary)
    args.add("--sarif", sarif)
    args.add("--status", status)
    args.add("--lang", ",".join(languages))
    args.add("--only", ",".join(ctx.attr.only))
    args.add("--fail-on", ctx.attr.fail_on)
    paths = {}
    for flag, inputs in [("--src", ctx.files.srcs), ("--data", ctx.files.data)]:
        for f in inputs:
            if f.is_directory or f.short_path.startswith("../") or f.short_path in paths:
                fail("Expected distinct workspace files, got " + f.short_path)
            paths[f.short_path] = True
            args.add(flag, f)
            args.add(f.short_path)
    ctx.actions.run(
        executable = ctx.attr._driver[DefaultInfo].files_to_run,
        arguments = [args],
        inputs = depset(ctx.files.srcs + ctx.files.data, transitive = [tool.compile_tool_files]),
        outputs = [sarif, status],
        mnemonic = "ElideCheck",
    )
    return [
        DefaultInfo(files = depset([sarif])),
        OutputGroupInfo(sarif = depset([sarif]), status = depset([status])),
        ElideReportInfo(sarif = sarif, status = status),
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

def _check_test_impl(ctx):
    info = ctx.attr.check[ElideReportInfo]
    script = ctx.actions.declare_file(ctx.label.name + ".sh")
    ctx.actions.write(
        output = script,
        content = """#!/bin/sh
set -eu
read -r status < {status}
if [ "$status" != 0 ]; then
    cat {sarif} >&2
    exit 1
fi
""".format(status = shell.quote(info.status.short_path), sarif = shell.quote(info.sarif.short_path)),
        is_executable = True,
    )
    return [DefaultInfo(executable = script, runfiles = ctx.runfiles(files = [info.sarif, info.status]))]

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
    )
    return [DefaultInfo(files = depset([output]))]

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
