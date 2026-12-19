# SPDX-License-Identifier: Apache-2.0
"""Generate an SBOM or compare committed RJE exports to a read-only Elide lock in a scratch project."""

import argparse
import json
import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from elide.private.install.install import maven_exports


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binary", type=Path)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("lock", type=Path)
    parser.add_argument("--sbom", choices=["spdx", "cyclonedx"])
    parser.add_argument("--scanner-pom", type=Path)
    parser.add_argument("files", type=Path, nargs="+")
    args = parser.parse_args()
    if args.sbom:
        output, *data = args.files
    else:
        catalog, maven_install, *data = args.files
    with TemporaryDirectory() as tmp:
        root = Path(tmp).resolve()
        (root / ".dev").mkdir()
        shutil.copyfile(args.lock, root / ".dev/elide.lock.v2.bin")
        for src in [args.manifest] + data:
            rel = src.relative_to(args.manifest.parent)
            if ".." in rel.parts or rel.is_absolute():
                raise ValueError(f"Expected project input: {src}")
            dest = root / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            if dest.exists():
                raise ValueError(f"Duplicate project input: {src}")
            shutil.copyfile(src, dest)
        graph = root / "graph.json"
        subprocess.run(
            [
                args.binary.absolute(),
                "--no-env",
                "--no-properties",
                "project",
                *(["sbom", "--format=" + args.sbom] if args.sbom else ["lock"]),
                "--out",
                graph,
            ],
            cwd=root,
            env={
                "HOME": tmp,
                "TMPDIR": tmp,
                "PATH": "",
                "ELIDE_BAZEL": "1",
                "LANG": "C.UTF-8",
            },
            check=True,
        )
        if args.sbom:
            doc = json.loads(graph.read_bytes())
            if not (
                doc.get("bomFormat") == "CycloneDX"
                if args.sbom == "cyclonedx"
                else doc.get("spdxVersion", "").startswith("SPDX-")
            ):
                raise ValueError("Invalid SBOM format")
            shutil.copyfile(graph, output)
            return
        exports = maven_exports(
            json.loads(graph.read_text(encoding="utf-8")), bool(args.scanner_pom)
        )
        paths = {
            "elide.versions.toml": catalog,
            "maven_install.json": maven_install,
        }
        if args.scanner_pom:
            paths["elide-maven/pom.xml"] = args.scanner_pom
        for name, path in paths.items():
            if path.read_text(encoding="utf-8") != exports[name]:
                raise SystemExit(
                    f"{name} differs from the Elide lock. Regenerate with your elide_install target."
                )


if __name__ == "__main__":
    main()
