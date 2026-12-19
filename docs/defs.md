<!-- Generated with Stardoc: http://skydoc.bazel.build -->

Public API entry point for rules_elide.

Downstream users should load all symbols from this file. Internal paths under
`elide/` are not part of the stable API.

<a id="elide_analysis_report"></a>

## elide_analysis_report

<pre>
load("@rules_elide//elide:defs.bzl", "elide_analysis_report")

elide_analysis_report(<a href="#elide_analysis_report-name">name</a>, <a href="#elide_analysis_report-baseline">baseline</a>, <a href="#elide_analysis_report-fail_on">fail_on</a>, <a href="#elide_analysis_report-only">only</a>, <a href="#elide_analysis_report-targets">targets</a>, <a href="#elide_analysis_report-transitive">transitive</a>)
</pre>

Check existing targets and merge their SARIF runs. Shared dependencies are included once.

**ATTRIBUTES**


| Name  | Description | Type | Mandatory | Default |
| :------------- | :------------- | :------------- | :------------- | :------------- |
| <a id="elide_analysis_report-name"></a>name |  A unique name for this target.   | <a href="https://bazel.build/concepts/labels#target-names">Name</a> | required |  |
| <a id="elide_analysis_report-baseline"></a>baseline |  Prior rules_elide report with fingerprints. Only new findings count against the test threshold.   | <a href="https://bazel.build/concepts/labels">Label</a> | optional |  `None`  |
| <a id="elide_analysis_report-fail_on"></a>fail_on |  Lowest failing severity. Changing this only re-evaluates the aggregate.   | String | optional |  `"error"`  |
| <a id="elide_analysis_report-only"></a>only |  Categories to collect. types uses the JVM compile classpath.   | List of strings | optional |  `["fmt", "lint"]`  |
| <a id="elide_analysis_report-targets"></a>targets |  Targets with supported workspace sources.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | required |  |
| <a id="elide_analysis_report-transitive"></a>transitive |  Include deps and exports recursively.   | Boolean | optional |  `False`  |


<a id="elide_api_check"></a>

## elide_api_check

<pre>
load("@rules_elide//elide:defs.bzl", "elide_api_check")

elide_api_check(<a href="#elide_api_check-name">name</a>, <a href="#elide_api_check-baseline">baseline</a>, <a href="#elide_api_check-site">site</a>)
</pre>

Report removed symbols and changed declared signatures as SARIF. Pair with elide_check_test to enforce.

**ATTRIBUTES**


| Name  | Description | Type | Mandatory | Default |
| :------------- | :------------- | :------------- | :------------- | :------------- |
| <a id="elide_api_check-name"></a>name |  A unique name for this target.   | <a href="https://bazel.build/concepts/labels#target-names">Name</a> | required |  |
| <a id="elide_api_check-baseline"></a>baseline |  Reviewed .api.json snapshot.   | <a href="https://bazel.build/concepts/labels">Label</a> | required |  |
| <a id="elide_api_check-site"></a>site |  An elide_docs_site target.   | <a href="https://bazel.build/concepts/labels">Label</a> | required |  |


<a id="elide_apidocs"></a>

## elide_apidocs

<pre>
load("@rules_elide//elide:defs.bzl", "elide_apidocs")

elide_apidocs(<a href="#elide_apidocs-name">name</a>, <a href="#elide_apidocs-deps">deps</a>, <a href="#elide_apidocs-data">data</a>, <a href="#elide_apidocs-doclet">doclet</a>, <a href="#elide_apidocs-doclet_class">doclet_class</a>, <a href="#elide_apidocs-exclude_packages">exclude_packages</a>, <a href="#elide_apidocs-generated_sources">generated_sources</a>,
              <a href="#elide_apidocs-include_subpackages">include_subpackages</a>, <a href="#elide_apidocs-java_runtime">java_runtime</a>, <a href="#elide_apidocs-javadoc_opts">javadoc_opts</a>, <a href="#elide_apidocs-jvm_flags">jvm_flags</a>, <a href="#elide_apidocs-links">links</a>, <a href="#elide_apidocs-module_name">module_name</a>,
              <a href="#elide_apidocs-offline_links">offline_links</a>, <a href="#elide_apidocs-packages">packages</a>, <a href="#elide_apidocs-problems">problems</a>, <a href="#elide_apidocs-source_ref">source_ref</a>, <a href="#elide_apidocs-theme">theme</a>, <a href="#elide_apidocs-title">title</a>, <a href="#elide_apidocs-version">version</a>)
</pre>

Generates an API reference site with a custom doclet.

Javadoc runs once, in unnamed-module `-sourcepath` mode, over the unpacked source jars of
`deps` (module descriptors are dropped), the way `mx javadoc --unified` documents several
projects as one reference. The compile classpath is the transitive compile classpath of `deps`,
so public API that refers to annotation-processor-generated classes resolves.

javadoc comes from `java_runtime`: by default the execution-platform runtime that
`--tool_java_runtime_version` selects. elide-dev/doclet needs JDK 25. Documenting GraalVM
sources needs a JDK without GraalVM modules, such as LabsJDK: a GraalVM JDK already contains
`org.graalvm.*`, and javadoc fails with "package exists in another module".

The doclet renders through the Elide binary of the registered Elide toolchain, passed as the
`APIDOCS_JS_RUNTIME` environment variable. Outputs are the site directory (`<name>_site`,
output group `apidocs_site`) and a reproducible `<name>.tar.gz` (output group
`apidocs_archive`).

```starlark
elide_apidocs(
    name = "api_reference",
    deps = [":api"],
    doclet = "@elide_doclet//:doclet",
    packages = ["com.example.api"],
    title = "Example API",
    version = "1.0.0",
)
```

**ATTRIBUTES**


| Name  | Description | Type | Mandatory | Default |
| :------------- | :------------- | :------------- | :------------- | :------------- |
| <a id="elide_apidocs-name"></a>name |  A unique name for this target.   | <a href="https://bazel.build/concepts/labels#target-names">Name</a> | required |  |
| <a id="elide_apidocs-deps"></a>deps |  Targets to document. Their source jars are the sources, and their transitive compile jars the classpath.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | required |  |
| <a id="elide_apidocs-data"></a>data |  Files that `javadoc_opts` refer to with `$(execpath)`.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_apidocs-doclet"></a>doclet |  The doclet: a jar, or a target providing `JavaInfo` (its runtime classpath becomes `-docletpath`). elide-dev/doclet has no release yet; build it from a pinned commit (see docs/api_reference.md).   | <a href="https://bazel.build/concepts/labels">Label</a> | required |  |
| <a id="elide_apidocs-doclet_class"></a>doclet_class |  The doclet's class.   | String | optional |  `"dev.elide.doclet.ElideDoclet"`  |
| <a id="elide_apidocs-exclude_packages"></a>exclude_packages |  Packages left out, with their subpackages (`-exclude`).   | List of strings | optional |  `[]`  |
| <a id="elide_apidocs-generated_sources"></a>generated_sources |  Also document the annotation-processor source jars of `deps`, as `mx javadoc` does. When false, generated classes are still on the classpath.   | Boolean | optional |  `True`  |
| <a id="elide_apidocs-include_subpackages"></a>include_subpackages |  Expand selected packages to include their subpackages. Disable to document only the named packages.   | Boolean | optional |  `True`  |
| <a id="elide_apidocs-java_runtime"></a>java_runtime |  The JDK that runs javadoc. The default follows `--tool_java_runtime_version`.   | <a href="https://bazel.build/concepts/labels">Label</a> | optional |  `"@bazel_tools//tools/jdk:current_java_runtime"`  |
| <a id="elide_apidocs-javadoc_opts"></a>javadoc_opts |  Additional javadoc and doclet options, after the generated ones. `$(execpath)` expands labels in `data`.   | List of strings | optional |  `[]`  |
| <a id="elide_apidocs-jvm_flags"></a>jvm_flags |  JVM flags for the javadoc process, such as `-Xmx4g`.   | List of strings | optional |  `[]`  |
| <a id="elide_apidocs-links"></a>links |  Javadoc sites to link to (`-link`). javadoc downloads each `element-list`, which needs network access in the action; prefer `offline_links`.   | List of strings | optional |  `[]`  |
| <a id="elide_apidocs-module_name"></a>module_name |  Library name in `api.json` (`--module-name`); defaults to `title`.   | String | optional |  `""`  |
| <a id="elide_apidocs-offline_links"></a>offline_links |  Javadoc sites to link to without network access (`-linkoffline`): site URL to a label of its `element-list` file, or of a directory holding it.   | Dictionary: String -> Label | optional |  `{}`  |
| <a id="elide_apidocs-packages"></a>packages |  Packages to document, with their subpackages (`-subpackages`). Empty documents every package in the source jars.   | List of strings | optional |  `[]`  |
| <a id="elide_apidocs-problems"></a>problems |  How the doclet reports comments it cannot represent (`--problems`), such as `warning` or `error,inheritdoc=warning`. The doclet's default is `error`.   | String | optional |  `""`  |
| <a id="elide_apidocs-source_ref"></a>source_ref |  Revision for source links (`--source-ref`).   | String | optional |  `""`  |
| <a id="elide_apidocs-theme"></a>theme |  Renderer theme JSON (`--theme`).   | <a href="https://bazel.build/concepts/labels">Label</a> | optional |  `None`  |
| <a id="elide_apidocs-title"></a>title |  Reference title (`-doctitle` and `-windowtitle`).   | String | optional |  `""`  |
| <a id="elide_apidocs-version"></a>version |  Library version in `api.json` (`--module-version`).   | String | optional |  `""`  |


<a id="elide_cc_binary"></a>

## elide_cc_binary

<pre>
load("@rules_elide//elide:defs.bzl", "elide_cc_binary")

elide_cc_binary(<a href="#elide_cc_binary-name">name</a>, <a href="#elide_cc_binary-srcs">srcs</a>, <a href="#elide_cc_binary-data">data</a>, <a href="#elide_cc_binary-hdrs">hdrs</a>, <a href="#elide_cc_binary-copts">copts</a>, <a href="#elide_cc_binary-defines">defines</a>, <a href="#elide_cc_binary-linkopts">linkopts</a>)
</pre>

Compiles and links a C executable with Elide's bundled LLVM toolchain.

Each `.c` source is compiled in its own action, then linked with lld against the
distribution's glibc sysroot, compiler-rt, and libunwind. Actions use only the
toolchain's declared `cc_tool_files`, run with an empty environment, and never
consult a host compiler, headers, or libraries. Output targets the toolchain's
own Linux platform; cross-compilation and C++ are not supported.

`elide cc` itself is not used: in Elide 1.6.3 it only compiles a single
freestanding source without system headers or linking.

**ATTRIBUTES**


| Name  | Description | Type | Mandatory | Default |
| :------------- | :------------- | :------------- | :------------- | :------------- |
| <a id="elide_cc_binary-name"></a>name |  A unique name for this target.   | <a href="https://bazel.build/concepts/labels#target-names">Name</a> | required |  |
| <a id="elide_cc_binary-srcs"></a>srcs |  C sources and private headers.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | required |  |
| <a id="elide_cc_binary-data"></a>data |  Runtime data files.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_cc_binary-hdrs"></a>hdrs |  Headers included by srcs. Include them by workspace-relative path.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_cc_binary-copts"></a>copts |  Additional compiler options, e.g. `-O2` or `-Wall`.   | List of strings | optional |  `[]`  |
| <a id="elide_cc_binary-defines"></a>defines |  Preprocessor definitions, NAME or NAME=VALUE.   | List of strings | optional |  `[]`  |
| <a id="elide_cc_binary-linkopts"></a>linkopts |  Additional linker driver options, e.g. `-lm`.   | List of strings | optional |  `[]`  |


<a id="elide_cc_object"></a>

## elide_cc_object

<pre>
load("@rules_elide//elide:defs.bzl", "elide_cc_object")

elide_cc_object(<a href="#elide_cc_object-name">name</a>, <a href="#elide_cc_object-src">src</a>, <a href="#elide_cc_object-hdrs">hdrs</a>, <a href="#elide_cc_object-copts">copts</a>)
</pre>

Compile a freestanding C or C++ object with bundled Clang resource headers. No host SDK or linking.

**ATTRIBUTES**


| Name  | Description | Type | Mandatory | Default |
| :------------- | :------------- | :------------- | :------------- | :------------- |
| <a id="elide_cc_object-name"></a>name |  A unique name for this target.   | <a href="https://bazel.build/concepts/labels#target-names">Name</a> | required |  |
| <a id="elide_cc_object-src"></a>src |  Source translation unit.   | <a href="https://bazel.build/concepts/labels">Label</a> | required |  |
| <a id="elide_cc_object-hdrs"></a>hdrs |  Declared project headers.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_cc_object-copts"></a>copts |  Extra Clang options.   | List of strings | optional |  `[]`  |


<a id="elide_check"></a>

## elide_check

<pre>
load("@rules_elide//elide:defs.bzl", "elide_check")

elide_check(<a href="#elide_check-name">name</a>, <a href="#elide_check-srcs">srcs</a>, <a href="#elide_check-data">data</a>, <a href="#elide_check-fail_on">fail_on</a>, <a href="#elide_check-only">only</a>)
</pre>

Run Elide check once. Findings produce SARIF. Use elide_check_test to enforce the threshold.

**ATTRIBUTES**


| Name  | Description | Type | Mandatory | Default |
| :------------- | :------------- | :------------- | :------------- | :------------- |
| <a id="elide_check-name"></a>name |  A unique name for this target.   | <a href="https://bazel.build/concepts/labels#target-names">Name</a> | required |  |
| <a id="elide_check-srcs"></a>srcs |  Workspace sources to check without modification.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | required |  |
| <a id="elide_check-data"></a>data |  Additional project files, such as analyzer configuration.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_check-fail_on"></a>fail_on |  Lowest severity that fails the companion test.   | String | optional |  `"error"`  |
| <a id="elide_check-only"></a>only |  Check categories. types is opt-in for self-contained Java or Kotlin.   | List of strings | optional |  `["fmt", "lint"]`  |


<a id="elide_check_test"></a>

## elide_check_test

<pre>
load("@rules_elide//elide:defs.bzl", "elide_check_test")

elide_check_test(<a href="#elide_check_test-name">name</a>, <a href="#elide_check_test-check">check</a>)
</pre>

Fail on the recorded verdict of an elide_check target without rerunning the analyzer.

**ATTRIBUTES**


| Name  | Description | Type | Mandatory | Default |
| :------------- | :------------- | :------------- | :------------- | :------------- |
| <a id="elide_check_test-name"></a>name |  A unique name for this target.   | <a href="https://bazel.build/concepts/labels#target-names">Name</a> | required |  |
| <a id="elide_check_test-check"></a>check |  Check to enforce.   | <a href="https://bazel.build/concepts/labels">Label</a> | required |  |


<a id="elide_docs_site"></a>

## elide_docs_site

<pre>
load("@rules_elide//elide:defs.bzl", "elide_docs_site")

elide_docs_site(<a href="#elide_docs_site-name">name</a>, <a href="#elide_docs_site-targets">targets</a>, <a href="#elide_docs_site-transitive">transitive</a>)
</pre>

Build an offline Java documentation site and a sorted public signature snapshot with Elide 1.7.

**ATTRIBUTES**


| Name  | Description | Type | Mandatory | Default |
| :------------- | :------------- | :------------- | :------------- | :------------- |
| <a id="elide_docs_site-name"></a>name |  A unique name for this target.   | <a href="https://bazel.build/concepts/labels#target-names">Name</a> | required |  |
| <a id="elide_docs_site-targets"></a>targets |  Java library targets to document.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | required |  |
| <a id="elide_docs_site-transitive"></a>transitive |  Traverse deps and exports.   | Boolean | optional |  `True`  |


<a id="elide_format"></a>

## elide_format

<pre>
load("@rules_elide//elide:defs.bzl", "elide_format")

elide_format(<a href="#elide_format-name">name</a>, <a href="#elide_format-srcs">srcs</a>, <a href="#elide_format-target">target</a>)
</pre>



**ATTRIBUTES**


| Name  | Description | Type | Mandatory | Default |
| :------------- | :------------- | :------------- | :------------- | :------------- |
| <a id="elide_format-name"></a>name |  A unique name for this target.   | <a href="https://bazel.build/concepts/labels#target-names">Name</a> | required |  |
| <a id="elide_format-srcs"></a>srcs |  Source files to format. All must be .java or all .kt/.kts.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_format-target"></a>target |  Format the direct workspace sources of an existing target with elide fmt. Requires Elide 1.7.   | <a href="https://bazel.build/concepts/labels">Label</a> | optional |  `None`  |


<a id="elide_format_patch"></a>

## elide_format_patch

<pre>
load("@rules_elide//elide:defs.bzl", "elide_format_patch")

elide_format_patch(<a href="#elide_format_patch-name">name</a>, <a href="#elide_format_patch-targets">targets</a>)
</pre>

Generate a unified patch from cached formatter findings for direct target sources without modifying them.

**ATTRIBUTES**


| Name  | Description | Type | Mandatory | Default |
| :------------- | :------------- | :------------- | :------------- | :------------- |
| <a id="elide_format_patch-name"></a>name |  A unique name for this target.   | <a href="https://bazel.build/concepts/labels#target-names">Name</a> | required |  |
| <a id="elide_format_patch-targets"></a>targets |  Workspace source targets to format.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | required |  |


<a id="elide_html_report"></a>

## elide_html_report

<pre>
load("@rules_elide//elide:defs.bzl", "elide_html_report")

elide_html_report(<a href="#elide_html_report-name">name</a>, <a href="#elide_html_report-build">build</a>, <a href="#elide_html_report-check">check</a>, <a href="#elide_html_report-coverage">coverage</a>, <a href="#elide_html_report-tests">tests</a>)
</pre>

Render one offline HTML file from declared machine-readable reports without rerunning their producers.

**ATTRIBUTES**


| Name  | Description | Type | Mandatory | Default |
| :------------- | :------------- | :------------- | :------------- | :------------- |
| <a id="elide_html_report-name"></a>name |  A unique name for this target.   | <a href="https://bazel.build/concepts/labels#target-names">Name</a> | required |  |
| <a id="elide_html_report-build"></a>build |  Build SARIF files.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_html_report-check"></a>check |  elide_check targets or SARIF files.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_html_report-coverage"></a>coverage |  LCOV line coverage files.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_html_report-tests"></a>tests |  JUnit XML files.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |


<a id="elide_install"></a>

## elide_install

<pre>
load("@rules_elide//elide:defs.bzl", "elide_install")

elide_install(<a href="#elide_install-name">name</a>, <a href="#elide_install-data">data</a>, <a href="#elide_install-ecosystems">ecosystems</a>, <a href="#elide_install-project">project</a>, <a href="#elide_install-relock">relock</a>, <a href="#elide_install-scanner_pom">scanner_pom</a>)
</pre>

Run Elide's dependency installers explicitly with bazel run. Writes locks beside the project. Requires Elide 1.7 and the Python overlay for PyPI.

**ATTRIBUTES**


| Name  | Description | Type | Mandatory | Default |
| :------------- | :------------- | :------------- | :------------- | :------------- |
| <a id="elide_install-name"></a>name |  A unique name for this target.   | <a href="https://bazel.build/concepts/labels#target-names">Name</a> | required |  |
| <a id="elide_install-data"></a>data |  Additional project files for relocking, such as imported catalogs and workspace manifests. Root package.json and pyproject.toml are included automatically for the selected ecosystems.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_install-ecosystems"></a>ecosystems |  Select maven, npm and/or pypi.   | List of strings | optional |  `["maven"]`  |
| <a id="elide_install-project"></a>project |  Workspace elide.pkl in the directory to update.   | <a href="https://bazel.build/concepts/labels">Label</a> | required |  |
| <a id="elide_install-relock"></a>relock |  Resolve a clean copy of the declared manifests and publish only the regenerated locks and exports.   | Boolean | optional |  `False`  |
| <a id="elide_install-scanner_pom"></a>scanner_pom |  Also export elide-maven/pom.xml for dependency scanners.   | Boolean | optional |  `False`  |


<a id="elide_jar"></a>

## elide_jar

<pre>
load("@rules_elide//elide:defs.bzl", "elide_jar")

elide_jar(<a href="#elide_jar-name">name</a>, <a href="#elide_jar-srcs">srcs</a>, <a href="#elide_jar-main_class">main_class</a>, <a href="#elide_jar-manifest">manifest</a>, <a href="#elide_jar-strip_prefix">strip_prefix</a>)
</pre>



**ATTRIBUTES**


| Name  | Description | Type | Mandatory | Default |
| :------------- | :------------- | :------------- | :------------- | :------------- |
| <a id="elide_jar-name"></a>name |  A unique name for this target.   | <a href="https://bazel.build/concepts/labels#target-names">Name</a> | required |  |
| <a id="elide_jar-srcs"></a>srcs |  Files or directory artifacts to archive; input jars are stored, not merged.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | required |  |
| <a id="elide_jar-main_class"></a>main_class |  -   | String | optional |  `""`  |
| <a id="elide_jar-manifest"></a>manifest |  -   | <a href="https://bazel.build/concepts/labels">Label</a> | optional |  `None`  |
| <a id="elide_jar-strip_prefix"></a>strip_prefix |  Prefix removed from workspace-relative file paths. Directory contents are stored at the archive root.   | String | optional |  `""`  |


<a id="elide_java_binary"></a>

## elide_java_binary

<pre>
load("@rules_elide//elide:defs.bzl", "elide_java_binary")

elide_java_binary(<a href="#elide_java_binary-name">name</a>, <a href="#elide_java_binary-deps">deps</a>, <a href="#elide_java_binary-srcs">srcs</a>, <a href="#elide_java_binary-data">data</a>, <a href="#elide_java_binary-resources">resources</a>, <a href="#elide_java_binary-abi_mode">abi_mode</a>, <a href="#elide_java_binary-compile_mode">compile_mode</a>, <a href="#elide_java_binary-coverage_enabled">coverage_enabled</a>,
                  <a href="#elide_java_binary-coverage_exclude_packages">coverage_exclude_packages</a>, <a href="#elide_java_binary-exported_compiler_plugins">exported_compiler_plugins</a>, <a href="#elide_java_binary-exports">exports</a>, <a href="#elide_java_binary-javac_opts">javac_opts</a>,
                  <a href="#elide_java_binary-jvm_flags">jvm_flags</a>, <a href="#elide_java_binary-main_class">main_class</a>, <a href="#elide_java_binary-neverlink">neverlink</a>, <a href="#elide_java_binary-plugins">plugins</a>, <a href="#elide_java_binary-resource_jars">resource_jars</a>, <a href="#elide_java_binary-resource_strip_prefix">resource_strip_prefix</a>,
                  <a href="#elide_java_binary-runtime_deps">runtime_deps</a>, <a href="#elide_java_binary-unified_outputs">unified_outputs</a>, <a href="#elide_java_binary-unified_release">unified_release</a>)
</pre>



**ATTRIBUTES**


| Name  | Description | Type | Mandatory | Default |
| :------------- | :------------- | :------------- | :------------- | :------------- |
| <a id="elide_java_binary-name"></a>name |  A unique name for this target.   | <a href="https://bazel.build/concepts/labels#target-names">Name</a> | required |  |
| <a id="elide_java_binary-deps"></a>deps |  Compile-time dependencies. Targets must provide JavaInfo.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_java_binary-srcs"></a>srcs |  Java source files to compile.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_java_binary-data"></a>data |  Files made available to this target's runfiles at action time.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_java_binary-resources"></a>resources |  Resource files packaged into the output JAR alongside compiled classes.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_java_binary-abi_mode"></a>abi_mode |  Per-target ABI strategy. inherit uses the language build settings; off uses full compilation plus ijar; separate requests an early header action; combined requests full and header jars in one action. Explicit modes override build settings. Existing processor, resource, mixed-source, plugin, friend, and incremental-compiler safety fallbacks still apply.   | String | optional |  `"inherit"`  |
| <a id="elide_java_binary-compile_mode"></a>compile_mode |  JVM implementation compile mode. Unified requires a toolchain with the unified JVM compile request.   | String | optional |  `"inherit"`  |
| <a id="elide_java_binary-coverage_enabled"></a>coverage_enabled |  Instrument this library during bazel coverage.   | Boolean | optional |  `True`  |
| <a id="elide_java_binary-coverage_exclude_packages"></a>coverage_exclude_packages |  Packages and their subpackages to omit during coverage.   | List of strings | optional |  `[]`  |
| <a id="elide_java_binary-exported_compiler_plugins"></a>exported_compiler_plugins |  Compiler plugins propagated to direct rdeps via ElideInfo (mirrors java_plugin.exported_plugins).   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_java_binary-exports"></a>exports |  Targets re-exported to direct rdeps (transitive compile classpath).   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_java_binary-javac_opts"></a>javac_opts |  Flags appended to the `elide javac --` invocation.   | List of strings | optional |  `[]`  |
| <a id="elide_java_binary-jvm_flags"></a>jvm_flags |  Flags passed to the JVM when running the binary.   | List of strings | optional |  `[]`  |
| <a id="elide_java_binary-main_class"></a>main_class |  Fully qualified main class.   | String | required |  |
| <a id="elide_java_binary-neverlink"></a>neverlink |  If true, outputs are used only for compilation, not packaged into binaries.   | Boolean | optional |  `False`  |
| <a id="elide_java_binary-plugins"></a>plugins |  Compiler plugins for this compilation (only). Targets must provide JavaInfo.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_java_binary-resource_jars"></a>resource_jars |  Pre-built JARs whose contents are merged into the output JAR.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_java_binary-resource_strip_prefix"></a>resource_strip_prefix |  Workspace-root-relative path prefix stripped from each `resources` entry when computing its in-JAR location (mirrors java_library.resource_strip_prefix). Empty -> use the full short_path.   | String | optional |  `""`  |
| <a id="elide_java_binary-runtime_deps"></a>runtime_deps |  Runtime-only dependencies (excluded from compile classpath).   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_java_binary-unified_outputs"></a>unified_outputs |  Optional unified compile outputs. Rote facts are experimental and require explicit selection.   | List of strings | optional |  `[]`  |
| <a id="elide_java_binary-unified_release"></a>unified_release |  Java platform API and classfile release for unified compilation.   | Integer | optional |  `21`  |


<a id="elide_java_library"></a>

## elide_java_library

<pre>
load("@rules_elide//elide:defs.bzl", "elide_java_library")

elide_java_library(<a href="#elide_java_library-name">name</a>, <a href="#elide_java_library-deps">deps</a>, <a href="#elide_java_library-srcs">srcs</a>, <a href="#elide_java_library-data">data</a>, <a href="#elide_java_library-resources">resources</a>, <a href="#elide_java_library-abi_mode">abi_mode</a>, <a href="#elide_java_library-compile_mode">compile_mode</a>, <a href="#elide_java_library-coverage_enabled">coverage_enabled</a>,
                   <a href="#elide_java_library-coverage_exclude_packages">coverage_exclude_packages</a>, <a href="#elide_java_library-exported_compiler_plugins">exported_compiler_plugins</a>, <a href="#elide_java_library-exports">exports</a>, <a href="#elide_java_library-javac_opts">javac_opts</a>,
                   <a href="#elide_java_library-neverlink">neverlink</a>, <a href="#elide_java_library-plugins">plugins</a>, <a href="#elide_java_library-resource_jars">resource_jars</a>, <a href="#elide_java_library-resource_strip_prefix">resource_strip_prefix</a>, <a href="#elide_java_library-runtime_deps">runtime_deps</a>,
                   <a href="#elide_java_library-unified_outputs">unified_outputs</a>, <a href="#elide_java_library-unified_release">unified_release</a>)
</pre>



**ATTRIBUTES**


| Name  | Description | Type | Mandatory | Default |
| :------------- | :------------- | :------------- | :------------- | :------------- |
| <a id="elide_java_library-name"></a>name |  A unique name for this target.   | <a href="https://bazel.build/concepts/labels#target-names">Name</a> | required |  |
| <a id="elide_java_library-deps"></a>deps |  Compile-time dependencies. Targets must provide JavaInfo.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_java_library-srcs"></a>srcs |  Java source files to compile.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_java_library-data"></a>data |  Files made available to this target's runfiles at action time.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_java_library-resources"></a>resources |  Resource files packaged into the output JAR alongside compiled classes.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_java_library-abi_mode"></a>abi_mode |  Per-target ABI strategy. inherit uses the language build settings; off uses full compilation plus ijar; separate requests an early header action; combined requests full and header jars in one action. Explicit modes override build settings. Existing processor, resource, mixed-source, plugin, friend, and incremental-compiler safety fallbacks still apply.   | String | optional |  `"inherit"`  |
| <a id="elide_java_library-compile_mode"></a>compile_mode |  JVM implementation compile mode. Unified requires a toolchain with the unified JVM compile request.   | String | optional |  `"inherit"`  |
| <a id="elide_java_library-coverage_enabled"></a>coverage_enabled |  Instrument this library during bazel coverage.   | Boolean | optional |  `True`  |
| <a id="elide_java_library-coverage_exclude_packages"></a>coverage_exclude_packages |  Packages and their subpackages to omit during coverage.   | List of strings | optional |  `[]`  |
| <a id="elide_java_library-exported_compiler_plugins"></a>exported_compiler_plugins |  Compiler plugins propagated to direct rdeps via ElideInfo (mirrors java_plugin.exported_plugins).   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_java_library-exports"></a>exports |  Targets re-exported to direct rdeps (transitive compile classpath).   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_java_library-javac_opts"></a>javac_opts |  Flags appended to the `elide javac --` invocation.   | List of strings | optional |  `[]`  |
| <a id="elide_java_library-neverlink"></a>neverlink |  If true, outputs are used only for compilation, not packaged into binaries.   | Boolean | optional |  `False`  |
| <a id="elide_java_library-plugins"></a>plugins |  Compiler plugins for this compilation (only). Targets must provide JavaInfo.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_java_library-resource_jars"></a>resource_jars |  Pre-built JARs whose contents are merged into the output JAR.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_java_library-resource_strip_prefix"></a>resource_strip_prefix |  Workspace-root-relative path prefix stripped from each `resources` entry when computing its in-JAR location (mirrors java_library.resource_strip_prefix). Empty -> use the full short_path.   | String | optional |  `""`  |
| <a id="elide_java_library-runtime_deps"></a>runtime_deps |  Runtime-only dependencies (excluded from compile classpath).   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_java_library-unified_outputs"></a>unified_outputs |  Optional unified compile outputs. Rote facts are experimental and require explicit selection.   | List of strings | optional |  `[]`  |
| <a id="elide_java_library-unified_release"></a>unified_release |  Java platform API and classfile release for unified compilation.   | Integer | optional |  `21`  |


<a id="elide_java_test"></a>

## elide_java_test

<pre>
load("@rules_elide//elide:defs.bzl", "elide_java_test")

elide_java_test(<a href="#elide_java_test-name">name</a>, <a href="#elide_java_test-deps">deps</a>, <a href="#elide_java_test-srcs">srcs</a>, <a href="#elide_java_test-data">data</a>, <a href="#elide_java_test-resources">resources</a>, <a href="#elide_java_test-abi_mode">abi_mode</a>, <a href="#elide_java_test-compile_mode">compile_mode</a>, <a href="#elide_java_test-coverage_enabled">coverage_enabled</a>,
                <a href="#elide_java_test-coverage_exclude_packages">coverage_exclude_packages</a>, <a href="#elide_java_test-exported_compiler_plugins">exported_compiler_plugins</a>, <a href="#elide_java_test-exports">exports</a>, <a href="#elide_java_test-javac_opts">javac_opts</a>, <a href="#elide_java_test-jvm_flags">jvm_flags</a>,
                <a href="#elide_java_test-neverlink">neverlink</a>, <a href="#elide_java_test-plugins">plugins</a>, <a href="#elide_java_test-resource_jars">resource_jars</a>, <a href="#elide_java_test-resource_strip_prefix">resource_strip_prefix</a>, <a href="#elide_java_test-runtime_deps">runtime_deps</a>, <a href="#elide_java_test-test_class">test_class</a>,
                <a href="#elide_java_test-unified_outputs">unified_outputs</a>, <a href="#elide_java_test-unified_release">unified_release</a>)
</pre>



**ATTRIBUTES**


| Name  | Description | Type | Mandatory | Default |
| :------------- | :------------- | :------------- | :------------- | :------------- |
| <a id="elide_java_test-name"></a>name |  A unique name for this target.   | <a href="https://bazel.build/concepts/labels#target-names">Name</a> | required |  |
| <a id="elide_java_test-deps"></a>deps |  Compile-time dependencies. Targets must provide JavaInfo.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_java_test-srcs"></a>srcs |  Java source files to compile.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_java_test-data"></a>data |  Files made available to this target's runfiles at action time.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_java_test-resources"></a>resources |  Resource files packaged into the output JAR alongside compiled classes.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_java_test-abi_mode"></a>abi_mode |  Per-target ABI strategy. inherit uses the language build settings; off uses full compilation plus ijar; separate requests an early header action; combined requests full and header jars in one action. Explicit modes override build settings. Existing processor, resource, mixed-source, plugin, friend, and incremental-compiler safety fallbacks still apply.   | String | optional |  `"inherit"`  |
| <a id="elide_java_test-compile_mode"></a>compile_mode |  JVM implementation compile mode. Unified requires a toolchain with the unified JVM compile request.   | String | optional |  `"inherit"`  |
| <a id="elide_java_test-coverage_enabled"></a>coverage_enabled |  Instrument this library during bazel coverage.   | Boolean | optional |  `True`  |
| <a id="elide_java_test-coverage_exclude_packages"></a>coverage_exclude_packages |  Packages and their subpackages to omit during coverage.   | List of strings | optional |  `[]`  |
| <a id="elide_java_test-exported_compiler_plugins"></a>exported_compiler_plugins |  Compiler plugins propagated to direct rdeps via ElideInfo (mirrors java_plugin.exported_plugins).   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_java_test-exports"></a>exports |  Targets re-exported to direct rdeps (transitive compile classpath).   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_java_test-javac_opts"></a>javac_opts |  Flags appended to the `elide javac --` invocation.   | List of strings | optional |  `[]`  |
| <a id="elide_java_test-jvm_flags"></a>jvm_flags |  Flags passed to the JVM when running the test.   | List of strings | optional |  `[]`  |
| <a id="elide_java_test-neverlink"></a>neverlink |  If true, outputs are used only for compilation, not packaged into binaries.   | Boolean | optional |  `False`  |
| <a id="elide_java_test-plugins"></a>plugins |  Compiler plugins for this compilation (only). Targets must provide JavaInfo.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_java_test-resource_jars"></a>resource_jars |  Pre-built JARs whose contents are merged into the output JAR.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_java_test-resource_strip_prefix"></a>resource_strip_prefix |  Workspace-root-relative path prefix stripped from each `resources` entry when computing its in-JAR location (mirrors java_library.resource_strip_prefix). Empty -> use the full short_path.   | String | optional |  `""`  |
| <a id="elide_java_test-runtime_deps"></a>runtime_deps |  Runtime-only dependencies (excluded from compile classpath).   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_java_test-test_class"></a>test_class |  Single JUnit Platform test class to select. Empty -> --scan-classpath.   | String | optional |  `""`  |
| <a id="elide_java_test-unified_outputs"></a>unified_outputs |  Optional unified compile outputs. Rote facts are experimental and require explicit selection.   | List of strings | optional |  `[]`  |
| <a id="elide_java_test-unified_release"></a>unified_release |  Java platform API and classfile release for unified compilation.   | Integer | optional |  `21`  |


<a id="elide_javadoc"></a>

## elide_javadoc

<pre>
load("@rules_elide//elide:defs.bzl", "elide_javadoc")

elide_javadoc(<a href="#elide_javadoc-name">name</a>, <a href="#elide_javadoc-deps">deps</a>, <a href="#elide_javadoc-srcs">srcs</a>, <a href="#elide_javadoc-data">data</a>, <a href="#elide_javadoc-doclet">doclet</a>, <a href="#elide_javadoc-doclet_deps">doclet_deps</a>, <a href="#elide_javadoc-jar">jar</a>, <a href="#elide_javadoc-opts">opts</a>, <a href="#elide_javadoc-theme">theme</a>)
</pre>



**ATTRIBUTES**


| Name  | Description | Type | Mandatory | Default |
| :------------- | :------------- | :------------- | :------------- | :------------- |
| <a id="elide_javadoc-name"></a>name |  A unique name for this target.   | <a href="https://bazel.build/concepts/labels#target-names">Name</a> | required |  |
| <a id="elide_javadoc-deps"></a>deps |  Compile classpath for documented sources.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_javadoc-srcs"></a>srcs |  Java source files to document.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | required |  |
| <a id="elide_javadoc-data"></a>data |  Declared doclet resources and offline link metadata.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_javadoc-doclet"></a>doclet |  Optional custom doclet class.   | String | optional |  `""`  |
| <a id="elide_javadoc-doclet_deps"></a>doclet_deps |  Custom doclet runtime dependencies.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_javadoc-jar"></a>jar |  Also produce a reproducible -javadoc.jar.   | Boolean | optional |  `True`  |
| <a id="elide_javadoc-opts"></a>opts |  Additional javadoc options; declare referenced files in data.   | List of strings | optional |  `[]`  |
| <a id="elide_javadoc-theme"></a>theme |  Standard Javadoc by default. Select elide for the bundled rc.2 doclet. A custom doclet takes precedence.   | String | optional |  `"default"`  |


<a id="elide_javap"></a>

## elide_javap

<pre>
load("@rules_elide//elide:defs.bzl", "elide_javap")

elide_javap(<a href="#elide_javap-name">name</a>, <a href="#elide_javap-deps">deps</a>, <a href="#elide_javap-srcs">srcs</a>, <a href="#elide_javap-data">data</a>, <a href="#elide_javap-classes">classes</a>, <a href="#elide_javap-opts">opts</a>)
</pre>



**ATTRIBUTES**


| Name  | Description | Type | Mandatory | Default |
| :------------- | :------------- | :------------- | :------------- | :------------- |
| <a id="elide_javap-name"></a>name |  A unique name for this target.   | <a href="https://bazel.build/concepts/labels#target-names">Name</a> | required |  |
| <a id="elide_javap-deps"></a>deps |  Runtime classpath used to resolve classes.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_javap-srcs"></a>srcs |  Jars or class files to analyze with jdeps.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_javap-data"></a>data |  -   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_javap-classes"></a>classes |  Fully qualified classes to inspect with javap.   | List of strings | optional |  `[]`  |
| <a id="elide_javap-opts"></a>opts |  -   | List of strings | optional |  `[]`  |


<a id="elide_jdeps"></a>

## elide_jdeps

<pre>
load("@rules_elide//elide:defs.bzl", "elide_jdeps")

elide_jdeps(<a href="#elide_jdeps-name">name</a>, <a href="#elide_jdeps-deps">deps</a>, <a href="#elide_jdeps-srcs">srcs</a>, <a href="#elide_jdeps-data">data</a>, <a href="#elide_jdeps-classes">classes</a>, <a href="#elide_jdeps-opts">opts</a>)
</pre>



**ATTRIBUTES**


| Name  | Description | Type | Mandatory | Default |
| :------------- | :------------- | :------------- | :------------- | :------------- |
| <a id="elide_jdeps-name"></a>name |  A unique name for this target.   | <a href="https://bazel.build/concepts/labels#target-names">Name</a> | required |  |
| <a id="elide_jdeps-deps"></a>deps |  Runtime classpath used to resolve classes.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_jdeps-srcs"></a>srcs |  Jars or class files to analyze with jdeps.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_jdeps-data"></a>data |  -   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_jdeps-classes"></a>classes |  Fully qualified classes to inspect with javap.   | List of strings | optional |  `[]`  |
| <a id="elide_jdeps-opts"></a>opts |  -   | List of strings | optional |  `[]`  |


<a id="elide_jextract"></a>

## elide_jextract

<pre>
load("@rules_elide//elide:defs.bzl", "elide_jextract")

elide_jextract(<a href="#elide_jextract-name">name</a>, <a href="#elide_jextract-srcs">srcs</a>, <a href="#elide_jextract-data">data</a>, <a href="#elide_jextract-hdrs">hdrs</a>, <a href="#elide_jextract-defines">defines</a>, <a href="#elide_jextract-header_class">header_class</a>, <a href="#elide_jextract-includes">includes</a>, <a href="#elide_jextract-opts">opts</a>, <a href="#elide_jextract-package">package</a>)
</pre>



**ATTRIBUTES**


| Name  | Description | Type | Mandatory | Default |
| :------------- | :------------- | :------------- | :------------- | :------------- |
| <a id="elide_jextract-name"></a>name |  A unique name for this target.   | <a href="https://bazel.build/concepts/labels#target-names">Name</a> | required |  |
| <a id="elide_jextract-srcs"></a>srcs |  Entry-point C headers.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | required |  |
| <a id="elide_jextract-data"></a>data |  -   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_jextract-hdrs"></a>hdrs |  Transitive included headers; their directories are added to the include path.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_jextract-defines"></a>defines |  Preprocessor definitions, NAME or NAME=VALUE.   | List of strings | optional |  `[]`  |
| <a id="elide_jextract-header_class"></a>header_class |  Generated header class name.   | String | optional |  `""`  |
| <a id="elide_jextract-includes"></a>includes |  Additional execroot-relative include directories; declare all files in hdrs/data.   | List of strings | optional |  `[]`  |
| <a id="elide_jextract-opts"></a>opts |  Additional jextract options, such as symbol filters and library names.   | List of strings | optional |  `[]`  |
| <a id="elide_jextract-package"></a>package |  Generated Java package.   | String | optional |  `""`  |


<a id="elide_js_binary"></a>

## elide_js_binary

<pre>
load("@rules_elide//elide:defs.bzl", "elide_js_binary")

elide_js_binary(<a href="#elide_js_binary-name">name</a>, <a href="#elide_js_binary-deps">deps</a>, <a href="#elide_js_binary-srcs">srcs</a>, <a href="#elide_js_binary-data">data</a>, <a href="#elide_js_binary-entry_point">entry_point</a>, <a href="#elide_js_binary-npm">npm</a>)
</pre>

Run a JavaScript or TypeScript entry point under Elide with declared inputs.

**ATTRIBUTES**


| Name  | Description | Type | Mandatory | Default |
| :------------- | :------------- | :------------- | :------------- | :------------- |
| <a id="elide_js_binary-name"></a>name |  A unique name for this target.   | <a href="https://bazel.build/concepts/labels#target-names">Name</a> | required |  |
| <a id="elide_js_binary-deps"></a>deps |  Elide JS or TypeScript source libraries.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_js_binary-srcs"></a>srcs |  Direct JavaScript or TypeScript sources.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_js_binary-data"></a>data |  Declared project files, including tsconfig.json and assets.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_js_binary-entry_point"></a>entry_point |  Program entry source.   | <a href="https://bazel.build/concepts/labels">Label</a> | required |  |
| <a id="elide_js_binary-npm"></a>npm |  Linked rules_js node_modules package targets.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |


<a id="elide_js_bundle"></a>

## elide_js_bundle

<pre>
load("@rules_elide//elide:defs.bzl", "elide_js_bundle")

elide_js_bundle(<a href="#elide_js_bundle-name">name</a>, <a href="#elide_js_bundle-deps">deps</a>, <a href="#elide_js_bundle-srcs">srcs</a>, <a href="#elide_js_bundle-data">data</a>, <a href="#elide_js_bundle-additional_formats">additional_formats</a>, <a href="#elide_js_bundle-declarations">declarations</a>, <a href="#elide_js_bundle-defines">defines</a>, <a href="#elide_js_bundle-entry_point">entry_point</a>,
                <a href="#elide_js_bundle-external">external</a>, <a href="#elide_js_bundle-format">format</a>, <a href="#elide_js_bundle-global_name">global_name</a>, <a href="#elide_js_bundle-library">library</a>, <a href="#elide_js_bundle-minify">minify</a>, <a href="#elide_js_bundle-npm">npm</a>, <a href="#elide_js_bundle-platform">platform</a>, <a href="#elide_js_bundle-sourcemap">sourcemap</a>)
</pre>

Bundle JS or TypeScript with the Elide distribution. Returns a directory containing the bundle and optional source map.

**ATTRIBUTES**


| Name  | Description | Type | Mandatory | Default |
| :------------- | :------------- | :------------- | :------------- | :------------- |
| <a id="elide_js_bundle-name"></a>name |  A unique name for this target.   | <a href="https://bazel.build/concepts/labels#target-names">Name</a> | required |  |
| <a id="elide_js_bundle-deps"></a>deps |  Elide JS or TypeScript source libraries.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_js_bundle-srcs"></a>srcs |  Direct JavaScript or TypeScript sources.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_js_bundle-data"></a>data |  Declared project files, including tsconfig.json and assets.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_js_bundle-additional_formats"></a>additional_formats |  Extra library formats alongside format. Choose distinct esm, cjs or iife values.   | List of strings | optional |  `[]`  |
| <a id="elide_js_bundle-declarations"></a>declarations |  Emit TypeScript .d.ts files for a library. This does not check types.   | Boolean | optional |  `False`  |
| <a id="elide_js_bundle-defines"></a>defines |  Global substitutions expressed as JavaScript.   | <a href="https://bazel.build/rules/lib/core/dict">Dictionary: String -> String</a> | optional |  `{}`  |
| <a id="elide_js_bundle-entry_point"></a>entry_point |  Program entry source.   | <a href="https://bazel.build/concepts/labels">Label</a> | required |  |
| <a id="elide_js_bundle-external"></a>external |  Imports to leave unbundled.   | List of strings | optional |  `[]`  |
| <a id="elide_js_bundle-format"></a>format |  Output module format.   | String | optional |  `"esm"`  |
| <a id="elide_js_bundle-global_name"></a>global_name |  Global name for an IIFE library.   | String | optional |  `""`  |
| <a id="elide_js_bundle-library"></a>library |  Bundle a library, leaving package dependencies as imports.   | Boolean | optional |  `False`  |
| <a id="elide_js_bundle-minify"></a>minify |  Minify the output.   | Boolean | optional |  `True`  |
| <a id="elide_js_bundle-npm"></a>npm |  Linked rules_js node_modules package targets.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_js_bundle-platform"></a>platform |  Import resolution platform.   | String | optional |  `"browser"`  |
| <a id="elide_js_bundle-sourcemap"></a>sourcemap |  Source map mode.   | String | optional |  `"none"`  |


<a id="elide_js_library"></a>

## elide_js_library

<pre>
load("@rules_elide//elide:defs.bzl", "elide_js_library")

elide_js_library(<a href="#elide_js_library-name">name</a>, <a href="#elide_js_library-deps">deps</a>, <a href="#elide_js_library-srcs">srcs</a>, <a href="#elide_js_library-data">data</a>, <a href="#elide_js_library-npm">npm</a>)
</pre>

Collect a JS/TS source graph without invoking a compiler.

**ATTRIBUTES**


| Name  | Description | Type | Mandatory | Default |
| :------------- | :------------- | :------------- | :------------- | :------------- |
| <a id="elide_js_library-name"></a>name |  A unique name for this target.   | <a href="https://bazel.build/concepts/labels#target-names">Name</a> | required |  |
| <a id="elide_js_library-deps"></a>deps |  Elide JS or TypeScript source libraries.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_js_library-srcs"></a>srcs |  Direct JavaScript or TypeScript sources.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_js_library-data"></a>data |  Declared project files, including tsconfig.json and assets.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_js_library-npm"></a>npm |  Linked rules_js node_modules package targets.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |


<a id="elide_js_test"></a>

## elide_js_test

<pre>
load("@rules_elide//elide:defs.bzl", "elide_js_test")

elide_js_test(<a href="#elide_js_test-name">name</a>, <a href="#elide_js_test-deps">deps</a>, <a href="#elide_js_test-srcs">srcs</a>, <a href="#elide_js_test-data">data</a>, <a href="#elide_js_test-npm">npm</a>)
</pre>

Run JS/TS tests under Elide, publish JUnit XML and record LCOV when coverage is enabled.

**ATTRIBUTES**


| Name  | Description | Type | Mandatory | Default |
| :------------- | :------------- | :------------- | :------------- | :------------- |
| <a id="elide_js_test-name"></a>name |  A unique name for this target.   | <a href="https://bazel.build/concepts/labels#target-names">Name</a> | required |  |
| <a id="elide_js_test-deps"></a>deps |  Elide JS or TypeScript source libraries.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_js_test-srcs"></a>srcs |  Direct JavaScript or TypeScript sources.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_js_test-data"></a>data |  Declared project files, including tsconfig.json and assets.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_js_test-npm"></a>npm |  Linked rules_js node_modules package targets.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |


<a id="elide_kapt"></a>

## elide_kapt

<pre>
load("@rules_elide//elide:defs.bzl", "elide_kapt")

elide_kapt(<a href="#elide_kapt-name">name</a>, <a href="#elide_kapt-deps">deps</a>, <a href="#elide_kapt-srcs">srcs</a>, <a href="#elide_kapt-data">data</a>, <a href="#elide_kapt-kotlinc_opts">kotlinc_opts</a>, <a href="#elide_kapt-processor_deps">processor_deps</a>, <a href="#elide_kapt-processor_jars">processor_jars</a>, <a href="#elide_kapt-processor_options">processor_options</a>,
           <a href="#elide_kapt-processors">processors</a>)
</pre>



**ATTRIBUTES**


| Name  | Description | Type | Mandatory | Default |
| :------------- | :------------- | :------------- | :------------- | :------------- |
| <a id="elide_kapt-name"></a>name |  A unique name for this target.   | <a href="https://bazel.build/concepts/labels#target-names">Name</a> | required |  |
| <a id="elide_kapt-deps"></a>deps |  Source compile classpath.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_kapt-srcs"></a>srcs |  -   | <a href="https://bazel.build/concepts/labels">List of labels</a> | required |  |
| <a id="elide_kapt-data"></a>data |  Additional files read by processors.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_kapt-kotlinc_opts"></a>kotlinc_opts |  -   | List of strings | optional |  `[]`  |
| <a id="elide_kapt-processor_deps"></a>processor_deps |  Processor runtime dependencies.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_kapt-processor_jars"></a>processor_jars |  Additional processor jars.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_kapt-processor_options"></a>processor_options |  Processor options passed as key=value.   | <a href="https://bazel.build/rules/lib/core/dict">Dictionary: String -> String</a> | optional |  `{}`  |
| <a id="elide_kapt-processors"></a>processors |  KAPT processor class names; empty means service discovery.   | List of strings | optional |  `[]`  |


<a id="elide_kotlin_binary"></a>

## elide_kotlin_binary

<pre>
load("@rules_elide//elide:defs.bzl", "elide_kotlin_binary")

elide_kotlin_binary(<a href="#elide_kotlin_binary-name">name</a>, <a href="#elide_kotlin_binary-deps">deps</a>, <a href="#elide_kotlin_binary-srcs">srcs</a>, <a href="#elide_kotlin_binary-data">data</a>, <a href="#elide_kotlin_binary-resources">resources</a>, <a href="#elide_kotlin_binary-abi_mode">abi_mode</a>, <a href="#elide_kotlin_binary-associates">associates</a>, <a href="#elide_kotlin_binary-builtin_plugins">builtin_plugins</a>,
                    <a href="#elide_kotlin_binary-compile_mode">compile_mode</a>, <a href="#elide_kotlin_binary-exported_compiler_plugins">exported_compiler_plugins</a>, <a href="#elide_kotlin_binary-exports">exports</a>, <a href="#elide_kotlin_binary-incremental_mode">incremental_mode</a>, <a href="#elide_kotlin_binary-javac_opts">javac_opts</a>,
                    <a href="#elide_kotlin_binary-jvm_flags">jvm_flags</a>, <a href="#elide_kotlin_binary-kotlinc_opts">kotlinc_opts</a>, <a href="#elide_kotlin_binary-main_class">main_class</a>, <a href="#elide_kotlin_binary-module_name">module_name</a>, <a href="#elide_kotlin_binary-neverlink">neverlink</a>, <a href="#elide_kotlin_binary-plugins">plugins</a>,
                    <a href="#elide_kotlin_binary-resource_jars">resource_jars</a>, <a href="#elide_kotlin_binary-resource_strip_prefix">resource_strip_prefix</a>, <a href="#elide_kotlin_binary-runtime_deps">runtime_deps</a>, <a href="#elide_kotlin_binary-unified_outputs">unified_outputs</a>,
                    <a href="#elide_kotlin_binary-unified_release">unified_release</a>)
</pre>



**ATTRIBUTES**


| Name  | Description | Type | Mandatory | Default |
| :------------- | :------------- | :------------- | :------------- | :------------- |
| <a id="elide_kotlin_binary-name"></a>name |  A unique name for this target.   | <a href="https://bazel.build/concepts/labels#target-names">Name</a> | required |  |
| <a id="elide_kotlin_binary-deps"></a>deps |  Compile-time dependencies. Targets must provide JavaInfo.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_kotlin_binary-srcs"></a>srcs |  Kotlin (and optionally Java) source files to compile via `elide kotlinc`.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_kotlin_binary-data"></a>data |  Files made available to this target's runfiles at action time.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_kotlin_binary-resources"></a>resources |  Resource files packaged into the output JAR alongside compiled classes.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_kotlin_binary-abi_mode"></a>abi_mode |  Per-target ABI strategy. inherit uses the language build settings; off uses full compilation plus ijar; separate requests an early header action; combined requests full and header jars in one action. Explicit modes override build settings. Existing processor, resource, mixed-source, plugin, friend, and incremental-compiler safety fallbacks still apply.   | String | optional |  `"inherit"`  |
| <a id="elide_kotlin_binary-associates"></a>associates |  Targets whose compile jars become Kotlin friend-paths (grants internal visibility).   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_kotlin_binary-builtin_plugins"></a>builtin_plugins |  Builtin Kotlin compiler plugins to enable by name via `elide kotlinc --plugins` (e.g. "serialization", "metro", "atomicfu", "power-assert"). Use to force on plugins the classpath heuristic may miss (notably Metro). Note: an explicit suite does not yet fully disable heuristic-detected plugins it omits (WHIPLASH#1119).   | List of strings | optional |  `[]`  |
| <a id="elide_kotlin_binary-compile_mode"></a>compile_mode |  JVM implementation compile mode. Unified requires a toolchain with the unified JVM compile request.   | String | optional |  `"inherit"`  |
| <a id="elide_kotlin_binary-exported_compiler_plugins"></a>exported_compiler_plugins |  Compiler plugins propagated to direct rdeps via ElideInfo (mirrors java_plugin.exported_plugins).   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_kotlin_binary-exports"></a>exports |  Targets re-exported to direct rdeps (transitive compile classpath).   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_kotlin_binary-incremental_mode"></a>incremental_mode |  Override //config/kotlinc:incremental for this target. Use on for selected modules and off for small consumers. Incremental targets retain all compiler inputs and use separate ABI emission even when combined emission is requested.   | String | optional |  `"inherit"`  |
| <a id="elide_kotlin_binary-javac_opts"></a>javac_opts |  Flags forwarded to javac through kotlinc (`-Xjavac-arguments=`).   | List of strings | optional |  `[]`  |
| <a id="elide_kotlin_binary-jvm_flags"></a>jvm_flags |  Flags passed to the JVM when running the binary.   | List of strings | optional |  `[]`  |
| <a id="elide_kotlin_binary-kotlinc_opts"></a>kotlinc_opts |  Flags appended to the `elide kotlinc --` invocation.   | List of strings | optional |  `[]`  |
| <a id="elide_kotlin_binary-main_class"></a>main_class |  Fully qualified main class.   | String | required |  |
| <a id="elide_kotlin_binary-module_name"></a>module_name |  Kotlin module name (`-module-name`).   | String | optional |  `""`  |
| <a id="elide_kotlin_binary-neverlink"></a>neverlink |  If true, outputs are used only for compilation, not packaged into binaries.   | Boolean | optional |  `False`  |
| <a id="elide_kotlin_binary-plugins"></a>plugins |  Compiler plugins for this compilation (only). Targets must provide JavaInfo.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_kotlin_binary-resource_jars"></a>resource_jars |  Pre-built JARs whose contents are merged into the output JAR.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_kotlin_binary-resource_strip_prefix"></a>resource_strip_prefix |  Workspace-root-relative path prefix stripped from each `resources` entry when computing its in-JAR location (mirrors java_library.resource_strip_prefix). Empty -> use the full short_path.   | String | optional |  `""`  |
| <a id="elide_kotlin_binary-runtime_deps"></a>runtime_deps |  Runtime-only dependencies (excluded from compile classpath).   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_kotlin_binary-unified_outputs"></a>unified_outputs |  Optional unified compile outputs. Rote facts are experimental and require explicit selection.   | List of strings | optional |  `[]`  |
| <a id="elide_kotlin_binary-unified_release"></a>unified_release |  Java platform API and classfile release for unified compilation.   | Integer | optional |  `21`  |


<a id="elide_kotlin_library"></a>

## elide_kotlin_library

<pre>
load("@rules_elide//elide:defs.bzl", "elide_kotlin_library")

elide_kotlin_library(<a href="#elide_kotlin_library-name">name</a>, <a href="#elide_kotlin_library-deps">deps</a>, <a href="#elide_kotlin_library-srcs">srcs</a>, <a href="#elide_kotlin_library-data">data</a>, <a href="#elide_kotlin_library-resources">resources</a>, <a href="#elide_kotlin_library-abi_mode">abi_mode</a>, <a href="#elide_kotlin_library-associates">associates</a>, <a href="#elide_kotlin_library-builtin_plugins">builtin_plugins</a>,
                     <a href="#elide_kotlin_library-compile_mode">compile_mode</a>, <a href="#elide_kotlin_library-exported_compiler_plugins">exported_compiler_plugins</a>, <a href="#elide_kotlin_library-exports">exports</a>, <a href="#elide_kotlin_library-incremental_mode">incremental_mode</a>, <a href="#elide_kotlin_library-javac_opts">javac_opts</a>,
                     <a href="#elide_kotlin_library-kotlinc_opts">kotlinc_opts</a>, <a href="#elide_kotlin_library-module_name">module_name</a>, <a href="#elide_kotlin_library-neverlink">neverlink</a>, <a href="#elide_kotlin_library-plugins">plugins</a>, <a href="#elide_kotlin_library-resource_jars">resource_jars</a>,
                     <a href="#elide_kotlin_library-resource_strip_prefix">resource_strip_prefix</a>, <a href="#elide_kotlin_library-runtime_deps">runtime_deps</a>, <a href="#elide_kotlin_library-unified_outputs">unified_outputs</a>, <a href="#elide_kotlin_library-unified_release">unified_release</a>)
</pre>



**ATTRIBUTES**


| Name  | Description | Type | Mandatory | Default |
| :------------- | :------------- | :------------- | :------------- | :------------- |
| <a id="elide_kotlin_library-name"></a>name |  A unique name for this target.   | <a href="https://bazel.build/concepts/labels#target-names">Name</a> | required |  |
| <a id="elide_kotlin_library-deps"></a>deps |  Compile-time dependencies. Targets must provide JavaInfo.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_kotlin_library-srcs"></a>srcs |  Kotlin (and optionally Java) source files to compile via `elide kotlinc`.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_kotlin_library-data"></a>data |  Files made available to this target's runfiles at action time.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_kotlin_library-resources"></a>resources |  Resource files packaged into the output JAR alongside compiled classes.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_kotlin_library-abi_mode"></a>abi_mode |  Per-target ABI strategy. inherit uses the language build settings; off uses full compilation plus ijar; separate requests an early header action; combined requests full and header jars in one action. Explicit modes override build settings. Existing processor, resource, mixed-source, plugin, friend, and incremental-compiler safety fallbacks still apply.   | String | optional |  `"inherit"`  |
| <a id="elide_kotlin_library-associates"></a>associates |  Targets whose compile jars become Kotlin friend-paths (grants internal visibility).   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_kotlin_library-builtin_plugins"></a>builtin_plugins |  Builtin Kotlin compiler plugins to enable by name via `elide kotlinc --plugins` (e.g. "serialization", "metro", "atomicfu", "power-assert"). Use to force on plugins the classpath heuristic may miss (notably Metro). Note: an explicit suite does not yet fully disable heuristic-detected plugins it omits (WHIPLASH#1119).   | List of strings | optional |  `[]`  |
| <a id="elide_kotlin_library-compile_mode"></a>compile_mode |  JVM implementation compile mode. Unified requires a toolchain with the unified JVM compile request.   | String | optional |  `"inherit"`  |
| <a id="elide_kotlin_library-exported_compiler_plugins"></a>exported_compiler_plugins |  Compiler plugins propagated to direct rdeps via ElideInfo (mirrors java_plugin.exported_plugins).   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_kotlin_library-exports"></a>exports |  Targets re-exported to direct rdeps (transitive compile classpath).   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_kotlin_library-incremental_mode"></a>incremental_mode |  Override //config/kotlinc:incremental for this target. Use on for selected modules and off for small consumers. Incremental targets retain all compiler inputs and use separate ABI emission even when combined emission is requested.   | String | optional |  `"inherit"`  |
| <a id="elide_kotlin_library-javac_opts"></a>javac_opts |  Flags forwarded to javac through kotlinc (`-Xjavac-arguments=`).   | List of strings | optional |  `[]`  |
| <a id="elide_kotlin_library-kotlinc_opts"></a>kotlinc_opts |  Flags appended to the `elide kotlinc --` invocation.   | List of strings | optional |  `[]`  |
| <a id="elide_kotlin_library-module_name"></a>module_name |  Kotlin module name (`-module-name`).   | String | optional |  `""`  |
| <a id="elide_kotlin_library-neverlink"></a>neverlink |  If true, outputs are used only for compilation, not packaged into binaries.   | Boolean | optional |  `False`  |
| <a id="elide_kotlin_library-plugins"></a>plugins |  Compiler plugins for this compilation (only). Targets must provide JavaInfo.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_kotlin_library-resource_jars"></a>resource_jars |  Pre-built JARs whose contents are merged into the output JAR.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_kotlin_library-resource_strip_prefix"></a>resource_strip_prefix |  Workspace-root-relative path prefix stripped from each `resources` entry when computing its in-JAR location (mirrors java_library.resource_strip_prefix). Empty -> use the full short_path.   | String | optional |  `""`  |
| <a id="elide_kotlin_library-runtime_deps"></a>runtime_deps |  Runtime-only dependencies (excluded from compile classpath).   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_kotlin_library-unified_outputs"></a>unified_outputs |  Optional unified compile outputs. Rote facts are experimental and require explicit selection.   | List of strings | optional |  `[]`  |
| <a id="elide_kotlin_library-unified_release"></a>unified_release |  Java platform API and classfile release for unified compilation.   | Integer | optional |  `21`  |


<a id="elide_kotlin_test"></a>

## elide_kotlin_test

<pre>
load("@rules_elide//elide:defs.bzl", "elide_kotlin_test")

elide_kotlin_test(<a href="#elide_kotlin_test-name">name</a>, <a href="#elide_kotlin_test-deps">deps</a>, <a href="#elide_kotlin_test-srcs">srcs</a>, <a href="#elide_kotlin_test-data">data</a>, <a href="#elide_kotlin_test-resources">resources</a>, <a href="#elide_kotlin_test-abi_mode">abi_mode</a>, <a href="#elide_kotlin_test-associates">associates</a>, <a href="#elide_kotlin_test-builtin_plugins">builtin_plugins</a>,
                  <a href="#elide_kotlin_test-compile_mode">compile_mode</a>, <a href="#elide_kotlin_test-exported_compiler_plugins">exported_compiler_plugins</a>, <a href="#elide_kotlin_test-exports">exports</a>, <a href="#elide_kotlin_test-incremental_mode">incremental_mode</a>, <a href="#elide_kotlin_test-javac_opts">javac_opts</a>,
                  <a href="#elide_kotlin_test-jvm_flags">jvm_flags</a>, <a href="#elide_kotlin_test-kotlinc_opts">kotlinc_opts</a>, <a href="#elide_kotlin_test-module_name">module_name</a>, <a href="#elide_kotlin_test-neverlink">neverlink</a>, <a href="#elide_kotlin_test-plugins">plugins</a>, <a href="#elide_kotlin_test-resource_jars">resource_jars</a>,
                  <a href="#elide_kotlin_test-resource_strip_prefix">resource_strip_prefix</a>, <a href="#elide_kotlin_test-runtime_deps">runtime_deps</a>, <a href="#elide_kotlin_test-test_class">test_class</a>, <a href="#elide_kotlin_test-unified_outputs">unified_outputs</a>, <a href="#elide_kotlin_test-unified_release">unified_release</a>)
</pre>



**ATTRIBUTES**


| Name  | Description | Type | Mandatory | Default |
| :------------- | :------------- | :------------- | :------------- | :------------- |
| <a id="elide_kotlin_test-name"></a>name |  A unique name for this target.   | <a href="https://bazel.build/concepts/labels#target-names">Name</a> | required |  |
| <a id="elide_kotlin_test-deps"></a>deps |  Compile-time dependencies. Targets must provide JavaInfo.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_kotlin_test-srcs"></a>srcs |  Kotlin (and optionally Java) source files to compile via `elide kotlinc`.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_kotlin_test-data"></a>data |  Files made available to this target's runfiles at action time.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_kotlin_test-resources"></a>resources |  Resource files packaged into the output JAR alongside compiled classes.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_kotlin_test-abi_mode"></a>abi_mode |  Per-target ABI strategy. inherit uses the language build settings; off uses full compilation plus ijar; separate requests an early header action; combined requests full and header jars in one action. Explicit modes override build settings. Existing processor, resource, mixed-source, plugin, friend, and incremental-compiler safety fallbacks still apply.   | String | optional |  `"inherit"`  |
| <a id="elide_kotlin_test-associates"></a>associates |  Targets whose compile jars become Kotlin friend-paths (grants internal visibility).   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_kotlin_test-builtin_plugins"></a>builtin_plugins |  Builtin Kotlin compiler plugins to enable by name via `elide kotlinc --plugins` (e.g. "serialization", "metro", "atomicfu", "power-assert"). Use to force on plugins the classpath heuristic may miss (notably Metro). Note: an explicit suite does not yet fully disable heuristic-detected plugins it omits (WHIPLASH#1119).   | List of strings | optional |  `[]`  |
| <a id="elide_kotlin_test-compile_mode"></a>compile_mode |  JVM implementation compile mode. Unified requires a toolchain with the unified JVM compile request.   | String | optional |  `"inherit"`  |
| <a id="elide_kotlin_test-exported_compiler_plugins"></a>exported_compiler_plugins |  Compiler plugins propagated to direct rdeps via ElideInfo (mirrors java_plugin.exported_plugins).   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_kotlin_test-exports"></a>exports |  Targets re-exported to direct rdeps (transitive compile classpath).   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_kotlin_test-incremental_mode"></a>incremental_mode |  Override //config/kotlinc:incremental for this target. Use on for selected modules and off for small consumers. Incremental targets retain all compiler inputs and use separate ABI emission even when combined emission is requested.   | String | optional |  `"inherit"`  |
| <a id="elide_kotlin_test-javac_opts"></a>javac_opts |  Flags forwarded to javac through kotlinc (`-Xjavac-arguments=`).   | List of strings | optional |  `[]`  |
| <a id="elide_kotlin_test-jvm_flags"></a>jvm_flags |  Flags passed to the JVM when running the test.   | List of strings | optional |  `[]`  |
| <a id="elide_kotlin_test-kotlinc_opts"></a>kotlinc_opts |  Flags appended to the `elide kotlinc --` invocation.   | List of strings | optional |  `[]`  |
| <a id="elide_kotlin_test-module_name"></a>module_name |  Kotlin module name (`-module-name`).   | String | optional |  `""`  |
| <a id="elide_kotlin_test-neverlink"></a>neverlink |  If true, outputs are used only for compilation, not packaged into binaries.   | Boolean | optional |  `False`  |
| <a id="elide_kotlin_test-plugins"></a>plugins |  Compiler plugins for this compilation (only). Targets must provide JavaInfo.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_kotlin_test-resource_jars"></a>resource_jars |  Pre-built JARs whose contents are merged into the output JAR.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_kotlin_test-resource_strip_prefix"></a>resource_strip_prefix |  Workspace-root-relative path prefix stripped from each `resources` entry when computing its in-JAR location (mirrors java_library.resource_strip_prefix). Empty -> use the full short_path.   | String | optional |  `""`  |
| <a id="elide_kotlin_test-runtime_deps"></a>runtime_deps |  Runtime-only dependencies (excluded from compile classpath).   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_kotlin_test-test_class"></a>test_class |  Single JUnit Platform test class to select. Empty -> --scan-classpath.   | String | optional |  `""`  |
| <a id="elide_kotlin_test-unified_outputs"></a>unified_outputs |  Optional unified compile outputs. Rote facts are experimental and require explicit selection.   | List of strings | optional |  `[]`  |
| <a id="elide_kotlin_test-unified_release"></a>unified_release |  Java platform API and classfile release for unified compilation.   | Integer | optional |  `21`  |


<a id="elide_ksp"></a>

## elide_ksp

<pre>
load("@rules_elide//elide:defs.bzl", "elide_ksp")

elide_ksp(<a href="#elide_ksp-name">name</a>, <a href="#elide_ksp-deps">deps</a>, <a href="#elide_ksp-srcs">srcs</a>, <a href="#elide_ksp-data">data</a>, <a href="#elide_ksp-kotlinc_opts">kotlinc_opts</a>, <a href="#elide_ksp-processor_deps">processor_deps</a>, <a href="#elide_ksp-processor_jars">processor_jars</a>, <a href="#elide_ksp-processor_options">processor_options</a>,
          <a href="#elide_ksp-processors">processors</a>)
</pre>



**ATTRIBUTES**


| Name  | Description | Type | Mandatory | Default |
| :------------- | :------------- | :------------- | :------------- | :------------- |
| <a id="elide_ksp-name"></a>name |  A unique name for this target.   | <a href="https://bazel.build/concepts/labels#target-names">Name</a> | required |  |
| <a id="elide_ksp-deps"></a>deps |  Source compile classpath.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_ksp-srcs"></a>srcs |  -   | <a href="https://bazel.build/concepts/labels">List of labels</a> | required |  |
| <a id="elide_ksp-data"></a>data |  Additional files read by processors.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_ksp-kotlinc_opts"></a>kotlinc_opts |  -   | List of strings | optional |  `[]`  |
| <a id="elide_ksp-processor_deps"></a>processor_deps |  Processor runtime dependencies.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_ksp-processor_jars"></a>processor_jars |  Additional processor jars.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_ksp-processor_options"></a>processor_options |  Processor options passed as key=value.   | <a href="https://bazel.build/rules/lib/core/dict">Dictionary: String -> String</a> | optional |  `{}`  |
| <a id="elide_ksp-processors"></a>processors |  KAPT processor class names; empty means service discovery.   | List of strings | optional |  `[]`  |


<a id="elide_maven_lock_test"></a>

## elide_maven_lock_test

<pre>
load("@rules_elide//elide:defs.bzl", "elide_maven_lock_test")

elide_maven_lock_test(<a href="#elide_maven_lock_test-name">name</a>, <a href="#elide_maven_lock_test-data">data</a>, <a href="#elide_maven_lock_test-catalog">catalog</a>, <a href="#elide_maven_lock_test-lock">lock</a>, <a href="#elide_maven_lock_test-maven_install">maven_install</a>, <a href="#elide_maven_lock_test-project">project</a>, <a href="#elide_maven_lock_test-scanner_pom">scanner_pom</a>)
</pre>

Verify the committed Maven catalog and rules_jvm_external v4 lock against Elide's binary lock without installing packages.

**ATTRIBUTES**


| Name  | Description | Type | Mandatory | Default |
| :------------- | :------------- | :------------- | :------------- | :------------- |
| <a id="elide_maven_lock_test-name"></a>name |  A unique name for this target.   | <a href="https://bazel.build/concepts/labels#target-names">Name</a> | required |  |
| <a id="elide_maven_lock_test-data"></a>data |  Additional manifest inputs beneath the project directory.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_maven_lock_test-catalog"></a>catalog |  Direct Maven catalog.   | <a href="https://bazel.build/concepts/labels">Label</a> | required |  |
| <a id="elide_maven_lock_test-lock"></a>lock |  Elide binary lock.   | <a href="https://bazel.build/concepts/labels">Label</a> | required |  |
| <a id="elide_maven_lock_test-maven_install"></a>maven_install |  rules_jvm_external v4 lock.   | <a href="https://bazel.build/concepts/labels">Label</a> | required |  |
| <a id="elide_maven_lock_test-project"></a>project |  Workspace project manifest.   | <a href="https://bazel.build/concepts/labels">Label</a> | required |  |
| <a id="elide_maven_lock_test-scanner_pom"></a>scanner_pom |  Optional generated Maven scanner inventory.   | <a href="https://bazel.build/concepts/labels">Label</a> | optional |  `None`  |


<a id="elide_native_image"></a>

## elide_native_image

<pre>
load("@rules_elide//elide:defs.bzl", "elide_native_image")

elide_native_image(<a href="#elide_native_image-name">name</a>, <a href="#elide_native_image-deps">deps</a>, <a href="#elide_native_image-main_class">main_class</a>, <a href="#elide_native_image-native_image_opts">native_image_opts</a>)
</pre>



**ATTRIBUTES**


| Name  | Description | Type | Mandatory | Default |
| :------------- | :------------- | :------------- | :------------- | :------------- |
| <a id="elide_native_image-name"></a>name |  A unique name for this target.   | <a href="https://bazel.build/concepts/labels#target-names">Name</a> | required |  |
| <a id="elide_native_image-deps"></a>deps |  JVM dependencies whose runtime classpath enters the native image.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_native_image-main_class"></a>main_class |  Fully qualified main class.   | String | required |  |
| <a id="elide_native_image-native_image_opts"></a>native_image_opts |  Extra flags appended to the native-image invocation.   | List of strings | optional |  `[]`  |


<a id="elide_sbom"></a>

## elide_sbom

<pre>
load("@rules_elide//elide:defs.bzl", "elide_sbom")

elide_sbom(<a href="#elide_sbom-name">name</a>, <a href="#elide_sbom-data">data</a>, <a href="#elide_sbom-format">format</a>, <a href="#elide_sbom-lock">lock</a>, <a href="#elide_sbom-project">project</a>)
</pre>

Export an Elide project lock inventory as CycloneDX or SPDX JSON without installing packages.

**ATTRIBUTES**


| Name  | Description | Type | Mandatory | Default |
| :------------- | :------------- | :------------- | :------------- | :------------- |
| <a id="elide_sbom-name"></a>name |  A unique name for this target.   | <a href="https://bazel.build/concepts/labels#target-names">Name</a> | required |  |
| <a id="elide_sbom-data"></a>data |  Additional manifest inputs beneath the project directory.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | optional |  `[]`  |
| <a id="elide_sbom-format"></a>format |  JSON inventory format.   | String | optional |  `"cyclonedx"`  |
| <a id="elide_sbom-lock"></a>lock |  Elide binary lock.   | <a href="https://bazel.build/concepts/labels">Label</a> | required |  |
| <a id="elide_sbom-project"></a>project |  Workspace project manifest.   | <a href="https://bazel.build/concepts/labels">Label</a> | required |  |


<a id="elide_toolchain"></a>

## elide_toolchain

<pre>
load("@rules_elide//elide:defs.bzl", "elide_toolchain")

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


<a id="ElideAnalysisInfo"></a>

## ElideAnalysisInfo

<pre>
load("@rules_elide//elide:defs.bzl", "ElideAnalysisInfo")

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
load("@rules_elide//elide:defs.bzl", "ElideInfo")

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
load("@rules_elide//elide:defs.bzl", "ElideReportInfo")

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
load("@rules_elide//elide:defs.bzl", "ElideToolchainInfo")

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
load("@rules_elide//elide:defs.bzl", "ElideWebInfo")

ElideWebInfo(<a href="#ElideWebInfo-files">files</a>)
</pre>

Source and package inputs for Elide web operations.

**FIELDS**

| Name  | Description |
| :------------- | :------------- |
| <a id="ElideWebInfo-files"></a>files |  depset[File]. Source files, linked packages and project data.    |


<a id="elide_check_aspect"></a>

## elide_check_aspect

<pre>
load("@rules_elide//elide:defs.bzl", "elide_check_aspect")

elide_check_aspect()
</pre>

Expose direct and transitive formatting, lint and JVM type checks as lazy output groups.

**ASPECT ATTRIBUTES**


| Name | Type |
| :------------- | :------------- |
| deps| String |
| exports| String |


**ATTRIBUTES**



<a id="elide_docs_aspect"></a>

## elide_docs_aspect

<pre>
load("@rules_elide//elide:defs.bzl", "elide_docs_aspect")

elide_docs_aspect()
</pre>

Document workspace JavaInfo sources with the bundled Elide doclet, once per configured target.

**ASPECT ATTRIBUTES**


| Name | Type |
| :------------- | :------------- |
| deps| String |
| exports| String |


**ATTRIBUTES**
