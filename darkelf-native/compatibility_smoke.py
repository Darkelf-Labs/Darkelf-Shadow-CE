# Copyright Darkelf Shadow CE contributors.
# SPDX-License-Identifier: LGPL-3.0-only

import darkelf_native as n


def main():
    rule = "example.com##+js(darkelf-hide-ad-labels)"
    if not (n.compatibility_scriptlets("example.com", rule)):
        raise AssertionError("compatibility_smoke.py:6 validation failed")
    if not (not n.compatibility_scriptlets("example.com.evil.test", rule)):
        raise AssertionError("compatibility_smoke.py:7 validation failed")
    if not (not n.compatibility_scriptlets("example.com", rule + "\nexample.com#@#+js(darkelf-hide-ad-labels)")):
        raise AssertionError("compatibility_smoke.py:8 validation failed")
    if not (not n.compatibility_scriptlets("youtube.com", "youtube.com##+js(darkelf-hide-ad-labels)")):
        raise AssertionError("compatibility_smoke.py:9 validation failed")
    if not (not n.compatibility_scriptlets("example.com", "example.com##+js(eval,alert)")):
        raise AssertionError("compatibility_smoke.py:10 validation failed")
    if n.compatibility_resource("unknown") is not None:
        raise AssertionError("compatibility_smoke.py:11 validation failed")
    if not (n.compatibility_resource("darkelf-empty-js")[0] == "application/javascript"):
        raise AssertionError("compatibility_smoke.py:12 validation failed")
    if not (n.youtube_compatibility_class("rr1.googlevideo.com", "/videoplayback") == "preserve-media"):
        raise AssertionError("compatibility_smoke.py:13 validation failed")
    if not (n.youtube_compatibility_class("googlevideo.com.evil.test", "/videoplayback") == "ordinary"):
        raise AssertionError("compatibility_smoke.py:14 validation failed")
    if not (n.compatibility_site_policy("www.youtube.com") == "existing-policy-only"):
        raise AssertionError("compatibility_smoke.py:15 validation failed")
    print("Darkelf compatibility smoke tests passed")


if __name__ == "__main__":
    main()
