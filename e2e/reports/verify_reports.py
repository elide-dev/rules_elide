# SPDX-License-Identifier: Apache-2.0
"""Check actual artifacts from the rc.2 integration workspace."""

import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from zipfile import ZipFile

out = Path("bazel-bin")
for name, expected, engines in [
    ("quality", "0", {"google-java-format", "javac"}),
    ("findings", "1", {"google-java-format", "javac"}),
    ("kotlin", "1", {"ktfmt", "kotlinc"}),
    ("web", "1", {"oxfmt", "oxlint"}),
]:
    text = (out / f"{name}.sarif").read_text()
    assert "file://" not in text and "%SRCROOT%" not in text, name
    report = json.loads(text)
    assert report["version"] == "2.1.0"
    assert engines <= {run["tool"]["driver"]["name"] for run in report["runs"]}
    assert (out / f"{name}.status").read_text().strip() == expected
    results = [item for run in report["runs"] for item in run["results"]]
    assert bool(results) == (expected == "1")
    if name == "findings":
        assert any(item.get("fixes") for item in results)
        assert any(item["ruleId"].startswith("compiler.err") for item in results)
    if name == "web":
        assert all(item["level"] == "warning" for item in results)

for name, labels in [
    ("direct", ["//:consumer"]),
    ("graph", ["//:api"] * 3 + ["//:consumer"] * 3),
]:
    runs = json.loads((out / f"{name}.sarif").read_text())["runs"]
    assert sorted(r["properties"]["bazelTarget"] for r in runs) == labels
    assert (out / f"{name}.status").read_text().strip() == "0"

site=out/"docs.site"
symbols=json.loads((site/"search.json").read_text())
assert {s["module"] for s in symbols}=={"//:api","//:consumer"}
assert all((site/s["href"]).is_file() for s in symbols)
assert "demo.Example#greet()" in (site/"index.html").read_text()
prior = json.loads((out / "before.sarif").read_text())["runs"][0]["results"][0]
current = json.loads((out / "after.sarif").read_text())["runs"][0]["results"][0]
assert prior["partialFingerprints"] == current["partialFingerprints"]
assert current["baselineState"] == "unchanged"
page = (out / "overview.html").read_text()
for marker in (
    "Bad.java:1",
    "Invocation failed",
    "2 tests · 1 failed",
    "1 of 2 lines covered",
    "expected &lt;script&gt;",
    "default-src 'none'",
):
    assert marker in page, marker
assert "<script>" not in page
for name in ("reference", "standard"):
    with ZipFile(out / f"{name}-javadoc.jar") as jar:
        assert "demo/Example.html" in jar.namelist()
        assert ("api.json" in jar.namelist()) == (name == "reference")
        assert (
            jar.read("demo/Example.html")
            == (out / f"{name}_html/demo/Example.html").read_bytes()
        )
print("Verified rc.2 SARIF, verdicts, four HTML sections and both Javadoc jars.")

if len(sys.argv) > 1:
    folder = Path(sys.argv[1])
    events = json.loads((folder / "results.json").read_text())
    assert events["invocation"]["exit"] == "TESTS_FAILED"
    assert {t["label"]: t["overallStatus"] for t in events["tests"]} == {
        "//:direct_test": "PASSED",
        "//:findings_test": "FAILED",
    }
    assert any(
        a.get("name", "").endswith("check.sarif") and a.get("detail") == "included"
        for a in events["artifacts"]
        if a["label"] == "//:findings_test"
    )
    assert "compiler.err" in (folder / "page.html").read_text()
    cases = ET.parse("bazel-testlogs/findings_test/test.xml").findall(".//testcase")
    assert len(cases) == 2 and all(c.get("classname") == "//:findings" for c in cases)
    assert any(
        "Bad.java:1" in c.find("failure").get("message")
        for c in cases
        if c.find("failure") is not None
    )
    direct = ET.parse("bazel-testlogs/direct_test/test.xml").find(".//testcase")
    assert (
        direct.get("classname") == "//:consumer"
        and direct.get("name") == "javac · java · types"
    )
    assert direct.find("failure") is None
    print("Verified BEP test results, per-engine JUnit and attached SARIF.")
