# Lock dependencies with Elide and consume them in Bazel

Elide owns resolution. Bazel's existing Maven, npm and Python extensions read
the checked-in results and fetch pinned artifacts for their own repositories.
Builds can use the same labels, providers and remote cache as other consumers
of those extensions. No build or test action runs a package installer.

## Commands

In a workspace configured like the [example](../e2e/dependencies/BUILD.bazel),
edit the manifests and run the following from the workspace root.

```sh
bazel run //:relock
bazel test //:lock_test
```

| Command | Effect |
| --- | --- |
| `bazel run //:relock` | Resolve from the manifests in a clean temporary project. Replace the selected locks and exports after all resolvers succeed. |
| `bazel run //:relock -- --check` | Resolve again in isolation and fail if any text export would change. Can use the network and populate resolver caches. |
| `bazel test //:lock_test` | Compare the checked-in Maven exports with the recorded binary lock using `elide project lock`. This cacheable test does no resolution. |
| `bazel run //:install` | Install in the developer's project using existing locks where supported. Updates local dependency trees and lockfiles. |
| `bazel run //:install -- --check-maven` | Check the recorded Maven lock against its exports without installing. |

The two checks cover different changes. Regenerating from manifests detects
stale resolutions. The Maven test detects differences between the recorded
graph and its exports. Relocking can change versions allowed by ranges.
Review the diff before committing. Treat the generated files as one update.
A clean relock replaces the binary lock, so use it for projects whose entire
lock is owned by the selected ecosystems. Keep unrelated project locks separate.

## Bootstrap

Register the [Elide toolchain](../README.md#quick-start) with
`elide.install(version = "1.7.0-rc.2", python = True)` in `MODULE.bazel`.
The overlay is required for PyPI. First add the following targets in
`BUILD.bazel` alongside `elide.pkl`, `package.json` and `pyproject.toml`.
Remove unused ecosystems. For a Maven-only project, omit the Python overlay.
Use `data` for imported catalogs and additional manifest files under the
project directory. A clean relock only copies those inputs and the selected
top-level manifests.

```starlark
load("@rules_elide//elide:defs.bzl", "elide_install", "elide_maven_lock_test")

elide_install(
    name = "relock",
    project = "elide.pkl",
    ecosystems = ["maven", "npm", "pypi"],
    relock = True,
    scanner_pom = True,
)

elide_install(
    name = "install",
    project = "elide.pkl",
    ecosystems = ["maven", "npm", "pypi"],
    scanner_pom = True,
)
```

Run `bazel run //:relock` **before** loading generated repositories. The
target writes beside the manifest. When migrating a project, preserve any
existing locks for comparison first. Add the consumer extensions below and
the verification target after generating the files. The complete example
is in [MODULE.bazel](../e2e/dependencies/MODULE.bazel).

## Maven and dependency scanners

Commit `.dev/elide.lock.v2.bin`, `elide.versions.toml`, `maven_install.json`
and, when enabled, `elide-maven/pom.xml`. The driver reads the version 1 JSON
from `elide project lock`. The catalog carries direct requests. The
rules_jvm_external 7.3 v4 lock carries selected artifacts, SHA-256 digests,
repository URLs, direct request metadata, dependency edges and record hashes.
Use the default resolver settings for the Bazel reader. Regenerate with
`//:relock` instead of repinning from a second resolver.

```starlark
bazel_dep(name = "rules_jvm_external", version = "7.3")
maven = use_extension("@rules_jvm_external//:extensions.bzl", "maven")
maven.from_toml(name = "maven", libs_versions_toml = "//:elide.versions.toml")
maven.install(
    name = "maven",
    repositories = ["https://maven.pkg.st"],
    lock_file = "//:maven_install.json",
    fail_if_repin_required = True,
)
use_repo(maven, "maven")
```

Choose a repository name that matches existing labels. Use a dedicated
name if other modules contribute unrelated artifacts to `@maven`. The
fixture uses `@demo_maven//:junit_junit` and verifies the transitive
Hamcrest edge. Keep repository credentials in Bazel's downloader configuration.

```starlark
elide_maven_lock_test(
    name = "lock_test",
    project = "elide.pkl",
    lock = ".dev/elide.lock.v2.bin",
    catalog = "elide.versions.toml",
    maven_install = "maven_install.json",
    scanner_pom = "elide-maven/pom.xml",
)
```

For tools that read Maven projects, `scanner_pom = True` adds a flat inventory
of all selected versions, including transitive dependencies. Point a Maven
scanner such as Dependabot at `/elide-maven` for this root layout. Apply
suggested changes to the source manifests and regenerate. Generated POM edits
alone fail the consistency test. The fixture verifies the XML and selected
versions. It does not run a hosted scanner or establish support for every
scanner's v4 JSON parser.

This export currently supports one ordinary unclassified JAR per Maven
identity over HTTPS. It rejects missing digests, ambiguous versions, classifiers,
other packaging and unresolved edges. Multiple source sets share one exported
graph. Bazel targets still choose their direct compile, runtime and test deps.
Private repositories must provide URLs without embedded credentials.

## npm

Commit `package.json` and Elide's `aube-lock.yaml`. The latter is a pnpm v9
lock, consumed directly by `npm.npm_translate_lock` from aspect_rules_js.
The fixture disables lifecycle hooks and uses an empty
`pnpm.onlyBuiltDependencies` array. Add `node_modules` to `.bazelignore`.
Use `npm_link_all_packages(name = "node_modules")` from `@npm//:defs.bzl`
to expose targets such as `:node_modules/is-odd`. Bazel recreates these
from the lock even when the developer's node_modules directory is absent.

## PyPI

Commit `pyproject.toml` and `requirements_lock.txt`. Elide's bundled
`uv pip compile` generates universal, hash-pinned requirements. Clean relocks and drift checks skip Python installation.
The explicit install target uses the same bundled tool with `--require-hashes` and wheels only. Pass the
file to `pip.parse(requirements_lock = "//:requirements_lock.txt", ...)`
from rules_python and retain hash and wheel enforcement. The example imports
`@demo_pip//idna` with a Bazel-managed Python 3.13 toolchain. Native wheel
compatibility with other runtimes and platforms needs separate testing.

In rc.2, `--offline` and `--frozen` on `elide install` apply only to Maven.
The launcher rejects those flags for mixed or non-Maven installs and clean
relocks. Use the checked-in Bazel locks for CI builds.

## Reproduce the integration

```sh
(cd e2e/dependencies && bazel run //:relock)
./tools/verify_integrations.sh dependencies
```

The verification command runs Java with a transitive Hamcrest class from the pinned Maven repository,
imports a pinned wheel, reads the npm package from Bazel runfiles, runs the
Maven consistency test and regenerates the text exports in isolation.
See the [generated API reference](install.md) for attribute details.

## Export a project SBOM

```starlark
load("@rules_elide//elide:defs.bzl", "elide_sbom")

elide_sbom(
    name = "inventory",
    project = "elide.pkl",
    lock = ".dev/elide.lock.v2.bin",
    format = "cyclonedx",
)
```

Run `bazel build :inventory` and collect `bazel-bin/inventory.cyclonedx.json`
from the default outputs or the `elide_sbom` output group. Use
`format = "spdx"` for SPDX JSON. The action runs `elide project sbom`
in a private scratch directory with the declared lock and project inputs.
Declare imported manifests in `data`. The fixture verifies direct and
transitive Maven entries in both formats. Coverage is limited to the
Elide binary lock. Audit separate npm and Python locks and the contents
of packaged artifacts independently.
