# Copyright Darkelf Shadow CE contributors.
# SPDX-License-Identifier: LGPL-3.0-only

from pathlib import Path
from tempfile import TemporaryDirectory
from darkelf_native import subscription_fetch_ordered

with TemporaryDirectory() as directory:
    a = Path(directory) / "a.txt"
    b = Path(directory) / "b.txt"
    a.write_text("rules", encoding="utf-8")
    b.write_text("", encoding="utf-8")
    plans = [("a", str(a), False, False, 1024), ("b", str(b), False, False, 1024)]
    texts, warnings = subscription_fetch_ordered(["a", "b", "a"], plans)
    if texts != ["rules", "rules"]:
        raise RuntimeError(f"Unexpected subscription texts: {texts!r}")
    if warnings != []:
        raise RuntimeError(f"Unexpected subscription warnings: {warnings!r}")
    if subscription_fetch_ordered([], []) != ([], []):
        raise RuntimeError("Empty subscription result mismatch")
print("Ordered subscription parity passed")
