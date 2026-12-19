# SPDX-License-Identifier: Apache-2.0
"""Summarize Bazel JSON build events after the invocation has finished."""

import argparse
import hashlib
import json
import xml.etree.ElementTree as ET
from html import escape
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit

from elide.private.reports import render


def select(obj, *keys):
    return {key: obj[key] for key in keys if key in obj}


def owner(key):
    return dict(
        select(key, "label", "aspect", "run", "shard", "attempt"),
        configuration=key.get("configuration", {}).get("id", ""),
    )


def metrics(summary):
    result = {}
    result["counts"] = select(
        summary,
        "actionsCreated",
        "actionsExecuted",
        "actionsCreatedNotIncludingAspects",
    )
    cache = summary.get("actionCacheStatistics", {})
    result["actionCache"] = select(cache, "hits", "misses", "sizeInBytes")
    result["misses"] = [
        select(m, "reason", "count")
        for m in cache.get("missDetails", [])
        if m.get("count")
    ]
    result["runners"] = [
        select(r, "name", "count", "execKind") for r in summary.get("runnerCount", [])
    ]
    result["mnemonics"] = [
        select(
            a, "mnemonic", "actionsExecuted", "actionsCreated", "systemTime", "userTime"
        )
        for a in summary.get("actionData", [])
    ]
    return result


def collect(lines):
    """Keep only selected event fields. Resolve named sets after their consumers."""
    result = {
        "invocation": {"exit": "INCOMPLETE"},
        "targets": [],
        "actions": [],
        "tests": [],
        "attempts": [],
        "aborted": [],
        "artifacts": [],
    }
    sets = {}
    groups = []
    for line in lines:
        if not line.strip():
            continue
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            result["invocation"]["malformedEvents"] = (
                result["invocation"].get("malformedEvents", 0) + 1
            )
            continue
        key = event["id"]
        if "started" in event:
            result["invocation"].update(
                select(
                    event["started"], "uuid", "command", "buildToolVersion", "startTime"
                )
            )
        elif "finished" in event:
            code = event["finished"].get("exitCode", {})
            result["invocation"].update(
                exit=code.get("name", "UNKNOWN"), code=code.get("code", 0)
            )
        elif "buildMetrics" in event:
            result.update(metrics(event["buildMetrics"].get("actionSummary", {})))
        elif "aborted" in event:
            kind, detail = next(iter(key.items()))
            result["aborted"].append(
                dict(
                    owner(detail),
                    event=kind,
                    reason=event["aborted"].get("reason", "UNKNOWN"),
                )
            )
        elif "namedSetOfFiles" in event:
            data = event["namedSetOfFiles"]
            if "namedSet" in key:
                sets[key["namedSet"]["id"]] = data
            elif "coverageActionsFinished" in key:
                groups.append(({}, "coverage", data))
        elif "completed" in event:
            data = event["completed"]
            target = owner(key["targetCompleted"])
            result["targets"].append(
                dict(
                    target,
                    success=data.get("success", False),
                    groups=[g["name"] for g in data.get("outputGroup", [])],
                )
            )
            for group in data.get("outputGroup", []):
                groups.append((target, group["name"], group))
            for field in ("importantOutput", "directoryOutput"):
                if field in data:
                    groups.append((target, field, {"files": data[field]}))
        elif "action" in event:
            data = event["action"]
            action = key["actionCompleted"]
            result["actions"].append(
                dict(
                    owner(action),
                    mnemonic=data.get("type", ""),
                    success=data.get("success", False),
                    output=action.get("primaryOutput", ""),
                )
            )
        elif "testSummary" in event:
            data = event["testSummary"]
            result["tests"].append(
                dict(
                    owner(key["testSummary"]),
                    **select(
                        data,
                        "overallStatus",
                        "totalRunCount",
                        "totalNumCached",
                        "runCount",
                        "shardCount",
                        "attemptCount",
                    ),
                )
            )
        elif "testResult" in event:
            data = event["testResult"]
            attempt = owner(key["testResult"])
            result["attempts"].append(
                dict(
                    attempt,
                    status=data.get("status", "NO_STATUS"),
                    cachedLocally=data.get("cachedLocally", False),
                    cachedRemotely=data.get("executionInfo", {}).get(
                        "cachedRemotely", False
                    ),
                )
            )
            groups.append(
                (attempt, "test", {"files": data.get("testActionOutput", [])})
            )
    files = []
    for target, group, data in groups:
        pending = [data]
        seen = set()
        while pending:
            node = pending.pop()
            if node.get("incomplete"):
                result.setdefault("incompleteGroups", []).append(
                    dict(target, group=group)
                )
            for ref in node.get("fileSets", []):
                name = ref["id"]
                if name not in seen:
                    seen.add(name)
                    pending.append(sets.get(name, {"incomplete": True}))
            for f in node.get("files", []) + node.get("inlineFiles", []):
                item = dict(
                    target, group=group, **select(f, "name", "digest", "length")
                )
                result["artifacts"].append(item)
                files.append((item, f.get("uri", "")))
    return result, files


def details(files, root):
    """Only open explicitly trusted local outputs. Never dereference remote URIs."""
    sections = {}
    visited = {}
    for item, uri in files:
        item["source"] = (
            "local" if uri.startswith("file:") else "remote" if uri else "unavailable"
        )
        name = item.get("name", "")
        if name.endswith(".sarif"):
            kind = (
                "build"
                if "build" in item["group"] or name.endswith("build.sarif")
                else "check"
            )
        elif name.endswith("test.xml") or (
            item["group"] != "test" and name.endswith(".xml")
        ):
            kind = "tests"
        elif name.endswith((".lcov", ".info", "coverage.dat")):
            kind = "coverage"
        else:
            continue
        item["kind"] = kind
        if root is None or item["source"] != "local":
            continue
        item["detail"] = "unavailable"
        try:
            parsed = urlsplit(uri)
            if parsed.netloc or not parsed.path.startswith("/"):
                continue
            path = Path(unquote(parsed.path)).resolve()
            if root not in path.parents or not path.is_file():
                continue
            digest = item.get("digest", "")
            if (
                len(digest) == 64
                and hashlib.sha256(path.read_bytes()).hexdigest() != digest
            ):
                item["detail"] = "digest mismatch"
                continue
            if path not in visited:
                visited[path] = render.SECTIONS[kind](path)
                sections.setdefault(kind, []).append((name, visited[path]))
            item["detail"] = "included"
        except (
            OSError,
            RuntimeError,
            ET.ParseError,
            ValueError,
            KeyError,
            TypeError,
            AttributeError,
        ):
            item["detail"] = "invalid"
    return sections


def page(result, sections, results_url=None):
    parts = [render.HEADER]
    invocation = result["invocation"]
    if results_url and invocation.get("uuid"):
        parsed = urlsplit(results_url)
        if (
            parsed.scheme not in ("https", "http")
            or not parsed.hostname
            or parsed.username
            or parsed.query
            or parsed.fragment
        ):
            raise ValueError(
                "Expected HTTP(S) results prefix without credentials, query or fragment"
            )
        link = results_url.rstrip("/") + "/" + quote(invocation["uuid"], safe="")
        parts.append(f'<a href="{escape(link)}">Open invocation</a>')
    for key, data in result.items():
        rows = [data] if isinstance(data, dict) else data
        if not data:
            continue
        columns = list(dict.fromkeys(k for row in rows for k in row))
        parts.append(f"<h2>{escape(key[0].upper() + key[1:])}</h2>")
        parts.append(
            render.table(
                columns, [[str(row.get(c, "")) for c in columns] for row in rows]
            )
        )
    for kind, reports in sections.items():
        parts.append(f"<h2>{kind.title()}</h2>")
        for name, (summary, columns, rows) in reports:
            parts.append(f"<h3>{escape(name)}</h3><p>{escape(summary)}</p>")
            parts.append(render.table(columns, rows))
    return "\n".join(parts) + "</body></html>\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--events", type=Path, required=True)
    parser.add_argument("--artifact-root", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--json", type=Path)
    parser.add_argument("--bes-results-url")
    args = parser.parse_args()
    with args.events.open(encoding="utf-8") as stream:
        result, files = collect(stream)
    sections = details(
        files, args.artifact_root.resolve() if args.artifact_root else None
    )
    args.output.write_text(
        page(result, sections, args.bes_results_url), encoding="utf-8"
    )
    if args.json:
        args.json.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
