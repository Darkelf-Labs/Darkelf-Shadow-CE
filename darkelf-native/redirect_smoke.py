# Copyright Darkelf Shadow CE contributors.
# SPDX-License-Identifier: LGPL-3.0-only

from darkelf_native import RedirectEngine

e = RedirectEngine(
    [
        "||ads.test^$script,redirect=noopjs\n||css.test^$stylesheet,redirect-rule=noopcss\n@@||safe.ads.test^$script,redirect\n||off.test^$script,redirect=noopjs\n||off.test^$script,redirect=noopjs,badfilter\n||remote.test^$script,redirect=https://evil.test/x"
    ]
)
if not (e.replacement("ads.test", "script", True).startswith("data:application/javascript,")):
    raise AssertionError("redirect_smoke.py:4 validation failed")
if not (e.replacement("css.test", "stylesheet", True).startswith("data:text/css,")):
    raise AssertionError("redirect_smoke.py:5 validation failed")
for host in ("safe.ads.test", "off.test", "remote.test", "notads.test"):
    if e.replacement(host, "script", True) is not None:
        raise AssertionError("redirect_smoke.py:7 validation failed")
if e.replacement("ads.test", "script", False) is not None:
    raise AssertionError("redirect_smoke.py:8 validation failed")
if e.replacement("ads.test", "document", True) is not None:
    raise AssertionError("redirect_smoke.py:9 validation failed")
print("redirect smoke passed")
e = RedirectEngine(["||ads.test^$image,redirect=1x1.gif"])
if not (e.replacement("ads.test", "image", True).startswith("data:image/gif;base64,")):
    raise AssertionError("redirect_smoke.py:12 validation failed")

e = RedirectEngine(["||ads.test^$image,redirect=1x1.png"])
if not e.replacement("ads.test", "image", True).startswith("data:image/png;base64,"):
    raise AssertionError("PNG redirect failed")

e = RedirectEngine(
    [
        "||ads.test^$image,redirect=1x1.gif\n"
        "||ads.test/banner/*$image,redirect=1x1.png:10\n"
        "@@||ads.test/banner/safe/*$image,redirect"
    ]
)
if not e.replacement("ads.test", "image", True, "/banner/a").startswith("data:image/png;"):
    raise AssertionError("path priority failed")
if not e.replacement("ads.test", "image", True, "/other").startswith("data:image/gif;"):
    raise AssertionError("path fallback failed")
if e.replacement("ads.test", "image", True, "/banner/safe/a") is not None:
    raise AssertionError("path exception failed")
