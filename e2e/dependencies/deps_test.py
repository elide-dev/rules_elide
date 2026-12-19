# SPDX-License-Identifier: Apache-2.0
import json
from pathlib import Path

import idna

assert idna.__version__ == "3.10"
assert (
    json.loads(Path("node_modules/is-odd/package.json").read_text())["version"]
    == "3.0.1"
)
