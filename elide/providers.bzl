# SPDX-License-Identifier: Apache-2.0

"""Public providers for rules_elide."""

ElideToolchainInfo = provider(
    doc = "Resolved Elide toolchain information.",
    fields = {
        "binary": "File. The elide binary executable.",
        "bundled_java": "bool. Distribution contains both the Java launcher and JDK module image.",
        "cc_compiler": "File or None. Bundled LLVM clang driver for C compile/link actions, if the distribution has one.",
        "cc_tool_files": "depset[File]. Inputs for C compile/link actions: clang, lld, resource headers, runtimes, and sysroot.",
        "compile_tool_files": "depset[File]. Inputs for JVM compile actions (javac, kotlinc, jar). " +
                              "Excludes LLVM and native-image-only subtrees (lib/llvm, lib/static, lib/svm, lib/truffle, doc).",
        "javadoc_doclet": "bool. Javadoc supports the --doclet selector.",
        "jextract_tool_files": "depset[File]. JVM tools plus LLVM inputs needed for C binding generation.",
        "kotlin_stdlib_jars": "depset[File]. Kotlin stdlib jar(s) bundled with this Elide release.",
        "python_tool_files": "depset[File]. Python runtime inputs, including resources and component markers.",
        "runtime_tool_files": "depset[File]. JVM launcher and formatter runtime inputs.",
        "tool_files": "depset[File]. Inputs for native-image actions (includes lib/svm, include/).",
        "unified_compile_tool_files": "depset[File]. Distribution inputs for the unified JVM compiler.",
        "version": "string. Semantic version of the elide binary.",
        "web_tool_files": "depset[File]. Standalone JavaScript tooling inputs.",
    },
)

ElideInfo = provider(
    doc = "Elide-specific metadata emitted by rules_elide build rules.",
    fields = {
        "classpath_guards": "depset[File]. Compiler classpath guards for transitive ABI jars.",
        "exported_compiler_plugins": "depset[Target]. Compiler plugins propagated " +
                                     "to direct rdeps. Mirrors java_plugin's exported_plugins.",
        "manifest": "File or None. Optional elide.pkl-style project manifest.",
    },
)

ElideReportInfo = provider(
    doc = "Machine-readable check result and its independently enforceable verdict.",
    fields = {
        "junit": "File. Per-target and per-analyzer JUnit cases for the verdict test.",
        "sarif": "File. SARIF 2.1.0 findings with workspace-relative locations.",
        "status": "File. Zero for a passing check, one for findings at the threshold.",
    },
)

ElideAnalysisInfo = provider(
    doc = "Per-category SARIF artifacts collected by elide_check_aspect.",
    fields = {
        "direct": "Dict of category to depset of this target's SARIF files.",
        "sources": "Direct workspace sources eligible for explicit in-place formatting.",
        "transitive": "Dict of category to depset including dependencies and exports.",
    },
)

ElideWebInfo = provider(
    doc = "Source and package inputs for Elide web operations.",
    fields = {"files": "depset[File]. Source files, linked packages and project data."},
)
