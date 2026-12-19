# SPDX-License-Identifier: Apache-2.0

"""The elide_toolchain rule wraps a concrete elide binary as a Bazel toolchain."""

load(":providers.bzl", "ElideToolchainInfo")

def _elide_toolchain_impl(ctx):
    # Exactly one driver or none. Never fail here: that would break analysis of every
    # Elide rule for users who do not build C. elide_cc_binary reports the problem.
    cc_compiler = ctx.files.cc_compiler[0] if len(ctx.files.cc_compiler) == 1 else None
    compile_tool_files = depset(
        direct = [ctx.executable.binary],
        transitive = [depset(ctx.files.compile_tool_files)],
    )
    tool_files = depset(
        direct = [ctx.executable.binary],
        transitive = [depset(ctx.files.tool_files)],
    )
    kotlin_stdlib_jars = depset(direct = ctx.files.kotlin_stdlib)
    return [platform_common.ToolchainInfo(
        elide_info = ElideToolchainInfo(
            binary = ctx.executable.binary,
            cc_compiler = cc_compiler,
            cc_tool_files = depset(
                direct = [cc_compiler] if cc_compiler else [],
                transitive = [depset(ctx.files.cc_tool_files)],
            ),
            compile_tool_files = compile_tool_files,
            runtime_tool_files = depset([ctx.executable.binary] + ctx.files.runtime_tool_files) if ctx.files.runtime_tool_files else depset(transitive = [tool_files, compile_tool_files]),
            javadoc_doclet = ctx.attr.javadoc_mode == "doclet" or (ctx.attr.javadoc_mode == "auto" and any(["/lib/resources/doclet/renderer/" in f.path for f in ctx.files.compile_tool_files])),
            bundled_java = any([f.basename in ["java.bin", "java.exe"] for f in ctx.files.bundled_java_files]) and any([f.basename == "modules" for f in ctx.files.bundled_java_files]),
            web_tool_files = depset([ctx.executable.binary] + ctx.files.web_tool_files) if ctx.files.web_tool_files else compile_tool_files,
            unified_compile_tool_files = depset([ctx.executable.binary] + ctx.files.unified_compile_tool_files) if ctx.files.unified_compile_tool_files else compile_tool_files,
            jextract_tool_files = depset(ctx.files.jextract_tool_files, transitive = [compile_tool_files]),
            kotlin_stdlib_jars = kotlin_stdlib_jars,
            version = ctx.attr.version,
            tool_files = tool_files,
            python_tool_files = depset(direct = [ctx.executable.binary] + ctx.files.python_tool_files),
        ),
    )]

elide_toolchain = rule(
    implementation = _elide_toolchain_impl,
    attrs = {
        "binary": attr.label(
            doc = "Executable target for the elide binary.",
            mandatory = True,
            executable = True,
            cfg = "exec",
            allow_files = True,
        ),
        "bundled_java_files": attr.label_list(allow_files = True, cfg = "exec", doc = "Bundled Java launcher and module image for self-contained JVM execution. Include these in compile_tool_files."),
        "cc_compiler": attr.label_list(
            doc = "At most one file: the bundled clang driver used by elide_cc_binary. Downloaded " +
                  "toolchains use elide_cc_compiler, which is empty when the distribution has no LLVM toolchain.",
            allow_files = True,
            cfg = "exec",
        ),
        "cc_tool_files": attr.label_list(
            doc = "Inputs for C compile/link actions (lld, clang resource headers, runtimes, sysroot). " +
                  "Downloaded toolchains use elide_cc_files.",
            allow_files = True,
            cfg = "exec",
        ),
        "compile_tool_files": attr.label_list(
            doc = "Inputs for JVM compile actions (javac, kotlinc, jar). " +
                  "Should reference the elide_compile_files filegroup.",
            allow_files = True,
            cfg = "exec",
        ),
        "javadoc_mode": attr.string(default = "auto", values = ["auto", "theme", "doclet"], doc = "Detect bundled doclet resources or select the CLI renderer flag explicitly."),
        "jextract_tool_files": attr.label_list(
            doc = "Additional inputs for C binding generation, including LLVM. " +
                  "Combined with compile_tool_files; downloaded toolchains use elide_jextract_files.",
            allow_files = True,
            cfg = "exec",
        ),
        "kotlin_stdlib": attr.label_list(
            doc = "Kotlin stdlib jars bundled with this Elide release (from kotlin_stdlib_jars filegroup).",
            allow_files = [".jar"],
            cfg = "exec",
        ),
        "python_tool_files": attr.label_list(
            doc = "Python runtime inputs from the elide_python_files filegroup. " +
                  "Include these when running Python through the toolchain binary.",
            allow_files = True,
            cfg = "exec",
        ),
        "runtime_tool_files": attr.label_list(allow_files = True, cfg = "exec", doc = "JVM and formatter runtime inputs. Defaults to tool_files plus compile_tool_files."),
        "tool_files": attr.label_list(
            doc = "Inputs for native-image actions (includes lib/svm, include/). " +
                  "Should reference the elide_native_image_files filegroup.",
            allow_files = True,
            cfg = "exec",
        ),
        "unified_compile_tool_files": attr.label_list(
            doc = "Distribution inputs for the in-process unified JVM compiler. Defaults to compile_tool_files.",
            allow_files = True,
            cfg = "exec",
        ),
        "version": attr.string(
            doc = "Semantic version of the elide binary.",
            mandatory = True,
        ),
        "web_tool_files": attr.label_list(allow_files = True, cfg = "exec", doc = "Standalone JS engine and bundler inputs. Defaults to compile_tool_files."),
    },
    provides = [platform_common.ToolchainInfo],
)
