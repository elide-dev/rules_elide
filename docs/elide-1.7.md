# Elide 1.7 integration plan

Use `elide.install(version = "1.7.0-rc.1")` to opt in. The default stays at
1.6.2. The check and report rules below are proposals. Start with read-only checks and a separate test that enforces their
verdict. Add HTML to the same invocation once the runtime can write it.

## What we can test today

All four base archives and four matching Python overlays were verified against
their published SHA-256 files and GitHub asset digests. A temporary macOS arm64
Bazel workspace compiled Java, generated standard Javadoc and ran a Java
formatting check in the sandbox. With the overlay and Python 3.13 selected,
a GraalPy test launched a child process successfully. Archive verification
alone does not establish execution support on the other platforms.

The [rc.1 release](https://github.com/elide-dev/elide/releases/tag/v1.7.0-rc.1)
and the development sources have different capabilities. On macOS with
`1.7.0-rc.1+6468be89` the following probes gave these results.

| Surface | Observed in rc.1 | Next acceptance check |
| --- | --- | --- |
| `check` | Java formatting produced SARIF 2.1.0 on clean and dirty files. Invalid category exited 2. | Exercise lint and types separately, including missing engines and classpath resolution. |
| Javadoc | `--theme default` produced HTML. `--theme elide` could not load `dev.elide.doclet.ElideDoclet`. | Run both built-in doclets, a user doclet and the existing API site fixture. |
| Test and coverage | Help advertises JUnit reporting and coverage. | Verify JUnit XML, LCOV and linked pages for passing and failing runs. |
| Check and build reports | Check rejected `--report html`. Build help lacks the new diagnostic format option. | Verify each command independently, including build SARIF on compiler failure. |

Upstream development snapshot `bfcc6f2b0a` describes the page writer and
index in `project/features/33-reports.md`. Command wiring is still pending
there. Treat `--report` and `--report-dir` as provisional. The check and build
diagnostic contracts are in `project/features/30-fmt-check.md`, and the
doclet transition is in `project/features/20-lang-jvm.md`.

Run the developer probe with the actual distribution executable. It works in
a temporary project. The second invocation requires both optional capabilities
and fails if either is missing.

```sh
python3 tools/probe_elide.py /path/to/elide/bin/elide
python3 tools/probe_elide.py /path/to/elide/bin/elide --require-doclet --require-html
```

The probe tests Java formatting, check HTML when available and Javadoc.
It compares two SARIF reports after removing the validated workspace base
and its references from both findings and fixes. The fixture includes a
path with spaces to check that percent encoding survives.
It does not establish sandbox compatibility or test the other report producers.

## One analysis run, two consumers

In this proposed BUILD example, the check target produces reports for CI.
The test reads its result without rerunning Elide. On rc.1, request only SARIF.

```starlark
elide_check(
    name = "quality",
    srcs = glob(["src/**/*.java"]),
    languages = ["java"],
    only = ["fmt"],
    fail_on = "warning",
    reports = ["sarif", "html"],
)

elide_check_test(name = "quality_test", check = ":quality")
```

1. In `elide/rules/check.bzl`, validate languages, categories (`fmt`, `lint`,
   `types`), threshold (`error` by default, or `warning`) and requested formats.
   Start with SARIF by default. Require explicit languages and nonempty sources.
   Support a language/category combination only after proving its engine runs.
   Use `check --lang java --only fmt --fail-on warning --format sarif -o FILE`
   plus explicit relative files for the first fixture. Exclude fixes, installs,
   watch mode and arbitrary flags that could override outputs.
2. Use a declared execution tool in `elide/private/` to stage a private root
   preserving package paths. Include declared configs, manifests, dependencies,
   generated inputs and tool files. Reject collisions and paths outside the root.
   Isolate home and caches. Never walk the checkout, fetch engines or reuse
   workspace `.dev`. Keep analyzer components separate from ordinary compiler
   inputs and target Python runfiles. Verify offline JVM classpath support
   before accepting `JavaInfo` for type checking. Test each external analyzer
   with an explicit executable and data closure.
3. Record the CLI verdict in a small declared status file. Exit 0 is clean at
   the selected threshold. Exit 1 with valid findings is a successful report
   action and a failing test. Reject empty runs, failed invocations, missing
   requested engines, malformed output, exit 2, signals and unexpected exits.
   Preserve diagnostics on stderr. Never turn a tool failure into a green check.
4. Keep every SARIF run, rule, fix and region. rc.1 includes an absolute
   temporary directory in `originalUriBaseIds["%SRCROOT%"]`. Map locations
   and fix paths back to repository-relative URIs and remove the temporary
   base consistently. Test spaces, Unicode, generated files and external repos.
   Compare outputs across two sandbox roots. Keep JSON and GitHub annotations
   as optional renderings once independently verified. No automatic upload.
5. Return SARIF in `DefaultInfo` and expose `sarif` and optional `reports`
   output groups. A proposed `ElideReportInfo` carries the verdict file,
   machine-readable files by kind and format, and optional report tree.
   Include all consumed files in the test's runfiles. Changing the selection
   of output groups must never run a second analysis.

## Report ownership

| Producer | Bazel integration | Artifacts to preserve |
| --- | --- | --- |
| `elide check` | Report action and verdict test above | Check HTML, SARIF and status |
| `elide test` | Opt-in test rule with declared runfiles and an isolated writable project | Tests HTML and JUnit XML, with coverage HTML and LCOV when selected |
| `elide build` | Opt-in action for a declared Elide project and offline dependencies | Build HTML, diagnostic SARIF and task outcome |
| Native Bazel tests, coverage and builds | Keep existing JUnit and Bazel coverage paths. Evaluate a separate post-run renderer for XML, LCOV and Build Event Protocol files. | Only claim HTML support when a renderer accepts those inputs |

For tests, write the tree under `TEST_UNDECLARED_OUTPUTS_DIR` and supply
JUnit to `XML_OUTPUT_FILE` before returning the test exit code. Exercise failed
tests and shards. Test outputs are retrieved from test logs or build events.
A downstream build action cannot depend on files produced by a test run.
Keep Bazel coverage instrumentation independent of Elide's coverage switch.

For build actions use a fresh declared directory per target. Never invoke
Bazel recursively. Preserve the build's own status independently of diagnostic
severity. To retain a failed build's reports, isolate report generation and
verdict enforcement as for checks. Only expose usable compiled artifacts after
success. If a run crashes, surface the failure even when partial reports exist.

Request HTML and companion formats together. Read the root `reports.json`
after completion. For schema version 1, validate `complete`, `outcome` and
each `kind`/`format`/`path` entry. Reject traversal, escaping links, missing
files, duplicates and missing requested formats. Ignore unknown fields and
unindexed files. Preserve relative navigation from the unified page to
`tests`, `coverage`, `check` and `build` as present. Keep each invocation
intact. An optional cross-target index can link to separate trees without
inventing a shared run. Verify offline navigation, source path privacy and
embedded logs before artifact publication. Keep volatile timing and host data
out of compile keys. Document cached pages as records of the producing run.

## Javadoc compatibility

Preserve `elide_javadoc`'s standard default even when upstream changes its
default. Map the existing themes to `--doclet=standard` and `--doclet=elide`
on capable releases and retain `--theme` for older tools. Keep `doclet` for
a user class passed after `--` with its execution-platform doclet path.
Avoid built-in-only options for custom doclets. Declare the bundled
`lib/resources/doclet` payload and renderer tools for themed actions.
Verify symbol links, assets, missing-resource errors and reproducible jars.
Keep `elide_apidocs`' selected-JDK, multi-source-jar and archive contracts.
Promote the manual themed fixture only after it passes on a pinned runtime.

## Delivery order and release gates

1. Inventory the release delta against the existing pins, including changes
   to archive layout, JVM tools, Kotlin workers, C tools and Python subprocess
   behavior. Verify published base and matching Python archives for Linux
   amd64/arm64, macOS arm64 and Windows amd64. Add opt-in pins, URL and
   version tests before considering a default bump. Track capabilities per
   verified distribution, with explicit overrides for local/custom toolchains.
   No CLI probes during Bazel analysis.
2. Land the SARIF action and verdict test with a real fixture first. Assert
   source/config changes invalidate the action, unrelated edits hit cache,
   and reports survive a failing verdict. Add the Javadoc changes independently.
3. Enable each report producer only after its command writes the expected
   index and files. Test clean, failed, interrupted and incomplete outcomes,
   concurrent targets, two clean builds and cache restoration. If HTML is
   unavailable, reject an explicit HTML request and keep SARIF usable.
4. For each rule update exports, BUILD dependencies, examples, Stardoc and
   [test coverage](testing.md). Run the [contributor checks](../CONTRIBUTING.md)
   on Bazel 8 and 9 with real fixtures for execution, including the existing
   suites and new check/report fixtures. Keep the previous runtime in the
   compatibility matrix until the default change is reviewed.
