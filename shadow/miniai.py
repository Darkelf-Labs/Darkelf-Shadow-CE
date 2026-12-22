# Copyright Darkelf Shadow CE contributors.
# SPDX-License-Identifier: LGPL-3.0-only

# shadow/miniai.py

import time
from collections import deque
from hashlib import sha256
from urllib.parse import urlparse, unquote, unquote_to_bytes

from darkelf_native import (
    NativeSentinelState,
    NativeAnomalyWindows,
    sentinel_domain_matches,
    sentinel_high_risk_tld,
    sentinel_token_present,
    sentinel_passive_hits,
    sentinel_intrusion_hits,
)


class DarkelfMiniAISentinel:
    """
    Aggressive + Expanded Edition for Darkelf Shadow (PyQt5) - Enhanced for modern trackers,
    ClearURLs, AdGuard, full fingerprint monitoring, and advanced reporting.
    """

    MAX_URL_LENGTH = 2048
    CRITICAL_WINDOW_SECONDS = 60

    @property
    def tracker_hits(self):
        return self._native_state.tracker_hits

    @tracker_hits.setter
    def tracker_hits(self, value):
        self._native_state.tracker_hits = value

    @property
    def suspicious_hits(self):
        return self._native_state.suspicious_hits

    @suspicious_hits.setter
    def suspicious_hits(self, value):
        self._native_state.suspicious_hits = value

    @property
    def malware_hits(self):
        return self._native_state.malware_hits

    @malware_hits.setter
    def malware_hits(self, value):
        self._native_state.malware_hits = value

    @property
    def exploit_attempts(self):
        return self._native_state.exploit_attempts

    @exploit_attempts.setter
    def exploit_attempts(self, value):
        self._native_state.exploit_attempts = value

    @property
    def fingerprint_attempts(self):
        return self._native_state.fingerprint_attempts

    @fingerprint_attempts.setter
    def fingerprint_attempts(self, value):
        self._native_state.fingerprint_attempts = value

    @property
    def intrusion_attempts(self):
        return self._native_state.intrusion_attempts

    @intrusion_attempts.setter
    def intrusion_attempts(self, value):
        self._native_state.intrusion_attempts = value

    @property
    def http_blocks_attempts(self):
        return self._native_state.http_blocks_attempts

    @http_blocks_attempts.setter
    def http_blocks_attempts(self, value):
        self._native_state.http_blocks_attempts = value

    @property
    def lockdown_active(self):
        return self._native_state.lockdown_active

    @lockdown_active.setter
    def lockdown_active(self, value):
        self._native_state.lockdown_active = value

    @property
    def panic_mode_active(self):
        return self._native_state.panic_mode_active

    @panic_mode_active.setter
    def panic_mode_active(self, value):
        self._native_state.panic_mode_active = value

    @property
    def lockdown_triggered_at(self):
        return self._native_state.lockdown_triggered_at

    @lockdown_triggered_at.setter
    def lockdown_triggered_at(self, value):
        self._native_state.lockdown_triggered_at = value

    @property
    def panic_triggered_at(self):
        return self._native_state.panic_triggered_at

    @panic_triggered_at.setter
    def panic_triggered_at(self, value):
        self._native_state.panic_triggered_at = value

    def __init__(self):
        self._native_state = NativeSentinelState()
        self._trusted_homepages = deque(maxlen=64)
        self.enabled = True
        self._native_state.tracker_hits = 0
        self._native_state.suspicious_hits = 0
        self._native_state.malware_hits = 0
        self._native_state.exploit_attempts = 0
        self._native_state.fingerprint_attempts = 0
        self._native_state.intrusion_attempts = 0
        self._native_state.http_blocks_attempts = 0
        self.session_start = time.time()
        self.redirects = []
        # Aggressive lockdown!
        self._native_state.lockdown_active = False
        self.lockdown_threshold = 4  # 4 critical event triggers lockdown
        self._native_state.lockdown_triggered_at = None
        self._anomaly_windows = NativeAnomalyWindows()
        self.ui = None

        # --- Panic Mode ---
        self._native_state.panic_mode_active = False
        self.panic_threshold = 8  # number of critical events within window
        self._native_state.panic_triggered_at = None

        # --- Enhancements to reduce false positives ---
        # Only treat these as "tools" when they appear as separate tokens in path/query/fragment
        # (not as part of random words/domains).
        self.hacker_tools = [
            "nmap",
            "sqlmap",
            "metasploit",
            "burpsuite",
            "nikto",
            "dirbuster",
            "hydra",
            "wireshark",
            "tcpdump",
            "ettercap",
            "aircrack",
            "hashcat",
            "johntheripper",
            "cobalt",
            "mimikatz",
        ]

        # Intrusion patterns: keep your list, but we will apply smarter matching below.
        self.intrusion_patterns = {
            "sql_injection": ["union select", "or 1=1", "'; drop", "exec(", "script>"],
            # `onload=` is intentionally excluded here: modern CAPTCHA/API URLs
            # commonly use a benign ?onload=callback query parameter. DOM event
            # handler detection belongs in page/content inspection, not URL telemetry.
            "xss": ["<script", "javascript:", "onerror=", "eval("],
            "path_traversal": ["../", "..\\", "%2e%2e", "etc/passwd", "windows/system"],
            "command_injection": ["| cat", "; ls", "&& whoami", "cmd.exe", "/bin/bash"],
            "malware": ["ransomware", "cryptolocker", "wannacry", "trojan", "backdoor"],
            "exploit": ["metasploit", "shellcode", "exploit-db", "cve-", "0day"],
            "phishing": [
                "verify-account",
                "suspended-account",
                "confirm-identity",
                "urgent-action",
            ],
            "exfil": [
                "download.php?file=",
                "data:application/octet-stream",
                "data:text/plain;base64",
            ],
        }

        # Add AdGuard/clearurls-specific domains
        # Fix: "clearurls" is not a domain; keep it for URL keyword detection but not domain matching.
        # Fix: TLD markers (".tk" etc.) should match exact TLD, not substring anywhere in domain.
        self.high_risk_domains = [
            "doubleclick.net",
            "googlesyndication.com",
            "googleadservices.com",
            "adguard.com",
            "facebook.net",
            "scorecardresearch.com",
            "quantserve.com",
            "taboola.com",
            "outbrain.com",
            "criteo.com",
            "adnxs.com",
        ]
        self.high_risk_tlds = {".tk", ".ml", ".ga", ".cf", ".gq"}

        # Trusted high-traffic infrastructure (prevents false positives)
        self.trusted_cdn_domains = {
            "youtube.com",
            "ytimg.com",
            "googlevideo.com",
            "gstatic.com",
            "fonts.gstatic.com",
            "googleusercontent.com",
            "cloudflare.com",
            "cdnjs.cloudflare.com",
        }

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
        self.anomaly_threshold = 150  # Aggressive!
        self.flood_threshold = 3500

        # Static assets that should not trigger anomaly detection
        self.static_extensions = (
            ".svg",
            ".png",
            ".jpg",
            ".jpeg",
            ".webp",
            ".gif",
            ".woff",
            ".woff2",
            ".ttf",
            ".css",
            ".ico",
        )

        print("[MiniAI] Aggressive & Expanded Sentinel ready (threshold=4)")

    # --- Helper methods (new) ---
    def _safe_parse_url(self, url_norm: str):
        """
        Parse URL once and return (parsed, domain, path, query, fragment).
        This reduces false positives by applying stricter checks to path/query rather than entire URL string.
        """
        try:
            p = urlparse(url_norm)
            domain = (p.netloc or "").lower()
            path = (p.path or "").lower()
            query = (p.query or "").lower()
            fragment = (p.fragment or "").lower()
            return p, domain, path, query, fragment
        except Exception as e:
            print(e)
            return None, "", "", "", ""

    def _domain_matches(self, domain: str, candidate: str) -> bool:
        """
        True if domain is exactly candidate or a subdomain of it.
        Avoids substring false positives like 'notdoubleclick.net.example.com' containing 'doubleclick.net'.
        """
        return sentinel_domain_matches(domain, candidate)

    def _has_high_risk_tld(self, domain: str) -> bool:
        return sentinel_high_risk_tld(domain, sorted(self.high_risk_tlds))

    def _token_present(self, haystack: str, token: str) -> bool:
        return sentinel_token_present(haystack, token)

    def monitor_network(self, url, headers=None):

        if not self.enabled or not url:
            return

        if self._native_state.panic_mode_active:
            print("🚨 [MiniAI] PANIC MODE: All requests blocked:", str(url)[:80])
            return

        # AUTO-RELEASE LOCKDOWN AFTER 5 MINUTES
        if self._native_state.lockdown_active:
            print("[MiniAI] LOCKDOWN: Absolute block:", str(url)[:80])
            return

        now = time.time()

        # Normalize carefully: decode twice like you do, but keep within MAX_URL_LENGTH.
        url_norm = unquote(unquote(str(url)))[: self.MAX_URL_LENGTH]
        url_norm_l = url_norm.lower()

        parsed, domain, path, query, fragment = self._safe_parse_url(url_norm_l)

        event = {
            "url": url_norm_l,
            "timestamp": now,
            "datetime": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(now)),
            "threats": [],
            "risk_level": "low",
        }

        if self._native_state.observe_domain(domain):
            event["threats"].append("DOMAIN_CACHE")
        # -------------------------
        # 1) Intrusion pattern detection (reduced false positives)
        # -------------------------
        # Apply most string patterns to query+path+fragment, not full URL (domain can contain misleading substrings).
        focus = f"{path}?{query}#{fragment}"

        matches, tools, regex_hits = sentinel_intrusion_hits(
            focus, f"{path}&{query}#{fragment}", list(self.intrusion_patterns.items()), self.hacker_tools
        )
        threats, risk = self._native_state.classify_intrusion(
            matches, tools, regex_hits, domain, self.high_risk_domains, sorted(self.high_risk_tlds)
        )
        event["threats"].extend(threats)
        event["risk_level"] = risk

        # -------------------------
        # 3) Passive tracker/fingerprint/malware/exploit detection (reduced false positives)
        # -------------------------
        # Malware: require stronger context than just substring "trojan" etc anywhere.
        malware, exploit, phishing, tracker, fingerprint_hits = sentinel_passive_hits(
            focus, path, query, url_norm_l, list(self.fingerprint_apis)
        )
        tracker_burst = self._anomaly_windows.tracker_count(now) if tracker else 0
        threats, risk = self._native_state.classify_passive(
            (malware, exploit, phishing, tracker), fingerprint_hits, tracker_burst, event["risk_level"]
        )
        event["threats"].extend(threats)
        event["risk_level"] = risk
        for k in fingerprint_hits:
            self.fingerprint_apis[k] += 1

        last1s = self._anomaly_windows.request_count(now)
        trusted_domain = any(self._domain_matches(domain, d) for d in self.trusted_cdn_domains)
        is_static_asset = any(path.endswith(ext) for ext in self.static_extensions)
        threats, risk = self._native_state.classify_anomaly(
            (last1s, len(self.redirects)),
            (self.anomaly_threshold, self.flood_threshold),
            trusted_domain or is_static_asset,
            event["risk_level"],
        )
        event["threats"].extend(threats)
        event["risk_level"] = risk

        self._native_state.record_event(
            event["url"],
            event["timestamp"],
            event["datetime"],
            event["threats"],
            event["risk_level"],
            event.get("upgrade_to"),
        )

        # -------------------------
        # 5) Lockdown trigger
        # -------------------------
        real_attack = any(
            kw in t.upper() for t in event.get("threats", []) for kw in ("INTRUSION", "MALWARE", "EXPLOIT", "TOOL")
        )

        if event.get("risk_level") == "critical" and real_attack:
            engaged, panic = self._native_state.record_critical(
                now, self.CRITICAL_WINDOW_SECONDS, self.lockdown_threshold, self.panic_threshold
            )
            print("\n🔴 [MiniAI] CRITICAL threat detected!")
            print("Threats:", event.get("threats"))
            if engaged:
                print("🔒 Darkelf MiniAI LOCKDOWN ENGAGED")
            if panic:
                self.trigger_panic_mode("Multiple critical intrusion events")

            print("🛑 Event:", event)

    def on_http_blocked(self, url):

        https_url = url.replace("http://", "https://", 1)

        self._native_state.http_blocks_attempts += 1

        event = {
            "url": url,
            "timestamp": time.time(),
            "datetime": time.strftime("%Y-%m-%d %H:%M:%S"),
            "threats": ["HTTP_AUTO_UPGRADE"],
            "risk_level": "medium",
            "upgrade_to": https_url,
        }

        self._native_state.record_event(
            event["url"],
            event["timestamp"],
            event["datetime"],
            event["threats"],
            event["risk_level"],
            event.get("upgrade_to"),
        )

        print(f"[MiniAI] 🔒 HTTP upgraded: {url[:60]} → {https_url[:60]}")

    # Expanded statistics/report as passive mode
    def register_homepage(self, html):
        digest = sha256(html.encode("utf-8")).digest()
        if digest not in self._trusted_homepages:
            self._trusted_homepages.append(digest)

    def is_trusted_homepage(self, encoded_url):
        header, separator, payload = encoded_url.partition(b",")
        if not separator or header.lower() != b"data:text/html;charset=utf-8":
            return False
        return sha256(unquote_to_bytes(payload)).digest() in self._trusted_homepages

    def security_countdown(self):
        return self._native_state.security_remaining_seconds(time.time())

    def get_statistics(self):

        return self._native_state.statistics(time.time() - self.session_start, self.lockdown_threshold, self.fingerprint_apis)

    def get_threat_report(self):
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
        report = f"""
╔══════════════════════════════════════════════════════════╗
║         DARKELF MiniAI - THREAT REPORT                   ║
╚══════════════════════════════════════════════════════════╝
Session Uptime:     {uptime_min:.1f} min
Total Events:       {stats["total_events"]}
Unique Domains:     {stats["unique_domains"]}
Lockdown Status:    {lockdown_status}
THREAT SUMMARY:
├─ Trackers:        {stats["threats"]["trackers"]}
├─ Suspicious:      {stats["threats"]["suspicious"]}
├─ Malware:         {stats["threats"]["malware"]}
├─ Exploits:        {stats["threats"]["exploits"]}
├─ Intrusions:      {stats["threats"]["intrusions"]}
├─ HTTP Blocks:     {stats["threats"].get("http_blocks", 0)}
└─ Fingerprinting:  {stats["threats"]["fingerprinting"]}
FINGERPRINTING DEFENSE STATUS:
├─ Canvas:          {stats["fingerprinting_apis"]["canvas"]} attempts → NOISE
├─ WebGL:           {stats["fingerprinting_apis"]["webgl"]} attempts → SPOOFED
├─ Audio:           {stats["fingerprinting_apis"]["audio"]} attempts → ZEROED
├─ Font:            {stats["fingerprinting_apis"]["font"]} attempts → HIDDEN
├─ Battery:         {stats["fingerprinting_apis"]["battery"]} attempts → SPOOFED
├─ Geolocation:     {stats["fingerprinting_apis"]["geolocation"]} attempts → BLOCKED
├─ Media Devices:   {stats["fingerprinting_apis"]["media_devices"]} attempts → EMPTY
└─ WebRTC:          {stats["fingerprinting_apis"]["webrtc"]} attempts → DISABLED
TOP 10 THREAT DOMAINS:
"""
        for i, (dom, threats) in enumerate(sorted_domains[:10], 1):
            tracker_icon = "🔴" if threats["trackers"] > 0 else "⚪"
            fp_icon = "🟡" if threats["fingerprinting"] > 0 else "⚪"
            malware_icon = "🚨" if threats["malware"] > 0 else "⚪"
            intrusion_icon = "⛔" if threats["intrusions"] > 0 else "⚪"
            http_icon = "🔒" if threats["http_blocks"] > 0 else "⚪"
            risk_color = {
                "critical": "🔴",
                "high": "🟠",
                "medium": "🟡",
                "low": "⚪",
            }.get(threats["risk_level"], "⚪")
            report += (
                f"\n{i:2d}. {risk_color} {dom[:45]:<45}\n"
                f"    Track: {tracker_icon} {threats['trackers']:2d}"
                f" | FP: {fp_icon} {threats['fingerprinting']:2d}"
                f" | Mal: {malware_icon} {threats['malware']:2d}"
                f" | Intru: {intrusion_icon} {threats['intrusions']:2d}"
                f" | HTTP: {http_icon} {threats['http_blocks']:2d}"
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

    def is_locked_down(self):
        return self._native_state.lockdown_active

    def request_block_mode(self):
        return self._native_state.request_block_mode()

    def reset_lockdown(self, admin_override=False):
        if not self._native_state.reset_lockdown_state(bool(admin_override)):
            print("[MiniAI] Lockdown reset requires admin_override=True")
            return False
        self._native_state.clear_events()
        print("[MiniAI] 🟢 Lockdown reset - System restored")
        return True

    def trigger_panic_mode(self, reason="unknown"):
        if not self._native_state.engage_panic(time.time()):
            return
        print("\n🚨🚨🚨 DARKELF PANIC MODE ACTIVATED 🚨🚨🚨")
        print("Reason:", reason)
        print("All browser network activity halted.")
        print("User intervention required.\n")

    def reset_panic(self, admin_override=False):
        if not self._native_state.reset_panic_state(bool(admin_override)):
            print("[MiniAI] Panic reset requires admin_override=True")
            return False
        print("[MiniAI] 🟢 Panic mode cleared - system restored")
        return True

    def check_lockdown_timeout(self):
        lockdown, panic = self._native_state.expire_security_state(time.time())
        if lockdown:
            print("[MiniAI] 🟢 Lockdown auto-released")
        if panic:
            print("[MiniAI] 🟢 Panic auto-released")

    def shutdown(self):
        if not self.enabled:
            return
        # Reports remain available through get_threat_report(); shutdown
        # no longer emits the full session report to Terminal.
        self.enabled = False
