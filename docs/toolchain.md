<!-- Generated with Stardoc: http://skydoc.bazel.build -->

The elide_toolchain rule wraps a concrete elide binary as a Bazel toolchain.

<a id="elide_toolchain"></a>

## elide_toolchain

<pre>
load("@rules_elide//elide:toolchain.bzl", "elide_toolchain")

elide_toolchain(<a href="#elide_toolchain-name">name</a>, <a href="#elide_toolchain-binary">binary</a>, <a href="#elide_toolchain-bundled_java_files">bundled_java_files</a>, <a href="#elide_toolchain-cc_compiler">cc_compiler</a>, <a href="#elide_toolchain-cc_tool_files">cc_tool_files</a>, <a href="#elide_toolchain-compile_tool_files">compile_tool_files</a>,
                <a href="#elide_toolchain-javadoc_mode">javadoc_mode</a>, <a href="#elide_toolchain-jextract_tool_files">jextract_tool_files</a>, <a href="#elide_toolchain-kotlin_stdlib">kotlin_stdlib</a>, <a href="#elide_toolchain-python_tool_files">python_tool_files</a>,
                <a href="#elide_toolchain-runtime_tool_files">runtime_tool_files</a>, <a href="#elide_toolchain-tool_files">tool_files</a>, <a href="#elide_toolchain-unified_compile_tool_files">unified_compile_tool_files</a>, <a href="#elide_toolchain-version">version</a>, <a href="#elide_toolchain-web_tool_files">web_tool_files</a>)
</pre>



**ATTRIBUTES**


| Name  | Description | Type | Mandatory | Default |
| :------------- | :------------- | :------------- | :------------- | :------------- |
| <a id="elide_toolchain-name"></a>name |  A unique name for this target.   | <a href="https://bazel.build/concepts/labels#target-names">Name</a> | required |  |
| <a id="elide_toolchain-binary"></a>binary |  Executable target for the elide binary.   | <a href="https://bazel.build/concepts/labels">Label</a> | required |  |
| <a id="elide_toolchain-bundled_java_files"></a>bundled_java_files |  Bundled Java launcher and module image for self-contained JVM execution. Include these in compile_tool_files.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_toolchain-cc_compiler"></a>cc_compiler |  At most one file: the bundled clang driver used by elide_cc_binary. Downloaded toolchains use elide_cc_compiler, which is empty when the distribution has no LLVM toolchain.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_toolchain-cc_tool_files"></a>cc_tool_files |  Inputs for C compile/link actions (lld, clang resource headers, runtimes, sysroot). Downloaded toolchains use elide_cc_files.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_toolchain-compile_tool_files"></a>compile_tool_files |  Inputs for JVM compile actions (javac, kotlinc, jar). Should reference the elide_compile_files filegroup.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_toolchain-javadoc_mode"></a>javadoc_mode |  Detect bundled doclet resources or select the CLI renderer flag explicitly.   | String | optional |  `"auto"`  |
| <a id="elide_toolchain-jextract_tool_files"></a>jextract_tool_files |  Additional inputs for C binding generation, including LLVM. Combined with compile_tool_files; downloaded toolchains use elide_jextract_files.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_toolchain-kotlin_stdlib"></a>kotlin_stdlib |  Kotlin stdlib jars bundled with this Elide release (from kotlin_stdlib_jars filegroup).   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_toolchain-python_tool_files"></a>python_tool_files |  Python runtime inputs from the elide_python_files filegroup. Include these when running Python through the toolchain binary.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_toolchain-runtime_tool_files"></a>runtime_tool_files |  JVM and formatter runtime inputs. Defaults to tool_files plus compile_tool_files.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_toolchain-tool_files"></a>tool_files |  Inputs for native-image actions (includes lib/svm, include/). Should reference the elide_native_image_files filegroup.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_toolchain-unified_compile_tool_files"></a>unified_compile_tool_files |  Distribution inputs for the in-process unified JVM compiler. Defaults to compile_tool_files.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_toolchain-version"></a>version |  Semantic version of the elide binary.   | String | required |  |
| <a id="elide_toolchain-web_tool_files"></a>web_tool_files |  Standalone JS engine and bundler inputs. Defaults to compile_tool_files.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
