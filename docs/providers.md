<!-- Generated with Stardoc: http://skydoc.bazel.build -->

Public providers for rules_elide.

<a id="ElideAnalysisInfo"></a>

## ElideAnalysisInfo

<pre>
load("@rules_elide//elide:providers.bzl", "ElideAnalysisInfo")

ElideAnalysisInfo(<a href="#ElideAnalysisInfo-direct">direct</a>, <a href="#ElideAnalysisInfo-sources">sources</a>, <a href="#ElideAnalysisInfo-transitive">transitive</a>)
</pre>

Per-category SARIF artifacts collected by elide_check_aspect.

**FIELDS**

| Name  | Description |
| :------------- | :------------- |
| <a id="ElideAnalysisInfo-direct"></a>direct |  Dict of category to depset of this target's SARIF files.    |
| <a id="ElideAnalysisInfo-sources"></a>sources |  Direct workspace sources eligible for explicit in-place formatting.    |
| <a id="ElideAnalysisInfo-transitive"></a>transitive |  Dict of category to depset including dependencies and exports.    |


<a id="ElideInfo"></a>

## ElideInfo

<pre>
load("@rules_elide//elide:providers.bzl", "ElideInfo")

ElideInfo(<a href="#ElideInfo-classpath_guards">classpath_guards</a>, <a href="#ElideInfo-exported_compiler_plugins">exported_compiler_plugins</a>, <a href="#ElideInfo-manifest">manifest</a>)
</pre>

Elide-specific metadata emitted by rules_elide build rules.

**FIELDS**

| Name  | Description |
| :------------- | :------------- |
| <a id="ElideInfo-classpath_guards"></a>classpath_guards |  depset[File]. Compiler classpath guards for transitive ABI jars.    |
| <a id="ElideInfo-exported_compiler_plugins"></a>exported_compiler_plugins |  depset[Target]. Compiler plugins propagated to direct rdeps. Mirrors java_plugin's exported_plugins.    |
| <a id="ElideInfo-manifest"></a>manifest |  File or None. Optional elide.pkl-style project manifest.    |


<a id="ElideReportInfo"></a>

## ElideReportInfo

<pre>
load("@rules_elide//elide:providers.bzl", "ElideReportInfo")

ElideReportInfo(<a href="#ElideReportInfo-junit">junit</a>, <a href="#ElideReportInfo-sarif">sarif</a>, <a href="#ElideReportInfo-status">status</a>)
</pre>

Machine-readable check result and its independently enforceable verdict.

**FIELDS**

| Name  | Description |
| :------------- | :------------- |
| <a id="ElideReportInfo-junit"></a>junit |  File. Per-target and per-analyzer JUnit cases for the verdict test.    |
| <a id="ElideReportInfo-sarif"></a>sarif |  File. SARIF 2.1.0 findings with workspace-relative locations.    |
| <a id="ElideReportInfo-status"></a>status |  File. Zero for a passing check, one for findings at the threshold.    |


<a id="ElideToolchainInfo"></a>

## ElideToolchainInfo

<pre>
load("@rules_elide//elide:providers.bzl", "ElideToolchainInfo")

ElideToolchainInfo(<a href="#ElideToolchainInfo-binary">binary</a>, <a href="#ElideToolchainInfo-bundled_java">bundled_java</a>, <a href="#ElideToolchainInfo-cc_compiler">cc_compiler</a>, <a href="#ElideToolchainInfo-cc_tool_files">cc_tool_files</a>, <a href="#ElideToolchainInfo-compile_tool_files">compile_tool_files</a>,
                   <a href="#ElideToolchainInfo-javadoc_doclet">javadoc_doclet</a>, <a href="#ElideToolchainInfo-jextract_tool_files">jextract_tool_files</a>, <a href="#ElideToolchainInfo-kotlin_stdlib_jars">kotlin_stdlib_jars</a>, <a href="#ElideToolchainInfo-python_tool_files">python_tool_files</a>,
                   <a href="#ElideToolchainInfo-runtime_tool_files">runtime_tool_files</a>, <a href="#ElideToolchainInfo-tool_files">tool_files</a>, <a href="#ElideToolchainInfo-unified_compile_tool_files">unified_compile_tool_files</a>, <a href="#ElideToolchainInfo-version">version</a>,
                   <a href="#ElideToolchainInfo-web_tool_files">web_tool_files</a>)
</pre>

Resolved Elide toolchain information.

**FIELDS**

| Name  | Description |
| :------------- | :------------- |
| <a id="ElideToolchainInfo-binary"></a>binary |  File. The elide binary executable.    |
| <a id="ElideToolchainInfo-bundled_java"></a>bundled_java |  bool. Distribution contains both the Java launcher and JDK module image.    |
| <a id="ElideToolchainInfo-cc_compiler"></a>cc_compiler |  File or None. Bundled LLVM clang driver for C compile/link actions, if the distribution has one.    |
| <a id="ElideToolchainInfo-cc_tool_files"></a>cc_tool_files |  depset[File]. Inputs for C compile/link actions: clang, lld, resource headers, runtimes, and sysroot.    |
| <a id="ElideToolchainInfo-compile_tool_files"></a>compile_tool_files |  depset[File]. Inputs for JVM compile actions (javac, kotlinc, jar). Excludes LLVM and native-image-only subtrees (lib/llvm, lib/static, lib/svm, lib/truffle, doc).    |
| <a id="ElideToolchainInfo-javadoc_doclet"></a>javadoc_doclet |  bool. Javadoc supports the --doclet selector.    |
| <a id="ElideToolchainInfo-jextract_tool_files"></a>jextract_tool_files |  depset[File]. JVM tools plus LLVM inputs needed for C binding generation.    |
| <a id="ElideToolchainInfo-kotlin_stdlib_jars"></a>kotlin_stdlib_jars |  depset[File]. Kotlin stdlib jar(s) bundled with this Elide release.    |
| <a id="ElideToolchainInfo-python_tool_files"></a>python_tool_files |  depset[File]. Python runtime inputs, including resources and component markers.    |
| <a id="ElideToolchainInfo-runtime_tool_files"></a>runtime_tool_files |  depset[File]. JVM launcher and formatter runtime inputs.    |
| <a id="ElideToolchainInfo-tool_files"></a>tool_files |  depset[File]. Inputs for native-image actions (includes lib/svm, include/).    |
| <a id="ElideToolchainInfo-unified_compile_tool_files"></a>unified_compile_tool_files |  depset[File]. Distribution inputs for the unified JVM compiler.    |
| <a id="ElideToolchainInfo-version"></a>version |  string. Semantic version of the elide binary.    |
| <a id="ElideToolchainInfo-web_tool_files"></a>web_tool_files |  depset[File]. Standalone JavaScript tooling inputs.    |


<a id="ElideWebInfo"></a>

## ElideWebInfo

<pre>
load("@rules_elide//elide:providers.bzl", "ElideWebInfo")

ElideWebInfo(<a href="#ElideWebInfo-files">files</a>)
</pre>

Source and package inputs for Elide web operations.

**FIELDS**

| Name  | Description |
| :------------- | :------------- |
| <a id="ElideWebInfo-files"></a>files |  depset[File]. Source files, linked packages and project data.    |
