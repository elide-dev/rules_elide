<!-- Generated with Stardoc: http://skydoc.bazel.build -->

Read-only static analysis and offline reports.

<a id="elide_check"></a>

## elide_check

<pre>
load("@rules_elide//elide/rules:reports.bzl", "elide_check")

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
load("@rules_elide//elide/rules:reports.bzl", "elide_check_test")

elide_check_test(<a href="#elide_check_test-name">name</a>, <a href="#elide_check_test-check">check</a>)
</pre>

Fail on the recorded verdict of an elide_check target without rerunning the analyzer.

**ATTRIBUTES**


| Name  | Description | Type | Mandatory | Default |
| :------------- | :------------- | :------------- | :------------- | :------------- |
| <a id="elide_check_test-name"></a>name |  A unique name for this target.   | <a href="https://bazel.build/concepts/labels#target-names">Name</a> | required |  |
| <a id="elide_check_test-check"></a>check |  Check to enforce.   | <a href="https://bazel.build/concepts/labels">Label</a> | required |  |


<a id="elide_html_report"></a>

## elide_html_report

<pre>
load("@rules_elide//elide/rules:reports.bzl", "elide_html_report")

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
