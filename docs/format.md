<!-- Generated with Stardoc: http://skydoc.bazel.build -->

Source-code formatter rule for rules_elide.

`elide_format` is a runnable target (`bazel run`) that formats its `srcs`
in place via the embedded Elide formatters:

  - `.java` sources -> `elide javaformat` (google-java-format)
  - `.kt` / `.kts` sources -> `elide ktfmt`

With `target` the rc.2 formatter handles Java, Kotlin, JavaScript and TypeScript.
With explicit `srcs`, keep Java and Kotlin separate.

<a id="elide_format"></a>

## elide_format

<pre>
load("@rules_elide//elide/rules:format.bzl", "elide_format")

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
load("@rules_elide//elide/rules:format.bzl", "elide_format_patch")

elide_format_patch(<a href="#elide_format_patch-name">name</a>, <a href="#elide_format_patch-targets">targets</a>)
</pre>

Generate a unified patch from cached formatter findings for direct target sources without modifying them.

**ATTRIBUTES**


| Name  | Description | Type | Mandatory | Default |
| :------------- | :------------- | :------------- | :------------- | :------------- |
| <a id="elide_format_patch-name"></a>name |  A unique name for this target.   | <a href="https://bazel.build/concepts/labels#target-names">Name</a> | required |  |
| <a id="elide_format_patch-targets"></a>targets |  Workspace source targets to format.   | <a href="https://bazel.build/concepts/labels">List of labels</a> | required |  |
