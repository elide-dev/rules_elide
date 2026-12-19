# SPDX-License-Identifier: Apache-2.0
"""Run an isolated check and separate its findings from execution failures."""

import argparse
import json
import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import unquote

ENGINES = {
    "java": ("google-java-format", "javac"),
    "kotlin": ("ktfmt", "kotlinc"),
    "javascript": ("oxfmt", "oxlint"),
    "typescript": ("oxfmt", "oxlint"),
}


def normalize(report, root, files, expected, code, threshold):
    """Validate runs and remove only the known workspace base from all locations."""
    if report["version"] != "2.1.0" or not report["runs"]:
        raise ValueError("Expected SARIF 2.1.0 with at least one run")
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
            level = result.get("level", "warning")
            failed |= level == "error" or (
                threshold == "warning" and level == "warning"
            )
    if expected - engines:
        raise ValueError(f"Missing check engines {sorted(expected - engines)}")
    if code != int(failed):
        raise ValueError("Check exit status disagrees with reported findings")
    text = json.dumps(report, sort_keys=True, indent=2) + "\n"
    if root.as_uri() in text or str(root) in text:
        raise ValueError("Report contains an absolute sandbox path")
    return text


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--sarif", type=Path, required=True)
    parser.add_argument("--status", type=Path, required=True)
    parser.add_argument("--lang", required=True)
    parser.add_argument("--only", required=True)
    parser.add_argument("--fail-on", required=True)
    parser.add_argument("--src", nargs=2, action="append", required=True)
    parser.add_argument("--data", nargs=2, action="append", default=[])
    args = parser.parse_args()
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
        report = json.loads(output.read_text(encoding="utf-8"))
        args.sarif.write_text(
            normalize(report, root, files, expected, result.returncode, args.fail_on),
            encoding="utf-8",
        )
        args.status.write_text(f"{result.returncode}\n", encoding="ascii")


if __name__ == "__main__":
    main()
