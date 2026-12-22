# Copyright Darkelf Shadow CE contributors.
# SPDX-License-Identifier: LGPL-3.0-only

import sys
from pathlib import Path

import darkelf_native as n

r = "example.com##div.ad:has-text(Sponsored)"
if not (n.procedural_rules("example.com", r) == [("div.ad", "has-text", "Sponsored")]):
    raise AssertionError("procedural_smoke.py:3 validation failed")
if not (not n.procedural_rules("example.com.evil.test", r)):
    raise AssertionError("procedural_smoke.py:4 validation failed")
if not (not n.procedural_rules("example.com", r + "\nexample.com#@#div.ad:has-text(Sponsored)")):
    raise AssertionError("procedural_smoke.py:5 validation failed")
if not (not n.procedural_rules("youtube.com", r.replace("example.com", "youtube.com"))):
    raise AssertionError("procedural_smoke.py:6 validation failed")
if not (not n.procedural_rules("example.com", "example.com##div:has-text(alert(1))")):
    raise AssertionError("procedural_smoke.py:7 validation failed")
if not (n.procedural_rules("example.com", "example.com##div:has(.ad)")):
    raise AssertionError("procedural_smoke.py:8 validation failed")
if not (n.procedural_rules("example.com", "example.com##div:matches-css(display: block)")):
    raise AssertionError("procedural_smoke.py:9 validation failed")
if not (n.procedural_rules("example.com", "example.com##div:upward(2)")):
    raise AssertionError("procedural_smoke.py:10 validation failed")
s = "example.com##+js(darkelf-hide-sponsored)"
if not (n.expanded_scriptlets("example.com", s)):
    raise AssertionError("procedural_smoke.py:12 validation failed")
if not (not n.expanded_scriptlets("example.com", s + "\nexample.com#@#+js(darkelf-hide-sponsored)")):
    raise AssertionError("procedural_smoke.py:13 validation failed")

for host in (
    "www.youtube.com",
    "youtube-nocookie.com",
    "youtu.be",
    "googlevideo.com",
    "youtubei.googleapis.com",
    "ytimg.com",
    "youtube.googleapis.com",
):
    if not (not n.procedural_rules(host, r.replace("example.com", host))):
        raise AssertionError("procedural_smoke.py:17 validation failed")
    if not (not n.expanded_scriptlets(host, s.replace("example.com", host))):
        raise AssertionError("procedural_smoke.py:18 validation failed")
if not (n.procedural_rules("example.com", "example.com##div:not(.safe)")):
    raise AssertionError("procedural_smoke.py:19 validation failed")
if not (n.procedural_rules("example.com", "example.com##div:min-text-length(100)")):
    raise AssertionError("procedural_smoke.py:20 validation failed")
if not (n.procedural_rules("example.com", "example.com##div:upward(.container)")):
    raise AssertionError("procedural_smoke.py:21 validation failed")

for rule in (
    "div:matches-attr(data-ad=yes)",
    "div:matches-css-before(display: block)",
    "div:matches-css-after(visibility: hidden)",
):
    if not n.procedural_rules("example.com", "example.com##" + rule):
        raise AssertionError("procedural operator failed: " + rule)

# Check the actual Python dispatch policy and generated program.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from shadow.compatibility_runtime import _procedural_allowed, _procedural_source  # noqa: E402

for host in ("youtube.com", "WWW.YouTube.com.", "rr1.googlevideo.com", "www.youtube-nocookie.com"):
    if _procedural_allowed(host):
        raise AssertionError("Protected host accepted: " + host)
if not _procedural_allowed("example.com"):
    raise AssertionError("Ordinary host rejected")
program = _procedural_source([("div.ad", "has-text", "Sponsored")], "https://example.com/")
if "setInterval" in program or "location.origin !== expected.origin" not in program:
    raise AssertionError("Procedural dispatch must be bounded and navigation scoped")

chain = "example.com##div.ad:has-text(/Sponsored|Promoted/):not(.safe):upward(1)"
expected = [("div.ad", "chain", "has-text\n/Sponsored|Promoted/\nnot\n.safe\nupward\n1")]
if n.procedural_rules("example.com", chain) != expected:
    raise AssertionError("Chained procedural rule failed")
if n.procedural_rules("example.com", chain + "\n" + chain.replace("##", "#@#")):
    raise AssertionError("Chained exception failed")
if n.procedural_rules("example.com", "example.com##div:has-text(/a+/)"):
    raise AssertionError("Unbounded regex accepted")
if n.procedural_rules("youtube.com", chain.replace("example.com", "youtube.com")):
    raise AssertionError("Protected chain accepted")

print("5.4.1 procedural smoke passed")
