import tempfile
from pathlib import Path
import darkelf_native as n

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
    unified.evaluate_request("https://ads.test/a", "ads.test", "example.com", "image", "/a", "ads.test", "example.com")[0]
):
    raise AssertionError("Smoke test failed at original line 81")
if not (
    not unified.evaluate_request("https://ads.test/ok", "ads.test", "example.com", "image", "/ok", "ads.test", "example.com")[
        0
    ]
):
    raise AssertionError("Smoke test failed at original line 82")
if not (
    unified.evaluate_request(
        "https://example.com/ads/banner.png",
        "example.com",
        "example.com",
        "image",
        "/ads/banner.png",
        "example.com",
        "example.com",
    )
    == (True, "HIGH_CONFIDENCE_AD_ASSET")
):
    raise AssertionError("Smoke test failed at original line 85")
if not (
    unified.evaluate_request(
        "https://doubleclick.net/", "doubleclick.net", "example.com", "document", "/", "doubleclick.net", "example.com"
    )
    == (False, None)
):
    raise AssertionError("Smoke test failed at original line 94")
if not (
    unified.evaluate_request(
        "https://doubleclick.net/", "doubleclick.net", "example.com", "subdocument", "/", "doubleclick.net", "example.com"
    )
    == (True, "AD_SUBDOCUMENT: doubleclick.net")
):
    raise AssertionError("Smoke test failed at original line 97")
if not (
    unified.evaluate_request(
        "https://ads.test/a", "ads.test", "browserbench.org", "image", "/a", "ads.test", "browserbench.org"
    )
    == (False, None)
):
    raise AssertionError("Smoke test failed at original line 100")
print("1.0.0 stable migration smoke tests passed")
