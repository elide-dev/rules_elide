<!-- Generated with Stardoc: http://skydoc.bazel.build -->

JS and TypeScript source graphs, bundling, programs and tests with Elide.

<a id="elide_js_binary"></a>

## elide_js_binary

<pre>
load("@rules_elide//elide/rules:web.bzl", "elide_js_binary")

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
load("@rules_elide//elide/rules:web.bzl", "elide_js_bundle")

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
load("@rules_elide//elide/rules:web.bzl", "elide_js_library")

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
load("@rules_elide//elide/rules:web.bzl", "elide_js_test")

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
