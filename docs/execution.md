# Execution, caching and bundled tools

## Measure cache reuse

Run `python3 tools/verify_cache.py` for a local disk-cache audit. Run
`python3 tools/verify_cache.py --remote` to use the
[BuildBuddy fixture](../e2e/rbe/README.md) with a configured credential.
The latter uploads build events and uses remote execution. Both runs
operate in temporary workspaces and leave the caller's Bazel outputs alone.

The audit compiles Java and freestanding C, checks formatting, lint and types, merges SARIF,
renders HTML, packages Javadoc and bundles TypeScript. It uses two separate
output bases. The second build must report a cache hit from the selected
backend for every Elide action. It compares SHA-256 digests and paths for
the downloaded artifacts. A warm cache is valid for the first build.
Run `python3 tools/verify_cache.py --cold` to compare two local executions
with separate empty caches. This mode also rejects unexpected hits.

The fixture selects Linux x86_64 for execution and target platforms and
keeps the actual host platform. The executor image is pinned by digest
and action networking is disabled. Use `--config=buildbuddy` for local
execution with BES and remote cache, `--config=cache-read` to avoid uploads
of local action results, or `--config=rbe` for remote one-shot compilation.
The read configuration still sends build events. Keep event and execution
logs private. Use `bb explain` on compact execution logs to investigate
unexpected reruns.

## Tool inputs

JS bundles and web checks receive the native binary and engine libraries.
The JVM rules ship compiler inputs with JVM programs and tests. Distributions
with a bundled Java launcher and module image run tests without a second
JDK in runfiles. Older distributions retain the Bazel test JDK. Native Image
uses the full native tool set, including the bundled compiler and linker.

On macOS arm64 with an installed Apple SDK, exercise the Native Image fixture
from `e2e/dependencies` with the following command.

```sh
bazel run :native --@rules_elide//elide:apple_sdk_root="$(xcrun --sdk macosx --show-sdk-path)"
```

The SDK path and the optional legacy `graalvm_home` override select local
uncached actions. Ambient JAVA_HOME and GRAALVM_HOME do not enter the action.
The rc.2 Java alias still invokes Bash and POSIX utilities. The action gives
it a small explicit set of shell tools and a private home and temporary
directory. Apple SDK files and these host utilities remain platform dependencies.
Do not infer cross-compilation or remote Native Image support from this test.

## Compile with bundled LLVM

```starlark
load("@rules_elide//elide:defs.bzl", "elide_cc_object")

elide_cc_object(name = "object", src = "double.c")
```

Run `bazel build :object` to produce `object.o` with the execution platform's
bundled Clang and resource headers. List project headers in `hdrs`.
Freestanding compilation disables system includes. Avoid host paths in
`copts`. The rc.2 Linux x86_64 distribution lacks the sysroot needed to
link hosted C programs. The Linux `e2e/cc` fixture pins a distribution
with a sysroot for that separate contract.

Use a Linux x86_64 host for the remote fixture. Cross-host analysis from
macOS also requires a compatible C++ toolchain for Bazel's auxiliary
`zipper` executable. The freestanding object rule does not register one.
