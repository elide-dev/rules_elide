# SPDX-License-Identifier: Apache-2.0

"""Unit tests for pure helpers in elide/private/versions.bzl."""

load("@bazel_skylib//lib:unittest.bzl", "asserts", "unittest")

# buildifier: disable=bzl-visibility
load("//elide/private:versions.bzl", "DEFAULT_VERSION", "ELIDE_VERSIONS", "PLATFORMS", "PYTHON_VERSIONS", "archive_ext", "binary_ext", "download_url", "python_download_url", "release_tag", "select_version")

def _archive_ext_test_impl(ctx):
    env = unittest.begin(ctx)
    asserts.equals(env, "tgz", archive_ext("linux"))
    asserts.equals(env, "tgz", archive_ext("macos"))
    asserts.equals(env, "zip", archive_ext("windows"))
    return unittest.end(env)

_archive_ext_test = unittest.make(_archive_ext_test_impl)

def _binary_ext_test_impl(ctx):
    env = unittest.begin(ctx)
    asserts.equals(env, "", binary_ext("linux"))
    asserts.equals(env, "", binary_ext("macos"))
    asserts.equals(env, ".exe", binary_ext("windows"))  # token still mapped for future use
    return unittest.end(env)

_binary_ext_test = unittest.make(_binary_ext_test_impl)

def _platforms_complete_test_impl(ctx):
    env = unittest.begin(ctx)
    asserts.equals(env, 4, len(PLATFORMS))
    asserts.true(env, ("linux", "amd64") in PLATFORMS, "linux/amd64 missing")
    asserts.true(env, ("linux", "arm64") in PLATFORMS, "linux/arm64 missing")
    asserts.true(env, ("macos", "arm64") in PLATFORMS, "macos/arm64 missing")
    asserts.true(env, ("windows", "amd64") in PLATFORMS, "windows/amd64 missing")
    return unittest.end(env)

_platforms_complete_test = unittest.make(_platforms_complete_test_impl)

def _release_tag_test_impl(ctx):
    env = unittest.begin(ctx)
    asserts.equals(env, "1.3.6+20260628", release_tag("1.3.6+20260628"))
    asserts.equals(env, "v1.6.0", release_tag("1.6.0"))
    asserts.equals(env, "v1.6.1", release_tag("1.6.1"))
    asserts.equals(env, "v1.6.2", release_tag("1.6.2"))
    asserts.equals(env, "v1.6.3", release_tag("1.6.3"))
    asserts.true(env, "1.6.3" in ELIDE_VERSIONS and "1.6.3" in PYTHON_VERSIONS, "1.6.3 needs base and Python overlay rows")
    asserts.equals(env, "v1.7.0-rc.1", release_tag("1.7.0-rc.1"))
    asserts.equals(env, "v1.7.0-rc.2", release_tag("1.7.0-rc.2"))
    asserts.equals(env, "v1.7.0-rc.4", release_tag("1.7.0-rc.4"))
    for table in [ELIDE_VERSIONS, PYTHON_VERSIONS]:
        asserts.equals(env, sorted(PLATFORMS), sorted(table["1.7.0-rc.1"].keys()))
        asserts.equals(env, sorted(PLATFORMS), sorted(table["1.7.0-rc.2"].keys()))
        asserts.equals(env, sorted(PLATFORMS), sorted(table["1.7.0-rc.4"].keys()))
    asserts.equals(env, "1.6.2+20261103", release_tag("1.6.2+20261103"))
    asserts.true(env, DEFAULT_VERSION in ELIDE_VERSIONS, "DEFAULT_VERSION has no integrity row")
    return unittest.end(env)

_release_tag_test = unittest.make(_release_tag_test_impl)

def _select_version_test_impl(ctx):
    env = unittest.begin(ctx)
    asserts.equals(env, "1.6.0", select_version(["1.6.0", "1.6.0-rc.2"]))
    asserts.equals(env, "1.6.0", select_version(["1.6.0-rc.2", "1.6.0"]))
    asserts.equals(env, "1.6.0-rc.2", select_version(["1.3.6+20260628", "1.6.0-rc.2"]))
    asserts.equals(env, "1.10.0", select_version(["1.9.0", "1.10.0"]))
    asserts.equals(env, "1.7.0-rc.2", select_version(["1.7.0-rc.2", "1.7.0-rc.1"]))
    asserts.equals(env, "1.7.0-rc.4", select_version(["1.7.0-rc.4", "1.7.0-rc.2"]))
    asserts.equals(env, "1.7.0-rc.1", select_version(["1.6.3", "1.7.0-rc.1"]))
    asserts.equals(env, "latest", select_version(["1.6.0", "latest"]))
    return unittest.end(env)

_select_version_test = unittest.make(_select_version_test_impl)

def _download_url_test_impl(ctx):
    env = unittest.begin(ctx)
    asserts.equals(
        env,
        "https://github.com/elide-dev/elide/releases/download/v1.6.0/elide.linux-amd64.tgz",
        download_url("", "", "1.6.0", "linux", "amd64"),
    )
    asserts.equals(
        env,
        "file:///releases/1.6.0/elide.windows-amd64.zip",
        download_url("file:///releases/{version}/elide.{os}-{cpu}.{ext}", "", "1.6.0", "windows", "amd64"),
    )
    return unittest.end(env)

_download_url_test = unittest.make(_download_url_test_impl)

def _python_overlay_test_impl(ctx):
    env = unittest.begin(ctx)
    asserts.equals(
        env,
        "https://github.com/elide-dev/elide/releases/download/v1.7.0-rc.2/elide.python.macos-arm64.tgz",
        python_download_url("", "", "1.7.0-rc.2", "macos", "arm64"),
    )
    asserts.equals(
        env,
        "https://github.com/elide-dev/elide/releases/download/v1.7.0-rc.4/elide.python.windows-amd64.zip",
        python_download_url("", "", "1.7.0-rc.4", "windows", "amd64"),
    )
    for version, integrities in PYTHON_VERSIONS.items():
        asserts.true(env, version in ELIDE_VERSIONS)
        asserts.equals(env, sorted(ELIDE_VERSIONS[version].keys()), sorted(integrities.keys()))
        for integrity in integrities.values():
            asserts.true(env, integrity.startswith("sha256-"))
            asserts.equals(env, 51, len(integrity))
    asserts.equals(
        env,
        "https://github.com/elide-dev/elide/releases/download/v1.6.2/elide.python.windows-amd64.zip",
        python_download_url("", "", "1.6.2", "windows", "amd64"),
    )
    asserts.equals(
        env,
        "https://github.com/elide-dev/elide/releases/download/1.6.2+20261103/elide.python.linux-amd64.tgz",
        python_download_url("", "", "1.6.2+20261103", "linux", "amd64"),
    )
    asserts.equals(
        env,
        "file:///nightly/1.6.2/python.macos-arm64.tgz",
        python_download_url("file:///{channel}/{version}/python.{os}-{cpu}.{ext}", "nightly", "1.6.2", "macos", "arm64"),
    )
    return unittest.end(env)

_python_overlay_test = unittest.make(_python_overlay_test_impl)

def versions_test_suite(name):
    """Wires unit tests for versions.bzl helpers.

    Args:
        name: test_suite target name aggregating all version-helper tests.
    """
    _archive_ext_test(name = "archive_ext_test")
    _binary_ext_test(name = "binary_ext_test")
    _platforms_complete_test(name = "platforms_complete_test")
    _release_tag_test(name = "release_tag_test")
    _select_version_test(name = "select_version_test")
    _python_overlay_test(name = "python_overlay_test")
    _download_url_test(name = "download_url_test")
    native.test_suite(
        name = name,
        tests = [
            ":archive_ext_test",
            ":binary_ext_test",
            ":platforms_complete_test",
            ":release_tag_test",
            ":select_version_test",
            ":python_overlay_test",
            ":download_url_test",
        ],
    )
