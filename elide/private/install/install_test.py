# SPDX-License-Identifier: Apache-2.0
"""Compatibility tests for Elide lock exports."""

import json
import os
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import unittest
import xml.etree.ElementTree as ET

from elide.private.install.install import maven_exports, record_hash, main


class ExportTests(unittest.TestCase):
    def setUp(self):
        self.graph = {
            "version": 1,
            "roots": {"main": {"compile": ["example:app:1"]}},
            "artifacts": [
                {
                    "id": "example:app",
                    "version": "1",
                    "dependencies": [{"id": "example:lib", "version": "2"}],
                    "files": [
                        {
                            "packaging": "jar",
                            "sha256": "a" * 64,
                            "repository": "https://example.com/maven",
                        }
                    ],
                },
                {
                    "id": "example:lib",
                    "version": "2",
                    "dependencies": [],
                    "files": [
                        {
                            "packaging": "jar",
                            "sha256": "b" * 64,
                            "repository": "https://example.com/maven",
                        }
                    ],
                },
            ],
        }

    def test_reference_row(self):
        # From a stock rules_jvm_external 7.3 :pin run.
        self.assertEqual(
            record_hash(
                "org.apache.commons:commons-lang3:3.17.0",
                "6ee731df5c8e5a2976a1ca023b6bb320ea8d3539fbe64c8a1d5cb765127c33b4",
                [],
                {"requests": [{}]},
            ),
            1422758026,
        )

    def test_roundtrip_inventory(self):
        exports = maven_exports(self.graph, True)
        self.graph["artifacts"].reverse()
        self.assertEqual(exports, maven_exports(self.graph, True))
        lock = json.loads(exports["maven_install.json"])
        self.assertEqual(lock["dependencies"], {"example:app": ["example:lib"]})
        self.assertEqual(lock["artifacts"][0][3], {"requests": [{}]})
        self.assertEqual(lock["artifacts"][1][1], "b" * 64)
        self.assertNotIn("example:lib", exports["elide.versions.toml"])
        pom = ET.fromstring(exports["elide-maven/pom.xml"])
        self.assertEqual(
            [d.text for d in pom.findall(".//{*}dependency/{*}artifactId")],
            ["app", "lib"],
        )

    def test_invalid_file(self):
        jar = self.graph["artifacts"][0]["files"][0]
        for key, value in [
            ("sha256", ""),
            ("packaging", "aar"),
            ("classifier", "sources"),
            ("repository", "https://user@example.org"),
        ]:
            with self.subTest(key=key), self.assertRaises(ValueError):
                self.graph["artifacts"][0]["files"] = [dict(jar, **{key: value})]
                maven_exports(self.graph)

    def test_missing_dependency(self):
        self.graph["artifacts"].pop()
        with self.assertRaisesRegex(ValueError, "Unresolved edge"):
            maven_exports(self.graph)


class RelockTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        for name in ("elide.pkl", "package.json"):
            (self.root / name).write_text("fixture")
        self.lock = self.root / "aube-lock.yaml"
        self.lock.write_text("old")
        self.args = ["install", "unused", "elide.pkl", "npm", "--relock"]

    def invoke(self, *options, fail=False):
        def resolve(*unused):
            self.assertFalse(Path("aube-lock.yaml").exists())
            self.assertEqual(Path("package.json").read_text(), "fixture")
            Path("aube-lock.yaml").write_text("new")
            if fail:
                raise ValueError("resolver failed")

        with (
            patch.dict(os.environ, BUILD_WORKSPACE_DIRECTORY=str(self.root)),
            patch.object(sys, "argv", self.args + list(options)),
            patch("elide.private.install.install.install", side_effect=resolve),
        ):
            cwd = Path.cwd()
            try:
                main()
            finally:
                os.chdir(cwd)

    def test_relock_and_drift(self):
        with self.assertRaises(SystemExit):
            self.invoke("--check")
        self.assertEqual(self.lock.read_text(), "old")
        with self.assertRaisesRegex(ValueError, "resolver failed"):
            self.invoke(fail=True)
        self.assertEqual(self.lock.read_text(), "old")
        self.invoke()
        self.assertEqual(self.lock.read_text(), "new")
        self.invoke("--check")

    def test_pypi_relock_only_compiles(self):
        self.addCleanup(os.chdir, Path.cwd())
        (self.root / "pyproject.toml").write_text("fixture")

        def run(argv, check):
            self.assertEqual(argv[6], "compile")
            Path(argv[-1]).write_text("pinned")

        for options in (["--relock"], ["--check"], ["--relock", "--check"]):
            with (
                patch.dict(os.environ, BUILD_WORKSPACE_DIRECTORY=str(self.root)),
                patch.object(
                    sys, "argv", ["install", "unused", "elide.pkl", "pypi", *options]
                ),
                patch(
                    "elide.private.install.install.subprocess.run", side_effect=run
                ) as mocked,
            ):
                main()
                mocked.assert_called_once()

    def test_maven_only_flags(self):
        for flag in ("--frozen", "--offline"):
            with self.subTest(flag=flag), self.assertRaises(SystemExit):
                self.invoke(flag)
        self.assertEqual(self.lock.read_text(), "old")


if __name__ == "__main__":
    unittest.main()
