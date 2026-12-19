# SPDX-License-Identifier: Apache-2.0
"""Execute Elide web tools in an isolated project with explicit dependencies."""

import json
import os
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from tempfile import TemporaryDirectory


def stage(root, files):
    # Bazel's sandbox and runfiles also use symlinks. Only reconstruct
    # aliases whose package store target is itself a declared input.
    stores = {}
    for name, path in files.items():
        if ".aspect_rules_js" in Path(name).parts and Path(path).is_dir():
            actual = Path(path).resolve(strict=True)
            if actual.as_posix().endswith("/" + name):
                stores[actual] = name
    for name, path in files.items():
        if Path(name).is_absolute() or ".." in Path(name).parts:
            raise ValueError(f"Invalid workspace path {name}")
        dest = root / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        if Path(path).is_dir():
            target = stores.get(Path(path).resolve(strict=True))
            if target and target != name:
                dest.symlink_to(
                    os.path.relpath(root / target, dest.parent),
                    target_is_directory=True,
                )
            else:
                shutil.copytree(path, dest)
        else:
            shutil.copyfile(path, dest)


def test_results(work, root, coverage, exit_code):
    suites = ET.Element("testsuites")
    for path in sorted((work / "reports").rglob("*.xml")):
        suite = ET.parse(path).getroot()
        suites.extend(
            [suite] if suite.tag == "testsuite" else suite.findall("testsuite")
        )
    if not exit_code and not suites.findall(".//testcase"):
        raise ValueError("Elide did not report any test cases")
    if len(suites) and os.environ.get("XML_OUTPUT_FILE"):
        ET.ElementTree(suites).write(
            os.environ["XML_OUTPUT_FILE"], encoding="utf-8", xml_declaration=True
        )
    if coverage:
        report = root / ".dev/reports/coverage/js/lcov.info"
        if exit_code and not report.exists():
            return
        lines = []
        for line in report.read_text(encoding="utf-8").splitlines():
            if line.startswith("SF:"):
                source = (root / line[3:]).resolve().relative_to(root)
                line = "SF:" + source.as_posix()
            lines.append(line)
        dest = Path(os.environ["COVERAGE_OUTPUT_FILE"])
        dest.write_text("\n".join(lines) + "\n", encoding="utf-8")
        if os.environ.get("TEST_UNDECLARED_OUTPUTS_DIR"):
            shutil.copyfile(
                dest, Path(os.environ["TEST_UNDECLARED_OUTPUTS_DIR"]) / "lcov.info"
            )


def main():
    binary = Path(sys.argv[1]).absolute()
    plan = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
    mode = plan["mode"]
    with TemporaryDirectory() as tmp:
        work = Path(tmp).resolve()
        root = work / "project"
        root.mkdir()
        stage(root, plan["files"])
        env = dict(os.environ) if mode != "bundle" else {}
        env.update(HOME=tmp, TMPDIR=tmp, ELIDE_BAZEL="1", TZ="UTC", LANG="C.UTF-8")
        command = [binary, "--no-env", "--no-properties"]
        coverage = bool(os.environ.get("COVERAGE_OUTPUT_FILE"))
        if mode == "bundle":
            command.extend(
                ["bundle", "--outdir=dist", *plan["options"], *plan["entries"]]
            )
        elif mode == "test":
            command.extend(
                [
                    "test",
                    "--reporter=junit",
                    "--reporter-outfile=" + str(work / "reports"),
                ]
            )
            if coverage:
                command.append("--coverage")
            if os.environ.get("TESTBRIDGE_TEST_ONLY"):
                command.extend(["-t", os.environ["TESTBRIDGE_TEST_ONLY"]])
            command.extend(plan["entries"] + sys.argv[3:])
        else:
            command.extend(plan["entries"] + sys.argv[3:])
        result = subprocess.run(command, cwd=root, env=env)
        if mode == "test":
            test_results(work, root, coverage, result.returncode)
        if mode == "bundle" and result.returncode == 0:
            if "--types" in plan["options"] and not any(
                (root / "dist").rglob("*.d.ts")
            ):
                raise ValueError("Elide omitted the requested TypeScript declarations")
            shutil.copytree(root / "dist", sys.argv[3], dirs_exist_ok=True)
        return result.returncode


if __name__ == "__main__":
    sys.exit(main())
