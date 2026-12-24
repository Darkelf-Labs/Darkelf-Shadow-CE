# Copyright Darkelf Shadow CE contributors.
# SPDX-License-Identifier: LGPL-3.0-only

import os
from collections import deque as _window_deque
import hashlib as _rc7_hashlib
import tempfile
from pathlib import Path
import darkelf_native as n

import hashlib as _privacy_hashlib
import darkelf_native as _privacy_native
import hashlib as _guard_hashlib
import darkelf_native as _guard_native
import hashlib as _canvas_hashlib
import darkelf_native as _canvas_native
import hashlib as _phase2_hashlib
import darkelf_native as _phase2_native
import darkelf_native as _policy_native
import darkelf_native as _compat_native
import hashlib as _compat_hashlib
from darkelf_native import NativeSentinelState as _Phase5DState
from itertools import product as _phase6_product
import darkelf_native as _phase6b_native
import hashlib as _phase6c_hashlib
import darkelf_native as _phase6c_native
import darkelf_native as _phase6d_native
from itertools import product as _phase6e_product
import darkelf_native as _phase6e_native

s = n.compile_filterlists(["||ads.test^$script,third-party\n##.ad\n||ok.test^", "||ads.test^$badfilter,third-party,script"])
if not ("ads.test" not in s and "||ok.test^" in s):
    raise AssertionError("Smoke test failed at original line 6")
if not (n.registrable_domain("a.b.co.uk") == "b.co.uk"):
    raise AssertionError("Smoke test failed at original line 7")
if not (n.third_party_check("a.github.io", "b.github.io")):
    raise AssertionError("Smoke test failed at original line 8")
if not (not n.third_party_check("a.example.com", "b.example.com")):
    raise AssertionError("Smoke test failed at original line 9")
with tempfile.TemporaryDirectory() as d:
    p = Path(d) / "compiled.txt"
    n.write_compiled_filter(str(p), s)
    if not (p.read_text() == s):
        raise AssertionError("Smoke test failed at original line 13")
rule = r"/^https:\/\/(www\.)?[a-z0-9-]+\.[a-z]+(\.[a-z]+)?\/[A-Z0-9]{6}\/$/$script"
engine = n.NativeFilterEngine(rule)
if not (len(engine) == 1):
    raise AssertionError("Smoke test failed at original line 16")
if not (engine.evaluate("https://example.com/abc123/", "site.test", "script", True)[0]):
    raise AssertionError("Smoke test failed at original line 17")
if not (not engine.evaluate("https://example.com/abc123/extra", "site.test", "script", True)[0]):
    raise AssertionError("Smoke test failed at original line 18")
if not (not engine.evaluate("https://example.com/abc123/", "site.test", "image", True)[0]):
    raise AssertionError("Smoke test failed at original line 19")
if rule not in n.compile_filterlists([rule]):
    raise AssertionError("Smoke test failed at original line 20")
if not (rule not in n.compile_filterlists([rule, rule + ",badfilter"])):
    raise AssertionError("Smoke test failed at original line 21")
c = n.CosmeticEngine("##.ad\n##.ad\nexample.com##.local\nexample.com#@#.ad\nother.test##.other\nexample.com#?#.unsupported")
if not (len(c) == 3):
    raise AssertionError("Smoke test failed at original line 23")
if not (".ad {" not in c.css_for_host("sub.example.com")):
    raise AssertionError("Smoke test failed at original line 24")
if ".local {" not in c.css_for_host("sub.example.com"):
    raise AssertionError("Smoke test failed at original line 25")
if ".ad {" not in c.css_for_host("else.test"):
    raise AssertionError("Smoke test failed at original line 26")
if not (".unsupported" not in c.css_for_host("example.com")):
    raise AssertionError("Smoke test failed at original line 27")
if not (n.policy_family_mask("WWW.YOUTUBE.COM") == 1):
    raise AssertionError("Smoke test failed at original line 28")
if not (n.policy_family_mask("fbcdn.net") == 1 << 8 | 1 << 9):
    raise AssertionError("Smoke test failed at original line 29")
if not (n.policy_family_mask("notyoutube.com") == 0):
    raise AssertionError("Smoke test failed at original line 30")
if not (n.policy_matches_host_group("a.example.com", ["example.com"])):
    raise AssertionError("Smoke test failed at original line 31")
if not (not n.policy_matches_host_group("badexample.com", ["example.com"])):
    raise AssertionError("Smoke test failed at original line 32")
if not (not n.policy_matches_host_group("A.EXAMPLE.COM", ["example.com"])):
    raise AssertionError("Smoke test failed at original line 33")
with tempfile.TemporaryDirectory() as d:
    p = Path(d) / "subscription.txt"
    if not (n.cache_needs_refresh(str(p), 86400)):
        raise AssertionError("Smoke test failed at original line 36")
    n.write_compiled_filter(str(p), "||example.test^")
    if not (not n.cache_needs_refresh(str(p), 86400)):
        raise AssertionError("Smoke test failed at original line 38")
    import os

    os.utime(p, (1, 1))
    if not (n.cache_needs_refresh(str(p), 86400)):
        raise AssertionError("Smoke test failed at original line 42")
if not (n.supplemental_match("example.com", "example.com", "image", "/ads/banner.png") == "HIGH_CONFIDENCE_AD_ASSET"):
    raise AssertionError("Smoke test failed at original line 43")
if n.supplemental_match("example.com", "example.com", "image", "/banner/logo.png") is not None:
    raise AssertionError("Smoke test failed at original line 44")
if not (n.supplemental_match("cdn.test", "example.com", "script", "/bugsnag.js") == "THIRD_PARTY_BUGSNAG_SDK"):
    raise AssertionError("Smoke test failed at original line 45")
if n.supplemental_match("cdn.example.com", "example.com", "script", "/bugsnag.js") is not None:
    raise AssertionError("Smoke test failed at original line 46")
if not (
    n.supplemental_match("analytics.s3.amazonaws.com", "example.com", "script", "/x")
    == "SUPPLEMENTAL_TRACKER_HOSTS: analytics.s3.amazonaws.com"
):
    raise AssertionError("Smoke test failed at original line 47")
if not (n.supplemental_match("example.com", "adblocktester.pages.dev", "script", "/ads.js") == "ADBLOCK_TEST_BAIT: ads.js"):
    raise AssertionError("Smoke test failed at original line 51")
if n.supplemental_match("example.com", "example.com", "script", "/ads.js") is not None:
    raise AssertionError("Smoke test failed at original line 52")
if not (n.compatibility_bypass("chrome://settings", "settings", "example.com")):
    raise AssertionError("Smoke test failed at original line 53")
if not (n.compatibility_bypass("https://example.com/x", "example.com", "www.browserleaks.com")):
    raise AssertionError("Smoke test failed at original line 54")
if not (n.compatibility_bypass("https://browserbench.org/x", "browserbench.org", "example.com")):
    raise AssertionError("Smoke test failed at original line 55")
if not (not n.compatibility_bypass("https://notbrowserbench.org/x", "notbrowserbench.org", "example.com")):
    raise AssertionError("Smoke test failed at original line 56")
if not (not n.compatibility_bypass("https://example.com/x", "example.com", "example.com")):
    raise AssertionError("Smoke test failed at original line 57")
for unsafe in (
    "file:///etc/passwd",
    "http://127.0.0.1/",
    "http://169.254.169.254/",
    "http://localhost/",
    "https://example.com:444/",
):
    try:
        n.download_filter_list(unsafe, 1024)
    except ValueError:
        pass
    else:
        raise AssertionError(f"Unsafe URL accepted: {unsafe}")
if not (n.request_policy("example.com", "example.com", "script", "x.js", True, False) == (1, None)):
    raise AssertionError("Smoke test failed at original line 71")
if not (n.request_policy("example.com", "example.com", "image", "x.png", True, False) == (0, None)):
    raise AssertionError("Smoke test failed at original line 72")
if not (
    n.request_policy("doubleclick.net", "example.com", "subdocument", "", False, True)
    == (2, "AD_SUBDOCUMENT: doubleclick.net")
):
    raise AssertionError("Smoke test failed at original line 73")
if not (n.request_policy("doubleclick.net", "example.com", "image", "", False, True) == (2, "HARD_TRACKER: doubleclick.net")):
    raise AssertionError("Smoke test failed at original line 77")
if not (n.request_policy("cdn.example.net", "example.com", "ping", "", False, True) == (0, None)):
    raise AssertionError("Smoke test failed at original line 78")
if not (n.request_policy("cdn.jsdelivr.net", "example.com", "script", "video.js", False, True) == (1, None)):
    raise AssertionError("Smoke test failed at original line 79")
unified = n.NativeFilterEngine("||ads.test^$image,third-party\n@@||ads.test/ok^$image")
if not (
    unified.evaluate_request("https://ads.test/a", "ads.test", "example.com", "image", "/a", ("ads.test", "example.com"))[0]
):
    raise AssertionError("Smoke test failed at original line 81")
if not (
    not unified.evaluate_request(
        "https://ads.test/ok",
        "ads.test",
        "example.com",
        "image",
        "/ok",
        ("ads.test", "example.com"),
    )[0]
):
    raise AssertionError("Smoke test failed at original line 82")
if not (
    unified.evaluate_request(
        "https://example.com/ads/banner.png",
        "example.com",
        "example.com",
        "image",
        "/ads/banner.png",
        ("example.com", "example.com"),
    )
    == (True, "HIGH_CONFIDENCE_AD_ASSET")
):
    raise AssertionError("Smoke test failed at original line 85")
if not (
    unified.evaluate_request(
        "https://doubleclick.net/", "doubleclick.net", "example.com", "document", "/", ("doubleclick.net", "example.com")
    )
    == (False, None)
):
    raise AssertionError("Smoke test failed at original line 94")
if not (
    unified.evaluate_request(
        "https://doubleclick.net/", "doubleclick.net", "example.com", "subdocument", "/", ("doubleclick.net", "example.com")
    )
    == (True, "AD_SUBDOCUMENT: doubleclick.net")
):
    raise AssertionError("Smoke test failed at original line 97")
if not (
    unified.evaluate_request(
        "https://ads.test/a", "ads.test", "browserbench.org", "image", "/a", ("ads.test", "browserbench.org")
    )
    == (False, None)
):
    raise AssertionError("Smoke test failed at original line 100")


if not n.is_domain("WWW.Example.com.", "example.com") or n.is_domain("fakeexample.com", "example.com"):
    raise AssertionError("Domain boundary regression")
if not n.local_host_allowed("192.168.1.1") or n.local_host_allowed("10.tracker.example"):
    raise AssertionError("Local host regression")
if n.strip_tracking_query("a=%26&utm_source=x&a=2&flag", ["utm_source"]) != "a=%26&a=2&flag":
    raise AssertionError("Query preservation regression")
if n.request_policy("doubleclick.net", "fakegithub.com", "image", "", False, True)[0] != 2:
    raise AssertionError("Lookalike domain bypass regression")
shield = n.NativeScriptShield("standard", [], ["blocked.test"])
if not shield.allows_request("site.test", "blocked.test", "script"):
    raise AssertionError("Standard mode regression")
shield.set_mode("enhanced")
if shield.allows_request("site.test", "blocked.test", "script"):
    raise AssertionError("Blocked host regression")
if not shield.allows_request("site.test", "site.test", "script"):
    raise AssertionError("Same host regression")
if shield.allows_request("site.test", "other.test", "script"):
    raise AssertionError("Enhanced third-party regression")
shield.set_mode("strict")
if shield.allows_javascript("site.test"):
    raise AssertionError("Strict mode regression")
shield.set_permission("site.test", "temporary")
if not shield.allows_request("site.test", "other.test", "script"):
    raise AssertionError("Temporary permission regression")
if shield.persistent_permissions() != ([], ["blocked.test"]):
    raise AssertionError("Temporary permission persistence regression")
if not shield.allows_request("site.test", "blocked.test", None):
    raise AssertionError("Inactive resource regression")
print("1.1.0 migration smoke tests passed")

# RC3 MiniAI matching parity.
if not n.sentinel_domain_matches("a.example.com", "example.com"):
    raise AssertionError("MiniAI domain match")
if n.sentinel_domain_matches("fakeexample.com", "example.com"):
    raise AssertionError("MiniAI domain boundary")
if not n.sentinel_high_risk_tld("a.tk:443", [".tk"]):
    raise AssertionError("MiniAI TLD")
if not n.sentinel_token_present("/canvas?x=1", "canvas") or n.sentinel_token_present("/canvases", "canvas"):
    raise AssertionError("MiniAI token boundary")
if n.sentinel_regex_hits("/ordinary") or n.sentinel_regex_hits("/../") != ["critical"]:
    raise AssertionError("MiniAI regex parity")
print("RC3 MiniAI matching smoke tests passed")

# RC4 fixed reference vectors (legacy Python algorithms).
if n.pq_sha3_512(b"abc").hex() != (
    "b751850b1a57168a5693cd924b6b096e08f621827444f70d884f5d0240d2712e"
    "10e116e9192af3c91a7ec57647e3934057340b4cf408d5a56592f8274eec53f0"
):
    raise AssertionError("SHA3-512 mismatch")
if n.pq_derive(b"key", b"darkelf", b"pq-layer").hex() != (
    "5fdd189c062defbd0a5c47b96b182d5efb83d335606991a7818db876aa01aa38"
    "2ebea78e68bc219d70858a2f99c9303bd22788cc68177f28f05474646af492fc"
):
    raise AssertionError("PQ derivation mismatch")
print("RC4 cryptographic vectors passed")

if not n.interceptor_captcha_allowed("www.google.com", "/recaptcha/api.js"):
    raise AssertionError("CAPTCHA path regression")
if n.interceptor_captcha_allowed("fakehcaptcha.com", "/"):
    raise AssertionError("CAPTCHA boundary regression")
if n.interceptor_captcha_allowed("google.com", "/other"):
    raise AssertionError("CAPTCHA path scope regression")
if not n.interceptor_compat_allowed("GMAIL.COM.", "cdn.gstatic.com"):
    raise AssertionError("Compatibility regression")
if n.interceptor_compat_allowed("fakegmail.com", "gstatic.com"):
    raise AssertionError("Compatibility boundary regression")
for scheme, document, known, expected in (
    ("http", False, False, 1),
    ("http", True, True, 2),
    ("http", True, False, 0),
    ("https", False, True, 0),
):
    if n.interceptor_https_action(scheme, document, known) != expected:
        raise AssertionError("HTTPS action regression")
print("RC5 interceptor policy smoke tests passed")


# RC6 native Sentinel state and threshold boundaries.
state = n.NativeSentinelState()
state.tracker_hits = 2
state.malware_hits = 1
if state.threat_score() != 8:
    raise AssertionError("Sentinel score regression")
for i in range(8):
    engaged, panic = state.record_critical(float(i + 1), 60.0, 4, 8)
    if engaged != (i == 3) or panic != (i == 7):
        raise AssertionError("Sentinel threshold regression")
if not state.lockdown_active or state.lockdown_triggered_at != 4.0:
    raise AssertionError("Sentinel lockdown regression")
state.clear_critical()
state.lockdown_active = False
if state.record_critical(100.0, 60.0, 4, 8) != (False, False):
    raise AssertionError("Sentinel reset regression")
print("RC6 Sentinel state smoke tests passed")

# RC7 native observation lifecycle.

_rc7 = n.NativePQSession()
if _rc7.observe("chain", "fp") != _rc7_hashlib.sha3_512(b"chainfp").hexdigest():
    raise RuntimeError("RC7 chain mismatch")
_rc7.observe("chain", "fp")
if _rc7.total_requests != 2 or _rc7.observed() != 1:
    raise RuntimeError("RC7 duplicate accounting mismatch")
for _i in range(5000):
    _rc7.observe("chain", str(_i))
if _rc7.observed() != 2500 or _rc7.contains("fp"):
    raise RuntimeError("RC7 FIFO trimming mismatch")
_rc7.clear()
if _rc7.total_requests or _rc7.observed():
    raise RuntimeError("RC7 clear mismatch")
print("RC7 native observation state smoke tests passed")

# RC8 cache compatibility and recovery.
with tempfile.TemporaryDirectory() as _dir:
    _path = Path(_dir) / "merged.txt"
    _urls = ["https://example.com/list"]
    _texts = ["||ads.example^\n##.ad"]
    _compiled, _hit = n.load_merged_cache(str(_path), _urls, _texts)
    if _hit or _compiled != n.compile_filterlists(_texts):
        raise RuntimeError("RC8 initial merge mismatch")
    _digest = _rc7_hashlib.sha256(b"darkelf-merge-v6-native\0")
    for _value in _urls + _texts:
        _encoded = _value.encode("utf-8")
        _digest.update(len(_encoded).to_bytes(8, "big"))
        _digest.update(_encoded)
    if not _path.read_text().startswith("! Darkelf source SHA256: " + _digest.hexdigest() + "\n"):
        raise RuntimeError("RC8 cache signature mismatch")
    if n.load_merged_cache(str(_path), _urls, _texts) != (_compiled, True):
        raise RuntimeError("RC8 cache hit mismatch")
    _path.write_text(_path.read_text() + "corrupt")
    if n.load_merged_cache(str(_path), _urls, _texts) != (_compiled, False):
        raise RuntimeError("RC8 cache recovery mismatch")
    if n.load_merged_cache(str(_path), _urls, ["||other.example^"])[1]:
        raise RuntimeError("RC8 stale cache accepted")
print("RC8 native merged-cache smoke tests passed")

# RC9 atomic policy updates and persistence snapshots.
_rc9 = n.NativeScriptShield("invalid", ["trusted.example"], ["blocked.example"])
if _rc9.settings_snapshot() != ("standard", ["trusted.example"], ["blocked.example"]):
    raise RuntimeError("RC9 settings initialization mismatch")
if _rc9.update_mode("strict") != "strict":
    raise RuntimeError("RC9 mode update mismatch")
try:
    _rc9.update_mode("invalid")
except ValueError:
    pass
else:
    raise RuntimeError("RC9 invalid mode accepted")
if _rc9.mode != "strict":
    raise RuntimeError("RC9 invalid mode changed state")
if _rc9.update_permission("trusted.example", "temporary") != ([], ["blocked.example"]):
    raise RuntimeError("RC9 temporary permission persisted")
if not _rc9.allows_javascript("trusted.example"):
    raise RuntimeError("RC9 temporary permission lost")
if _rc9.update_permission("", "trusted") is not None:
    raise RuntimeError("RC9 invalid host accepted")
if _rc9.update_permission("blocked.example", "default") != ([], []):
    raise RuntimeError("RC9 permission reset mismatch")
print("RC9 native settings snapshot smoke tests passed")

print("Darkelf Native 1.1.0 stable smoke tests passed")

# RC1: exact output parity with the original Python script generator.
if _rc7_hashlib.sha256(n.build_scriptlet("main", False).encode()).hexdigest() != (
    "8d0a03a264a2aeac0161bad3c3c18d70112457702f932e62de28c43716c5b393"
):
    raise RuntimeError("Scriptlet output parity regression")
if _rc7_hashlib.sha256(n.build_scriptlet("main", True).encode()).hexdigest() != (
    "88128a326f20aff25853f3b7c3522d72f5ecd09e089a7baae90005ce3e47e25c"
):
    raise RuntimeError("Scriptlet output parity regression")
if _rc7_hashlib.sha256(n.build_scriptlet("application", False).encode()).hexdigest() != (
    "eebbc2101acae4ac80bf1df3cba7e187ce5cb48f4269b87314059f6856194f7c"
):
    raise RuntimeError("Scriptlet output parity regression")
if _rc7_hashlib.sha256(n.build_scriptlet("application", True).encode()).hexdigest() != (
    "11a0b137a39d6421d7da0c84e59bba7f74594f942e3aa6b43df79066567980ca"
):
    raise RuntimeError("Scriptlet output parity regression")
try:
    n.build_scriptlet("invalid", False)
except ValueError:
    pass
else:
    raise RuntimeError("Invalid scriptlet world accepted")
print("1.2.0 RC1 scriptlet parity tests passed")

# RC2 registration plan parity.
for _enabled in (False, True):
    for _main in (False, True):
        for _debug in (False, True):
            _worlds = (["application", "main"] if _main else ["application"]) if _enabled else []
            _expected = [
                (f"DarkelfAntiAdblockV5-{world}-{phase}", world, phase, n.build_scriptlet(world, _debug))
                for world in _worlds
                for phase in ("creation", "ready")
            ]
            if n.injection_plan(_enabled, _main, _debug) != _expected:
                raise RuntimeError("RC2 registration plan regression")
for _flag in ("1", " TRUE ", "yes", "ON"):
    if not n.flag_enabled(_flag):
        raise RuntimeError("RC2 flag regression")
for _flag in ("", "0", "false", "other"):
    if n.flag_enabled(_flag):
        raise RuntimeError("RC2 disabled flag regression")
print("1.2.0 RC2 injection plan tests passed")

# RC3 Canvas policy boundaries.
for host, path, session, expected in (
    ("", "", [], "blocked"),
    ("WWW.GITHUB.COM.", "", [], "trusted"),
    ("fakegithub.com", "", [], "blocked"),
    ("google.com", "", [], "compatible"),
    ("duckduckgo.com", "", [], "protected"),
    ("browserleaks.com", "/proxy", [], "protected"),
    ("browserleaks.com", "/", [], "blocked"),
    ("example.com", "", ["example.com"], "trusted"),
    ("sub.example.com", "", ["example.com"], "blocked"),
):
    if n.canvas_mode(host, path, session) != expected:
        raise RuntimeError(f"Canvas mode mismatch: {host} {path}")
print("1.2.0 RC3 Canvas policy tests passed")

# RC4 byte-for-byte fingerprint script parity.
for _kind, _digest in (
    ("hardware", "6006f83abdde6d99d60cd5c9590c3cbcddd233fcca4de70f106ae77c84eb487d"),
    ("webgl", "c2e296509df9524f2d5f3bc399edb08aa385b83e57fdfae06050aef9c3c0befe"),
    ("audio", "9ce3b0a8be67f447975fbbb40678513dd4833ad30de70c6e8a1f03599025ef14"),
    ("battery", "b2e4f7c5bf7786121c50eb5602334424d982f6a41d5ff17019806cb16eb573b1"),
    ("font", "1f6eed11d07497f94e04998c8436e3cfad58d9eebb41b2126223ca2f077a99bb"),
    ("concurrency", "82d4de57b8e7503196d97e0a74e3c95ccf90b9cb7119bb72de84c9db1882a575"),
    ("environment", "aeca47165d70f8bd57b356040b26f731fee51830a0a88afebb2a2e891f71d386"),
):
    if _rc7_hashlib.sha256(n.fingerprint_script(_kind).encode()).hexdigest() != _digest:
        raise RuntimeError(f"RC4 fingerprint script mismatch: {_kind}")
try:
    n.fingerprint_script("unknown")
except ValueError:
    pass
else:
    raise RuntimeError("RC4 unknown script accepted")
print("1.2.0 RC4 fingerprint script parity tests passed")

# RC5 video script byte parity.
if n.video_adblock_name() != "darkelf-original-video-adblock-v1":
    raise RuntimeError("RC5 video script name mismatch")
if _rc7_hashlib.sha256(n.video_adblock_script().encode()).hexdigest() != (
    "c93b7f5fa1789203ec0de66576d4f2d1de07b9e623e2f7c846bd178fc2cc0c99"
):
    raise RuntimeError("RC5 video script parity mismatch")
print("1.2.0 RC5 video script parity tests passed")

# RC6 shared registration parity.
for _enabled in (False, True):
    for _main in (False, True):
        for _debug in (False, True):
            _expected = [(*entry, False) for entry in n.injection_plan(_enabled, _main, _debug)]
            if n.native_script_plan("anti_adblock", _enabled, _main, _debug) != _expected:
                raise RuntimeError("RC6 anti-adblock registration mismatch")
if n.native_script_plan("video", False, False, False):
    raise RuntimeError("RC6 disabled video registration")
if n.native_script_plan("video", True, False, False) != [
    (n.video_adblock_name(), "main", "creation", n.video_adblock_script(), False)
]:
    raise RuntimeError("RC6 video registration mismatch")
try:
    n.native_script_plan("unknown", True, False, False)
except ValueError:
    pass
else:
    raise RuntimeError("RC6 unknown family accepted")
print("1.2.0 RC6 shared script runtime tests passed")

if n.sentinel_passive_hits("/canvas?x=phish", "/canvas", "x=phish", "https://example.org/canvas?x=phish", ["canvas"]) != (
    False,
    False,
    True,
    False,
    ["canvas"],
):
    raise AssertionError("Passive indicator parity failed")
if n.sentinel_intrusion_hits(
    "/example?alpha=beta", "/example&alpha=beta", [("first", ["beta", "alpha"])], ["alpha", "alp"]
) != ([("first", "beta"), ("first", "alpha")], ["alpha"], []):
    raise AssertionError("Intrusion ordering failed")
if "<svg" not in n.native_icon_svg("left", "#A855F7", 22):
    raise AssertionError("Native icon SVG missing")
print("Darkelf Native 1.4.0 regression smoke tests passed")

# 1.4.0 PQ byte parity (also runs under python -O).
for _seed in (b"", b"a", bytes(range(32))):
    _url = b"https://example.org/"
    _parts = [b"A", b"1", b"B", b"2"]
    _bucket = b"123456"
    if n.pq_fingerprint_native(_url, _parts, _bucket, _seed) != (
        _rc7_hashlib.sha3_512(_url + b"".join(_parts) + _bucket + _seed).hexdigest()
    ):
        raise RuntimeError("PQ fingerprint mismatch")
    for _counter in (0, 1, 2**64 - 1):
        if n.pq_chain_native(_seed, _url, _counter) != (
            _rc7_hashlib.sha3_512(_seed + _url + _counter.to_bytes(8, "big")).digest()
        ):
            raise RuntimeError("PQ chain mismatch")
    if n.pq_canvas_seed_native(_seed) != int.from_bytes(_seed[:4], "big"):
        raise RuntimeError("PQ canvas seed mismatch")
print("Darkelf Native 1.4.0 PQ parity tests passed")

# 1.5.0 bounded window parity, including exact boundaries and clock reversal.

_windows = n.NativeAnomalyWindows()
_track = _window_deque(maxlen=50)
_req = _window_deque(maxlen=3502)
for _now in [0.0] * 3600 + [1.0, 2.0, 1.5, 4.0]:
    _track.append(_now)
    if _windows.tracker_count(_now) != sum(1 for _t in _track if _now - _t < 2):
        raise RuntimeError("Tracker window mismatch")
    while _req and _now - _req[0] >= 1.0:
        _req.popleft()
    _req.append(_now)
    if _windows.request_count(_now) != len(_req):
        raise RuntimeError("Request window mismatch")
print("Darkelf Native 1.5.0 anomaly window parity passed")

# Filter compatibility regression checks (also active under python -O).
for modifier in ("rewrite=blank", "method=POST", "to=other.test", "match-case", "popup"):
    for prefix in ("", "@@"):
        rule = prefix + "||ads.test^$" + modifier
        if rule in n.compile_filterlists([rule]) or len(n.NativeFilterEngine(rule)) != 0:
            raise RuntimeError("Unsupported modifier survived: " + rule)
engine = n.NativeFilterEngine("||ads.test^$xhr,3p,domain=site.test|~excluded.site.test")
for host, kind, third, expected in (
    ("site.test", "xmlhttprequest", True, True),
    ("site.test", "image", True, False),
    ("site.test", "xmlhttprequest", False, False),
    ("excluded.site.test", "xmlhttprequest", True, False),
):
    if engine.evaluate("https://ads.test/a", host, kind, third)[0] != expected:
        raise RuntimeError("Filter alias/domain regression")

# Native startup policy: explicit checks also run under python -O.
if any(flag in n.chromium_startup_flags().split() for flag in ("--disable-http2", "--disable-quic")):
    raise RuntimeError("Networking defaults unexpectedly restricted")
flags = n.configure_chromium_flags("--disable-http2 --disable-quic --disable-http2 --disable-quic", False).split()
if flags.count("--disable-http2") != 1 or flags.count("--disable-quic") != 1 or len(flags) != 9:
    raise RuntimeError("Native default flag regression")
if "--disable-http2" in n.configure_chromium_flags("", True).split():
    raise RuntimeError("HTTP/2 opt-out regression")
for bad in ("--no-sandbox", "--ignore-certificate-errors", "--disable-web-security"):
    try:
        n.configure_chromium_flags(bad, False)
    except ValueError:
        pass
    else:
        raise RuntimeError("Unsafe flag accepted: " + bad)
# The native initializer uses Python's os.environ directly; no child process needed.
keys = ("QTWEBENGINE_CHROMIUM_FLAGS", "DARKELF_HTTP2")
saved = {key: os.environ.get(key) for key in keys}
try:
    for mode in (None, "auto", "enabled", "disabled"):
        os.environ["QTWEBENGINE_CHROMIUM_FLAGS"] = ""
        os.environ.pop("DARKELF_HTTP2", None)
        if mode is not None:
            os.environ["DARKELF_HTTP2"] = mode
        flags = n.initialize_chromium_flags()
        if flags != os.environ["QTWEBENGINE_CHROMIUM_FLAGS"] or ("--disable-http2" in flags.split()) != (mode == "disabled"):
            raise RuntimeError("Native startup environment regression")
        if "--disable-quic" in flags.split():
            raise RuntimeError("QUIC unexpectedly disabled")
finally:
    for key, value in saved.items():
        if value is None:
            os.environ.pop(key, None)
        else:
            os.environ[key] = value
print("Native 4.6.2 startup policy checks passed")


# Native privacy migration: exact source parity.

_privacy_expected = {
    "letterboxing": "540704b76e9c856b1f2631c8fd0afaa6846c7b24d0bf956a0d147b9da92c3114",
    "webrtc": "b12201a6ad45117b7b1ba291b5a1869ad789a878a17e65b43d58b8e2518e0dea",
    "webrtc_sdp": "53cbad2e9c3110710517c6b2bb5852d504b0b1f14bdf9642f38f6dea70db711f",
    "geolocation": "901fd4cca4ab7195860a0979d6d91e06560b5816a6da0d58bad1069d6e36249f",
    "human_verification": "78d143e42dd82a7b2517c3ea52f264741325f0be7efb4631cf1a5815289c74ba",
    "resize_observer": "23cc6f24d0d02a9b1a0c5016cc5e43a4ab38d4a159ce9607539b2bcbc65362a6",
    "youtube_environment": "1dce59beeaad370dda1e66aeb84f41f594a5dc94c59eeb62366efdbc3bc20bc0",
}
for _kind, _expected in _privacy_expected.items():
    _actual = _privacy_hashlib.sha256(_privacy_native.fingerprint_script(_kind).encode("utf-8")).hexdigest()
    if not (_actual == _expected):
        raise AssertionError(f"Privacy script changed: {_kind}")


# Native compatibility guard source parity.

_guard_cases = [
    ([], "console.log('test');", "03999a2952bf82df354ead73b5b32d26ca1a3315379c1bdcddeb14535e5cf063"),
    (["google.com", "github.com"], "(() => {})();", "31dd1827bbccb47d2db85e8c2eecdd56957f0bdc4b4c356087086632198c5f5d"),
    (["z.example", "a.example"], "const value = {x: 1};", "f9bbe57596668b2b85c577e1eb0ffaa13a2cb53e9d27dd8ba7c6070a9b369bac"),
    (["example.com"], "", "9c827096a7691eb6007b871863978ad06f7d19eebb925ead640e31162f3c5c4f"),
    (
        ["é.example", "例.example", "😀.example"],
        "/* Unicode */",
        "28315d380ad92f828b1fef5ee02ad3852dfff2164bafdfdd4ccf032454a0717b",
    ),
    (
        ['quote".example', "back\\slash.example"],
        "/* escaping */",
        "2853af6f129a48bbb4034dff4a0e8b87c5cd9775dc862f9344766ca0d7646a38",
    ),
    (
        ["line\nbreak", "tab\tvalue", "\x7f"],
        "/* controls */",
        "acd342a3559b091f2615762b09889d8c5cdeedecf16d01eaef9ad0f0a8280fd8",
    ),
    (["example.com"], "const text = '${value}';", "091864fb8b836071c584d7804a3877ea53ca833f5d7578661dd30793299016ed"),
]
for _domains, _script, _expected in _guard_cases:
    _result = _guard_native.privacy_guard_script(_script, _domains)
    if not (_guard_hashlib.sha256(_result.encode("utf-8")).hexdigest() == _expected):
        raise AssertionError(
            "Regression check failed: _guard_hashlib.sha256(_result.encode('utf-8')).hexdigest() == _expected"
        )
print("Native compatibility guard parity passed")


# Native canvas generation: exact source parity.

_canvas_cases = [
    (0, [], [], "577249a612a9fa2efcbdb3ba19f92d2d89d1d4d5e283610d54105fe38bfb8606"),
    (1, ["github.com"], [], "fc2811ad679f9ff30fd8a391a01d2de8266e954de7fbd1fda381d6b85bb0641a"),
    (42, ["github.com", "apple.com"], ["example.com"], "a8bdeef2a297cbff3b0f58432922483d534e505842ecf6f399bc016d2f1b8777"),
    (4294967295, ["google.com"], ["test.example"], "9969395ae8eb5bb0cc89fda2182b2afe58590f5d910de2d8d04521e23d32f8d7"),
    (2147483648, ["z.example", "a.example"], [], "e22b4fb6bbe6914f16cecab21ebcadf7c281a4de964bc2a512278a8d47b29da0"),
    (
        123456789,
        ["github.com", "github.com"],
        ["example.com"],
        "879a7d840fdad7bd015548464cd8fc2e99ae3722b50c2d9eec3d5fbe07ab49d8",
    ),
    (999, ["é.example", "例.example"], ["😀.example"], "8a1526ed8190fb4951870edbb766b0c0bdca2335ea36fdbb498425eb438f64c1"),
    (100, ['quote".example'], ["back\\slash.example"], "4395f7fff79a8771dd1a6369646bf8e476d7466246119a87a5897ec97556026e"),
    (200, [], ["a.example", "a.example"], "e7af462abd856f07a584801af11e7addb6c773d9c5446d2c0f728bbcd31cc689"),
    (300, ["github.com"], ["github.com", "example.com"], "f15dd8a70ac11545d871daeb7a4d03045b620d64c9ba14cea50b0e30bd3c4111"),
]
for _seed, _trusted, _session, _expected in _canvas_cases:
    _result = _canvas_native.privacy_canvas_script(_seed, _trusted, _session)
    if not (_canvas_hashlib.sha256(_result.encode("utf-8")).hexdigest() == _expected):
        raise AssertionError(
            "Regression check failed: _canvas_hashlib.sha256(_result.encode('utf-8')).hexdigest() == _expected"
        )
print("Native canvas generation parity passed")


# Native iframe and global UA exact-source parity.

_iframe_cases = [
    ("MacIntel", "6c8251bcd3f5ddda0fdfc26a1b7e85dba06d709ba152d9f807ff466aac119eec"),
    ("Win32", "0c795482a941a5d290c7e1709cd228d613c274fa5f71031195b210140c7dcdda"),
    ("Linux x86_64", "64b8572367ef06dd7f54fd775f83d0be7a7b429de8e623efba660a40b55620ce"),
    ("Linux aarch64", "5dc83dfe985d36d9133b7a1591879ac175c3986cb5d4b2fc6a6c8352cb8529bc"),
    ("Linux", "227b4479586a5929a2f5c8a3825b2800ccda7042a6cd0eccdb509cf64e8f4940"),
    ('Unicode-例-😀-"\\', "2bc56ebfed0f42ea6eb2bca099013f4a853988d35b1c89cfbcfce6261f4e54b1"),
]

for _platform, _expected in _iframe_cases:
    _script = _phase2_native.privacy_iframe_script(_platform)
    if not (_phase2_hashlib.sha256(_script.encode("utf-8")).hexdigest() == _expected):
        raise AssertionError(
            "Regression check failed: _phase2_hashlib.sha256(_script.encode('utf-8')).hexdigest() == _expected"
        )

print("Native iframe harmonization parity passed")

_ua_cases = [
    (
        "Darwin",
        (
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 1'
            '0_15_7) AppleWebKit/537.36 (KHTML, like '
            'Gecko) Chrome/140.0.0.0 Safari/537.36'
        ),
        "07dbeb45e3aa0747e95040133424ae75cd2d761c3a73bb62f72711ec48a2faa1",
    ),
    (
        "Windows",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36",
        "1914da4f541a34f27ba1cfbc6d74e1e76edcff8a4c74af298e94a09eea057c9f",
    ),
    (
        "Linux",
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36",
        "60c53bfd68d66e53f3461ddfe558576bb7d3fa56e78fb4bca51b1d78b7feb2bb",
    ),
    (
        "FreeBSD",
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36",
        "60c53bfd68d66e53f3461ddfe558576bb7d3fa56e78fb4bca51b1d78b7feb2bb",
    ),
    (
        "OpenBSD",
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36",
        "60c53bfd68d66e53f3461ddfe558576bb7d3fa56e78fb4bca51b1d78b7feb2bb",
    ),
    (
        "",
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36",
        "60c53bfd68d66e53f3461ddfe558576bb7d3fa56e78fb4bca51b1d78b7feb2bb",
    ),
]

for _system, _expected_ua, _expected_hash in _ua_cases:
    _ua, _script = _phase2_native.privacy_global_ua_script(_system)
    if not (_ua == _expected_ua):
        raise AssertionError("Regression check failed: _ua == _expected_ua")
    if not (_phase2_hashlib.sha256(_script.encode("utf-8")).hexdigest() == _expected_hash):
        raise AssertionError(
            "Regression check failed: _phase2_hashlib.sha256(_script.encode('utf-8')).hexdigest() == _expected_hash"
        )

print("Native global user-agent parity passed")


# Native privacy policy: original Python decision parity.

_policy_cases = [
    (
        "blocked",
        False,
        {
            "canvas_mode": "blocked",
            "canvas_readback": "disabled",
            "canvas_js": "scheduled",
            "webrtc_js": "scheduled",
            "webgl_js": "inactive",
            "native_webrtc": "not_verified",
            "native_webgl": "not_verified",
        },
    ),
    (
        "blocked",
        True,
        {
            "canvas_mode": "blocked",
            "canvas_readback": "disabled",
            "canvas_js": "bypassed",
            "webrtc_js": "bypassed",
            "webgl_js": "inactive",
            "native_webrtc": "not_verified",
            "native_webgl": "not_verified",
        },
    ),
    (
        "protected",
        False,
        {
            "canvas_mode": "protected",
            "canvas_readback": "enabled",
            "canvas_js": "scheduled",
            "webrtc_js": "scheduled",
            "webgl_js": "inactive",
            "native_webrtc": "not_verified",
            "native_webgl": "not_verified",
        },
    ),
    (
        "protected",
        True,
        {
            "canvas_mode": "protected",
            "canvas_readback": "enabled",
            "canvas_js": "bypassed",
            "webrtc_js": "bypassed",
            "webgl_js": "inactive",
            "native_webrtc": "not_verified",
            "native_webgl": "not_verified",
        },
    ),
    (
        "compatible",
        False,
        {
            "canvas_mode": "compatible",
            "canvas_readback": "enabled",
            "canvas_js": "scheduled",
            "webrtc_js": "scheduled",
            "webgl_js": "inactive",
            "native_webrtc": "not_verified",
            "native_webgl": "not_verified",
        },
    ),
    (
        "compatible",
        True,
        {
            "canvas_mode": "compatible",
            "canvas_readback": "enabled",
            "canvas_js": "bypassed",
            "webrtc_js": "bypassed",
            "webgl_js": "inactive",
            "native_webrtc": "not_verified",
            "native_webgl": "not_verified",
        },
    ),
    (
        "trusted",
        False,
        {
            "canvas_mode": "trusted",
            "canvas_readback": "enabled",
            "canvas_js": "bypassed",
            "webrtc_js": "scheduled",
            "webgl_js": "inactive",
            "native_webrtc": "not_verified",
            "native_webgl": "not_verified",
        },
    ),
    (
        "trusted",
        True,
        {
            "canvas_mode": "trusted",
            "canvas_readback": "enabled",
            "canvas_js": "bypassed",
            "webrtc_js": "bypassed",
            "webgl_js": "inactive",
            "native_webrtc": "not_verified",
            "native_webgl": "not_verified",
        },
    ),
]

for _mode, _compatibility, _expected in _policy_cases:
    _actual = _policy_native.privacy_policy_status(_mode, _compatibility)
    if not (_actual == _expected):
        raise AssertionError("Regression check failed: _actual == _expected")
    if not (list(_actual) == list(_expected)):
        raise AssertionError("Regression check failed: list(_actual) == list(_expected)")

print("Native privacy status parity passed")

_domain_cases = [
    ("example.com", "example.com", True),
    ("www.example.com", "example.com", True),
    ("notexample.com", "example.com", False),
    ("example.com.evil.org", "example.com", False),
    ("EXAMPLE.COM", "example.com", True),
    ("example.com.", "example.com", True),
    ("example.com...", "example.com.", True),
    ("example.com", ".example.com", False),
    (".example.com", "example.com", True),
    ("", "example.com", False),
    ("example.com", "", False),
    (None, "example.com", False),
    ("example.com", None, False),
    (None, None, False),
    (".", ".", False),
    ("ÉXAMPLE.COM", "éxample.com", True),
    ("sub.例.example", "例.example", True),
]

for _host, _domain, _expected in _domain_cases:
    if not (_policy_native.privacy_host_matches_domain(_host, _domain) == _expected):
        raise AssertionError(
            "Regression check failed: _policy_native.privacy_host_matches_domain(_host, _domain) == _expected"
        )

print("Native privacy domain matching parity passed")


# Phase 4A: compatibility policy regression tests.

_protected_domains = (
    "youtube.com",
    "youtube-nocookie.com",
    "youtu.be",
    "googlevideo.com",
    "youtubei.googleapis.com",
    "ytimg.com",
    "youtube.googleapis.com",
)


def _original_procedural_allowed(host):
    host = host.lower().rstrip(".")
    return (
        bool(host)
        and not any(host == domain or host.endswith("." + domain) for domain in _protected_domains)
        and _compat_native.compatibility_site_policy(host) == "trusted-scriptlets-only"
    )


def _original_expanded_allowed(host, enabled, hosts):
    if enabled != "1":
        return False
    allowed = {h.strip().lower().rstrip(".") for h in hosts.split(",") if h.strip()}
    return host in allowed and _compat_native.compatibility_site_policy(host) == "trusted-scriptlets-only"


_compat_hosts = [
    "",
    ".",
    "example.com",
    "www.example.com",
    "EXAMPLE.COM",
    "example.com.",
    "example.com.evil.test",
    "notyoutube.com",
    "youtube.com.evil.test",
    "browserleaks.com",
    "github.com",
    "ÉXAMPLE.COM",
    "éxample.com",
]

for _domain in _protected_domains:
    _compat_hosts.extend(
        [
            _domain,
            "www." + _domain,
            _domain.upper(),
            _domain + ".",
            _domain + ".evil.test",
        ]
    )

for _host in _compat_hosts:
    if not (_compat_native.compatibility_procedural_allowed(_host) == _original_procedural_allowed(_host)):
        raise AssertionError(_host)

    for _flag in ["", "0", "1", "true", " 1"]:
        for _allowed in [
            "",
            "example.com",
            " EXAMPLE.COM. , github.com ",
            "youtube.com,googlevideo.com",
            "www.example.com",
            "éxample.com",
            ".,, ",
            _host,
        ]:
            if not (
                _compat_native.compatibility_expanded_allowed(_host, _flag, _allowed)
                == _original_expanded_allowed(_host, _flag, _allowed)
            ):
                raise AssertionError((_host, _flag, _allowed))

_compat_rules = [
    ("div", "has", ".ad"),
    ("div", "not", ".content"),
    ("div", "chain", "anything"),
    ("div", "has-text", "/advertisement/"),
    ("div", "has-text", "advertisement"),
    ("div", "has-text", ""),
    ("div", "upward", "2"),
    ("div", "matches-css", "display:none"),
    ("div", "min-text-length", "20"),
]

_expected_rules = [
    (base, op, arg) for base, op, arg in _compat_rules if op != "chain" and not (op == "has-text" and arg.startswith("/"))
]

if not (_compat_native.compatibility_filter_procedural(_compat_rules) == _expected_rules):
    raise AssertionError(
        "Regression check failed: _compat_native.compatibility_filter_procedural(_compat_rules) == _expected_rules"
    )

if not (_compat_native.compatibility_filter_procedural([]) == []):
    raise AssertionError("Regression check failed: _compat_native.compatibility_filter_procedural([]) == []")

print("PASS: Phase 4A compatibility policy parity")


# Phase 4B: exact compatibility script generation parity.

_compat_generation_fixtures = [
    (
        "compatibility_guard_source",
        ("example.com", "console.log('test');"),
        "24452a4a333382a511cbdfedb58f6c53a04b48b236228cb88c788357c79f1ccf",
    ),
    (
        "compatibility_guard_source",
        ("sub.example.com", ""),
        "b60f300f644d6c11534252e8275f4c2cf34611a01eb18385629f072f008e568d",
    ),
    ("compatibility_guard_source", ("", ""), "552fa37c31aec375d71db77d1a5410d96fd5039cf9e74850b941445650948909"),
    (
        "compatibility_guard_source",
        ("youtube.com", "void 0;"),
        "12983f14d45d27e298a44f2fc2d3fea36bf13a4167484fa11664a2be1151351c",
    ),
    (
        "compatibility_guard_source",
        ("éxample.com", "const value = '世界';"),
        "55488fe01c7d6f67bfa9c328a2464b39c8e87567347ee5d687cb160fc0ae72d1",
    ),
    (
        "compatibility_guard_source",
        ('quote"host', "const x = `${value}`;"),
        "9bf516816e81b740a3af706f2e423dcad019ee8ce2a39f4bc484b1037daf5ab0",
    ),
    (
        "compatibility_guard_source",
        ("example.com", "line1\nline2\t"),
        "81ccdb00d945a36a3008a6b10fcbd257036f4d12b7dc6727cd36c2c9c33b1fa9",
    ),
    (
        "compatibility_guard_source",
        ("example.com", "const x = '\\\\';"),
        "6147078702849aace4865cb5b703614321c0830b193d9b17e2da74ed2f25316e",
    ),
    (
        "compatibility_guard_source",
        ("example.com", "/* 😀 */"),
        "c17717816295e01010cd0bbae1f9fe1b2acc8ac4c28111b77090b6f242df2bec",
    ),
    (
        "compatibility_procedural_source",
        ([], "https://example.com/"),
        "00372e1ffd35db7b2e44e2a8320ebcdc3e63fd28bbbfc09d312ebd45448ed83c",
    ),
    (
        "compatibility_procedural_source",
        ([("div.ad", "has-text", "Sponsored")], "https://example.com/"),
        "6f6d79db3b4386aae25508ec821856534412d1f768ac8075e44ed3959838a2ab",
    ),
    (
        "compatibility_procedural_source",
        ([("div", "has", ".ad"), ("span", "not", ".safe")], "https://example.com/path?q=1"),
        "1bdc709a7aa32a96f3360393fff329cfd2877153fe158bcafca2bbdf16b28109",
    ),
    (
        "compatibility_procedural_source",
        ([("div", "matches-css", "display: none")], "https://example.com/"),
        "0b899e21cebbf6d2ff0656328c8425f80fae6803bbd9729b07b5aca6d678dba6",
    ),
    (
        "compatibility_procedural_source",
        ([("div", "upward", "2")], "https://example.com/"),
        "423e01945a63b9c9be6b1bf4aadecefbc56a7c7adf13216f054527655780247c",
    ),
    (
        "compatibility_procedural_source",
        ([("div", "has-text", "世界 😀")], "https://example.com/é"),
        "3d674f8350f6d0295c4c2d0a940191ef7f331daa69c00277d69cc7126f40be54",
    ),
    (
        "compatibility_procedural_source",
        ([('div[data-x="a"]', "has-text", "a\\b\n\t")], 'https://example.com/?q="test"'),
        "b9efff9d82561abdcb4903c50df7426aaf3b39c184ea479891b6e6c050be6528",
    ),
    (
        "compatibility_procedural_source",
        ([("div", "has-text", "\x00\x08\x0c\x7f")], "https://example.com/"),
        "344e8ba5cb1068fbc0309e87d2a22f07a1d6820335320cab630805d8d2e6b454",
    ),
    (
        "compatibility_expanded_source",
        (
            "example.com",
            (
                "(()=>{const s=document.createElement('st"
                'yle\');s.textContent="[data-sponsored=tru'
                'e]{display:none!important}";(document.he'
                'ad||document.documentElement)?.append(s)'
                ';})();'
            ),
        ),
        "295f976c2ac8ccdcb963c51925ef8529a873995dca997c611575016b96fbc1d5",
    ),
    (
        "compatibility_expanded_source",
        (
            "sub.example.com",
            (
                "(()=>{const s=document.createElement('st"
                'yle\');s.textContent="[data-sponsored=tru'
                'e]{display:none!important}";(document.he'
                'ad||document.documentElement)?.append(s)'
                ';})();'
            ),
        ),
        "a844f0b7ff9c05afe2e0b86b09c860b89af12ca928c03b62d6232bb670fb2bc8",
    ),
    (
        "compatibility_expanded_source",
        (
            "éxample.com",
            (
                "(()=>{const s=document.createElement('st"
                'yle\');s.textContent="[data-sponsored=tru'
                'e]{display:none!important}";(document.he'
                'ad||document.documentElement)?.append(s)'
                ';})();'
            ),
        ),
        "d5aa23d0b8d12182a21beaf86367ecf7e5a28d932749beb8c228b1517b47b8d7",
    ),
    (
        "compatibility_expanded_source",
        (
            "youtube.com",
            (
                "(()=>{const s=document.createElement('st"
                'yle\');s.textContent="[data-sponsored=tru'
                'e]{display:none!important}";(document.he'
                'ad||document.documentElement)?.append(s)'
                ';})();'
            ),
        ),
        "c5c2fae7b3c299a047d1201d81f05896a268494e561eacdcc7ae8ab8d83f3df6",
    ),
    (
        "compatibility_expanded_source",
        (
            "example.com",
            (
                "(()=>{const s=document.createElement('st"
                'yle\');s.textContent="[data-sponsored=tru'
                'e]{display:none!important}";(document.he'
                'ad||document.documentElement)?.append(s)'
                ';})();\n'
            ),
        ),
        None,
    ),
    (
        "compatibility_expanded_source",
        (
            "example.com",
            (
                "(()=>{const s=document.createElement('st"
                'yle\');s.textContent="[data-ad-slot]{disp'
                'lay:none!important}";(document.head||doc'
                'ument.documentElement)?.append(s);})();'
            ),
        ),
        "3c0534ac22d958c332efa0b3f35e3653b3e4c957dd1089b748d5696c42e24542",
    ),
    (
        "compatibility_expanded_source",
        (
            "sub.example.com",
            (
                "(()=>{const s=document.createElement('st"
                'yle\');s.textContent="[data-ad-slot]{disp'
                'lay:none!important}";(document.head||doc'
                'ument.documentElement)?.append(s);})();'
            ),
        ),
        "734ddb1c238f5d1ffb017b53b7197f1249661c9dd9413fbfefcd7e32d3d9f444",
    ),
    (
        "compatibility_expanded_source",
        (
            "éxample.com",
            (
                "(()=>{const s=document.createElement('st"
                'yle\');s.textContent="[data-ad-slot]{disp'
                'lay:none!important}";(document.head||doc'
                'ument.documentElement)?.append(s);})();'
            ),
        ),
        "a4787bdb07dfc477129b373ab185ee1780632a5cfcf0066f5cafba7599d0859c",
    ),
    (
        "compatibility_expanded_source",
        (
            "youtube.com",
            (
                "(()=>{const s=document.createElement('st"
                'yle\');s.textContent="[data-ad-slot]{disp'
                'lay:none!important}";(document.head||doc'
                'ument.documentElement)?.append(s);})();'
            ),
        ),
        "5e6b6d0fe5b9e79c5d590c24440cd4174c46428789740a2119686ca1bddd1066",
    ),
    (
        "compatibility_expanded_source",
        (
            "example.com",
            (
                "(()=>{const s=document.createElement('st"
                'yle\');s.textContent="[data-ad-slot]{disp'
                'lay:none!important}";(document.head||doc'
                'ument.documentElement)?.append(s);})();\n'
            ),
        ),
        None,
    ),
    ("compatibility_expanded_source", ("example.com", ""), None),
    ("compatibility_expanded_source", ("example.com", "alert(1)"), None),
    ("compatibility_expanded_source", ("example.com", "console.log('unaudited')"), None),
    ("compatibility_expanded_source", ("example.com", "(()=>{})();"), None),
]

for _name, _args, _expected in _compat_generation_fixtures:
    _result = getattr(_compat_native, _name)(*_args)

    if _expected is None:
        if _result is not None:
            raise AssertionError((_name, _args))
    else:
        if not (isinstance(_result, str)):
            raise AssertionError((_name, _args))

        _digest = _compat_hashlib.sha256(_result.encode("utf-8")).hexdigest()

        if not (_digest == _expected):
            raise AssertionError((_name, _args, _digest, _expected))

print(
    "PASS: Phase 4B exact script parity:",
    len(_compat_generation_fixtures),
    "fixtures",
)


# Phase 4C: native compatibility dispatch planning parity.
def _original_document_policy(scheme, host, url, path):
    if scheme not in ("http", "https"):
        return None

    host = host.lower().rstrip(".")

    if not host or _compat_native.compatibility_bypass(url, host, host):
        return None

    return (
        host,
        _compat_native.compatibility_site_policy(host),
        _compat_native.youtube_compatibility_class(host, path),
    )


for _scheme in ("http", "https", "file", "data", "about", "ftp"):
    for _host in (
        "",
        ".",
        "example.com",
        "WWW.Example.COM.",
        "éxample.com",
        "youtube.com",
        "www.youtube.com",
        "youtube-nocookie.com",
        "youtu.be",
        "googlevideo.com",
        "youtubei.googleapis.com",
        "ytimg.com",
        "youtube.googleapis.com",
        "browserleaks.com",
        "www.browserleaks.com",
        "browseraudit.com",
        "browseraudit.org",
        "browserbench.org",
        "speedometer.dev",
        "motionmark.io",
        "jetstream2.net",
        "web-platform-tests.org",
        "youtube.com.evil.test",
        "browserleaks.com.evil.test",
    ):
        for _path in ("/", "/api/player", "/youtubei/v1/player"):
            _url = f"{_scheme}://{_host}{_path}"

            if not (
                _compat_native.compatibility_document_policy(_scheme, _host, _url, _path)
                == _original_document_policy(_scheme, _host, _url, _path)
            ):
                raise AssertionError((_scheme, _host, _path))

_compat_plan_rules = [
    "",
    "example.com##+js(darkelf-hide-ad-labels)",
    "example.com##+js(darkelf-hide-sponsored)",
    "example.com##+js(darkelf-hide-ad-slots)",
    "example.com##div.ad:has-text(Sponsored)",
    "example.com##div:has(.ad)",
    "example.com##div.ad:has-text(/Sponsored|Promoted/):not(.safe):upward(1)",
    "example.com##+js(eval,alert)",
    "example.com##+js(darkelf-hide-sponsored)\nexample.com#@#+js(darkelf-hide-sponsored)",
    "example.com##+js(darkelf-hide-ad-labels)\nexample.com##div.ad:has-text(Sponsored)",
    "example.com##+js(darkelf-hide-sponsored)\nexample.com##+js(darkelf-hide-ad-slots)",
]

for _host in (
    "example.com",
    "sub.example.com",
    "example.com.evil.test",
    "youtube.com",
    "googlevideo.com",
    "ytimg.com",
):
    for _rules in _compat_plan_rules:
        _url = f"https://{_host}/"

        _expected_expanded = []

        for _program in _compat_native.expanded_scriptlets(_host, _rules):
            _generated = _compat_native.compatibility_expanded_source(_host, _program)
            if _generated is not None:
                _expected_expanded.append(_generated)

        if not (_compat_native.compatibility_expanded_plan(_host, _rules) == _expected_expanded):
            raise AssertionError((_host, _rules))

        for _flag in ("0", "1", "", "true"):
            _legacy = _compat_native.compatibility_scriptlets(_host, _rules)

            _expected_legacy = list(_legacy)

            if _flag == "1" and _compat_native.compatibility_procedural_allowed(_host):
                _selected = [
                    (base, op, arg)
                    for base, op, arg in _compat_native.procedural_rules(_host, _rules)
                    if op != "chain" and not (op == "has-text" and arg.startswith("/"))
                ]

                if _selected:
                    _expected_legacy.append(_compat_native.compatibility_procedural_source(_selected, _url))

            _expected_legacy = [_compat_native.compatibility_guard_source(_host, item) for item in _expected_legacy]

            if not (_compat_native.compatibility_legacy_plan(_host, _url, _rules, _legacy, _flag) == _expected_legacy):
                raise AssertionError((_host, _rules, _flag))

print("PASS: Phase 4C compatibility dispatch planning parity")


# Phase 5A: native MiniAI evaluation parity.
import darkelf_native as _phase5_native  # noqa: E402

_phase5_old = _phase5_native.NativeSentinelState()
_phase5_new = _phase5_native.NativeSentinelState()

_phase5_patterns = [
    ("sql_injection", ["test-sql-indicator"]),
    ("xss", ["test-xss-indicator"]),
    ("malware", ["test-malware-indicator"]),
    ("phishing", ["test-phishing-indicator"]),
]

_phase5_tools = ["test-tool"]
_phase5_domains = ["tracker.example"]
_phase5_tlds = [".tk", ".ml"]

for _round in range(5):
    for _focus in (
        "/ordinary?#",
        "/test-sql-indicator?#",
        "/test-xss-indicator?#",
        "/test-malware-indicator?#",
        "/test-phishing-indicator?#",
        "/test-tool?#",
        "/test-toolkit?#",
        "/test-xss-indicator/test-malware-indicator?#",
    ):
        for _domain in (
            "example.com",
            "tracker.example",
            "sub.tracker.example",
            "tracker.example.invalid",
            "example.tk",
            "",
        ):
            _matches, _tools, _regex = _phase5_native.sentinel_intrusion_hits(
                _focus,
                _focus,
                _phase5_patterns,
                _phase5_tools,
            )

            _expected = _phase5_old.classify_intrusion(
                _matches,
                _tools,
                _regex,
                _domain,
                _phase5_domains,
                _phase5_tlds,
            )

            _actual = _phase5_new.evaluate_intrusion(
                _focus,
                _focus,
                _domain,
                _phase5_patterns,
                _phase5_tools,
                _phase5_domains,
                _phase5_tlds,
            )

            if not (_actual == _expected):
                raise AssertionError("Regression check failed: _actual == _expected")
            if not (_phase5_old.intrusion_attempts == _phase5_new.intrusion_attempts):
                raise AssertionError(
                    "Regression check failed: _phase5_old.intrusion_attempts == _phase5_new.intrusion_attempts"
                )
            if not (_phase5_old.threat_score() == _phase5_new.threat_score()):
                raise AssertionError("Regression check failed: _phase5_old.threat_score() == _phase5_new.threat_score()")

for _risk in ("low", "medium", "high", "critical"):
    for _threats in (
        [],
        ["TRACKER"],
        ["DOMAIN_CACHE"],
        ["FINGERPRINT:canvas"],
        ["INTRUSION:test"],
        ["malware"],
        ["EXPLOIT"],
        ["TOOL:test"],
        ["ANOMALY:REQUEST_FLOOD"],
        ["TRACKER", "intrusion:test"],
    ):
        _expected = _risk == "critical" and any(
            kw in t.upper() for t in _threats for kw in ("INTRUSION", "MALWARE", "EXPLOIT", "TOOL")
        )

        if not (_phase5_new.critical_event_eligible(_risk, _threats) == _expected):
            raise AssertionError("Regression check failed: _phase5_new.critical_event_eligible(_risk, _threats) == _expected")

for _domain in (
    "",
    "youtube.com",
    "www.youtube.com",
    "youtube.com.invalid",
    "example.com",
    "gstatic.com",
):
    for _path in (
        "/",
        "/index.html",
        "/image.png",
        "/style.css",
        "/image.png.html",
        "/font.woff2",
    ):
        _trusted = ["youtube.com", "gstatic.com"]
        _extensions = [".png", ".css", ".woff2"]

        _expected = any(_phase5_native.sentinel_domain_matches(_domain, candidate) for candidate in _trusted) or any(
            _path.endswith(ext) for ext in _extensions
        )

        if not (_phase5_new.anomaly_exempt(_domain, _path, _trusted, _extensions) == _expected):
            raise AssertionError(
                "Regression check failed: _phase5_new.anomaly_exempt(_domain, _path, _trusted, _extensions) == _expected"
            )

print("PASS: Phase 5A native MiniAI evaluation parity")


# Phase 5B: trusted homepage authentication parity.
from collections import deque as _homepage_deque  # noqa: E402
from hashlib import sha256 as _homepage_sha256  # noqa: E402
from urllib.parse import (  # noqa: E402
    quote_from_bytes as _homepage_quote,
    unquote_to_bytes as _homepage_unquote,
)

_homepage_state = _phase5_native.NativeSentinelState()
_homepage_reference = _homepage_deque(maxlen=64)
_homepage_header = b"data:text/html;charset=utf-8,"


def _homepage_register(html):
    digest = _homepage_sha256(html.encode("utf-8")).digest()
    if digest not in _homepage_reference:
        _homepage_reference.append(digest)
    _homepage_state.register_homepage(html)


def _homepage_expected(encoded):
    header, separator, payload = encoded.partition(b",")
    if not separator or header.lower() != b"data:text/html;charset=utf-8":
        return False
    return _homepage_sha256(_homepage_unquote(payload)).digest() in _homepage_reference


def _homepage_check(encoded):
    if not (_homepage_state.is_trusted_homepage(encoded) == _homepage_expected(encoded)):
        raise AssertionError(encoded)


_homepage_documents = [
    "",
    "<html>Darkelf</html>",
    "<html>Tiếng Việt</html>",
    "<html>日本語</html>",
    "<html>🔒</html>",
    "a+b",
    "a b",
    "a,b",
    "%",
    "%2",
    "%GG",
    "%2G",
    "%20",
    "%2520",
    "\x00",
    "\r\n",
    "é",
]

for _html in _homepage_documents:
    _homepage_register(_html)

for _html in _homepage_documents:
    _payload = _html.encode("utf-8")
    _quoted = _homepage_quote(_payload, safe="").encode("ascii")

    _homepage_check(_homepage_header + _quoted)
    _homepage_check(_homepage_header.upper() + _quoted)
    _homepage_check(_homepage_header + _payload)

for _encoded in (
    b"",
    b"data:text/html;charset=utf-8",
    b"data:text/html,",
    b"data:text/html;charset=utf-8;base64,",
    b"data:text/plain;charset=utf-8,",
    b"data:text/html;charset=utf-8 ,",
    b" data:text/html;charset=utf-8,",
    b"https://example.com/",
    _homepage_header + b"%GG",
    _homepage_header + b"%2",
    _homepage_header + b"%2G",
    _homepage_header + b"%00",
    _homepage_header + b"%ff",
    _homepage_header + b"\xff",
    _homepage_header + b"%c3%a9",
    _homepage_header + b"%C3%A9",
    _homepage_header + b"a+b",
    _homepage_header + b"a%20b",
    _homepage_header + b"%2520",
    _homepage_header + b"%252520",
    _homepage_header + b"unregistered document",
):
    _homepage_check(_encoded)

# Verify exact capacity, FIFO eviction and duplicate behaviour.
_homepage_state = _phase5_native.NativeSentinelState()
_homepage_reference.clear()

for _index in range(64):
    _homepage_register(f"homepage-{_index}")

_homepage_register("homepage-0")
_homepage_register("homepage-64")

if not (not _homepage_state.is_trusted_homepage(_homepage_header + b"homepage-0")):
    raise AssertionError("Regression check failed: not _homepage_state.is_trusted_homepage(_homepage_header + b'homepage-0')")

if not (_homepage_state.is_trusted_homepage(_homepage_header + b"homepage-1")):
    raise AssertionError("Regression check failed: _homepage_state.is_trusted_homepage(_homepage_header + b'homepage-1')")

if not (_homepage_state.is_trusted_homepage(_homepage_header + b"homepage-64")):
    raise AssertionError("Regression check failed: _homepage_state.is_trusted_homepage(_homepage_header + b'homepage-64')")

for _index in range(65):
    _homepage_check(_homepage_header + f"homepage-{_index}".encode())

# Additional eviction cycles.
for _index in range(65, 150):
    _homepage_register(f"homepage-{_index}")

    for _probe in range(_index + 1):
        _homepage_check(_homepage_header + f"homepage-{_probe}".encode())

# Separate Sentinel instances must not share trusted digests.
_homepage_other = _phase5_native.NativeSentinelState()

if not (not _homepage_other.is_trusted_homepage(_homepage_header + b"homepage-149")):
    raise AssertionError(
        "Regression check failed: not _homepage_other.is_trusted_homepage(_homepage_header + b'homepage-149')"
    )

print("PASS: Phase 5B homepage authentication parity")
print("PASS: UTF-8 and percent decoding")
print("PASS: Malformed data URL rejection")
print("PASS: 64-entry FIFO capacity")
print("PASS: Duplicate registration behaviour")
print("PASS: Independent Sentinel instances")


# Phase 5C: exact native threat report parity.
from urllib.parse import urlparse  # noqa: E402


def _phase5c_reference_report(self):
    stats = self.get_statistics()
    uptime_min = stats["uptime_seconds"] / 60
    if self._native_state.panic_mode_active:
        lockdown_status = "🚨 PANIC"
    elif stats["lockdown"]["active"]:
        lockdown_status = "🔴 LOCKDOWN"
    else:
        lockdown_status = "🟢 STANDBY"
    sorted_domains = self._native_state.domain_report(
        [urlparse(url).netloc or "unknown" for url in self._native_state.event_urls()]
    )
    report = (
        f"\n"
        f"╔══════════════════════════════════════════════════════════╗\n"
        f"║         DARKELF MiniAI - THREAT REPORT                   ║\n"
        f"╚══════════════════════════════════════════════════════════╝\n"
        f"Session Uptime:     {uptime_min:.1f} min\n"
        f"Total Events:       {stats['total_events']}\n"
        f"Unique Domains:     {stats['unique_domains']}\n"
        f"Lockdown Status:    {lockdown_status}\n"
        f"THREAT SUMMARY:\n"
        f"├─ Trackers:        {stats['threats']['trackers']}\n"
        f"├─ Suspicious:      {stats['threats']['suspicious']}\n"
        f"├─ Malware:         {stats['threats']['malware']}\n"
        f"├─ Exploits:        {stats['threats']['exploits']}\n"
        f"├─ Intrusions:      {stats['threats']['intrusions']}\n"
        f"├─ HTTP Blocks:     {stats['threats'].get('http_blocks', 0)}\n"
        f"└─ Fingerprinting:  {stats['threats']['fingerprinting']}\n"
        f"FINGERPRINTING DEFENSE STATUS:\n"
        f"├─ Canvas:          {stats['fingerprinting_apis']['canvas']} attempts → NOISE\n"
        f"├─ WebGL:           {stats['fingerprinting_apis']['webgl']} attempts → SPOOFED\n"
        f"├─ Audio:           {stats['fingerprinting_apis']['audio']} attempts → ZEROED\n"
        f"├─ Font:            {stats['fingerprinting_apis']['font']} attempts → HIDDEN\n"
        f"├─ Battery:         {stats['fingerprinting_apis']['battery']} attempts → SPOOFED\n"
        f"├─ Geolocation:     {stats['fingerprinting_apis']['geolocation']} attempts → BLOCKED\n"
        f"├─ Media Devices:   {stats['fingerprinting_apis']['media_devices']} attempts → EMPTY\n"
        f"└─ WebRTC:          {stats['fingerprinting_apis']['webrtc']} attempts → DISABLED\n"
        f"TOP 10 THREAT DOMAINS:\n"
    )
    for i, (dom, threats) in enumerate(sorted_domains[:10], 1):
        tracker_icon = "🔴" if threats["trackers"] > 0 else "⚪"
        fp_icon = "🟡" if threats["fingerprinting"] > 0 else "⚪"
        malware_icon = "🚨" if threats["malware"] > 0 else "⚪"
        intrusion_icon = "⛔" if threats["intrusions"] > 0 else "⚪"
        http_icon = "🔒" if threats["http_blocks"] > 0 else "⚪"
        risk_color = {"critical": "🔴", "high": "🟠", "medium": "🟡", "low": "⚪"}.get(threats["risk_level"], "⚪")
        report += (
            f"\n{i:2d}. {risk_color} {dom[:45]:<45}"
            f"\n    Track: {tracker_icon} {threats['trackers']:2d} | "
            f"FP: {fp_icon} {threats['fingerprinting']:2d} | "
            f"Mal: {malware_icon} {threats['malware']:2d} | "
            f"Intru: {intrusion_icon} {threats['intrusions']:2d} | "
            f"HTTP: {http_icon} {threats['http_blocks']:2d}"
        )
    report += f"\n\nRECENT HIGH-RISK EVENTS: {len(stats['recent_threats'])}"
    for event in stats["recent_threats"][-5:]:
        report += f"\n  • {event['datetime']} | {event['risk_level'].upper()} | {', '.join(event['threats'][:2])}"
    report += "\n" + "=" * 62
    if self._native_state.panic_mode_active:
        report += "\n  🚨 PANIC MODE ACTIVE - Browser compromised state"
    elif stats["lockdown"]["active"]:
        report += "\n  🔴 LOCKDOWN ACTIVE - All requests blocked"
    else:
        report += "\n  ✅ No fingerprint leaks. All tracker attempts defended."
    report += "\n" + "=" * 62
    return report


class _Phase5CReportFixture:
    def __init__(self, uptime):
        self._native_state = _phase5_native.NativeSentinelState()
        self.uptime = uptime
        self.fingerprint_apis = {
            "canvas": 0,
            "webgl": 0,
            "audio": 0,
            "font": 0,
            "battery": 0,
            "geolocation": 0,
            "media_devices": 0,
            "webrtc": 0,
        }

    def get_statistics(self):
        return self._native_state.statistics(self.uptime, 4, self.fingerprint_apis)

    def compare(self):
        domains = [urlparse(url).netloc or "unknown" for url in self._native_state.event_urls()]

        expected = _phase5c_reference_report(self)

        actual = self._native_state.threat_report(
            self.uptime,
            self.fingerprint_apis,
            domains,
        )

        if not (actual == expected):
            raise AssertionError((repr(expected), repr(actual)))


for _uptime in (
    0.0,
    1.0,
    3.0,
    9.0,
    30.0,
    60.0,
    90.0,
    123.45,
    3600.0,
    86400.0,
    -1.0,
    -60.0,
):
    _fixture = _Phase5CReportFixture(_uptime)

    _fixture.compare()

    _state = _fixture._native_state

    _state.tracker_hits = 25
    _state.suspicious_hits = 7
    _state.malware_hits = 2
    _state.exploit_attempts = 3
    _state.intrusion_attempts = 4
    _state.http_blocks_attempts = 12
    _state.fingerprint_attempts = 32

    for _index, _key in enumerate(_fixture.fingerprint_apis):
        _fixture.fingerprint_apis[_key] = _index + 1

    _fixtures = [
        ("example.com", ["TRACKER"], "medium"),
        ("example.com", ["FINGERPRINT:canvas"], "medium"),
        ("example.org", ["MALWARE"], "critical"),
        ("example.net", ["EXPLOIT"], "critical"),
        ("test.example", ["INTRUSION:test"], "high"),
        ("test.example", ["TOOL:test"], "critical"),
        ("http.example", ["HTTP_AUTO_UPGRADE"], "medium"),
        ("unicode-é.example", ["TRACKER"], "medium"),
        ("日本語.example", ["TRACKER"], "medium"),
        ("a" * 70 + ".example", ["TRACKER"], "medium"),
        ("empty.example", [], "low"),
    ]

    for _index, (_domain, _threats, _risk) in enumerate(_fixtures):
        _state.observe_domain(_domain)

        _state.record_event(
            f"https://{_domain}/",
            float(_index),
            "2026-12-24 10:00:00",
            _threats,
            _risk,
            None,
        )

        _fixture.compare()

    for _index in range(15):
        _domain = f"domain-{_index}.example"

        _state.observe_domain(_domain)

        _state.record_event(
            f"https://{_domain}/",
            float(_index + 20),
            "2026-12-24 10:01:00",
            ["TRACKER", "FINGERPRINT:canvas", "TEST"],
            "high",
            None,
        )

    _fixture.compare()

    _state.lockdown_active = True
    _fixture.compare()

    _state.panic_mode_active = True
    _fixture.compare()

    if not (_state.reset_panic_state(True)):
        raise AssertionError("Regression check failed: _state.reset_panic_state(True)")
    _state.clear_events()
    _fixture.compare()

print("PASS: Phase 5C exact threat report parity")
print("PASS: Unicode domain formatting")
print("PASS: Top-ten domain ranking")
print("PASS: Recent threat event ordering")
print("PASS: Standby, lockdown and panic reports")


# Phase 5D: native event coordination parity.

_defaults = _Phase5DState()

for _field in (
    "tracker_hits",
    "suspicious_hits",
    "malware_hits",
    "exploit_attempts",
    "fingerprint_attempts",
    "intrusion_attempts",
    "http_blocks_attempts",
):
    if not (getattr(_defaults, _field) == 0):
        raise AssertionError("Regression check failed: getattr(_defaults, _field) == 0")

if not (not _defaults.lockdown_active):
    raise AssertionError("Regression check failed: not _defaults.lockdown_active")
if not (not _defaults.panic_mode_active):
    raise AssertionError("Regression check failed: not _defaults.panic_mode_active")
if _defaults.lockdown_triggered_at is not None:
    raise AssertionError("Regression check failed: _defaults.lockdown_triggered_at is None")
if _defaults.panic_triggered_at is not None:
    raise AssertionError("Regression check failed: _defaults.panic_triggered_at is None")

print("PASS: Phase 5D native defaults")

# HTTP event parity and FIFO capacity.

_old = _Phase5DState()
_new = _Phase5DState()

_http_urls = [
    "http://example.com/",
    "http://example.org/path?q=http://example.net",
    "https://example.com/",
    "HTTP://example.com/",
    "http://unicode-é.example/日本語",
    "http://example.com/" + "a" * 100,
    "",
]

for _i in range(525):
    _url = _http_urls[_i % len(_http_urls)]
    _timestamp = float(_i + 100)
    _datetime = "2026-12-24 10:00:00"

    _expected = _url.replace("http://", "https://", 1)

    _old.http_blocks_attempts += 1

    _old.record_event(
        _url,
        _timestamp,
        _datetime,
        ["HTTP_AUTO_UPGRADE"],
        "medium",
        _expected,
    )

    _actual = _new.record_http_upgrade(
        _url,
        _timestamp,
        _datetime,
    )

    if not (_actual == _expected):
        raise AssertionError("Regression check failed: _actual == _expected")
    if not (_new.http_blocks_attempts == _old.http_blocks_attempts):
        raise AssertionError("Regression check failed: _new.http_blocks_attempts == _old.http_blocks_attempts")
    if not (_new.event_snapshot() == _old.event_snapshot()):
        raise AssertionError("Regression check failed: _new.event_snapshot() == _old.event_snapshot()")

if not (_new.event_count() == 500):
    raise AssertionError("Regression check failed: _new.event_count() == 500")

print("PASS: HTTP event and counter parity")
print("PASS: 500-event FIFO capacity")

# Network event ordering and critical decisions.

_old = _Phase5DState()
_new = _Phase5DState()

_event_cases = [
    ([], "low"),
    (["TRACKER"], "medium"),
    (["FINGERPRINT:canvas"], "medium"),
    (["ANOMALY:REQUEST_FLOOD"], "critical"),
    (["INTRUSION:test"], "high"),
    (["INTRUSION:test"], "critical"),
    (["MALWARE"], "critical"),
    (["EXPLOIT"], "critical"),
    (["TOOL:test"], "critical"),
    (["malware"], "critical"),
]

for _i in range(650):
    _threats, _risk = _event_cases[_i % len(_event_cases)]
    _timestamp = float(100 + _i)
    _url = f"https://example.com/{_i}"
    _datetime = "2026-12-24 10:00:00"

    _old.record_event(
        _url,
        _timestamp,
        _datetime,
        _threats,
        _risk,
        None,
    )

    _eligible = _old.critical_event_eligible(
        _risk,
        _threats,
    )

    _engaged, _panic = _old.record_critical(_timestamp, 60, 4, 8) if _eligible else (False, False)

    _actual = _new.record_network_event(
        _url,
        _timestamp,
        _datetime,
        _threats,
        _risk,
        60,
        4,
        8,
    )

    if not (_actual == (_eligible, _engaged, _panic)):
        raise AssertionError("Regression check failed: _actual == (_eligible, _engaged, _panic)")

    if _panic:
        if not (_old.engage_panic(_timestamp + 0.01) == _new.engage_panic(_timestamp + 0.01)):
            raise AssertionError(
                "Regression check failed: _old.engage_panic(_timestamp + 0.01) == _new.engage_panic(_timestamp + 0.01)"
            )

    if not (_old.event_snapshot() == _new.event_snapshot()):
        raise AssertionError("Regression check failed: _old.event_snapshot() == _new.event_snapshot()")
    if not (_old.lockdown_active == _new.lockdown_active):
        raise AssertionError("Regression check failed: _old.lockdown_active == _new.lockdown_active")
    if not (_old.panic_mode_active == _new.panic_mode_active):
        raise AssertionError("Regression check failed: _old.panic_mode_active == _new.panic_mode_active")
    if not (_old.lockdown_triggered_at == _new.lockdown_triggered_at):
        raise AssertionError("Regression check failed: _old.lockdown_triggered_at == _new.lockdown_triggered_at")
    if not (_old.panic_triggered_at == _new.panic_triggered_at):
        raise AssertionError("Regression check failed: _old.panic_triggered_at == _new.panic_triggered_at")

    if _i % 31 == 0:
        if not (_old.reset_panic_state(True) == _new.reset_panic_state(True)):
            raise AssertionError("Regression check failed: _old.reset_panic_state(True) == _new.reset_panic_state(True)")

print("PASS: Network event ordering")
print("PASS: Critical-event eligibility")
print("PASS: Lockdown and panic decision parity")

# Reset authorization parity.

for _authorized in (False, True):
    for _panic_active in (False, True):
        _old = _Phase5DState()
        _new = _Phase5DState()

        for _state in (_old, _new):
            _state.record_event(
                "https://example.com/",
                100.0,
                "2026-12-24 10:00:00",
                ["TRACKER"],
                "medium",
                None,
            )

            _state.lockdown_active = True
            _state.lockdown_triggered_at = 100.0
            _state.panic_mode_active = _panic_active

        _expected = _old.reset_lockdown_state(_authorized)

        if _expected:
            _old.clear_events()

        _actual = _new.reset_lockdown_and_events(_authorized)

        if not (_actual == _expected):
            raise AssertionError("Regression check failed: _actual == _expected")
        if not (_new.event_snapshot() == _old.event_snapshot()):
            raise AssertionError("Regression check failed: _new.event_snapshot() == _old.event_snapshot()")
        if not (_new.lockdown_active == _old.lockdown_active):
            raise AssertionError("Regression check failed: _new.lockdown_active == _old.lockdown_active")
        if not (_new.panic_mode_active == _old.panic_mode_active):
            raise AssertionError("Regression check failed: _new.panic_mode_active == _old.panic_mode_active")
        if not (_new.lockdown_triggered_at == _old.lockdown_triggered_at):
            raise AssertionError("Regression check failed: _new.lockdown_triggered_at == _old.lockdown_triggered_at")

print("PASS: Authorized reset parity")
print("PASS: Unauthorized reset preserves state")
print("PASS: Phase 5D native event coordination")


# ===== Phase 6A interceptor policy parity =====



def _phase6_domain(host, domain):
    host = host.lower().strip(".")
    domain = domain.lower().strip(".")
    return host == domain or host.endswith("." + domain)


_phase6_hosts = [
    "",
    "example.com",
    "localhost",
    "127.0.0.1",
    "::1",
    "youtube.com",
    "www.youtube.com",
    "YOUTUBE.COM.",
    "youtu.be",
    "googlevideo.com",
    "cdn.googlevideo.com",
    "ytimg.com",
    "i.ytimg.com",
    "fakeyoutube.com",
    "youtube.com.example.org",
    "cdn.shopify.com",
    "CDN.SHOPIFY.COM.",
    "assets.cdn.shopify.com",
    "fakecdn.shopify.com",
    "cdn.shopify.com.example.org",
    "fsharetv.com",
    "www.fsharetv.com",
    "fakefsharetv.com",
    "adblock-tester.com",
    "www.adblock-tester.com",
    "fakeadblock-tester.com",
    "adblock-tester.com.example.org",
    "ADBLOCK-TESTER.COM",
    "adblock-tester.com.",
    "例子.example",
]

_phase6_types = [
    "document",
    "subdocument",
    "script",
    "stylesheet",
    "image",
    "xmlhttprequest",
    "websocket",
    "media",
    "font",
    "ping",
    "worker",
    "serviceworker",
    "csp_report",
    "prefetch",
    "object",
    "other",
    "",
    "unknown",
    "DOCUMENT",
]

_phase6_schemes = [
    "http",
    "https",
    "file",
    "data",
    "blob",
    "about",
    "qrc",
    "chrome",
    "view-source",
    "ftp",
    "",
    "HTTP",
]

_phase6_methods = [
    b"GET",
    b"POST",
    b"HEAD",
    b"OPTIONS",
    b"PUT",
    b"DELETE",
    b"get",
    b"",
    b"\xff",
]

_phase6_paths = [
    "",
    "/",
    "/shopifycloud/storefront-forms-hcaptcha/",
    "/shopifycloud/storefront-forms-hcaptcha/loader.js",
    "/SHOPIFYCLOUD/STOREFRONT-FORMS-HCAPTCHA/loader.js",
    "/shopifycloud/storefront-forms-hcaptcha",
    "/shopifycloud/other.js",
    "/prefix/shopifycloud/storefront-forms-hcaptcha/a",
    "/%73hopifycloud/storefront-forms-hcaptcha/",
]

_phase6_active = {
    "document",
    "subdocument",
    "xmlhttprequest",
    "websocket",
}

_phase6_video = (
    "youtube.com",
    "youtu.be",
    "googlevideo.com",
    "ytimg.com",
)

_phase6_count = 0

for host, path in _phase6_product(_phase6_hosts, _phase6_paths):
    expected = _phase6_domain(host, "cdn.shopify.com") and "/shopifycloud/storefront-forms-hcaptcha/" in path.lower()

    if not (n.interceptor_shopify_captcha(host, path) == expected):
        raise AssertionError((host, path))

    _phase6_count += 1

for resource in _phase6_types:
    if not (n.interceptor_monitor_request(resource) == (resource in _phase6_active)):
        raise AssertionError(
            "Regression check failed: n.interceptor_monitor_request(resource) == (resource in _phase6_active)"
        )

    if not (n.interceptor_observe_pq(resource) == (resource in _phase6_active or resource == "media")):
        raise AssertionError(
            (
                'Regression check failed: n.interceptor_o'
                'bserve_pq(resource) == (resource in _pha'
                "se6_active or resource == 'media')"
            )
        )

    _phase6_count += 2

for host, resource in _phase6_product(_phase6_hosts, _phase6_types):
    expected_media = _phase6_domain(host, "fsharetv.com") and resource == "media"

    if not (n.interceptor_media_allowed(host, resource) == expected_media):
        raise AssertionError("Regression check failed: n.interceptor_media_allowed(host, resource) == expected_media")

    expected_diagnostic = (host == "adblock-tester.com" or host.endswith(".adblock-tester.com")) and resource in {
        "script",
        "image",
        "subdocument",
        "xmlhttprequest",
        "other",
    }

    if not (n.interceptor_diagnostic_resource(host, resource) == expected_diagnostic):
        raise AssertionError(
            "Regression check failed: n.interceptor_diagnostic_resource(host, resource) == expected_diagnostic"
        )

    _phase6_count += 2

for host in _phase6_hosts:
    expected = _phase6_domain(host, "youtube.com") or _phase6_domain(host, "youtu.be")

    if not (n.interceptor_special_ua(host) == expected):
        raise AssertionError("Regression check failed: n.interceptor_special_ua(host) == expected")

    _phase6_count += 1

for scheme, host in _phase6_product(_phase6_schemes, _phase6_hosts):
    expected = scheme in ("http", "https") and not any(_phase6_domain(host, domain) for domain in _phase6_video[:3])

    if not (n.interceptor_removeparam_allowed(scheme, host) == expected):
        raise AssertionError("Regression check failed: n.interceptor_removeparam_allowed(scheme, host) == expected")

    _phase6_count += 1

# Exhaustive request replacement eligibility.
for scheme, resource, method, host, first in _phase6_product(
    _phase6_schemes,
    _phase6_types,
    _phase6_methods,
    _phase6_hosts,
    _phase6_hosts,
):
    expected = bool(
        scheme in ("http", "https")
        and resource in {"script", "stylesheet", "image"}
        and method == b"GET"
        and first
        and not any(_phase6_domain(h, d) for h in (host, first) for d in _phase6_video)
    )

    actual = n.interceptor_replacement_allowed(
        scheme,
        resource,
        method,
        host,
        first,
    )

    if not (actual == expected):
        raise AssertionError((scheme, resource, method, host, first, actual, expected))

    _phase6_count += 1

_phase6_urls = [
    "",
    "https://example.com/",
    "https://example.com/#tab=",
    "https://example.com/#tab=123",
    "https://example.com/#tab=one#tab=two",
    "https://example.com/#TAB=123",
    "https://example.com/#tab=%E2%9C%93",
    "https://example.com/#tab=" + "a" * 100,
    "https://example.com/#tab=" + "é" * 40,
    "https://example.com/#tab=" + "🚀" * 40,
    "https://example.com/#tab=" + "漢字" * 40,
    "https://example.com/#tab=abc?x=1",
    "#tab=#tab=",
]

for url in _phase6_urls:
    expected = url.split("#tab=")[-1][:32] if "#tab=" in url else "default"

    if not (n.interceptor_tab_id(url) == expected):
        raise AssertionError("Regression check failed: n.interceptor_tab_id(url) == expected")

    _phase6_count += 1

print(
    "PASS: Phase 6A interceptor policy parity:",
    f"{_phase6_count:,}",
    "cases",
)


# ===== Phase 6B filter runtime parity =====


_phase6b_hosts = [
    "",
    "example.com",
    "EXAMPLE.COM",
    "example.com.",
    "localhost",
    "localhost.localdomain",
    "127.0.0.1",
    "192.168.1.1",
    "::1",
    "2001:db8::1",
    "例子.example",
    "xn--bcher-kva.example",
    "bücher.example",
    "youtube.com",
    "googlevideo.com",
    " ",
]

_phase6b_resources = [
    None,
    "",
    "document",
    "subdocument",
    "script",
    "stylesheet",
    "image",
    "xmlhttprequest",
    "websocket",
    "media",
    "font",
    "object",
    "ping",
    "other",
    "csp_report",
    "DOCUMENT",
    "Document",
    "unknown",
    " ",
]

_phase6b_flags = [
    None,
    "",
    "0",
    "1",
    "2",
    "-1",
    "01",
    "true",
    "TRUE",
    "false",
    "yes",
    "no",
    "enabled",
    "disabled",
    " 1",
    "1 ",
    "1\n",
    "\t1",
    "１",
    "١",
]

_phase6b_cases = 0

for host in _phase6b_hosts:
    for resource in _phase6b_resources:
        expected = bool(host and resource and resource != "document")

        actual = _phase6b_native.filter_request_eligible(
            host,
            resource,
        )

        if not (actual == expected):
            raise AssertionError((host, resource, expected, actual))

        _phase6b_cases += 1

for flag in _phase6b_flags:
    expected = flag == "1"

    actual = _phase6b_native.filter_optional_engine_enabled(flag)

    if not (actual == expected):
        raise AssertionError((flag, expected, actual))

    _phase6b_cases += 1

print(f"PASS: Phase 6B filter runtime parity ({_phase6b_cases} cases)")


# ===== Phase 6C PQ coordination parity =====


_phase6c_cases = 0

_phase6c_seeds = [
    b"",
    b"abc",
    b"\x00" * 32,
    b"\xff" * 32,
    bytes(range(256)),
    "Darkelf Shadow CE".encode("utf-8"),
    "安全性・暗号化".encode("utf-8"),
]

for _length in range(1025):
    _phase6c_seeds.append(bytes(i % 256 for i in range(_length)))

for seed in _phase6c_seeds:
    expected = _phase6c_hashlib.sha3_512(seed).hexdigest()
    actual = _phase6c_native.pq_initial_chain(seed)

    if not (actual == expected):
        raise AssertionError("Regression check failed: actual == expected")
    if not (len(actual) == 128):
        raise AssertionError("Regression check failed: len(actual) == 128")
    if not (actual == actual.lower()):
        raise AssertionError("Regression check failed: actual == actual.lower()")

    _phase6c_cases += 1

print("PASS: Phase 6C exact SHA3-512 chain parity")

_phase6c_resources = [
    None,
    "",
    "document",
    "subdocument",
    "xmlhttprequest",
    "media",
    "script",
    "stylesheet",
    "image",
    "websocket",
    "font",
    "object",
    "ping",
    "other",
    "csp_report",
    "MEDIA",
    "XMLHttpRequest",
    " media",
    "media ",
    "unknown",
]

for resource in _phase6c_resources:
    expected = resource in (
        "xmlhttprequest",
        "subdocument",
        "media",
    )

    actual = _phase6c_native.pq_observation_allowed(resource)

    if not (actual == expected):
        raise AssertionError((resource, expected, actual))

    _phase6c_cases += 1

print("PASS: Phase 6C observation eligibility parity")

if not (hasattr(_phase6c_native.NativePQSession, "status_snapshot")):
    raise AssertionError("Regression check failed: hasattr(_phase6c_native.NativePQSession, 'status_snapshot')")

if not (hasattr(_phase6c_native.NativePQTabs, "status")):
    raise AssertionError("Regression check failed: hasattr(_phase6c_native.NativePQTabs, 'status')")

print("PASS: Native PQ status API availability")

print(f"PASS: Phase 6C PQ coordination parity ({_phase6c_cases} cases)")


# ===== Phase 6D storage policy parity =====


_phase6d_cases = 0


def _phase6d_original_holders(lines):
    holders = set()

    for line in lines:
        fields = line.split()

        if len(fields) >= 2:
            holders.add(f"{fields[0]} (PID {fields[1]})")

    return ", ".join(sorted(holders)) or "unknown process"


_phase6d_diagnostics = [
    [],
    [""],
    [" "],
    ["invalid"],
    ["Darkelf 123"],
    ["Darkelf 123 user /private/path"],
    ["WebEngine 456", "Darkelf 123"],
    ["Darkelf 123", "Darkelf 123"],
    ["Darkelf 123", "Darkelf 456"],
    ["Darkelf 10", "Darkelf 2"],
    ["  Darkelf   123  "],
    ["Darkelf\t123"],
    ["Darkelf\n123"],
    ["浏览器 123", "暗影 456"],
    ["Élf 123", "Elf 456"],
    ["Darkelf \ufffd"],
    ["\ufffd 123"],
    ["\x00 123"],
    ["invalid", "", "Darkelf 123"],
    ["Darkelf -1"],
    ["Darkelf unknown"],
    ["Darkelf 123 /secret/path"],
]

for lines in _phase6d_diagnostics:
    expected = _phase6d_original_holders(lines)
    actual = _phase6d_native.storage_lock_holders(lines)

    if not (actual == expected):
        raise AssertionError((lines, expected, actual))

    _phase6d_cases += 1

print("PASS: Storage diagnostic formatting parity")

# Exhaustive Unicode scalar whitespace classification.
# Surrogates are excluded because Rust strings require valid UTF-8.

_phase6d_unicode_cases = 0

for codepoint in range(0x110000):
    if 0xD800 <= codepoint <= 0xDFFF:
        continue

    character = chr(codepoint)
    lines = [f"Darkelf{character}123"]

    expected = _phase6d_original_holders(lines)
    actual = _phase6d_native.storage_lock_holders(lines)

    if not (actual == expected):
        raise AssertionError((hex(codepoint), expected, actual))

    _phase6d_unicode_cases += 1

_phase6d_cases += _phase6d_unicode_cases

print(f"PASS: Exhaustive Unicode scalar parity ({_phase6d_unicode_cases:,} cases)")

# Preserve the existing timestamp-to-filename conversion.

_phase6d_timestamps = [
    0,
    1,
    -1,
    1798070400,
    2147483647,
    2147483648,
    4294967295,
    4294967296,
    2**63 - 1,
    -(2**63),
    10**100,
    -(10**100),
]

_phase6d_timestamps.extend(range(-1000, 1001))

for timestamp in _phase6d_timestamps:
    expected = f"darkelf_snapshot_{timestamp}.png"

    actual = _phase6d_native.snapshot_filename(str(timestamp))

    if not (actual == expected):
        raise AssertionError("Regression check failed: actual == expected")

    _phase6d_cases += 1

print("PASS: Snapshot filename parity")

# Verify that diagnostic formatting omits trailing path fields.

if not (_phase6d_native.storage_lock_holders(["Darkelf 123 user /private/secret/profile"]) == "Darkelf (PID 123)"):
    raise AssertionError(
        (
            'Regression check failed: _phase6d_native'
            ".storage_lock_holders(['Darkelf 123 user"
            " /private/secret/profile']) == 'Darkelf "
            "(PID 123)'"
        )
    )

print("PASS: Storage diagnostic path omission")

print(f"PASS: Phase 6D storage policy parity ({_phase6d_cases:,} cases)")


# ===== Phase 6E navigator platform parity =====



def _phase6e_original_platform(system, machine, fallback):
    machine = machine.lower()

    if system == "Darwin":
        return "MacIntel"

    if system == "Windows":
        return "Win32"

    if system == "Linux":
        if "aarch64" in machine or "arm" in machine:
            return "Linux aarch64"
        if "x86_64" in machine or "amd64" in machine:
            return "Linux x86_64"
        return "Linux"

    return fallback


_phase6e_systems = [
    "Darwin",
    "Windows",
    "Linux",
    "FreeBSD",
    "OpenBSD",
    "NetBSD",
    "Android",
    "SunOS",
    "AIX",
    "CYGWIN_NT",
    "darwin",
    "windows",
    "linux",
    "LINUX",
    " Linux",
    "Linux ",
    "",
    "Unknown",
    "未知",
    "Linux\x00",
]

_phase6e_machines = [
    "aarch64",
    "AARCH64",
    "arm",
    "ARM",
    "arm64",
    "ARM64",
    "armv7l",
    "armv8l",
    "x86_64",
    "X86_64",
    "amd64",
    "AMD64",
    "i386",
    "i686",
    "x86",
    "riscv64",
    "ppc64le",
    "s390x",
    "mips64",
    "loongarch64",
    "arm-amd64",
    "amd64-arm",
    "x86_64-aarch64",
    "aarch64-x86_64",
    "custom-arm-platform",
    "custom-amd64-platform",
    " arm64 ",
    "amd64\x00",
    "ARM\u0130",
    "架构",
    "",
    "unknown",
]

_phase6e_fallbacks = [
    "darwin",
    "win32",
    "linux",
    "freebsd",
    "openbsd",
    "custom-platform",
    "",
    "未知",
    "platform\x00",
]

_phase6e_cases = 0

for system, machine, fallback in _phase6e_product(
    _phase6e_systems,
    _phase6e_machines,
    _phase6e_fallbacks,
):
    expected = _phase6e_original_platform(system, machine, fallback)

    actual = _phase6e_native.navigator_platform_value(
        system,
        machine.lower(),
        fallback,
    )

    if not (actual == expected):
        raise AssertionError((system, machine, fallback, expected, actual))

    _phase6e_cases += 1

print(f"PASS: Phase 6E navigator platform parity ({_phase6e_cases:,} cases)")
