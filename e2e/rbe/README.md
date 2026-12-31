# e2e/rbe — BuildBuddy remote execution

End-to-end check that the Elide toolchain builds **and tests** on BuildBuddy
remote execution (RBE) + remote cache + Build Event Stream, across the
Java/Kotlin boundary.

The target graph is deliberately small:

```
lib (Java)  <-  kt_lib (Kotlin, depends on Java)  <-  kt_app (Kotlin binary)
lib (Java)  <-  HelloTest (JUnit test action)
```

so both a cross-language compile and a remote **test** action run on the
executor. The Elide native binary is shipped to the executor as an action input
(the public glibc image `gcr.io/flame-public/rbe-ubuntu24-04` is enough — no
custom worker image), which is why the RBE platform can set `network: off`.

## Running it

Remote needs a BuildBuddy API key, injected via `user.bazelrc` (git-ignored):

```sh
umask 077
printf 'common:buildbuddy --%s_header=x-buildbuddy-api-key=%s\n' \
  remote "$BUILDBUDDY_API_KEY" bes "$BUILDBUDDY_API_KEY" > user.bazelrc
bazel test //... --config=remote
```

`--config=remote` turns on cache + execution + BES; the run prints a BuildBuddy
invocation URL. Use `--config=buildbuddy` for cache only. Without a key, omit both profiles to run locally. The remote profile uses `rbe.elide.dev` and the `bb-native-standard` pool.

The remote config selects a Linux x86_64 target and execution platform.
CI uses a Linux host. Cross-host execution needs separate qualification.
For caching with local compilation use `--config=buildbuddy`. Use
`--config=cache-read` to disable uploads of local action results.
See [execution and caching](../../docs/execution.md) for the two-build audit.
CI runs this as the `rbe (BuildBuddy)` job (same-repo events only — the secret
is not exposed to fork PRs). See `.github/workflows/ci.yml` and the design at
`docs/superpowers/specs/2026-06-24-buildbuddy-rbe-design.md`.
