# Copyright Darkelf Shadow CE contributors.
# SPDX-License-Identifier: LGPL-3.0-only

# Native-only Qt adapter. RC4 Rust filtering behavior retained.
import ipaddress
import os
import time
from functools import lru_cache
from urllib.parse import urlparse

from darkelf_native import (
    CosmeticEngine,
    NativeFilterEngine,
    RedirectEngine,
    RemoveParamEngine,
    core_subscription_urls,
    filter_site_key,
    filter_request_eligible,
    filter_optional_engine_enabled,
    load_merged_cache,
    subscription_cache_name,
    subscription_cache_needs_refresh,
    subscription_fetch_ordered,
    subscription_plan_metadata,
    subscription_refresh_count,
    subscription_unique_urls,
)
from PySide6.QtCore import QUrl


def _ascii(host):
    return host.lower().strip(".").encode("idna").decode("ascii")


@lru_cache(maxsize=8192)
def registrable_domain(host):
    """Return a conservative filter site key; unknown namespaces stay hosts.

    The historical API name is retained for callers. This is not a guarantee
    that the result is a registrable domain or a complete eTLD+1 calculation.
    """
    host = host or ""
    try:
        address = ipaddress.ip_address(host.strip("[]"))
    except ValueError:
        pass
    else:
        return str(address)
    try:
        host = _ascii(host)
    except UnicodeError:
        # Malformed IDNA must not crash a request interception callback.
        return host.lower().strip(".")
    return filter_site_key(host)


EASYLIST_URLS = core_subscription_urls()


# Cache location (safe, user-level)
EASYLIST_CACHE_DIR = os.path.join(os.path.expanduser("~"), ".darkelf", "filterlists")
os.makedirs(EASYLIST_CACHE_DIR, exist_ok=True)

# Darkelf's locally compiled subscription.
DARKELF_COMPILED_FILTER = os.path.join(
    EASYLIST_CACHE_DIR,
    "darkelf-standard.txt",
)


def _safe_host(u: str) -> str:
    try:
        return QUrl(u).host().lower()
    except Exception as e:
        print(e)
        return ""


class NativeFilterRuntime:
    def __init__(self):
        self._removeparam = None
        self._redirect = None
        self._native_engine = None
        self._native_cosmetic = None
        self.network_rules = range(0)
        self.cosmetic = {}
        self.last_matched_rule = None

    def _cache_path_for_url(self, url: str) -> str:
        return os.path.join(EASYLIST_CACHE_DIR, subscription_cache_name(url))

    def _should_refresh(self, path, url=None):
        return subscription_cache_needs_refresh(path, url)

    @staticmethod
    def _is_private_host(host: str) -> bool:
        """
        SSRF guard for the filter fetcher.
        Blocks loopback, link-local (including cloud metadata),
        private IPv4/IPv6, and other non-global IPs.
        """
        host = (host or "").strip("[]").lower()

        if not host or host in ("localhost", "localhost.localdomain"):
            return True

        try:
            ip = ipaddress.ip_address(host)
            return not ip.is_global
        except ValueError:
            return host.endswith(".local") or host.endswith(".internal")

    def _subscription_plan(self, url):
        path, refresh, cap = subscription_plan_metadata(EASYLIST_CACHE_DIR, url)
        allowed = True
        if refresh:
            try:
                parsed = urlparse(url)
                allowed = parsed.scheme in ("http", "https") and not self._is_private_host(parsed.hostname or "")
            except Exception as error:
                print("[Darkelf] Subscription refresh failed:", url, error)
                refresh = False
        return url, path, refresh, allowed, cap

    def fetch_lists(self, urls: list[str]) -> list[str]:
        unique_urls = subscription_unique_urls(urls)
        plans = [self._subscription_plan(url) for url in unique_urls]
        texts, warnings = subscription_fetch_ordered(urls, plans)
        for url, warning in warnings:
            print("[Darkelf] Subscription refresh failed:", url, warning)
        return texts

    def load_and_build(self, urls: list[str], progress=None):
        def stage(value, message):
            if progress is not None:
                progress(value, message)

        started = time.perf_counter()
        refresh_count = subscription_refresh_count(EASYLIST_CACHE_DIR, urls)
        stage(52, (f"Refreshing {refresh_count} filter lists..." if refresh_count else "Reading cached filter lists..."))
        texts = self.fetch_lists(urls)
        if filter_optional_engine_enabled(os.environ.get("DARKELF_REMOVEPARAM")):
            self._removeparam = RemoveParamEngine(texts)
            print(f"[Darkelf] Experimental removeparam: {len(self._removeparam)} rules")
        else:
            self._removeparam = None
        self._redirect = RedirectEngine(texts) if filter_optional_engine_enabled(os.environ.get("DARKELF_REDIRECT")) else None
        if self._redirect is not None:
            print(f"[Darkelf] Experimental redirect: {len(self._redirect)} rules")
        fetched = time.perf_counter()

        stage(56, "Checking merged filter cache...")
        compiled, cache_hit = load_merged_cache(DARKELF_COMPILED_FILTER, urls, texts)
        if not cache_hit:
            stage(57, "Merged updated filter lists")
        merged = time.perf_counter()
        stage(59, "Compiling filter rules...")
        self._native_engine = NativeFilterEngine(compiled)
        self._native_cosmetic = CosmeticEngine(compiled)
        if not hasattr(self._native_engine, "evaluate_request"):
            raise RuntimeError("Unified native request API required")
        self.network_rules = range(len(self._native_engine))
        self.cosmetic = {"*": range(len(self._native_cosmetic))}
        stage(63, "Native filter indexes ready")
        print("[Darkelf] Mandatory native filtering engines initialized")
        print(
            f"[Darkelf] Filter startup: lists={fetched - started:.2f}s, merge={merged - fetched:.2f}s, "
            f"parse={time.perf_counter() - merged:.2f}s"
        )
        print(
            f"[Darkelf] Compiled filter ready: {len(self.network_rules)} network rules, "
            f"{len(self._native_cosmetic)} cosmetic rules"
        )

    def replacement_resource(self, host, kind, path=None):
        if self._redirect is None:
            return None
        return self._redirect.replacement(host, kind, True, path)

    def clean_tracking_query(self, host, query, third_party=None):
        if self._removeparam is None:
            return query
        return self._removeparam.clean(host, query, third_party)

    def should_block(
        self,
        url: str,
        first_party_url: str,
        req_type: str | None = None,
        *,
        req_host: str | None = None,
        first_party_host: str | None = None,
        request_path: str | None = None,
    ) -> bool:

        # Reset per-request diagnostic state so stale matches are never reported.
        self.last_matched_rule = None

        u = (url or "").lower()

        # The interceptor already has parsed QUrls/hosts. Reuse them when supplied
        # instead of constructing two more QUrl objects for every request.
        fp_host = (first_party_host or _safe_host(first_party_url)).lower().rstrip(".")
        req_host = (req_host or _safe_host(url)).lower().rstrip(".")

        # --------------------------------------------------
        # BASIC SAFETY
        # --------------------------------------------------

        if not filter_request_eligible(req_host, req_type):
            return False

        # --------------------------------------------------
        # CONSERVATIVE SUPPLEMENTAL BLOCKING
        # --------------------------------------------------

        if request_path is None:
            try:
                request_path = QUrl(url).path().lower()
            except Exception:
                request_path = ""
        else:
            request_path = request_path.lower()

        if self._native_engine is None:
            raise RuntimeError("Native filter engine not initialized")
        blocked, self.last_matched_rule = self._native_engine.evaluate_request(
            u,
            req_host,
            fp_host,
            req_type,
            request_path,
            (registrable_domain(req_host), registrable_domain(fp_host)),
        )
        return blocked

    def _cosmetic_count(self):
        return len(self._native_cosmetic) if self._native_cosmetic is not None else 0

    def css_for_host(self, host):
        if self._native_cosmetic is None:
            raise RuntimeError("Native cosmetic engine not initialized")
        return self._native_cosmetic.css_for_host(host or "")
