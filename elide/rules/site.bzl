# SPDX-License-Identifier: Apache-2.0
"""Per-target Javadoc, site assembly and public API checks."""

load("@rules_java//java/common:java_info.bzl", "JavaInfo")
load("//elide:providers.bzl", "ElideReportInfo")
load("//elide/private:compile_common.bzl", "TOOLCHAIN_TYPE", "compile_classpath")

_DocsInfo = provider("Direct and transitive module documentation trees.", fields = ["direct", "transitive"])

def _aspect(target, ctx):
    if ctx.label.workspace_name:
        return []
    deps = []
    for key in ["deps", "exports"]:
        edges = getattr(ctx.rule.attr, key, [])
        if type(edges) == "list":
            deps.extend(edges)
    children = [d[_DocsInfo].transitive for d in deps if _DocsInfo in d]
    direct = []
    sources = [f for f in getattr(ctx.rule.files, "srcs", []) if f.extension == "java" and f.is_source and not f.short_path.startswith("../")]
    if JavaInfo in target and sources and "no-elide-docs" not in getattr(ctx.rule.attr, "tags", []):
        tool = ctx.toolchains[TOOLCHAIN_TYPE].elide_info
        tree = ctx.actions.declare_directory(ctx.label.name + ".elide/docs")
        cp = compile_classpath(deps)
        args = ctx.actions.args()
        args.add_all(["--no-env", "--no-properties", "javadoc", "--doclet", "elide", "--", "-notimestamp"])
        args.add("-d", tree.path)
        args.add_joined("-classpath", cp, join_with = ctx.configuration.host_path_separator)
        args.add_all(sources)
        ctx.actions.run(
            executable = tool.binary,
            arguments = [args],
            inputs = depset(sources, transitive = [cp, tool.compile_tool_files]),
            outputs = [tree],
            env = {"ELIDE_BAZEL": "1", "SOURCE_DATE_EPOCH": "315532800", "TZ": "UTC"},
            mnemonic = "ElideModuleDocs",
            progress_message = "Documenting %{label}",
        )
        direct.append(tree)
    transitive = depset(direct, transitive = children)
    return [
        _DocsInfo(direct = depset(direct), transitive = transitive),
        OutputGroupInfo(elide_docs = depset(direct), elide_docs_transitive = transitive),
    ]

elide_docs_aspect = aspect(
    implementation = _aspect,
    attr_aspects = ["deps", "exports"],
    provides = [_DocsInfo],
    toolchains = [TOOLCHAIN_TYPE],
    doc = "Document workspace JavaInfo sources with the bundled Elide doclet, once per configured target.",
)

def _site(ctx):
    trees = depset(transitive = [dep[_DocsInfo].transitive if ctx.attr.transitive else dep[_DocsInfo].direct for dep in ctx.attr.targets])
    if not trees:
        fail("No eligible Java documentation sources")
    site = ctx.actions.declare_directory(ctx.label.name + ".site")
    api = ctx.actions.declare_file(ctx.label.name + ".api.json")
    args = ctx.actions.args()
    args.add("site")
    args.add(site.path)
    args.add(api)
    for tree in trees.to_list():
        args.add(str(tree.owner).removeprefix("@@"))
        args.add(tree.path)
    args.use_param_file("@%s")
    args.set_param_file_format("multiline")
    ctx.actions.run(
        executable = ctx.attr._driver[DefaultInfo].files_to_run,
        inputs = trees,
        outputs = [site, api],
        arguments = [args],
        mnemonic = "ElideDocsSite",
        progress_message = "Indexing %{label}",
    )
    return [
        DefaultInfo(files = depset([site, api])),
        OutputGroupInfo(elide_html = depset([site]), elide_api = depset([api])),
    ]

_DRIVER = attr.label(default = "//elide/private/reports:site", cfg = "exec", executable = True)

elide_docs_site = rule(
    implementation = _site,
    doc = "Build an offline Java documentation site and a sorted public signature snapshot with Elide 1.7.",
    attrs = {
        "targets": attr.label_list(aspects = [elide_docs_aspect], providers = [_DocsInfo], mandatory = True, allow_empty = False, doc = "Java library targets to document."),
        "transitive": attr.bool(default = True, doc = "Traverse deps and exports."),
        "_driver": _DRIVER,
    },
)

def _api_check(ctx):
    current = ctx.attr.site[OutputGroupInfo].elide_api
    sarif = ctx.actions.declare_file(ctx.label.name + ".sarif")
    junit = ctx.actions.declare_file(ctx.label.name + ".junit.xml")
    status = ctx.actions.declare_file(ctx.label.name + ".status")
    ctx.actions.run(
        executable = ctx.attr._driver[DefaultInfo].files_to_run,
        inputs = depset([ctx.file.baseline], transitive = [current]),
        arguments = ["check", current.to_list()[0].path, ctx.file.baseline.path, str(ctx.label).removeprefix("@@"), sarif.path, junit.path, status.path],
        outputs = [sarif, junit, status],
        mnemonic = "ElideApiCheck",
        progress_message = "Checking public signatures for %{label}",
    )
    return [
        DefaultInfo(files = depset([sarif])),
        OutputGroupInfo(elide_junit = depset([junit]), elide_sarif = depset([sarif]), status = depset([status])),
        ElideReportInfo(sarif = sarif, junit = junit, status = status),
    ]

elide_api_check = rule(
    implementation = _api_check,
    doc = "Report removed symbols and changed declared signatures as SARIF. Pair with elide_check_test to enforce.",
    attrs = {
        "baseline": attr.label(mandatory = True, allow_single_file = [".json"], doc = "Reviewed .api.json snapshot."),
        "site": attr.label(mandatory = True, doc = "An elide_docs_site target."),
        "_driver": _DRIVER,
    },
    provides = [ElideReportInfo],
)
