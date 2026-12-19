# SPDX-License-Identifier: Apache-2.0

"""Public API entry point for rules_elide.

Downstream users should load all symbols from this file. Internal paths under
`elide/` are not part of the stable API.
"""

load(
    "//elide/rules:apidocs.bzl",
    _elide_apidocs = "elide_apidocs",
)
load(
    "//elide/rules:cc.bzl",
    _elide_cc_binary = "elide_cc_binary",
    _elide_cc_object = "elide_cc_object",
)
load(
    "//elide/rules:format.bzl",
    _elide_format = "elide_format",
    _elide_format_patch = "elide_format_patch",
)
load("//elide/rules:install.bzl", _elide_install = "elide_install", _elide_maven_lock_test = "elide_maven_lock_test", _elide_sbom = "elide_sbom")
load(
    "//elide/rules:java.bzl",
    _elide_java_binary = "elide_java_binary",
    _elide_java_library = "elide_java_library",
    _elide_java_test = "elide_java_test",
)
load(
    "//elide/rules:jvm_tools.bzl",
    _elide_jar = "elide_jar",
    _elide_javadoc = "elide_javadoc",
    _elide_javap = "elide_javap",
    _elide_jdeps = "elide_jdeps",
    _elide_jextract = "elide_jextract",
)
load(
    "//elide/rules:kotlin.bzl",
    _elide_kotlin_binary = "elide_kotlin_binary",
    _elide_kotlin_library = "elide_kotlin_library",
    _elide_kotlin_test = "elide_kotlin_test",
)
load(
    "//elide/rules:native_image.bzl",
    _elide_native_image = "elide_native_image",
)
load(
    "//elide/rules:processing.bzl",
    _elide_kapt = "elide_kapt",
    _elide_ksp = "elide_ksp",
)
load(
    "//elide/rules:reports.bzl",
    _elide_analysis_report = "elide_analysis_report",
    _elide_check = "elide_check",
    _elide_check_aspect = "elide_check_aspect",
    _elide_check_test = "elide_check_test",
    _elide_html_report = "elide_html_report",
)
load("//elide/rules:site.bzl", _elide_api_check = "elide_api_check", _elide_docs_aspect = "elide_docs_aspect", _elide_docs_site = "elide_docs_site")
load("//elide/rules:web.bzl", _elide_js_binary = "elide_js_binary", _elide_js_bundle = "elide_js_bundle", _elide_js_library = "elide_js_library", _elide_js_test = "elide_js_test")
load(
    ":providers.bzl",
    _ElideAnalysisInfo = "ElideAnalysisInfo",
    _ElideInfo = "ElideInfo",
    _ElideReportInfo = "ElideReportInfo",
    _ElideToolchainInfo = "ElideToolchainInfo",
    _ElideWebInfo = "ElideWebInfo",
)
load(":toolchain.bzl", _elide_toolchain = "elide_toolchain")

ElideInfo = _ElideInfo
ElideToolchainInfo = _ElideToolchainInfo
elide_apidocs = _elide_apidocs
elide_cc_binary = _elide_cc_binary
elide_cc_object = _elide_cc_object
elide_format = _elide_format
elide_format_patch = _elide_format_patch
elide_sbom = _elide_sbom
elide_install = _elide_install
elide_maven_lock_test = _elide_maven_lock_test
elide_java_binary = _elide_java_binary
elide_java_library = _elide_java_library
elide_java_test = _elide_java_test
elide_kotlin_binary = _elide_kotlin_binary
elide_kotlin_library = _elide_kotlin_library
elide_kotlin_test = _elide_kotlin_test
elide_native_image = _elide_native_image
elide_toolchain = _elide_toolchain
elide_javadoc = _elide_javadoc
elide_jar = _elide_jar
elide_jdeps = _elide_jdeps
elide_javap = _elide_javap
elide_jextract = _elide_jextract
elide_kapt = _elide_kapt
elide_ksp = _elide_ksp
ElideReportInfo = _ElideReportInfo
elide_check = _elide_check
elide_check_test = _elide_check_test
elide_html_report = _elide_html_report
ElideAnalysisInfo = _ElideAnalysisInfo
elide_analysis_report = _elide_analysis_report
elide_check_aspect = _elide_check_aspect
elide_js_library = _elide_js_library
elide_js_binary = _elide_js_binary
elide_js_bundle = _elide_js_bundle
elide_js_test = _elide_js_test
ElideWebInfo = _ElideWebInfo
elide_docs_site = _elide_docs_site
elide_docs_aspect = _elide_docs_aspect
elide_api_check = _elide_api_check
