<!-- Generated with Stardoc: http://skydoc.bazel.build -->

Explicit workspace dependency installation with the selected Elide toolchain.

<a id="elide_install"></a>

## elide_install

<pre>
load("@rules_elide//elide/rules:install.bzl", "elide_install")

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


<a id="elide_maven_lock_test"></a>

## elide_maven_lock_test

<pre>
load("@rules_elide//elide/rules:install.bzl", "elide_maven_lock_test")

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


<a id="elide_sbom"></a>

## elide_sbom

<pre>
load("@rules_elide//elide/rules:install.bzl", "elide_sbom")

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
