# Copyright Darkelf Shadow CE contributors.
# SPDX-License-Identifier: LGPL-3.0-only

import subprocess
import sys
from pathlib import Path

excluded = {
    "smoke-native.py",
    "smoke-installed.py",
    "smoke-webengine-runtime.py",
    "smoke-browser-runtime.py",
}

for test in sorted(Path(__file__).parent.glob("smoke-*.py")):
    if test.name in excluded:
        continue

    subprocess.run(
        [sys.executable, "-X", "faulthandler", "-u", str(test)],
        check=True,
    )

print("All native smoke tests passed")
