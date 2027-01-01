# SPDX-License-Identifier: Apache-2.0
"""Analysis coverage for the public JVM tools and processor rules."""

load("@bazel_skylib//lib:unittest.bzl", "analysistest", "asserts")
load("@bazel_skylib//rules:write_file.bzl", "write_file")
load("//elide:defs.bzl", "ElideAnalysisInfo", "elide_check", "elide_check_aspect", "elide_html_report", "elide_jar", "elide_javadoc", "elide_javap", "elide_jdeps", "elide_jextract", "elide_kapt", "elide_ksp")

def _dep_holder_impl(ctx):
    return [DefaultInfo(files = depset(ctx.files.srcs))]

_dep_holder = rule(
    implementation = _dep_holder_impl,
    attrs = {
        "deps": attr.label_list(),
        "srcs": attr.label_list(allow_files = True),
    },
)

def _aspect_skip_test_impl(ctx):
    env = analysistest.begin(ctx)
    target = analysistest.target_under_test(env)
    asserts.true(env, ElideAnalysisInfo in target, "skipped targets and their consumers must provide ElideAnalysisInfo")
    info = target[ElideAnalysisInfo]
    asserts.equals(env, [], info.sources)
    for category in ["fmt", "lint", "types"]:
        asserts.equals(env, [], info.direct[category].to_list())
        asserts.equals(env, [], info.transitive[category].to_list())
    return analysistest.end(env)

_aspect_skip_test = analysistest.make(
    _aspect_skip_test_impl,
    extra_target_under_test_aspects = [elide_check_aspect],
)

def _tools_test_impl(ctx):
    env = analysistest.begin(ctx)
    actions = analysistest.target_actions(env)
    matches = [a for a in actions if a.mnemonic == ctx.attr.mnemonic]
    asserts.equals(env, 1, len(matches))
    if matches:
        action = matches[0]
        for flag in ctx.attr.flags:
            asserts.true(env, flag in action.argv, "missing " + flag)
        if ctx.attr.mnemonic == "ElideJavadoc":
            for flag in ["--theme", "--doclet"]:
                asserts.equals(env, flag in ctx.attr.flags, flag in action.argv, "unexpected javadoc mode")
        for name in ctx.attr.input_names:
            asserts.true(env, any([f.basename == name for f in action.inputs.to_list()]), "undeclared input " + name)
    for suffix in ctx.attr.output_suffixes:
        asserts.true(env, any([f.path.endswith(suffix) for a in actions for f in a.outputs.to_list()]), "missing output " + suffix)
    return analysistest.end(env)

_TOOLS_ATTRS = {
    "flags": attr.string_list(),
    "input_names": attr.string_list(),
    "mnemonic": attr.string(),
    "output_suffixes": attr.string_list(),
}
_tools_test = analysistest.make(_tools_test_impl, attrs = _TOOLS_ATTRS)
_legacy_doc_test = analysistest.make(
    _tools_test_impl,
    attrs = _TOOLS_ATTRS,
    config_settings = {
        "//command_line_option:extra_toolchains": [str(Label("//tests:_test_elide_theme_toolchain"))],
    },
)

def _invalid_test_impl(ctx):
    env = analysistest.begin(ctx)
    asserts.expect_failure(env, ctx.attr.message)
    return analysistest.end(env)

_invalid_test = analysistest.make(
    _invalid_test_impl,
    expect_failure = True,
    attrs = {"message": attr.string()},
)

def jvm_tools_test_suite(name):
    """Defines analysis-only fixtures and a suite.

    Args:
        name: Test suite name.
    """
    for file, content in [("Doc.java", "public class Doc {}"), ("api.h", "int add(int a, int b);"), ("types.h", "typedef int number;"), ("processor.jar", "analysis-only fixture")]:
        write_file(name = "_tool_" + file, out = "tool_fixture/" + file, content = [content], tags = ["manual"])
    common = {"tags": ["manual"], "testonly": True}
    elide_check(name = "_check", srcs = [":_tool_Doc.java"], only = ["types"], fail_on = "warning", **common)
    _dep_holder(
        name = "_aspect_skip_holder",
        srcs = [":_tool_Doc.java"],
        deps = [":_check", "@kt_test_deps//:org_junit_jupiter_junit_jupiter"],
        **common,
    )
    _aspect_skip_test(name = "aspect_skip_report_test", target_under_test = ":_check")
    _aspect_skip_test(name = "aspect_skip_external_test", target_under_test = "@kt_test_deps//:org_junit_jupiter_junit_jupiter")
    _aspect_skip_test(name = "aspect_skip_transitive_test", target_under_test = ":_aspect_skip_holder")
    elide_html_report(name = "_report", check = [":_check"], **common)
    elide_javadoc(name = "_doc", srcs = [":_tool_Doc.java"], theme = "elide", **common)
    elide_jar(name = "_archive", srcs = [":_tool_Doc.java"], strip_prefix = "tests/tool_fixture", **common)
    elide_jdeps(name = "_jdeps", srcs = [":_dep_lib_fixture"], **common)
    elide_javap(name = "_javap", deps = [":_dep_lib_fixture"], classes = ["Hello"], **common)
    elide_jextract(name = "_extract", srcs = [":_tool_api.h"], hdrs = [":_tool_types.h"], package = "bindings", **common)
    elide_kapt(name = "_kapt", srcs = [":_tool_Doc.java"], processor_jars = [":_tool_processor.jar"], processors = ["example.P"], processor_options = {"name": "Generated"}, **common)
    elide_ksp(name = "_ksp", srcs = [":_tool_Doc.java"], processor_jars = [":_tool_processor.jar"], **common)
    _legacy_doc_test(
        name = "legacy_doc_tool_test",
        target_under_test = ":_doc",
        mnemonic = "ElideJavadoc",
        flags = ["--theme", "elide", "-notimestamp"],
        input_names = ["Doc.java"],
        output_suffixes = ["-javadoc.jar", "_html"],
    )
    cases = [
        ("check", "ElideCheck", ["--only", "types", "--lang", "java", "--fail-on", "warning"], ["Doc.java"], [".sarif", ".status", ".junit.xml"]),
        ("report", "ElideHtmlReport", ["--check", "--output"], ["_check.sarif"], [".html"]),
        ("doc", "ElideJavadoc", ["--doclet", "elide", "-notimestamp"], ["Doc.java"], ["-javadoc.jar", "_html"]),
        ("archive", "ElideJar", ["--date=1980-01-01T00:00:02Z", "Doc.java"], ["Doc.java"], [".jar"]),
        ("jdeps", "ElideJdeps", ["jdeps"], [], [".txt"]),
        ("javap", "ElideJavap", ["javap", "Hello"], [], [".txt"]),
        ("extract", "ElideJextract", ["--target-package", "bindings", "-I"], ["api.h", "types.h"], [".srcjar", "_sources"]),
        ("kapt", "ElideKapt", ["--kapt-sources", "--kapt-stubs", "--processors", "example.P", "--processor-option", "name=Generated"], ["processor.jar"], [".srcjar", "-classes.jar", "-stubs.jar"]),
        ("ksp", "ElideKsp", ["--ksp-sources", "--ksp-classes", "--processorpath"], ["processor.jar"], [".srcjar", "-classes.jar"]),
    ]
    for case, mnemonic, flags, inputs, outputs in cases:
        _tools_test(name = case + "_tool_test", target_under_test = ":_" + case, mnemonic = mnemonic, flags = flags, input_names = inputs, output_suffixes = outputs)
    elide_jar(name = "_bad_strip", srcs = [":_tool_Doc.java"], strip_prefix = "wrong", **common)
    elide_jdeps(name = "_empty_jdeps", **common)
    elide_javap(name = "_empty_javap", **common)
    elide_kapt(name = "_missing_processor", srcs = [":_tool_Doc.java"], **common)
    elide_ksp(name = "_named_ksp", srcs = [":_tool_Doc.java"], processor_jars = [":_tool_processor.jar"], processors = ["example.P"], **common)
    elide_check(name = "_bad_category", srcs = [":_tool_Doc.java"], only = ["fix"], **common)
    elide_html_report(name = "_empty_report", **common)
    invalid_cases = [
        ("bad_category", "only requires one or more"),
        ("empty_report", "Provide at least one report input"),
        ("bad_strip", "is not under strip_prefix"),
        ("empty_jdeps", "requires at least one jar or class file"),
        ("empty_javap", "requires at least one class name"),
        ("missing_processor", "Provide processor_deps or processor_jars"),
        ("named_ksp", "processors is only valid for KAPT"),
    ]
    for case, message in invalid_cases:
        _invalid_test(name = case + "_test", target_under_test = ":_" + case, message = message)
    native.test_suite(
        name = name,
        tests = [
            ":aspect_skip_external_test",
            ":aspect_skip_report_test",
            ":aspect_skip_transitive_test",
            ":legacy_doc_tool_test",
        ] + [":" + case[0] + "_tool_test" for case in cases] + [":" + case[0] + "_test" for case in invalid_cases],
    )
