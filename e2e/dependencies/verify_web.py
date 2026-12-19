# SPDX-License-Identifier: Apache-2.0
"""Check the actual source map, test report and coverage paths."""

import json
import xml.etree.ElementTree as ET
from pathlib import Path

bundle = Path("bazel-bin/bundle.dist")
sources = json.loads((bundle / "app.js.map").read_text())["sources"]
assert {"../app.ts", "../math.ts"} <= set(sources), sources
for package in ("is-odd", "is-number"):
    assert any(s.endswith(f"/node_modules/{package}/index.js") for s in sources), (
        sources
    )
assert (bundle / "app.js").stat().st_size
library = Path("bazel-bin/library.dist")
assert "double(value: number): number" in (library / "math.d.ts").read_text()
for suffix in ["js", "cjs", "iife.js"]:
    assert (library / f"math.{suffix}").stat().st_size
assert "is-odd" in (library / "math.js").read_text()
xml = ET.parse("bazel-testlogs/web_test/test.xml")
assert any(case.get("name") == "double" for case in xml.iter("testcase"))
coverage = Path("bazel-out/_coverage/_coverage_report.dat").read_text()
assert "SF:math.ts\n" in coverage and "SF:/" not in coverage, coverage
print("Verified the npm bundle, source map, TypeScript JUnit and LCOV reports.")
