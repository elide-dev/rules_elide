# SPDX-License-Identifier: Apache-2.0
"""Run an isolated check and separate its findings from execution failures."""

import argparse
import hashlib
from collections import Counter
import json
import os
import re
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import quote, unquote

ENGINES = {
    "java": ("google-java-format", "javac"),
    "kotlin": ("ktfmt", "kotlinc"),
    "javascript": ("oxfmt", "oxlint"),
    "typescript": ("oxfmt", "oxlint"),
}


def fingerprint(run, item, root, source_lines):
    """Match equal findings across source line shifts, retaining multiplicity."""
    parts = [
        run.get("properties", {}).get("bazelTarget"),
        run["tool"]["driver"]["name"],
        item.get("ruleId"),
        item.get("level", "warning"),
        item["message"]["text"],
    ]
    for location in item.get("locations", []):
        physical = location.get("physicalLocation", {})
        uri = physical.get("artifactLocation", {}).get("uri", "")
        line = physical.get("region", {}).get("startLine")
        parts.append(uri)
        if root and uri and line:
            if uri not in source_lines:
                source_lines[uri] = (
                    (root / unquote(uri)).read_text(encoding="utf-8").splitlines()
                )
            lines = source_lines[uri]
            parts.append(lines[line - 1].strip() if 0 < line <= len(lines) else line)
    return hashlib.sha256(json.dumps(parts, ensure_ascii=True).encode()).hexdigest()


def fails(item, threshold):
    if item.get("baselineState") == "unchanged":
        return False
    level = item.get("level", "warning")
    return level == "error" or (threshold == "warning" and level == "warning")


def junit(report, threshold):
    """Keep each target and analyzer visible in Bazel test consumers."""
    suite = ET.Element(
        "testsuite", name="Elide", tests=str(len(report["runs"])), errors="0"
    )
    failures = 0
    for run in report["runs"]:
        props = run["properties"]
        name = " · ".join(
            [
                run["tool"]["driver"]["name"],
                props["elideLanguage"],
                props["elideCategories"],
            ]
        )
        case = ET.SubElement(
            suite, "testcase", classname=props["bazelTarget"], name=name
        )
        messages = []
        for item in run["results"]:
            if not fails(item, threshold):
                continue
            locations = item.get("locations") or [{}]
            loc = locations[0].get("physicalLocation", {})
            path = unquote(loc.get("artifactLocation", {}).get("uri", ""))
            line = loc.get("region", {}).get("startLine")
            where = f"{path}:{line}" if line else path
            messages.append(
                f"{where} {item.get('ruleId', '')}: {item['message']['text']}".strip()
            )
        if messages:
            failures += 1
            ET.SubElement(case, "failure", message=messages[0]).text = "\n".join(
                messages
            )
    suite.set("failures", str(failures))
    text = ET.tostring(suite, encoding="unicode")
    return re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\ufffe\uffff]", "�", text) + "\n"


def normalize(report, root, files, expected, code, threshold):
    """Validate runs and remove only the known workspace base from all locations."""
    if report["version"] != "2.1.0" or not report["runs"]:
        raise ValueError("Expected SARIF 2.1.0 with at least one run")
    source_lines = {}
    engines = set()
    failed = False
    for run in report["runs"]:
        engines.add(run["tool"]["driver"]["name"])
        if not run["invocations"] or any(
            i.get("executionSuccessful") is not True for i in run["invocations"]
        ):
            raise ValueError("Check engine did not complete")
        bases = run.pop("originalUriBaseIds", {})
        if bases and (
            set(bases) != {"%SRCROOT%"}
            or bases["%SRCROOT%"]["uri"].rstrip("/") != root.as_uri()
        ):
            raise ValueError("Unexpected source root")
        # SARIF fixes, related locations and primary findings all use artifactLocation.
        pending = [run]
        while pending:
            item = pending.pop()
            if isinstance(item, list):
                pending.extend(item)
            elif isinstance(item, dict):
                if "artifactLocation" in item:
                    artifact = item["artifactLocation"]
                    if (
                        artifact.pop("uriBaseId", None) not in (None, "%SRCROOT%")
                        or unquote(artifact["uri"]) not in files
                    ):
                        raise ValueError(f"Undeclared diagnostic path {artifact}")
                pending.extend(item.values())
        for result in run["results"]:
            if "message" in result:
                result.setdefault("partialFingerprints", {})["elide/v1"] = fingerprint(
                    run, result, root, source_lines
                )
            failed |= fails(result, threshold)
    if expected - engines:
        raise ValueError(f"Missing check engines {sorted(expected - engines)}")
    if code != int(failed):
        raise ValueError("Check exit status disagrees with reported findings")
    text = json.dumps(report, sort_keys=True, indent=2) + "\n"
    if root.as_uri() in text or str(root) in text:
        raise ValueError("Report contains an absolute sandbox path")
    return text


def jvm_report(text, lang):
    """Convert the JSON-lines interchange of jvmcheck to a type-check run."""
    results = []
    for line in text.splitlines():
        item = json.loads(line)
        start = item["start"]
        region = {"startLine": start["line"], "startColumn": start["column"]}
        if "end" in item:
            region.update(endLine=item["end"]["line"], endColumn=item["end"]["column"])
        results.append(
            {
                "ruleId": item["rule"],
                "level": item["severity"],
                "message": {"text": item["message"]},
                "locations": [
                    {
                        "physicalLocation": {
                            "artifactLocation": {"uri": quote(item["path"])},
                            "region": region,
                        }
                    }
                ],
                "properties": {
                    "lang": lang,
                    "category": "type",
                    "help": item.get("help", ""),
                },
            }
        )
    return {
        "version": "2.1.0",
        "runs": [
            {
                "tool": {"driver": {"name": ENGINES[lang][1]}},
                "invocations": [{"executionSuccessful": True}],
                "results": results,
            }
        ],
    }


_KEY = "elide/v1"


def merge(paths, threshold, baseline=None):
    prior = Counter()
    if baseline:
        old = json.loads(baseline.read_text(encoding="utf-8"))
        if old["version"] != "2.1.0" or not old["runs"]:
            raise ValueError("Expected a non-empty Elide SARIF baseline")
        for previous in old["runs"]:
            prior.update(
                item["partialFingerprints"][_KEY] for item in previous["results"]
            )
    runs = []
    failed = False
    for path in sorted(paths):
        report = json.loads(path.read_text(encoding="utf-8"))
        if report["version"] != "2.1.0" or not report["runs"]:
            raise ValueError(f"Invalid check report {path}")
        for run in report["runs"]:
            for item in run["results"]:
                if baseline:
                    key = item["partialFingerprints"][_KEY]
                    item["baselineState"] = "unchanged" if prior[key] else "new"
                    if prior[key]:
                        prior[key] -= 1
                failed |= fails(item, threshold)
            runs.append(run)
    return {"version": "2.1.0", "runs": runs}, int(failed)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--junit", type=Path)
    parser.add_argument("--baseline", type=Path)
    parser.add_argument("--merge", action="append", type=Path)
    parser.add_argument("--jar", action="append", type=Path, default=[])
    parser.add_argument("--label")
    parser.add_argument("--jvm", action="store_true")
    parser.add_argument("--binary", type=Path)
    parser.add_argument("--sarif", type=Path, required=True)
    parser.add_argument("--status", type=Path, required=True)
    parser.add_argument("--lang")
    parser.add_argument("--only")
    parser.add_argument("--fail-on", required=True)
    parser.add_argument("--src", nargs=2, action="append")
    parser.add_argument("--data", nargs=2, action="append", default=[])
    argv = sys.argv[1:]
    if len(argv) == 1 and argv[0].startswith("@"):
        argv = Path(argv[0][1:]).read_text(encoding="utf-8").splitlines()
    args = parser.parse_args(argv)
    if args.merge:
        report, code = merge(args.merge, args.fail_on, args.baseline)
        args.sarif.write_text(
            json.dumps(report, sort_keys=True, indent=2) + "\n", encoding="utf-8"
        )
        if args.junit:
            args.junit.write_text(junit(report, args.fail_on), encoding="utf-8")
        args.status.write_text(f"{code}\n", encoding="ascii")
        return
    expected = {
        ENGINES[lang][0 if category == "fmt" else 1]
        for lang in args.lang.split(",")
        for category in args.only.split(",")
    }
    with TemporaryDirectory() as tmp:
        work = Path(tmp).resolve()
        root = work / "project"
        root.mkdir()
        files = set()
        for path, name in args.src + args.data:
            if name in files or Path(name).is_absolute() or ".." in Path(name).parts:
                raise ValueError(f"Invalid or duplicate project path {name}")
            files.add(name)
            dest = root / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(path, dest)
        output = work / "check.sarif"
        command = [
            args.binary.absolute(),
            "--no-env",
            "--no-properties",
            "check",
            "--lang",
            args.lang,
            "--only",
            args.only,
            "--fail-on",
            args.fail_on,
            "--format",
            "sarif",
            "-o",
            output,
            "--",
        ] + [name for _, name in args.src]
        if args.jvm:
            command = [
                args.binary.absolute(),
                "--no-env",
                "--no-properties",
                "jvmcheck",
                "--",
                "--no-project",
                "--only=types",
                "--lang=" + args.lang,
                "-o",
                output,
            ]
            if args.jar:
                command.extend(
                    [
                        "--class-path",
                        os.pathsep.join(str(j.absolute()) for j in args.jar),
                    ]
                )
            command.extend(["--"] + [name for _, name in args.src])
        result = subprocess.run(
            command,
            cwd=root,
            env={
                "ELIDE_BAZEL": "1",
                "HOME": tmp,
                "TMPDIR": tmp,
                "PATH": "",
                "LANG": "C.UTF-8",
            },
        )
        if result.returncode not in (0, 1):
            raise SystemExit(f"Elide check failed with exit {result.returncode}")
        raw = output.read_text(encoding="utf-8")
        report = jvm_report(raw, args.lang) if args.jvm else json.loads(raw)
        for run in report["runs"]:
            run.setdefault("properties", {}).update(
                bazelTarget=args.label,
                elideCategories=args.only,
                elideLanguage=args.lang,
            )
        args.sarif.write_text(
            normalize(report, root, files, expected, result.returncode, args.fail_on),
            encoding="utf-8",
        )
        if args.junit:
            args.junit.write_text(junit(report, args.fail_on), encoding="utf-8")
        args.status.write_text(f"{result.returncode}\n", encoding="ascii")


if __name__ == "__main__":
    main()
