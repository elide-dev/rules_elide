"""Build the offline instrumenter against the JaCoCo library of the Java toolchain."""

load("@rules_java//java/common:java_common.bzl", "java_common")
load("@rules_java//java/common:java_info.bzl", "JavaInfo")

def _coverage_tool_impl(ctx):
    toolchain = ctx.toolchains["@bazel_tools//tools/jdk:toolchain_type"].java
    jacoco = toolchain.jacocorunner.executable
    jar = ctx.actions.declare_file(ctx.label.name + ".jar")
    java_common.compile(
        ctx,
        source_files = [ctx.file.src],
        output = jar,
        deps = [JavaInfo(output_jar = jacoco, compile_jar = jacoco)],
        java_toolchain = toolchain,
        enable_annotation_processing = False,
    )
    return [DefaultInfo(files = depset([jar]))]

coverage_tool = rule(
    implementation = _coverage_tool_impl,
    attrs = {"src": attr.label(allow_single_file = [".java"], mandatory = True)},
    fragments = ["java"],
    toolchains = ["@bazel_tools//tools/jdk:toolchain_type"],
)
