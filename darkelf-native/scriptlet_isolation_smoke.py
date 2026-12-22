# Copyright Darkelf Shadow CE contributors.
# SPDX-License-Identifier: LGPL-3.0-only

"""Exercise actual adapter selection without creating a Qt browser."""

import os
import sys
from pathlib import Path

import darkelf_native as native

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from shadow.compatibility_runtime import _expanded_allowed, _expanded_source

os.environ["DARKELF_EXPANDED_SCRIPTLETS"] = "1"
os.environ["DARKELF_EXPANDED_HOSTS"] = "example.com,youtube.com"
if not (_expanded_allowed("example.com")):
    raise AssertionError("scriptlet_isolation_smoke.py:13 validation failed")
if not (not _expanded_allowed("sub.example.com")):
    raise AssertionError("scriptlet_isolation_smoke.py:14 validation failed")
if not (not _expanded_allowed("youtube.com")):
    raise AssertionError("scriptlet_isolation_smoke.py:15 validation failed")
for name in ("darkelf-hide-sponsored", "darkelf-hide-ad-slots"):
    programs = native.expanded_scriptlets("example.com", f"example.com##+js({name})")
    if not (len(programs) == 1):
        raise AssertionError("scriptlet_isolation_smoke.py:18 validation failed")
    script = _expanded_source("example.com", programs[0])
    if not (script and "window !== window.top" in script):
        raise AssertionError("scriptlet_isolation_smoke.py:20 validation failed")
    if not ("h !== expected" in script and "youtube.com" in script):
        raise AssertionError("scriptlet_isolation_smoke.py:21 validation failed")
    if not ("createElement" not in script and "setInterval" not in script):
        raise AssertionError("scriptlet_isolation_smoke.py:22 validation failed")
if _expanded_source("example.com", "alert(1)") is not None:
    raise AssertionError("scriptlet_isolation_smoke.py:23 validation failed")
os.environ["DARKELF_EXPANDED_SCRIPTLETS"] = "0"
if not (not _expanded_allowed("example.com")):
    raise AssertionError("scriptlet_isolation_smoke.py:25 validation failed")
print("5.3.0 scriptlet isolation smoke passed")
