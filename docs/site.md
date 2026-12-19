<!-- Generated with Stardoc: http://skydoc.bazel.build -->

Per-target Javadoc, site assembly and public API checks.

<a id="elide_api_check"></a>

## elide_api_check

<pre>
load("@rules_elide//elide/rules:site.bzl", "elide_api_check")

elide_api_check(<a href="#elide_api_check-name">name</a>, <a href="#elide_api_check-baseline">baseline</a>, <a href="#elide_api_check-site">site</a>)
</pre>

Report removed symbols and changed declared signatures as SARIF. Pair with elide_check_test to enforce.

**ATTRIBUTES**


| Name  | Description | Type | Mandatory | Default |
| :------------- | :------------- | :------------- | :------------- | :------------- |
| <a id="elide_api_check-name"></a>name |  A unique name for this target.   | <a href="https://bazel.build/concepts/labels#target-names">Name</a> | required |  |
| <a id="elide_api_check-baseline"></a>baseline |  Reviewed .api.json snapshot.   | <a href="https://bazel.build/concepts/labels">Label</a> | required |  |
| <a id="elide_api_check-site"></a>site |  An elide_docs_site target.   | <a href="https://bazel.build/concepts/labels">Label</a> | required |  |


<a id="elide_docs_site"></a>

## elide_docs_site

<pre>
load("@rules_elide//elide/rules:site.bzl", "elide_docs_site")

elide_docs_site(<a href="#elide_docs_site-name">name</a>, <a href="#elide_docs_site-targets">targets</a>, <a href="#elide_docs_site-transitive">transitive</a>)
</pre>

Build an offline Java documentation site and a sorted public signature snapshot with Elide 1.7.

**ATTRIBUTES**


| Name  | Description | Type | Mandatory | Default |
| :------------- | :------------- | :------------- | :------------- | :------------- |
| <a id="elide_docs_site-name"></a>name |  A unique name for this target.   | <a href="https://bazel.build/concepts/labels#target-names">Name</a> | required |  |
| <a id="elide_docs_site-targets"></a>targets |  Java library targets to document.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | required |  |
| <a id="elide_docs_site-transitive"></a>transitive |  Traverse deps and exports.   | Boolean | optional |  `True`  |


<a id="elide_docs_aspect"></a>

## elide_docs_aspect

<pre>
load("@rules_elide//elide/rules:site.bzl", "elide_docs_aspect")

elide_docs_aspect()
</pre>

Document workspace JavaInfo sources with the bundled Elide doclet, once per configured target.

**ASPECT ATTRIBUTES**


| Name | Type |
| :------------- | :------------- |
| deps| String |
| exports| String |


**ATTRIBUTES**
