# Architecture

rules_elide integrates Elide distributions with Bazel's repository, toolchain,
action, provider, and runfiles APIs. It contains Starlark rules and a Kotlin
worker adapter; it does not implement the underlying language compilers.

```mermaid
flowchart LR
    Module[MODULE.bazel] --> Extension[Elide module extension]
    Extension --> Distribution[Pinned base and optional Python overlay]
    Distribution --> Toolchain[Platform toolchains and declared files]
    Toolchain --> Native[Java/Kotlin and JVM tool actions]
    Toolchain --> Python[rules_python runtime launcher]
    Kotlin[rules_kotlin requests] --> Builder[KotlinBuilder adapter]
    Builder --> Elide[Elide native compiler APIs]
    Builder --> Fallback[Stock worker for unsupported requests]
    Native --> Outputs[JavaInfo and output groups]
```

| Component | Implementation | Contract |
| --- | --- | --- |
| Distribution selection | `elide/extensions.bzl`, `elide/private/versions.bzl`, `download.bzl`, `hub.bzl` | Resolve a selected version; verify platform hashes; overlay matching Python components |
| Toolchain | `elide/toolchain.bzl`, `providers.bzl` | Expose the binary and distinct compile/native-image/Python file sets |
| Package installation | `elide/rules/install.bzl`, `elide/private/install/` | Run explicit dependency updates, export the Maven graph and verify locks offline |
| API documentation | `elide/rules/site.bzl`, `elide/private/reports/site.py` | Generate module docs, index symbols and compare signatures |
| Checks and reporting | `elide/rules/reports.bzl`, `elide/private/reports/` | Register source and aspect checks, merge SARIF, render declared inputs and summarize BEP after the build |
| Java/Kotlin rules | `elide/rules/java.bzl`, `kotlin.bzl`, `elide/private/compile_common.bzl` | Declare actions and classpaths; return JavaInfo; handle workers, ABI jars, resources, and reports |
| JVM tools and processing | `elide/rules/jvm_tools.bzl`, `processing.bzl` | Declare tool inputs and outputs for docs, archives, inspection, bindings, KAPT, and KSP |
| API reference | `elide/rules/apidocs.bzl`, `elide/private/apidocs/ApiDocs.java` | Run one javadoc over `JavaInfo` source jars with a custom doclet on the selected JDK, rendering through the Elide binary |
| KotlinBuilder adapter | `elide/kotlin/toolchain.bzl`, `elide/kotlin/builder/` | Parse rules_kotlin requests; preserve worker protocol; route supported requests to native APIs or legacy fallback |
| Python adapter | `elide/python/toolchain.bzl`, `launcher.sh.tpl` | Register a target-platform Python runtime with runfiles and controlled interpreter startup |
| Public API/docs | `elide/defs.bzl`, `docs/BUILD.bazel` | Keep exports and generated references synchronized |

Compiler tools execute on the **execution platform**. Python binaries use a
runtime for the **target platform**. Do not replace either with host-machine
interpreter or JDK discovery.

ABI jars are downstream compile inputs; full jars remain runtime outputs.
Unused-input reports may remove dependencies from future action keys, so both
conservative classification and rebuild behavior matter. Processor/plugin and
incremental paths deliberately retain inputs when their reads cannot be safely
inferred from class usage.

See [testing](testing.md) for contract and execution coverage and
[the security model](security-model.md) for trust boundaries.

## Tool input boundaries

Downloaded and local Elide toolchains expose separate input sets. JVM compilation,
archive operations, and Java inspection/documentation omit `lib/llvm`, `lib/resources/jextract`, `lib/static`, native-image
support, Python resources, and Maven tools. C binding generation adds LLVM and jextract resources back
through `jextract_tool_files`; native-image keeps its full native tool input set.
This reduces compiler action input discovery and the blobs required by a cold
remote cache without stripping files from the downloaded distribution.

For the Linux x86-64 Elide 1.6.2 distribution, separating jextract resources alone
removes 798 files (18,042,197 bytes) from each ordinary JVM compiler's tool inputs.
The C binding action retains those files. This is an input-size measurement,
not a compilation-time speedup claim.

C compilation (`elide_cc_binary`) uses a separate `cc_tool_files` set: the bundled
clang driver and target config, lld, clang resource headers, LLVM runtimes, and
the glibc sysroot under `lib/llvm/toolchain`. It excludes the `elide` launcher and
JVM files; JVM and jextract actions exclude it. See [C toolchain](c.md).

Custom `elide_toolchain` declarations may supply additional C binding inputs via
`jextract_tool_files`. It always includes `compile_tool_files`; omitting the new
attribute preserves the previous custom-toolchain input behavior. Python runtime
inputs remain separate and unchanged.

Native Kotlin rules publish the toolchain's Kotlin standard library as a
`JavaInfo` compile/runtime dependency. Stock Java consumers, including consumers
through intermediate exports or `runtime_deps`, therefore receive it without
relying on an Elide-specific launcher. Pure Java targets do not add Kotlin stdlib.

Native incremental Kotlin compilation uses `elide/private/ic_worker`, a stock-Java
worker adapter independent of the KotlinBuilder bootstrap. Its production binary
uses only the JDK; a small worker wire codec preserves unknown protocol fields
and is checked against generated protobuf classes in tests. Frames are limited
to 64 MiB, and malformed or truncated messages fail explicitly. It forwards input
digests to a resident Elide compiler, retains classes and IC state together in
private temporary storage, and packages the complete jar before responding.
Declared Bazel outputs are never used as persistent compiler state. Argument changes and non-source inputs outside ordinary classpath jars invalidate
the target state. Native IC tracks classpath jar content changes; explicit plugin
and friend-module configurations retain conservative full resets; compile/transport failures
and worker restarts cannot reuse incomplete output. The adapter serves multiplex
requests concurrently from a pool of resident compilers; ordinary native compilation
runs Elide directly as singleplex workers, which Bazel pools (`--worker_max_instances`).
