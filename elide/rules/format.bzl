# SPDX-License-Identifier: Apache-2.0

"""Source-code formatter rule for rules_elide.

`elide_format` is a runnable target (`bazel run`) that formats its `srcs`
in place via the embedded Elide formatters:

  - `.java` sources -> `elide javaformat` (google-java-format)
  - `.kt` / `.kts` sources -> `elide ktfmt`

With `target` the rc.2 formatter handles Java, Kotlin, JavaScript and TypeScript.
With explicit `srcs`, keep Java and Kotlin separate.
"""

load("@bazel_skylib//lib:shell.bzl", "shell")
load("//elide:providers.bzl", "ElideAnalysisInfo")
load("//elide/private:compile_common.bzl", "TOOLCHAIN_TYPE")
load(":reports.bzl", "elide_check_aspect")

_LAUNCHER_TEMPLATE = """\
#!/bin/sh
set -eu
if [ -z "${{BUILD_WORKSPACE_DIRECTORY:-}}" ]; then
  echo "elide_format must be invoked via 'bazel run'." >&2
  exit 64
fi
# Resolve elide to absolute path before cd-ing to the workspace, otherwise
# the runfiles-relative short_path stops resolving once CWD changes.
elide_abs="$(cd "$(dirname {elide})" && pwd)/$(basename {elide})"
cd "$BUILD_WORKSPACE_DIRECTORY"
exec "$elide_abs" {tool} {in_place_flag} {srcs} "$@"
"""

def _classify(srcs):
    java = [f for f in srcs if f.path.endswith(".java")]
    kotlin = [f for f in srcs if f.path.endswith(".kt") or f.path.endswith(".kts")]
    return java, kotlin

def _elide_format_impl(ctx):
    elide = ctx.toolchains[TOOLCHAIN_TYPE].elide_info
    if ctx.attr.target and ctx.files.srcs:
        fail("Specify either target or srcs")
    files = ctx.attr.target[ElideAnalysisInfo].sources if ctx.attr.target else ctx.files.srcs
    java, kotlin = _classify(files)
    if ctx.attr.target:
        if not files:
            fail("No supported source files on " + str(ctx.attr.target.label))
        tool = "fmt"
        in_place_flag = ""
        targets = files
    elif java and kotlin:
        fail(
            "elide_format target {} mixes .java and .kt/.kts sources; split into two targets.".format(ctx.label),
        )
    elif java:
        tool = "javaformat --"

        # google-java-format writes to stdout by default; --replace edits in place.
        in_place_flag = "--replace"
        targets = java
    elif kotlin:
        tool = "ktfmt --"

        # ktfmt edits in place by default; no extra flag required.
        in_place_flag = ""
        targets = kotlin
    else:
        fail("elide_format target {} has no .java/.kt/.kts sources.".format(ctx.label))

    src_args = " ".join([shell.quote("./" + f.short_path) for f in targets])
    content = _LAUNCHER_TEMPLATE.format(
        elide = shell.quote(elide.binary.short_path),
        tool = tool,
        in_place_flag = in_place_flag,
        srcs = src_args,
    )
    launcher = ctx.actions.declare_file(ctx.label.name + "_format.sh")
    ctx.actions.write(output = launcher, content = content, is_executable = True)
    runfiles = ctx.runfiles(
        files = [launcher] + files,
        transitive_files = elide.compile_tool_files,
    )
    return [DefaultInfo(executable = launcher, runfiles = runfiles, files = depset([launcher]))]

elide_format = rule(
    implementation = _elide_format_impl,
    attrs = {
        "srcs": attr.label_list(
            doc = "Source files to format. All must be .java or all .kt/.kts.",
            allow_files = [".java", ".kt", ".kts"],
        ),
        "target": attr.label(
            aspects = [elide_check_aspect],
            doc = "Format the direct workspace sources of an existing target with elide fmt. Requires Elide 1.7.",
        ),
    },
    toolchains = [TOOLCHAIN_TYPE],
    executable = True,
)
