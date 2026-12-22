# Copyright Darkelf Shadow CE contributors.
# SPDX-License-Identifier: LGPL-3.0-only

"""Synthetic precedence checks; no network access required."""

import os
import darkelf_native as n

rules = "||ads.example^$important\n@@||ads.example^"
url = "https://ads.example/banner.js"
for mode, expected in (("0", False), ("1", True)):
    os.environ["DARKELF_ADVANCED_PRECEDENCE"] = mode
    engine = n.NativeFilterEngine(rules)
    if not (engine.evaluate(url, "site.example", "script", True)[0] == expected):
        raise AssertionError("precedence_smoke.py:10 validation failed")
    ordinary = n.NativeFilterEngine("||ads.example^\n@@||ads.example^")
    if not (not ordinary.evaluate(url, "site.example", "script", True)[0]):
        raise AssertionError("precedence_smoke.py:12 validation failed")
    scoped = n.NativeFilterEngine("||ads.example^$important,domain=other.example\n@@||ads.example^")
    if not (not scoped.evaluate(url, "site.example", "script", True)[0]):
        raise AssertionError("precedence_smoke.py:14 validation failed")
print("4.7.0 precedence smoke tests passed")
