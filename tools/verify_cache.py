#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Qualify Elide action reuse across two independent Bazel output bases."""

import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory

FIXTURE = Path(__file__).resolve().parents[1] / "e2e/rbe"
EXPECTED = {
    "ElideJavac",
    "ElideNormalizeJar",
    "ElideLint",
    "ElideTypeCheck",
    "ElideFormatCheck",
    "ElideMergeSarif",
    "ElideHtmlReport",
    "ElideJavadoc",
    "ElideJar",
    "ElideBundle",
    "ElideCcObject",
}


def executions(path):
    # Bazel writes consecutive pretty-printed JSON objects. Do not print or
    # upload raw execution logs (they include environments and command lines).
    stream = path.read_text(encoding="utf-8")
    decoder = json.JSONDecoder()
    cursor = 0
    while cursor < len(stream):
        if stream[cursor].isspace():
            cursor += 1
            continue
        action, cursor = decoder.raw_decode(stream, cursor)
        if action["mnemonic"].startswith("Elide"):
            yield action


def build(root, workspace, remote, index):
    base = root / f"base-{index}"
    log = root / f"actions-{index}.json"
    options = (
        ["--config=remote", "--noremote_cache_async"]
        if remote
        else [f"--disk_cache={root}/cache", "--@rules_elide//elide:use_workers=false"]
    )
    subprocess.run(
        [
            "bazel",
            "--batch",
            f"--output_base={base}",
            "build",
            ":object",
            ":analysis",
            ":quality",
            ":api",
            ":web",
            ":lib",
            "--config=cache-audit",
            *options,
            f"--execution_log_json_file={log}",
        ],
        cwd=workspace,
        check=True,
    )
    actions = list(executions(log))
    seen = {a["mnemonic"] for a in actions}
    if EXPECTED - seen:
        raise AssertionError(f"Missing action evidence: {sorted(EXPECTED - seen)}")
    for a in actions:
        name = a["mnemonic"]
        runner = a["runner"]
        print(index, name, a["targetLabel"], runner)
        if not a["cacheable"] or not a["remoteCacheable"]:
            raise AssertionError(f"{name} is not cacheable")
        if not remote and index == 1 and a["cacheHit"]:
            raise AssertionError(f"Expected cold execution of {name}")
        if index == 2 and (
            not a["cacheHit"] or ("remote" if remote else "disk") not in runner.lower()
        ):
            raise AssertionError(f"{name} was not restored from the selected cache")
    out = workspace / "bazel-bin"
    hashes = {}
    for pattern in (
        "object.o",
        "analysis.sarif",
        "quality.html",
        "api-javadoc.jar",
        "api_html/**/*",
        "web.dist/**/*",
        "*lib.jar",
    ):
        files = [p for p in out.glob(pattern) if p.is_file()]
        if not files:
            raise AssertionError(f"Missing output: {pattern}")
        for file in files:
            hashes[str(file.relative_to(out))] = hashlib.sha256(
                file.read_bytes()
            ).hexdigest()
    subprocess.run(
        ["bazel", "--batch", f"--output_base={base}", "clean", "--expunge"],
        cwd=workspace,
        check=True,
    )
    return hashes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument(
        "--cold",
        action="store_true",
        help="Rebuild locally with a second empty cache and compare output digests.",
    )
    modes.add_argument(
        "--remote",
        action="store_true",
        help="Use the configured BuildBuddy executor and cache.",
    )
    args = parser.parse_args()
    with TemporaryDirectory() as tmp:
        root = Path(tmp).resolve()
        workspace = root / "rbe"
        workspace.mkdir()
        for name in (".bazelrc", ".bazeliskrc", ".bazelversion", "BUILD.bazel", "MODULE.bazel"):
            shutil.copyfile(FIXTURE / name, workspace / name)
        for name in ("sample", "tools"):
            shutil.copytree(FIXTURE / name, workspace / name)
        if args.remote and (FIXTURE / "user.bazelrc").exists():
            (workspace / "user.bazelrc").symlink_to(FIXTURE / "user.bazelrc")
        module = workspace / "MODULE.bazel"
        module.write_text(
            module.read_text().replace('"../.."', json.dumps(str(FIXTURE.parents[1])))
        )
        first = build(root, workspace, args.remote, 1)
        if args.cold:
            other = root / "cold"
            other.mkdir()
            second = build(other, workspace, False, 1)
        else:
            second = build(root, workspace, args.remote, 2)
        if first != second:
            changed = sorted(
                k for k in first.keys() | second.keys() if first.get(k) != second.get(k)
            )
            raise AssertionError(f"Output names or contents differ: {changed}")
        print(f"Verified {len(first)} artifacts from independent Bazel output bases.")


if __name__ == "__main__":
    main()
