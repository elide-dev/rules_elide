# SPDX-License-Identifier: Apache-2.0

"""Repository rule aggregating per-platform elide toolchains under one repo."""

load(":versions.bzl", "CPU_CONSTRAINTS", "OS_CONSTRAINTS", "PLATFORMS")

visibility(["//elide/...", "//tests/..."])

_BUILD_HEADER = """\
load("@rules_elide//elide:toolchain.bzl", "elide_toolchain")

package(default_visibility = ["//visibility:public"])

"""

_TOOLCHAIN_TEMPLATE = """\
elide_toolchain(
    name = "{name}_impl",
    binary = "@{repo}//:bin/elide{bin_ext}",
    cc_compiler = ["@{repo}//:elide_cc_compiler"],
    cc_tool_files = ["@{repo}//:elide_cc_files"],
    compile_tool_files = ["@{repo}//:elide_compile_files"],
    runtime_tool_files = ["@{repo}//:elide_compile_files"],
    javadoc_mode = "{javadoc_mode}",
    web_tool_files = ["@{repo}//:elide_web_files"],
    bundled_java_files = ["@{repo}//:elide_bundled_java"],
    unified_compile_tool_files = ["@{repo}//:elide_unified_compile_files"],
    jextract_tool_files = ["@{repo}//:elide_jextract_files"],
    kotlin_stdlib = ["@{repo}//:kotlin_stdlib_jars"],
    python_tool_files = ["@{repo}//:elide_python_files"],
    tool_files = ["@{repo}//:elide_native_image_files"],
    version = "{version}",
)

toolchain(
    name = "{name}",
    exec_compatible_with = [
        "{os_constraint}",
        "{cpu_constraint}",
    ],
    target_compatible_with = [
        "{os_constraint}",
        "{cpu_constraint}",
    ],
    toolchain = ":{name}_impl",
    toolchain_type = "@rules_elide//elide:toolchain_type",
)

"""

_NATIVE_IMAGE_TEMPLATE = """\
graalvm_sdk(
    name = "{name}_sdk",
    gvm_files = "@{repo}//:elide_native_image_files",
    native_image_bin = "@{repo}//:lib/svm/bin/native-image",
)

toolchain(
    name = "{name}",
    exec_compatible_with = ["{os_constraint}", "{cpu_constraint}"],
    target_compatible_with = ["{os_constraint}", "{cpu_constraint}"],
    toolchain = ":{name}_sdk",
    toolchain_type = "@rules_graalvm//graalvm/toolchain",
)

"""

def _elide_toolchains_hub_impl(ctx):
    parts = [_BUILD_HEADER]

    # Keep the optional rules_graalvm load out of the default hub package.
    native_images = ['load("@rules_graalvm//internal:toolchain.bzl", "graalvm_sdk")\n\npackage(default_visibility = ["//visibility:public"])\n\n']

    # Register a toolchain only for platforms that actually have a repo. Defaults
    # to all PLATFORMS (the pinned `install` path materializes all four); the
    # `use` path passes just the platforms it created (a BYO subset, or a single
    # host-only local override), keeping `//:all` resolvable.
    plats = ctx.attr.platforms or ["{os}_{cpu}".format(os = o, cpu = c) for (o, c) in PLATFORMS]
    for p in plats:
        os, cpu = p.split("_", 1)
        parts.append(_TOOLCHAIN_TEMPLATE.format(
            name = p,
            repo = ctx.attr.repo_prefix + "_" + p,
            version = ctx.attr.version,
            javadoc_mode = ctx.attr.javadoc_mode,
            os_constraint = OS_CONSTRAINTS[os],
            cpu_constraint = CPU_CONSTRAINTS[cpu],
            bin_ext = ".exe" if os == "windows" else "",
        ))
        if os in ["linux", "macos"]:
            native_images.append(_NATIVE_IMAGE_TEMPLATE.format(
                name = p,
                repo = ctx.attr.repo_prefix + "_" + p,
                os_constraint = OS_CONSTRAINTS[os],
                cpu_constraint = CPU_CONSTRAINTS[cpu],
            ))
    ctx.file("BUILD.bazel", "".join(parts))
    ctx.file("graalvm/BUILD.bazel", "".join(native_images))

elide_toolchains_hub = repository_rule(
    implementation = _elide_toolchains_hub_impl,
    attrs = {
        "javadoc_mode": attr.string(default = "auto"),
        "platforms": attr.string_list(
            default = [],
            doc = "`<os>_<cpu>` keys to register toolchains for. Empty = all PLATFORMS.",
        ),
        "repo_prefix": attr.string(
            default = "elide",
            doc = "Prefix used to name per-platform download repos.",
        ),
        "version": attr.string(mandatory = True),
    },
)
