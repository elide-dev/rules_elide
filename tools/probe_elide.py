# SPDX-License-Identifier: Apache-2.0
"""Probe a local Elide release before changing Bazel toolchain pins."""

import argparse
import json
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import quote


def require(condition, message):
    if not condition:
        raise SystemExit(message)


def portable_format_report(report, root, source):
    """Check whether the Java formatting result can be made workspace-relative."""
    for entry in report["runs"]:
        bases = entry.pop("originalUriBaseIds", {})
        if bases:
            require(set(bases) == {"%SRCROOT%"}, "Unexpected SARIF base IDs")
            require(
                bases["%SRCROOT%"]["uri"].rstrip("/") == root.resolve().as_uri(),
                "Unexpected SARIF source root",
            )
        for result in entry["results"]:
            locations = [item["physicalLocation"] for item in result["locations"]]
            changes = [
                change for fix in result["fixes"] for change in fix["artifactChanges"]
            ]
            require(locations and changes, "Missing finding or formatting fix")
            for node in locations + changes:
                artifact = node["artifactLocation"]
                require(
                    artifact.pop("uriBaseId", None) in (None, "%SRCROOT%")
                    and artifact["uri"] == quote(source),
                    "Unexpected source URI",
                )
    require(root.resolve().as_uri() not in json.dumps(report), "Leaked sandbox URI")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binary", type=Path)
    parser.add_argument("--require-doclet", action="store_true")
    parser.add_argument("--require-html", action="store_true")
    args = parser.parse_args()
    binary = args.binary.absolute()

    with TemporaryDirectory() as directory:
        root = Path(directory)

        def run(*argv, expected=0, cwd=root):
            result = subprocess.run(
                [binary, *argv], cwd=cwd, capture_output=True, text=True, timeout=120
            )
            if expected is not None and result.returncode != expected:
                raise SystemExit(
                    f"{argv} expected {expected}, got {result.returncode}\n"
                    f"{result.stdout}{result.stderr}"
                )
            return result

        print(run("--version").stdout.strip())
        source = root / "Example.java"
        clean = "public class Example {}\n"
        dirty = "public class Example{public int x;}\n"
        check = ("check", "--lang", "java", "--only", "fmt", "--fail-on", "warning")
        for code, content in enumerate((clean, dirty)):
            source.write_text(content)
            output = root / f"check-{code}.sarif"
            run(
                *check,
                "--format",
                "sarif",
                "-o",
                output.name,
                source.name,
                expected=code,
            )
            require(source.read_text() == content, "check modified the source")
            data = json.loads(output.read_text())
            require(data["version"] == "2.1.0" and data["runs"], "Invalid SARIF")
            findings = []
            for entry in data["runs"]:
                require(entry["invocations"], "Missing invocation")
                for invocation in entry["invocations"]:
                    require(invocation["executionSuccessful"] is True, "Engine failed")
                findings.extend(entry["results"])
            require(bool(findings) == bool(code), "Unexpected findings")
            if findings:
                location = findings[0]["locations"][0]["physicalLocation"]
                require(location["artifactLocation"]["uri"] == source.name, "Wrong URI")
                require(
                    findings[0]["ruleId"] and location["region"]["startLine"] == 1,
                    "Missing rule or wrong line",
                )
        run("check", "--only", "invalid", source.name, expected=2)
        print("PASS check SARIF, read-only sources and exits 0/1/2")

        reports_by_root = []
        relative = "src/with spaces/Example.java"
        for name in ("first", "second"):
            work = root / name
            path = work / relative
            path.parent.mkdir(parents=True)
            path.write_text(dirty)
            run(
                *check,
                "--format",
                "sarif",
                "-o",
                "report.sarif",
                relative,
                expected=1,
                cwd=work,
            )
            report = json.loads((work / "report.sarif").read_text())
            reports_by_root.append(portable_format_report(report, work, relative))
        require(reports_by_root[0] == reports_by_root[1], "SARIF varies by workspace")
        print("PASS relative SARIF locations and fixes across two workspaces")

        help_text = run("check", "--help").stdout
        if "--report-dir" in help_text or args.require_html:
            run(
                *check,
                "--report",
                "html",
                "--report-dir",
                "reports",
                source.name,
                expected=1,
            )
            reports = root / "reports"
            index = json.loads((reports / "reports.json").read_text())
            require(
                index["schemaVersion"] == 1
                and index["complete"] is True
                and index["outcome"] == "failed",
                "Unexpected check verdict",
            )
            pages = set()
            for item in index["reports"]:
                path = Path(item["path"])
                require(
                    not path.is_absolute()
                    and ".." not in path.parts
                    and (reports / path).is_file()
                    and reports.resolve() in (reports / path).resolve().parents,
                    f"Invalid report path {path}",
                )
                if item["format"] == "html":
                    require(
                        "<html" in (reports / path).read_text().lower(), "Invalid HTML"
                    )
                    pages.add(item["kind"])
            require({"unified", "check"} <= pages, "Missing check or unified page")
            print("PASS check HTML and reports.json on findings")
        else:
            print("SKIP check HTML (--report-dir absent from help)")

        source.write_text(
            "package demo;\n/** Example API. */\npublic class Example {}\n"
        )
        modern = "--doclet" in run("javadoc", "--help").stdout
        for mode in ("standard", "elide"):
            selector = (
                ("--doclet", mode)
                if modern
                else ("--theme", "default" if mode == "standard" else mode)
            )
            result = run(
                "javadoc",
                *selector,
                "--",
                "-d",
                mode,
                "-notimestamp",
                source.name,
                expected=None,
            )
            if (
                mode == "elide"
                and not args.require_doclet
                and result.returncode == 1
                and "Cannot find doclet class dev.elide.doclet.ElideDoclet"
                in result.stderr
            ):
                print("SKIP bundled Elide doclet (class missing)")
                continue
            require(
                result.returncode == 0 and (root / mode / "index.html").is_file(),
                f"Javadoc {mode} failed\n{result.stdout}{result.stderr}",
            )
            print(f"PASS Javadoc {mode}")


if __name__ == "__main__":
    main()
