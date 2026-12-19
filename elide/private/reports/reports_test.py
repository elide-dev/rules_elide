# SPDX-License-Identifier: Apache-2.0
"""Regression tests for check verdicts and report rendering."""

import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from elide.private.reports import bep
from elide.private.reports.check import normalize, merge
from elide.private.reports.render import coverage, render, diagnostics
from elide.private.reports.site import compare
from elide.private.reports.patch import patch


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

    def test_sarif_descriptors(self):
        driver = self.run_data["tool"]["driver"]
        driver["rules"] = [
            {
                "id": "X",
                "defaultConfiguration": {"level": "error"},
                "messageStrings": {"m": {"text": "problem {0} {{ok}}"}},
            }
        ]
        driver["globalMessageStrings"] = {"notice": {"text": "engine {0}"}}
        self.run_data["results"] = [
            {"ruleIndex": 0, "message": {"id": "m", "arguments": ["<x>"]}}
        ]
        self.run_data["invocations"][0]["toolExecutionNotifications"] = [
            {"message": {"id": "notice", "arguments": ["A"]}}
        ]
        report = self.root / "build.sarif"
        report.write_text(json.dumps(self.report))
        rows = diagnostics(report)[2]
        self.assertEqual(rows[0][-1], "engine A")
        self.assertEqual(rows[1], ("error", "javac X", "", "problem <x> {ok}"))

    def test_patch_preserves_non_lf_characters(self):
        src = self.root / "f"
        src.write_bytes(b"a\fb\r\n")
        change = {
            "artifactLocation": {"uri": "f"},
            "replacements": [{"deletedRegion": {"byteOffset": 1, "byteLength": 1}}],
        }
        report = {"runs": [{"results": [{"fixes": [{"artifactChanges": [change]}]}]}]}
        self.assertEqual(
            patch({"f": src}, [report]),
            "--- a/f\n+++ b/f\n@@ -1 +1 @@\n-a\fb\r\n+ab\r\n",
        )

    def test_api_diff(self):
        old = {
            "schema": "rules_elide/java-api/1",
            "symbols": {"a": "a", "b": "b", "c": "c"},
        }
        new = dict(old, symbols={"a": "a", "b": "int", "d": "added"})
        findings = compare(new, old, "//:lib")["runs"][0]["results"]
        self.assertEqual(
            [x["ruleId"] for x in findings], ["api.changed", "api.removed"]
        )
        with self.assertRaises(ValueError):
            compare(new, dict(old, schema="other"), "//:lib")

    def test_duplicate_fingerprint(self):
        finding = {
            "level": "error",
            "partialFingerprints": {"elide/v1": "x"},
            "message": {"text": "problem"},
        }
        old = self.root / "old.json"
        new = self.root / "new.json"
        for path, count in ((old, 1), (new, 2)):
            path.write_text(
                json.dumps(
                    {
                        "version": "2.1.0",
                        "runs": [
                            {
                                "tool": {"driver": {"name": "demo"}},
                                "results": [finding] * count,
                            }
                        ],
                    }
                )
            )
        doc, code = merge([new], "error", old)
        self.assertEqual(code, 1)
        self.assertEqual(
            [x["baselineState"] for x in doc["runs"][0]["results"]],
            ["unchanged", "new"],
        )
        new.write_text(json.dumps(doc))
        self.assertIn("1 errors", diagnostics(new)[0])

    def test_patch_bounds(self):
        source = self.root / "f"
        source.write_text("hello")
        change = {
            "artifactLocation": {"uri": "f"},
            "replacements": [{"deletedRegion": {"byteOffset": 4, "byteLength": 2}}],
        }
        report = {"runs": [{"results": [{"fixes": [{"artifactChanges": [change]}]}]}]}
        with self.assertRaisesRegex(ValueError, "overlapping"):
            patch({"f": source}, [report])
        change["artifactLocation"]["uri"] = "../f"
        with self.assertRaisesRegex(ValueError, "Unexpected"):
            patch({"f": source}, [report])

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

    def test_bep_artifacts(self):
        path = self.root / "check.sarif"
        path.write_text(json.dumps(self.report))
        events = [
            {
                "id": {"started": {}},
                "started": {"uuid": "abc", "optionsDescription": "SECRET"},
            },
            {
                "id": {
                    "targetCompleted": {
                        "label": "//:<lib>",
                        "aspect": "checks",
                        "configuration": {"id": "cfg"},
                    }
                },
                "completed": {
                    "success": True,
                    "outputGroup": [
                        {
                            "name": "elide_fmt",
                            "fileSets": [{"id": "1"}, {"id": "missing"}],
                        }
                    ],
                },
            },
            {
                "id": {"namedSet": {"id": "1"}},
                "namedSetOfFiles": {"fileSets": [{"id": "2"}, {"id": "2"}]},
            },
            {
                "id": {"namedSet": {"id": "2"}},
                "namedSetOfFiles": {
                    "fileSets": [{"id": "1"}],
                    "files": [
                        {"name": "check.sarif", "uri": path.as_uri()},
                        {"name": "remote.sarif", "uri": "bytestream://SECRET"},
                        {
                            "name": "other.sarif",
                            "uri": Path(__file__).resolve().as_uri(),
                        },
                        {"name": "old.sarif", "uri": path.as_uri(), "digest": "0" * 64},
                    ],
                },
            },
            {
                "id": {"buildMetrics": {}},
                "buildMetrics": {
                    "actionSummary": {
                        "actionsExecuted": "4",
                        "runnerCount": [{"name": "disk cache hit", "count": 3}],
                        "actionCacheStatistics": {"hits": 2},
                    }
                },
            },
        ]
        result, files = bep.collect(map(json.dumps, events))
        self.assertFalse(bep.details(files, None))
        sections = bep.details(files, self.root)
        html = bep.page(result, sections, "https://example.org/invocation/")
        self.assertIn("https://example.org/invocation/abc", html)
        self.assertIn("&lt;lib&gt;", html)
        self.assertNotIn("SECRET", html + json.dumps(result))
        self.assertEqual(len(files), 4)
        self.assertEqual(len(sections["check"]), 1)
        self.assertEqual(result["artifacts"][2]["detail"], "unavailable")
        self.assertEqual(result["artifacts"][3]["detail"], "digest mismatch")
        self.assertEqual(result["incompleteGroups"][0]["aspect"], "checks")
        self.assertEqual(result["actionCache"]["hits"], 2)
        self.assertEqual(result["invocation"]["exit"], "INCOMPLETE")
        with self.assertRaises(ValueError):
            bep.page(result, sections, "javascript:alert(1)")

    def test_bep_test_and_coverage(self):
        path = self.root / "coverage.dat"
        path.write_text("SF:file.java\nDA:1,1\nend_of_record\n")
        bad = self.root / "bad.sarif"
        bad.write_text("{}")
        events = [
            {
                "id": {
                    "testResult": {
                        "label": "//:test",
                        "attempt": 2,
                        "shard": 1,
                        "run": 1,
                    }
                },
                "testResult": {
                    "status": "PASSED",
                    "executionInfo": {"cachedRemotely": True},
                    "testActionOutput": [{"name": "bad.sarif", "uri": bad.as_uri()}],
                },
            },
            {
                "id": {"coverageActionsFinished": {}},
                "namedSetOfFiles": {
                    "files": [{"name": "coverage.dat", "uri": path.as_uri()}]
                },
            },
            {
                "id": {"targetCompleted": {"label": "//:other"}},
                "aborted": {"reason": "SKIPPED"},
            },
            {
                "id": {"buildFinished": {}},
                "finished": {"exitCode": {"code": 1, "name": "BUILD_FAILURE"}},
            },
        ]
        result, files = bep.collect(map(json.dumps, events))
        sections = bep.details(files, self.root)
        self.assertTrue(result["attempts"][0]["cachedRemotely"])
        self.assertEqual(result["artifacts"][0]["detail"], "invalid")
        self.assertEqual(result["aborted"][0]["reason"], "SKIPPED")
        self.assertIn("1 of 1 lines covered", bep.page(result, sections))

    def test_repeated_coverage(self):
        path = self.root / "lcov.info"
        path.write_text(
            "SF:a.java\nDA:2,0\nend_of_record\nSF:a.java\nDA:2,1\nDA:3,0\nend_of_record\n"
        )
        self.assertEqual(coverage(path)[2], [("50.0%", "a.java", "1 / 2", "3")])


if __name__ == "__main__":
    unittest.main()
