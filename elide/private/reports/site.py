# SPDX-License-Identifier: Apache-2.0
"""Index Elide doclet trees and compare public Java declarations."""

import hashlib
import json
import shutil
import sys
from html import escape
from pathlib import Path

from elide.private.reports.check import junit


def write(path, data):
    path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def signature(symbol):
    return "".join(t.get("ref", t["text"]) for t in symbol["signature"])


def site(out, api, modules):
    out.mkdir(parents=True, exist_ok=True)
    symbols = {}
    links = []
    index = []
    for label, src in sorted(modules):
        src = Path(src)
        model = json.loads((src / "api.json").read_text(encoding="utf-8"))
        if model["schema"] != "apidocs/1" or not (src / "index.html").is_file():
            raise ValueError(f"Expected Elide doclet output from {label}")
        folder = hashlib.sha256(label.encode()).hexdigest()[:20]
        shutil.copytree(src, out / folder)
        href = folder + "/index.html"
        links.append(f'<li><a href="{href}">{escape(label)}</a></li>')
        for package in model["packages"]:
            for typ in package["types"]:
                for symbol in [typ, *typ.get("members", [])]:
                    name = symbol["id"]
                    if name in symbols:
                        raise ValueError(f"Ambiguous public symbol {name}")
                    symbols[name] = signature(symbol)
                    index.append(dict(symbol=name, module=label, href=href))
    if not symbols:
        raise ValueError("No documented symbols")
    write(api, {"schema": "rules_elide/java-api/1", "symbols": symbols})
    index.sort(key=lambda item: item["symbol"])
    write(out / "search.json", index)
    rows = "".join(
        f'<li><a href="{item["href"]}">{escape(item["symbol"])}</a> · {escape(item["module"])}</li>'
        for item in index
    )
    (out / "index.html").write_text(
        f"""<!doctype html><html lang="en"><meta charset="utf-8">
<title>Java API</title><style>body{{max-width:70rem;margin:3em auto;font:16px/1.7 system-ui;padding:0 5%}}a{{color:#08685d}}li{{overflow-wrap:anywhere}}</style>
<h1>Java API</h1><h2>Modules</h2><ul>{"".join(links)}</ul>
<h2>Public symbols</h2><label>Filter <input type="search" id="filter"></label>
<ul id="symbols">{rows}</ul>
<script>document.querySelector('#filter').oninput=function(){{for(const row of document.querySelectorAll('#symbols li'))row.hidden=!row.textContent.toLowerCase().includes(this.value.toLowerCase())}}</script></html>
""",
        encoding="utf-8",
    )


def compare(current, baseline, label):
    for data in (current, baseline):
        if data["schema"] != "rules_elide/java-api/1" or not isinstance(
            data["symbols"], dict
        ):
            raise ValueError("Unsupported Java API snapshot")
    findings = []
    for name, old in sorted(baseline["symbols"].items()):
        new = current["symbols"].get(name)
        if old == new:
            continue
        findings.append(
            {
                "level": "error",
                "ruleId": "api.removed" if new is None else "api.changed",
                "message": {
                    "text": f"{name}: {old} → {new if new is not None else 'removed'}"
                },
            }
        )
    return {
        "version": "2.1.0",
        "runs": [
            {
                "tool": {"driver": {"name": "Elide API"}},
                "properties": {
                    "bazelTarget": label,
                    "elideLanguage": "java",
                    "elideCategories": "api",
                },
                "invocations": [{"executionSuccessful": True}],
                "results": findings,
            }
        ],
    }


def main(args):
    if len(args) == 1 and args[0].startswith("@"):
        args = Path(args[0][1:]).read_text(encoding="utf-8").splitlines()
    if args[0] == "site":
        site(Path(args[1]), Path(args[2]), zip(args[3::2], args[4::2]))
    else:
        _, current, baseline, label, output, xml, status = args
        report = compare(
            json.loads(Path(current).read_text(encoding="utf-8")),
            json.loads(Path(baseline).read_text(encoding="utf-8")),
            label,
        )
        write(Path(output), report)
        Path(xml).write_text(junit(report, "error"), encoding="utf-8")
        Path(status).write_text(
            "1\n" if report["runs"][0]["results"] else "0\n", encoding="ascii"
        )


if __name__ == "__main__":
    main(sys.argv[1:])
