# Test coverage and limitations

The project uses three layers: Starlark analysis tests, KotlinBuilder unit and
protocol tests, and real Elide integration fixtures. A successful build alone
is not the same as checking the generated artifacts.

| Area | Assertions | Where |
| --- | --- | --- |
| Version/overlay selection | Known pins, matching overlay hashes, provider runtime inputs isolated from JVM inputs | `tests/versions_test.bzl`, `tests/toolchain_test.bzl` |
| Java/Kotlin rules | Providers, classpaths, ABI actions, resource and processor handling | `tests/java_rule_test.bzl`, `tests/kotlin_rule_test.bzl` |
| Dependency locks | Maven graph, digests, scanner POM, rules_jvm_external compilation, npm runfiles, PyPI imports and isolated relocking | `elide/private/install/install_test.py`, `e2e/dependencies/` |
| Checks and HTML | Analysis and renderer tests, plus an rc.2 CI fixture for per-target checks, transitive SARIF, BEP attachments, test verdicts, HTML and bundled Javadoc | `tests/jvm_tools_test.bzl`, `elide/private/reports/reports_test.py`, `e2e/reports/` |
| JVM tools | Flags, declared headers/processors, outputs, invalid prefixes/empty requests/missing processors | `tests/jvm_tools_test.bzl` |
| Compiler metadata | Reports, labels, output groups, pruning disabled around processors/plugins | `tests/compile_metadata_test.bzl` |
| KotlinBuilder | Flag parsing, native/legacy routing, ABI/jdeps plans, strict-deps classifications | `tests/kotlin_builder/` |
| Builder workers | Singleplex and concurrent multiplex request handling, resident process request matching, restart after failure, process pool limits | `tests/worker/` |
| Python adapter | Runtime identity/version, launcher and stdlib/helper input closure | `tests/python_toolchain_test.bzl` |
| Kotlin/Java interoperability | Stock Java compile and runtime consumers inherit Kotlin stdlib through JavaInfo, including transitive exports, across worker and ABI modes | `e2e/integration/verify_kotlin_interop.py` |
| JVM execution | Javadoc HTML, fixed archive timestamps, binding symbols, bytecode/dependency text, unused-vs-used reports in worker and one-shot modes | `e2e/integration/verify_jvm_tools.py` |
| API reference | Javadoc on the selected JDK, Elide toolchain binary as the doclet's JS runtime, no PATH, declared doclet/theme/link inputs, optional doclet options omitted for other doclets, invalid inputs | `tests/apidocs_test.bzl` |
| API reference execution | elide-dev/doclet built from a pinned commit; site pages, `api.json`, Markdown comments, `{@inheritDoc}` of a JDK method, offline JDK links, excluded packages, theme, archive contents and fixed metadata (including PAX long paths), generated classes documented from source jars and resolved from the classpath | `e2e/apidocs/verify_apidocs.py` |
| ABI strategy selection | Per-target overrides of enabled/disabled global settings, compile/runtime jar separation, and eligibility fallbacks in both languages | `tests/abi_mode_test.bzl` |
| Combined ABI emission | Header digests, runtime outputs, body/API/constant/inline/resource edits, worker and one-shot modes, pruning, per-target combined mode with global ABI flags disabled, and Java classpath-cache reuse across consumer edits and invalidation across dependency edits | `e2e/integration/verify_fused_abi.py` |
| Pruning correctness | Changing unused dependency ABI skips consumer compilation; changing used dependency ABI rebuilds it | `e2e/integration/verify_pruning.py` |
| Processor execution | Generated Java/Kotlin compiled into output jars, processor options/resources, source jars, ABI and jdeps outputs | `e2e/kotlin_builder/verify_outputs.py` |
| C toolchain | Per-source compile and link actions, declared toolchain/header inputs, empty environment, no `elide` launcher in C inputs, missing-compiler and no-source errors | `tests/cc_rule_test.bzl`, `tests/toolchain_test.bzl` |
| C execution (local only, not yet in CI) | Build with only `bazel` on PATH in the hermetic Linux sandbox; bundled driver and LLD provenance; program output and exit codes with an empty PATH | `e2e/cc/` |
| Python execution | Transitive imports, data, runtime identity, module mode, arguments, child exit codes, expected Bazel test failure, environment isolation, Python-version selection | `e2e/python_overlay/` |

Run `tools/verify_integrations.sh all` from the repository root for the supported
real-runtime fixtures, or choose `jvm`, `java_builder`, `kotlin`, `python`, `apidocs`, `dependencies`, `reports`, or `cc`. See
[CONTRIBUTING.md](../CONTRIBUTING.md) for the faster root test commands.

## Runtime upgrade verification

For a published runtime upgrade, verify the base artifacts and matching overlays
for every supported platform before updating the version and integrity pins.
Keep immutable release artifacts unchanged. Use the candidate pins consistently
in the root workspace, integration fixtures, and benchmarks.

Run the root test suite and `tools/verify_integrations.sh all`, including the
incremental worker lifecycle, ABI/pruning, KotlinBuilder, processors, JVM tools,
and Python checks. Run the standalone probes documented in
[`e2e/ic_correctness`](../e2e/ic_correctness/README.md) against the candidate's
published executable; their current known failures are not passing CI coverage.
Retain the separate ABI action for incremental Kotlin until complete combined
output is verified through the rules' worker, one-shot, and cache lifecycles.

Then repeat the [incremental benchmark matrix](../benchmarks/INCREMENTAL.md)
with stock baselines, warm edits, fresh-server builds, and full warm rebuilds.
Verify runtime outputs and action scopes, retain raw samples and regressions,
and report host contention. A compiler correctness fix alone does not establish
a performance improvement or justify changing the rules' defaults.

## Repository security checks

`security.yml` runs on contributions, main pushes, and a weekly schedule. It
uses zizmor (without CodeQL), ShellCheck for release/integration entrypoints,
and `tools/repository_policy_test.py` plus the SBOM helper tests. The policy
checks cover token defaults, checkout credentials, action pins, exact BCR tag
exceptions, forbidden privileged triggers, and Scorecard Git-mode visibility.
Run them with the pinned tools in `requirements-dev.txt`.

## What CI runs

Pull requests, including ones stacked on another pull request's branch, get
analysis tests on Linux with Bazel 8, Bazel 9 and [Banda Preview 8](https://github.com/elide-dev/banda/releases/tag/v9.4.0-trufflestar.8).
Each runs `bazel test //tests:all --config=ci`. CI also checks smoke analysis,
lint and generated documentation. The real-toolchain jobs cover KotlinBuilder
and JavaBuilder unit and protocol tests, reproducible JNI header archives from
direct and archived Java sources on the JavaBuilder shim, JVM output and pruning
checks, full native KAPT/KSP fixtures, Python integration, and the API reference
fixture. The Elide 1.7 job verifies dependency consumption and isolated relocking,
including CycloneDX and SPDX inventories, a freestanding C object and
TypeScript bundling, tests and LCOV. It exercises SARIF baselines, formatting
patches, offline reports, bundled Javadoc and Java API snapshot checks. Those jobs use
the same `tools/verify_integrations.sh` runner as local development. Real
processor and Python adapter fixtures currently select Linux x86_64 explicitly.

The macOS Bazel 8/9 analysis tests run on a self-hosted pool, so they run for
main pushes and same-repository pull requests only; fork pull requests do not
get macOS coverage until they merge. The separate RBE job requires the
configured BuildBuddy secret and is gated to trusted events in the same way.
That job runs the [two-build cache audit](execution.md) against BuildBuddy.
Compile benchmarks run only for pull requests that target `main`.

Main pushes repeat every job above. Release-please pull requests skip them
because they only touch the changelog and version files.

## Remaining gaps

- Native-image execution remains outside the passing integration runner.
- The Elide-themed Javadoc doclet is missing from the published 1.6.2 archive;
  the rc.2 reports fixture executes both built-in themes. Custom
  doclets are covered through `elide_apidocs` with elide-dev/doclet, built from a
  pinned, unreleased commit; other doclets have analysis coverage only.
- `elide_apidocs` has run under BuildBuddy RBE manually, not in the RBE CI job,
  and CI runs its execution fixture on Linux x86_64 only.
- Python native wheels, coverage, precompiled bytecode, zip executables, macOS
  runtime execution, and manifest-only/Windows layouts are not validated.
- RBE coverage does not establish that every new tool or the Python runtime
  works remotely. Version/platform pins are not platform execution tests.
- Dependency-pruning cache behavior is exercised with a Java graph. Mixed
  language and Kotlin pruning have action/report coverage but need equivalent
  cache-invalidation experiments. The Java fixture uses separate packages;
  javac may conservatively retain dependencies discovered in the same package.
- The native-image and standalone ABI/IC soundness harnesses in `e2e/` are
  separate experiments; they are not silently counted as passing CI checks.

Keep this distinction when changing support claims or publishing benchmarks.

The JVM integration runner also checks experimental combined Java and Kotlin ABI emission.
It builds and executes three-target graphs in worker and one-shot modes, with
pruning both enabled and disabled: body edits
preserve the header and skip the consumer, constants/inline bodies/public methods
invalidate it, and no-op builds execute no compiler actions. Every case checks
runtime output, including reuse of a previously compiled consumer after a body
edit. Analysis tests cover conservative fallback for mixed sources, resources,
plugins, exported processors, friends, and incremental compilation.

The Java combined-emission graph packages a resource that the executable reads.
A resource-only edit changes runtime output while executing no compiler actions.
Java analysis tests cover library/binary/test providers, worker/one-shot argv,
ignored combined emission when ABI avoidance is off, and conservative fallbacks.

A separate consumer uses only Java constants or Kotlin constants/inline functions,
leaving no runtime reference to the dependency. Its compiled output and execution
must still update after compile-time values change, including with pruning enabled.

Native Kotlin IC has a real-toolchain regression in
`e2e/integration/verify_incremental.py`, run by the JVM integration suite. It
checks complete output after body edits, deleted nested classes, added/deleted
sources, failed compilation and recovery, dependency constant/inline changes,
unused dependency API additions, compiler option changes, and worker restart. Runtime assertions and jar-content checks run
with persistent workers, sandboxed workers, and one-shot execution. A selective
layout also enables IC only for Core while consumers use combined headers and
pruning, with global IC disabled. The standalone
`e2e/ic_correctness/output_recreation.py` intentionally remains a failing guard
against the underlying Elide 1.6.2 behavior; native rules use the adapter to avoid
that output/cache lifecycle.

The IC integration guard also restores an older jar from Bazel's disk action
cache while the worker retains newer private state, then edits again. Execution
logs must prove the cache hit and subsequent compiler execution; runtime results,
deleted nested classes, and cold-build equivalence must still match.

The native IC wire codec is tested against generated protobuf messages by
`//elide/private/ic_worker:worker_protocol_test`, also run in hosted integration.
The test also checks IC state signatures: ordinary classpath updates preserve
state; tool, option, source-set, plugin, and friend-module changes retain resets.
It checks input digests, argument rewriting, request IDs, diagnostics, cancellation
fields, unknown fields/groups, concatenated frames, and rejection of malformed or
truncated streams. Generated protobuf classes are test dependencies only.

Run `bazel coverage --combined_report=lcov //package:test` on a JVM test that
depends on an `elide_java_library`. Bazel writes combined line counts to
`bazel-out/_coverage/_coverage_report.dat`. The library accepts
`coverage_enabled = False` to skip instrumentation and
`coverage_exclude_packages` for package exclusions. The offline instrumenter
uses JaCoCo from the selected Java toolchain.
