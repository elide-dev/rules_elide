# SPDX-License-Identifier: Apache-2.0
"""Regression tests for check verdicts and report rendering."""

import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from elide.private.reports.check import normalize
from elide.private.reports.render import coverage, render


class ReportsTest(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.run_data = {
            "tool": {"driver": {"name": "javac"}},
            "originalUriBaseIds": {"%SRCROOT%": {"uri": self.root.as_uri() + "/"}},
            "invocations": [{"executionSuccessful": True}],
            "results": [],
        }
        self.report = {"version": "2.1.0", "runs": [self.run_data]}

    def normalized(self, code=0):
        return normalize(self.report, self.root, {"a b.java"}, {"javac"}, code, "error")

    def test_fix_and_primary_location(self):
        def location():
            return {"artifactLocation": {"uri": "a%20b.java", "uriBaseId": "%SRCROOT%"}}

        self.run_data["results"].append(
            {
                "level": "warning",
                "locations": [{"physicalLocation": location()}],
                "fixes": [{"artifactChanges": [location()]}],
            }
        )
        output = self.normalized()
        self.assertNotIn("%SRCROOT%", output)
        self.assertEqual(output.count("a%20b.java"), 2)

    def test_failed_invocation(self):
        self.run_data["invocations"][0]["executionSuccessful"] = False
        with self.assertRaisesRegex(ValueError, "did not complete"):
            self.normalized()

    def test_missing_engine(self):
        self.run_data["tool"]["driver"]["name"] = "other"
        with self.assertRaisesRegex(ValueError, "Missing check engines"):
            self.normalized()

    def test_inconsistent_exit(self):
        with self.assertRaisesRegex(ValueError, "exit status"):
            self.normalized(1)

    def test_outside_location(self):
        self.run_data["results"].append(
            {
                "locations": [
                    {
                        "physicalLocation": {
                            "artifactLocation": {"uri": "../secret.java"}
                        }
                    }
                ]
            }
        )
        with self.assertRaisesRegex(ValueError, "Undeclared"):
            self.normalized()

    def test_html_failure_and_escaping(self):
        self.run_data["invocations"][0]["executionSuccessful"] = False
        sarif = self.root / "build.sarif"
        sarif.write_text(json.dumps(self.report))
        xml = self.root / "tests.xml"
        xml.write_text(
            '<testsuite><testcase name="a"><error message="&lt;script&gt;"/></testcase></testsuite>'
        )
        page = render({"build": [sarif], "tests": [xml]})
        self.assertIn("Invocation failed", page)
        self.assertIn("&lt;script&gt;", page)
        self.assertNotIn("<script>", page)
        self.assertIn("1 failed", page)

    def test_repeated_coverage(self):
        path = self.root / "lcov.info"
        path.write_text(
            "SF:a.java\nDA:2,0\nend_of_record\nSF:a.java\nDA:2,1\nDA:3,0\nend_of_record\n"
        )
        self.assertEqual(coverage(path)[2], [("50.0%", "a.java", "1 / 2", "3")])


if __name__ == "__main__":
    unittest.main()
