# SPDX-License-Identifier: Apache-2.0

"""Native image rule for rules_elide.

`elide_native_image` runs `elide native-image` to compile JVM bytecode
(provided via JavaInfo deps) into a standalone native executable.
"""

load("@bazel_skylib//rules:common_settings.bzl", "BuildSettingInfo")
load("@rules_java//java/common:java_info.bzl", "JavaInfo")
load(
    "//elide/private:compile_common.bzl",
    "TOOLCHAIN_TYPE",
    "runtime_classpath",
)

def _elide_native_image_impl(ctx):
    elide = ctx.toolchains[TOOLCHAIN_TYPE].elide_info
    output = ctx.actions.declare_file(ctx.label.name)
    classpath = depset(transitive = [
        runtime_classpath(ctx.attr.deps, []),
        elide.kotlin_stdlib_jars,
    ])
    sep = ctx.configuration.host_path_separator

    graalvm = ctx.attr._graalvm_home[BuildSettingInfo].value
    sdk = ctx.attr._apple_sdk_root[BuildSettingInfo].value
    args = ctx.actions.args()
    args.add(elide.binary)
    args.add(output)
    args.add(graalvm)
    args.add(sdk)
    args.add(ctx.attr.main_class)
    args.add_joined("-classpath", classpath, join_with = sep)
    args.add_all(ctx.attr.native_image_opts)

    # Absolute paths are computed inside the sandbox. rc.2 uses a bash
    # bin/java alias (runtime #4187). Expose just its shell utilities to
    # the driver, never the host compiler, linker or Java search path.
    ctx.actions.run_shell(
        mnemonic = "ElideNativeImage",
        command = """set -eu
binary="$PWD/$1"
out="$PWD/$2"
home="${binary%/bin/*}"
export JAVA_HOME="${3:-$home}"
fallback=""
if [ -n "$3" ]; then fallback=":/usr/bin:/bin"; fi
if [ -n "$4" ]; then export SDKROOT="$4"; fi
main="$5"
shift 5
scratch="$(mktemp -d "${TMPDIR:-/tmp}/elide-native.XXXXXXXX")"
trap '/bin/rm -rf "$scratch"' EXIT
export HOME="$scratch" TMPDIR="$scratch"
for cmd in bash dirname basename uname readlink; do
  ln -s "$(command -v "$cmd")" "$scratch/$cmd"
done
export PATH="$JAVA_HOME/bin:$home/lib/llvm/toolchain/bin:$home/lib/svm/bin:$scratch$fallback"
"$binary" --no-env --no-properties native-image -- --no-fallback "$@" -o "$out" "$main"
""",
        arguments = [args],
        inputs = depset(transitive = [classpath, elide.tool_files]),
        outputs = [output],
        env = {"ELIDE_BAZEL": "1", "PATH": "/usr/bin:/bin", "SOURCE_DATE_EPOCH": "0", "TZ": "UTC"},
        execution_requirements = {"no-cache": "1", "no-remote": "1"} if sdk or graalvm else {},
        progress_message = "Building native image %{label}",
    )
    runfiles = ctx.runfiles(files = [output])
    return [DefaultInfo(executable = output, runfiles = runfiles, files = depset([output]))]

elide_native_image = rule(
    implementation = _elide_native_image_impl,
    attrs = {
        "deps": attr.label_list(
            doc = "JVM dependencies whose runtime classpath enters the native image.",
            providers = [[JavaInfo]],
        ),
        "main_class": attr.string(
            doc = "Fully qualified main class.",
            mandatory = True,
        ),
        "native_image_opts": attr.string_list(
            doc = "Extra flags appended to the native-image invocation.",
        ),
        "_apple_sdk_root": attr.label(default = "@rules_elide//elide:apple_sdk_root", providers = [BuildSettingInfo]),
        "_graalvm_home": attr.label(
            default = "@rules_elide//elide:graalvm_home",
            providers = [BuildSettingInfo],
        ),
    },
    toolchains = [TOOLCHAIN_TYPE],
    executable = True,
)
