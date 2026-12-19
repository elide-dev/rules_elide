# Static analysis and reports with Elide 1.7

Select `elide.install(version = "1.7.0-rc.2")` in the [module setup](../README.md#quick-start).
The default runtime stays at 1.6.2. Both release candidates have verified base
and Python overlay pins for Linux amd64 and arm64, macOS arm64 and Windows amd64.
The reports fixture selects rc.2 without the Python overlay. The analysis driver
and renderer use a Bazel-managed rules_python execution toolchain.

## Check once and enforce separately

```starlark
load("@rules_elide//elide:defs.bzl", "elide_check", "elide_check_test", "elide_html_report")

elide_check(
    name = "quality",
    srcs = glob(["src/**/*.java"]),
    only = ["fmt", "lint", "types"],
    fail_on = "warning",
)

elide_check_test(name = "quality_test", check = ":quality")
elide_html_report(name = "report", check = [":quality"])
```

Run `bazel build :quality :report` to write `quality.sarif` and `report.html`
under the package in `bazel-bin`. Run `bazel test :quality_test` to enforce
the threshold. Building the report first makes it available even when the
test fails. The test reads the same action's verdict and prints the SARIF
on failure. It does not invoke Elide again.

Each analyzer run becomes a JUnit test case under the original Bazel target.
The case name includes the engine, language and selected categories. Failures
report the source, line, rule and message. Bazel publishes this XML as
`test.xml` alongside the SARIF test attachment. To request the same XML
without running the test, use `bazel build :quality --output_groups=elide_junit`.
The output group is available on `elide_check` and `elide_analysis_report`.

- The default categories are formatting and lint. The default threshold is
  `error`. Java and Kotlin support opt-in `types` for self-contained sources.
  Use separate targets for Java and Kotlin. Dependency classpaths and annotation
  processing are outside the scope of this source check.
- JavaScript and TypeScript support formatting and lint. The rc.2 base
  distribution does not supply Ruff and ty for Python. No packages are
  installed during actions.
- Include any analyzer configuration as `data`. Only declared workspace files
  are copied into the temporary project, preserving their short paths.
  Generated files are supported. External inputs, directory artifacts and path
  collisions are rejected. The action never passes fix flags.
- Clean checks and findings both produce SARIF 2.1.0. Engine failures, missing
  engines, invalid output and inconsistent exit codes fail the action.
  Locations and fixes retain percent-encoded relative URIs. The driver verifies
  and removes the temporary source base. The `sarif` and `status` output groups
  and [ElideReportInfo](providers.md#ElideReportInfo) expose both artifacts.

## Combine reports

`elide_html_report` writes one offline page with a section for each input
kind. It can consume check targets, ordinary files or generated outputs.

```starlark
elide_html_report(
    name = "overview",
    check = [":quality"],
    build = ["build.sarif"],
    tests = ["junit.xml"],
    coverage = ["lcov.info"],
)
```

The rc.2 CLI rejects `--report` and `--report-dir` before running a command.
The HTML is rendered by rules_elide from the formats below. It uses no
external assets or scripts. It contains diagnostics, test failure text and
source paths from the supplied inputs. Review these before sharing.

| Input | Producer | Page contents |
| --- | --- | --- |
| Check SARIF | `elide_check` or `elide check --format sarif -o check.sarif` | Severity, tool, rule, location and message |
| Build SARIF | `elide build --format sarif -o build.sarif` in an Elide project | Compiler findings and failed invocations, even without findings |
| JUnit XML | `elide test --reporter=junit --reporter-outfile=xml` or a JUnit producer | Individual tests, skipped cases, errors and failures |
| LCOV | `elide test --coverage` or a coverage producer | Line counts, percentages and uncovered line numbers per file |

For example, a JavaScript test run with both reporter and coverage flags
writes XML under `xml/js/` and LCOV at `.dev/reports/coverage/js/lcov.info`.
Declare files from a prior run or a rule that produces them as build outputs.
A build action cannot depend directly on a test execution's `bazel-testlogs`
or a subsequent coverage collection step. The renderer does not run a
nested build, discover the latest report, or infer an overall verdict from
a set of independent inputs.

## Javadoc

With rc.2, `elide_javadoc(theme = "elide", ...)` selects the bundled Elide
doclet. The default remains standard Javadoc. An explicit custom `doclet`
takes precedence. Toolchains detect the bundled renderer in the JVM inputs. For custom
distributions, use `elide.use(javadoc_mode = "doclet", ...)` or set
`javadoc_mode = "theme"` for the legacy CLI. The same option is available
on `elide_toolchain`.
`elide_apidocs` continues to use the selected JDK and declared doclet.

## Verify the integration

Run `./tools/verify_integrations.sh reports` from the repository root.
The [fixture](../e2e/reports/BUILD.bazel) produces real Java, Kotlin and web
checks. Its build, test and coverage companion inputs are small fixed samples.
The verifier checks the positive and negative verdicts, the combined HTML
and the contents of both Javadoc jars.

For a standalone CLI check, run
`python3 tools/probe_elide.py /path/to/bin/elide --require-doclet`.
The probe compares formatting reports across two roots with spaces in source
paths. Use `--require-html` to test for native CLI support in a future release.
See the [generated rule reference](reports.md) for all attributes.

## Analyze an existing target

From a consuming workspace with the rc.2 toolchain registered, select just
the actions you need. This invocation checks formatting without editing files.

```sh
bazel build //app:lib \
  --aspects=@rules_elide//elide:aspects.bzl%elide_check_aspect \
  --output_groups=elide_fmt
```

Choose `elide_fmt`, `elide_lint`, or `elide_types` for direct sources.
Append `_transitive` to any of those groups to include dependencies and
exports. `elide_check` selects direct formatting and lint. `elide_sarif`
collects both recursively. Use a leading `+` to keep normal build outputs too.
These groups produce reports even for findings. Use a named test for enforcement.

```starlark
load("@rules_elide//elide:defs.bzl", "elide_analysis_report", "elide_check_test", "elide_format", "elide_html_report")

elide_analysis_report(
    name = "analysis",
    targets = [":lib"],
    only = ["fmt", "lint", "types"],
    transitive = True,
    fail_on = "warning",
)
elide_check_test(name = "analysis_test", check = ":analysis")
elide_html_report(name = "analysis_html", check = [":analysis"])
elide_format(name = "fix", target = ":lib")
```

Run `bazel run //app:fix` to edit only the target's direct eligible files.
The aspect reads workspace Java, Kotlin, JavaScript and TypeScript files in
`srcs`. It skips generated and external files and targets tagged
`no-elide-check`. JVM type checks use `jvmcheck` with declared dependency
jars. They analyze each language separately without processors or compiler
plugins. A raw aspect group can be empty. A named report requires eligible
inputs for each requested category per root.

Each target, language and category has a separate cacheable action. Only
type checks depend on compile jars. Shared dependencies contribute once.
The merge applies the severity threshold and preserves the originating label
in each SARIF run's `properties.bazelTarget`. The verdict test attaches
`check.sarif` to Bazel's test outputs.

## Inspect a Bazel invocation and link to BuildBuddy

Run this from the consuming workspace after defining the example targets.
The report includes results even when the test fails. Keep the raw JSON
private because Bazel events can contain command lines and credentials.

```sh
(
  dir="$(mktemp -d)" || exit 1
  echo "Invocation reports in $dir"
  status=0
  bazel test //app:analysis_test //app:analysis_html //app:analysis \
    --build_event_json_file="$dir/events.json" \
    --build_event_publish_all_actions --nozip_undeclared_test_outputs \
    --remote_download_outputs=toplevel || status=$?
  bazel run @rules_elide//elide:bep -- \
    --events "$dir/events.json" --artifact-root "$PWD/bazel-out" \
    --output "$dir/index.html" --json "$dir/summary.json" || exit 1
  exit "$status"
)
```

The first command can also be a build or coverage invocation. In this
repository `--config=elide-bep` supplies the three action and artifact flags.
Consumer workspaces supply their own flags. For BuildBuddy, use your
workspace's BES and cache configuration on the first command. To add a link
to the page, pass `--bes-results-url https://your-host/invocation/` to the
reader. It appends the invocation UUID. The reader makes no network calls.
The action stream can be large. Enable it selectively.

- Target labels, configurations, aspects, output groups and artifacts identify
  results across all rules, including compilation and API docs. Separate
  mnemonics identify formatting checks, lint, JVM type checks and SARIF merges.
  `bazel run` reports the launcher build. Its subsequent source edits run
  outside Bazel's action cache.
- The page and JSON include the build exit, aborted events, test attempts,
  test summaries, reported action cache statistics, runner counts and per-mnemonic
  metrics. A missing action event alone does not establish a cache hit.
- Omit `--artifact-root` for metadata only. With a trusted root, the page
  reads local SARIF, JUnit XML and LCOV files inside that directory. Keep
  test outputs unzipped for individual SARIF attachments. Remote-only,
  missing and invalid reports remain listed. Use a fresh event file for each
  invocation and render before another build replaces outputs.
- The reader omits environment, command lines, logs and file URIs from the
  event summary. Treat the page as sensitive since diagnostics may contain
  source text. Neither the raw stream nor invocation metadata enters a
  check or compilation action's inputs.

## Formatting patches and baselines

```starlark
load("@rules_elide//elide:defs.bzl", "elide_format_patch")

elide_format_patch(name = "suggestions", targets = [":lib"])
```

Build `:suggestions` and review `bazel-bin/suggestions.patch`. Use
`git apply --check` from the workspace root before applying the patch.
Only unambiguous formatter fixes with byte ranges are accepted. The patch
action reuses formatting SARIF and never edits workspace files.

To adopt checks incrementally, save a reviewed `elide_analysis_report`
SARIF file and set `baseline = "baseline.sarif"` on the aggregate.
Only new findings count against the severity threshold. Unchanged findings
remain in the report with `baselineState`. Matching uses the target, engine,
rule, severity, message, relative source and trimmed source line. Duplicates
consume separate baseline entries. This is a heuristic for line shifts.
Regenerate older reports without fingerprints before using them as baselines.

## Publish a Java site and review API changes

```starlark
load("@rules_elide//elide:defs.bzl", "elide_api_check", "elide_check_test", "elide_docs_site")

elide_docs_site(name = "docs", targets = [":lib"])
elide_api_check(name = "compat", site = ":docs", baseline = "api.json")
elide_check_test(name = "compat_test", check = ":compat")
```

Build `:docs` first. Open `bazel-bin/docs.site/index.html` to filter symbols
offline and follow links into each module. Review and commit
`bazel-bin/docs.api.json` as `api.json` to establish the baseline. Run
`bazel test :compat_test` to reject removals and changed declarations.
Additions pass. Review the SARIF and JUnit from `:compat` before replacing
the baseline. This is a source signature check with the rc.2 doclet.
Binary compatibility and behavioral changes require separate testing.

The [documentation aspect](site.md) generates each workspace Java module
once across `deps` and `exports`. It uses declared Java sources and the
compile classpath. Set `transitive = False` to index direct modules only,
or tag an individual library `no-elide-docs` to skip its sources.
Duplicate public symbol IDs fail site assembly. To inspect a single module
run `bazel build //:lib --aspects=@rules_elide//elide:aspects.bzl%elide_docs_aspect --output_groups=elide_docs`.
