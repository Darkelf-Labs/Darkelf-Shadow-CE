import tempfile
from pathlib import Path
import darkelf_native as n
s = n.compile_filterlists(['||ads.test^$script,third-party\n##.ad\n||ok.test^', '||ads.test^$badfilter,third-party,script'])
assert 'ads.test' not in s and '||ok.test^' in s
assert n.registrable_domain('a.b.co.uk') == 'b.co.uk'
assert n.third_party_check('a.github.io', 'b.github.io')
assert not n.third_party_check('a.example.com', 'b.example.com')
with tempfile.TemporaryDirectory() as d:
    p = Path(d) / 'compiled.txt'
    n.write_compiled_filter(str(p), s)
    assert p.read_text() == s
rule = r'/^https:\/\/(www\.)?[a-z0-9-]+\.[a-z]+(\.[a-z]+)?\/[A-Z0-9]{6}\/$/$script'
engine = n.NativeFilterEngine(rule)
assert len(engine) == 1
assert engine.evaluate('https://example.com/abc123/', 'site.test', 'script', True)[0]
assert not engine.evaluate('https://example.com/abc123/extra', 'site.test', 'script', True)[0]
assert not engine.evaluate('https://example.com/abc123/', 'site.test', 'image', True)[0]
assert rule in n.compile_filterlists([rule])
assert rule not in n.compile_filterlists([rule, rule + ',badfilter'])
c = n.CosmeticEngine("##.ad\n##.ad\nexample.com##.local\nexample.com#@#.ad\nother.test##.other\nexample.com#?#.unsupported")
assert len(c) == 3
assert '.ad {' not in c.css_for_host('sub.example.com')
assert '.local {' in c.css_for_host('sub.example.com')
assert '.ad {' in c.css_for_host('else.test')
assert '.unsupported' not in c.css_for_host('example.com')
assert n.policy_family_mask('WWW.YOUTUBE.COM') == 1
assert n.policy_family_mask('fbcdn.net') == (1 << 8) | (1 << 9)
assert n.policy_family_mask('notyoutube.com') == 0
assert n.policy_matches_host_group('a.example.com', ['example.com'])
assert not n.policy_matches_host_group('badexample.com', ['example.com'])
assert not n.policy_matches_host_group('A.EXAMPLE.COM', ['example.com'])
with tempfile.TemporaryDirectory() as d:
    p = Path(d) / 'subscription.txt'
    assert n.cache_needs_refresh(str(p), 86400)
    n.write_compiled_filter(str(p), '||example.test^')
    assert not n.cache_needs_refresh(str(p), 86400)
    import os
    os.utime(p, (1, 1))
    assert n.cache_needs_refresh(str(p), 86400)
assert n.supplemental_match('example.com', 'example.com', 'image', '/ads/banner.png') == 'HIGH_CONFIDENCE_AD_ASSET'
assert n.supplemental_match('example.com', 'example.com', 'image', '/banner/logo.png') is None
assert n.supplemental_match('cdn.test', 'example.com', 'script', '/bugsnag.js') == 'THIRD_PARTY_BUGSNAG_SDK'
assert n.supplemental_match('cdn.example.com', 'example.com', 'script', '/bugsnag.js') is None
assert n.supplemental_match('analytics.s3.amazonaws.com', 'example.com', 'script', '/x') == 'SUPPLEMENTAL_TRACKER_HOSTS: analytics.s3.amazonaws.com'
assert n.supplemental_match('example.com', 'adblocktester.pages.dev', 'script', '/ads.js') == 'ADBLOCK_TEST_BAIT: ads.js'
assert n.supplemental_match('example.com', 'example.com', 'script', '/ads.js') is None
assert n.compatibility_bypass('chrome://settings', 'settings', 'example.com')
assert n.compatibility_bypass('https://example.com/x', 'example.com', 'www.browserleaks.com')
assert n.compatibility_bypass('https://browserbench.org/x', 'browserbench.org', 'example.com')
assert not n.compatibility_bypass('https://notbrowserbench.org/x', 'notbrowserbench.org', 'example.com')
assert not n.compatibility_bypass('https://example.com/x', 'example.com', 'example.com')
for unsafe in ('file:///etc/passwd', 'http://127.0.0.1/', 'http://169.254.169.254/', 'http://localhost/', 'https://example.com:444/'):
    try:
        n.download_filter_list(unsafe, 1024)
    except ValueError:
        pass
    else:
        raise AssertionError(f'Unsafe URL accepted: {unsafe}')
assert n.request_policy('example.com', 'example.com', 'script', 'x.js', True, False) == (1, None)
assert n.request_policy('example.com', 'example.com', 'image', 'x.png', True, False) == (0, None)
assert n.request_policy('doubleclick.net', 'example.com', 'subdocument', '', False, True) == (2, 'AD_SUBDOCUMENT: doubleclick.net')
assert n.request_policy('doubleclick.net', 'example.com', 'image', '', False, True) == (2, 'HARD_TRACKER: doubleclick.net')
assert n.request_policy('cdn.example.net', 'example.com', 'ping', '', False, True) == (0, None)
assert n.request_policy('cdn.jsdelivr.net', 'example.com', 'script', 'video.js', False, True) == (1, None)
unified = n.NativeFilterEngine("||ads.test^$image,third-party\n@@||ads.test/ok^$image")
assert unified.evaluate_request('https://ads.test/a', 'ads.test', 'example.com', 'image', '/a', 'ads.test', 'example.com')[0]
assert not unified.evaluate_request('https://ads.test/ok', 'ads.test', 'example.com', 'image', '/ok', 'ads.test', 'example.com')[0]
assert unified.evaluate_request('https://example.com/ads/banner.png', 'example.com', 'example.com', 'image', '/ads/banner.png', 'example.com', 'example.com') == (True, 'HIGH_CONFIDENCE_AD_ASSET')
assert unified.evaluate_request('https://doubleclick.net/', 'doubleclick.net', 'example.com', 'document', '/', 'doubleclick.net', 'example.com') == (False, None)
assert unified.evaluate_request('https://doubleclick.net/', 'doubleclick.net', 'example.com', 'subdocument', '/', 'doubleclick.net', 'example.com') == (True, 'AD_SUBDOCUMENT: doubleclick.net')
assert unified.evaluate_request('https://ads.test/a', 'ads.test', 'browserbench.org', 'image', '/a', 'ads.test', 'browserbench.org') == (False, None)
print('1.0.0 stable migration smoke tests passed')
