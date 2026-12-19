# SPDX-License-Identifier: Apache-2.0
"""Render declared diagnostics, test results and line coverage as standalone HTML."""

import argparse
import json
import re
import xml.etree.ElementTree as ET
from html import escape
from pathlib import Path
from urllib.parse import unquote

HEADER = """<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Elide reports</title>
<style>
:root{color-scheme:light dark;--line:#8796ac55;--accent:#08776c;--bad:#bc3628}
@media(prefers-color-scheme:dark){:root{--accent:#72ddcd;--bad:#ff9f92}}
body{font:16px/1.55 system-ui,sans-serif;margin:3rem auto;padding:0 5%;max-width:72rem}
h1{letter-spacing:-.04em;font-size:2.5rem;margin:0}h2{margin:2rem 0 .5rem}
nav{display:flex;gap:1.3rem;flex-wrap:wrap}a{color:var(--accent)}
article{padding:1rem 0;border-top:1px solid var(--line);overflow:auto}
p{margin:.3rem 0}table{width:100%;border-collapse:collapse;font-size:.9rem;text-align:left}
th,td{border-bottom:1px solid var(--line);padding:.5rem;vertical-align:top;overflow-wrap:anywhere}
strong{color:var(--bad)}code{font-size:.88rem}td:last-child{white-space:pre-wrap}
</style></head><body><h1>Elide reports</h1>"""


def descriptor(tool, item, notification=False):
    ref = item.get("descriptor" if notification else "rule", {})
    component = ref.get("toolComponent", {})
    driver = tool["driver"]
    if component.get("index", -1) >= 0:
        driver = tool["extensions"][component["index"]]
    elif component.get("name"):
        driver = next(
            (t for t in tool.get("extensions", []) if t["name"] == component["name"]),
            driver,
        )
    descriptors = driver.get("notifications" if notification else "rules", [])
    index = ref.get("index", item.get("ruleIndex", -1))
    if index >= 0:
        return driver, descriptors[index]
    key = ref.get("id", item.get("ruleId"))
    return driver, next((d for d in descriptors if d["id"] == key), {})


def message_text(message, driver, rule):
    text = message.get("text")
    if text is None:
        key = message["id"]
        template = rule.get("messageStrings", {}).get(key) or driver.get(
            "globalMessageStrings", {}
        ).get(key)
        if not template:
            raise ValueError(f"Unknown SARIF message {key}")
        text = template["text"]
    args = message.get("arguments", [])

    def replace(match):
        if match[1] is None:
            return match[0][0]
        return args[int(match[1])]

    return re.sub(r"\{\{|\}\}|\{([0-9]+)\}", replace, text)


def diagnostics(path):
    report = json.loads(path.read_text(encoding="utf-8"))
    if report["version"] != "2.1.0" or not report["runs"]:
        raise ValueError(f"Expected SARIF 2.1.0 runs in {path}")
    rows = []
    errors = 0
    for run in report["runs"]:
        tool = run["tool"]["driver"]["name"]
        label = run.get("properties", {}).get("bazelTarget")
        if label:
            tool = f"{label} · {tool}"
        for invocation in run.get("invocations", []):
            if invocation.get("executionSuccessful") is False:
                errors += 1
                rows.append(("failed", tool, "", "Invocation failed"))
            for notice in invocation.get("toolExecutionNotifications", []):
                driver, rule = descriptor(run["tool"], notice, notification=True)
                level = notice.get(
                    "level",
                    rule.get("defaultConfiguration", {}).get("level", "warning"),
                )
                errors += level == "error"
                rows.append(
                    (level, tool, "", message_text(notice["message"], driver, rule))
                )
        for finding in run.get("results", []):
            driver, rule = descriptor(run["tool"], finding)
            level = finding.get(
                "level", rule.get("defaultConfiguration", {}).get("level", "warning")
            )
            state = finding.get("baselineState")
            errors += level == "error" and state != "unchanged"
            if state:
                level = f"{level} ({state})"
            locations = []
            for loc in finding.get("locations", []):
                physical = loc.get("physicalLocation", {})
                uri = unquote(physical.get("artifactLocation", {}).get("uri", ""))
                line = physical.get("region", {}).get("startLine")
                locations.append(f"{uri}:{line}" if line else uri)
            rows.append(
                (
                    level,
                    tool + " " + finding.get("ruleId", rule.get("id", "")),
                    ", ".join(locations),
                    message_text(finding["message"], driver, rule),
                )
            )
    return (
        f"{len(rows)} entries · {errors} errors or failed invocations",
        ("Level", "Tool / rule", "Source", "Message"),
        rows,
    )


def tests(path):
    root = ET.parse(path).getroot()
    if root.tag not in ("testsuite", "testsuites"):
        raise ValueError(f"Expected JUnit XML in {path}")
    rows = []
    failed = skipped = 0
    for case in root.iter("testcase"):
        state, detail = "passed", ""
        for kind in ("error", "failure", "skipped"):
            node = case.find(kind)
            if node is not None:
                state = kind
                detail = node.get("message") or node.text or ""
                skipped += kind == "skipped"
                failed += kind != "skipped"
                break
        rows.append((state, case.get("classname", ""), case.attrib["name"], detail))
    return (
        f"{len(rows)} tests · {failed} failed · {skipped} skipped",
        ("Result", "Class", "Test", "Details"),
        rows,
    )


def coverage(path):
    sources = {}
    current = None
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("SF:"):
            current = sources.setdefault(line[3:], {})
        elif line.startswith("DA:"):
            if current is None:
                raise ValueError(f"Line without source in {path}")
            number, hits = map(int, line[3:].split(",")[:2])
            current[number] = current.get(number, 0) + hits
        elif line == "end_of_record":
            current = None
    if not sources:
        raise ValueError(f"Expected LCOV source records in {path}")
    rows = []
    total = covered = 0
    for source, lines in sorted(sources.items()):
        missing = sorted(n for n, count in lines.items() if count <= 0)
        found = len(lines) - len(missing)
        total += len(lines)
        covered += found
        percent = f"{found / len(lines):.1%}" if lines else "—"
        rows.append(
            (percent, source, f"{found} / {len(lines)}", ", ".join(map(str, missing)))
        )
    return (
        f"{covered} of {total} lines covered",
        ("Coverage", "Source", "Covered", "Uncovered lines"),
        rows,
    )


SECTIONS = {
    "check": diagnostics,
    "build": diagnostics,
    "tests": tests,
    "coverage": coverage,
}


def table(headers, rows):
    parts = []
    parts.append(
        "<table><thead><tr>"
        + "".join(f"<th>{escape(h)}</th>" for h in headers)
        + "</tr></thead><tbody>"
    )
    for row in rows:
        cells = [escape(value) for value in row]
        if cells[0] in ("error", "failed", "failure"):
            cells[0] = f"<strong>{cells[0]}</strong>"
        parts.append("<tr>" + "".join(f"<td>{cell}</td>" for cell in cells) + "</tr>")
    parts.append("</tbody></table>")
    return "".join(parts)


def render(inputs):
    parts = [HEADER, "<nav>"]
    for kind in inputs:
        parts.append(f'<a href="#{kind}">{kind.title()}</a>')
    parts.append("</nav>")
    for kind, paths in inputs.items():
        parts.append(f'<section id="{kind}"><h2>{kind.title()}</h2>')
        for path in paths:
            summary, headers, rows = SECTIONS[kind](path)
            parts.append(
                f"<article><code>{escape(path.name)}</code><p>{escape(summary)}</p>"
            )
            parts.append(table(headers, rows))
            parts.append("</article>")
        parts.append("</section>")
    return "\n".join(parts) + "\n</body></html>\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    for kind in SECTIONS:
        parser.add_argument("--" + kind, action="append", type=Path)
    args = parser.parse_args()
    selected = {k: getattr(args, k) for k in SECTIONS if getattr(args, k)}
    args.output.write_text(render(selected), encoding="utf-8")
