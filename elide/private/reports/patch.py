# SPDX-License-Identifier: Apache-2.0
"""Convert Elide formatter SARIF byte edits to a reviewable unified patch."""

import argparse
import difflib
import json
from io import StringIO
from pathlib import Path
from urllib.parse import unquote


def patch(sources, reports):
    edits = {}
    for report in reports:
        for run in report["runs"]:
            for finding in run["results"]:
                fixes = finding.get("fixes", [])
                if len(fixes) != 1:
                    raise ValueError("Expected one unambiguous formatter fix")
                for change in fixes[0]["artifactChanges"]:
                    name = unquote(change["artifactLocation"]["uri"])
                    if name not in sources or any(ch in name for ch in "\n\r\t"):
                        raise ValueError(f"Unexpected formatter input {name!r}")
                    for edit in change["replacements"]:
                        region = edit["deletedRegion"]
                        start = region["byteOffset"]
                        stop = start + region["byteLength"]
                        text = (
                            edit.get("insertedContent", {})
                            .get("text", "")
                            .encode("utf-8")
                        )
                        edits.setdefault(name, set()).add((start, stop, text))
    lines = []
    for name in sorted(edits):
        original = sources[name].read_bytes()
        result = original
        limit = len(original)
        for start, stop, text in sorted(edits[name], reverse=True):
            if not 0 <= start <= stop <= limit:
                raise ValueError("Invalid or overlapping formatter changes")
            result = result[:start] + text + result[stop:]
            limit = start
        for line in difflib.unified_diff(
            StringIO(original.decode(), newline="\n").readlines(),
            StringIO(result.decode(), newline="\n").readlines(),
            "a/" + name,
            "b/" + name,
        ):
            lines.append(line)
            if not line.endswith("\n"):
                lines.append("\n\\ No newline at end of file\n")
    return "".join(lines)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", nargs=2, action="append", required=True)
    parser.add_argument("--report", action="append", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.write_bytes(
        patch(
            {k: Path(v) for k, v in args.source},
            [json.loads(f.read_text(encoding="utf-8")) for f in args.report],
        ).encode("utf-8")
    )
