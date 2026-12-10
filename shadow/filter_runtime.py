# Native-only Qt adapter. RC4 Rust filtering behavior retained.
import hashlib
import ipaddress
import os
import time
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
from urllib.parse import urlparse

from PySide6.QtCore import QUrl
from darkelf_native import (
    NativeFilterEngine,
    CosmeticEngine,
    cache_needs_refresh,
    compile_filterlists,
    write_compiled_filter,
    download_filter_list,
)

# Darkelf site-boundary policy v1 (independently researched 2026-10-01).
# This is a curated filter-classification policy, NOT a complete worldwide
# public suffix list. No PSL data is embedded, downloaded, or parsed here.
# Unknown namespaces retain the complete hostname; that can cause additional
# third-party blocking between related subdomains. Missing private hosting
# boundaries under a supported suffix can still group unrelated tenants.
# Do not use this policy for cookies, certificate validation, or access control.
# Extend only after checking registry/provider documentation, including any
# nested registration or tenant boundaries. Keep provenance beside each group.

# Registries that document ordinary registrations directly below these roots:
# https://www.verisign.com/domain-names/ (.com/.net)
# https://pir.org/our-domains/org-domain/
# https://www.registry.google/domains/dev/
# https://www.registry.google/domains/app/
_DARKELF_DIRECT_ROOTS = frozenset({"com", "net", "org", "dev", "app"})

# Registry namespaces and independently documented shared hosting boundaries.
# Longest matching boundary wins; tuples avoid parsing any external list.
_DARKELF_SUFFIX_GROUPS = (
    # https://registrars.nominet.uk/registry/dot-uk/policies/
    # sch.uk deliberately excluded: nested school allocation needs review.
    ("co.uk", "org.uk", "me.uk", "ltd.uk", "net.uk", "plc.uk"),
    # https://www.auda.org.au/registrar-resources/the-au-registry/
    # edu.au/gov.au excluded: their nested namespaces need separate review.
    ("com.au", "net.au", "org.au", "id.au", "asn.au"),
    # https://internetnz.nz/nz-domains/nz-rules-and-schedules/nz-rules/
    ("ac.nz", "co.nz", "geek.nz", "gen.nz", "kiwi.nz", "maori.nz", "net.nz", "org.nz", "school.nz"),
    # https://www.vnnic.vn/vi/ten-mien-vn/danh-cho-chu-the/dang-ky-ten-mien/huong-dan-dang-ky-ten-mien
    # Geographic and personal namespaces remain exact-host until verified.
    ("com.vn", "net.vn", "biz.vn", "ai.vn", "edu.vn", "gov.vn", "org.vn", "ac.vn", "health.vn", "int.vn"),
    # https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages
    ("github.io",),
    # https://developers.cloudflare.com/pages/how-to/redirect-to-custom-domain/
    ("pages.dev",),
    # https://vercel.com/docs/deployments/generated-urls
    ("vercel.app",),
    # https://docs.netlify.com/manage/domains/domains-fundamentals/domains-glossary/
    ("netlify.app",),
)
_DARKELF_SUFFIXES = frozenset(suffix for group in _DARKELF_SUFFIX_GROUPS for suffix in group)
_DARKELF_SUFFIX_DEPTH = max(suffix.count(".") + 1 for suffix in _DARKELF_SUFFIXES)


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
    if not host:
        return ""
    labels = host.split(".")
    if any(not label for label in labels):
        return host
    for depth in range(min(len(labels), _DARKELF_SUFFIX_DEPTH), 1, -1):
        if ".".join(labels[-depth:]) in _DARKELF_SUFFIXES:
            return ".".join(labels[-min(len(labels), depth + 1) :])
    if labels[-1] in _DARKELF_DIRECT_ROOTS:
        return ".".join(labels[-2:])
    return host


EASYLIST_URLS = [
    # Core
    "https://easylist.to/easylist/easylist.txt",
    "https://easylist.to/easylist/easyprivacy.txt",
    # Annoyances
    "https://secure.fanboy.co.nz/fanboy-annoyance.txt",
    # Social widgets
    "https://easylist.to/easylist/fanboy-social.txt",
    # Anti-adblock
    "https://easylist-downloads.adblockplus.org/antiadblockfilters.txt",
    # AdGuard Tracking Protection
    "https://filters.adtidy.org/extension/chromium/filters/3.txt",
    # ✅ uBlock Origin — Privacy
    "https://raw.githubusercontent.com/uBlockOrigin/uAssets/master/filters/privacy.txt",
    # ✅ uBlock Origin — Unbreak (fixes site breakage)
    "https://raw.githubusercontent.com/uBlockOrigin/uAssets/master/filters/unbreak.txt",
    # ✅ uBlock Origin — Badware
    "https://raw.githubusercontent.com/uBlockOrigin/uAssets/master/filters/badware.txt",
]


# Cache location (safe, user-level)
EASYLIST_CACHE_DIR = os.path.join(os.path.expanduser("~"), ".darkelf", "filterlists")
os.makedirs(EASYLIST_CACHE_DIR, exist_ok=True)

# Darkelf's locally compiled subscription.
DARKELF_COMPILED_FILTER = os.path.join(
    EASYLIST_CACHE_DIR,
    "darkelf-standard.txt",
)

# How often to refresh lists (seconds)
EASYLIST_REFRESH_EVERY = 24 * 60 * 60  # 24h

# Hard cap on a single downloaded list (protects against
# malicious or corrupted filter mirrors exhausting memory).
MAX_LIST_BYTES = 16 * 1024 * 1024  # 16 MiB


def _safe_host(u: str) -> str:
    try:
        return QUrl(u).host().lower()
    except Exception as e:
        print(e)
        return ""


class NativeFilterRuntime:
    def __init__(self):
        self._native_engine = None
        self._native_cosmetic = None
        self.network_rules = range(0)
        self.cosmetic = {}
        self.last_matched_rule = None

    def _cache_path_for_url(self, url: str) -> str:
        h = hashlib.sha256(url.encode("utf-8")).hexdigest()[:16]
        return os.path.join(EASYLIST_CACHE_DIR, f"{h}.txt")

    def _should_refresh(self, path):
        return cache_needs_refresh(path, EASYLIST_REFRESH_EVERY)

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

    def _fetch_one_list(self, url):
        path = self._cache_path_for_url(url)
        if self._should_refresh(path):
            try:
                parsed = urlparse(url)
                if parsed.scheme not in ("http", "https") or self._is_private_host(parsed.hostname or ""):
                    return ""
                text = download_filter_list(url, MAX_LIST_BYTES)
                write_compiled_filter(path, text)
                return text
            except Exception as error:
                print("[Darkelf] Subscription refresh failed:", url, error)
        if os.path.exists(path):
            with open(path, encoding="utf-8", errors="ignore") as stream:
                return stream.read()
        return ""

    def fetch_lists(self, urls: list[str]) -> list[str]:
        # Each cache path has one writer, even with duplicate subscriptions.
        unique_urls = list(dict.fromkeys(urls))
        if not unique_urls:
            return []
        with ThreadPoolExecutor(max_workers=min(4, len(unique_urls))) as pool:
            # map preserves subscription order regardless of download order.
            results = dict(zip(unique_urls, pool.map(self._fetch_one_list, unique_urls)))
        return [results[url] for url in urls if results[url]]

    def load_and_build(self, urls: list[str], progress=None):
        def stage(value, message):
            if progress is not None:
                progress(value, message)

        started = time.perf_counter()
        refresh_count = sum(self._should_refresh(self._cache_path_for_url(url)) for url in dict.fromkeys(urls))
        stage(52, (f"Refreshing {refresh_count} filter lists..." if refresh_count else "Reading cached filter lists..."))
        texts = self.fetch_lists(urls)
        fetched = time.perf_counter()

        stage(56, "Checking merged filter cache...")
        # Bump this version when the subscription-merging algorithm changes.
        digest = hashlib.sha256(b"darkelf-merge-v3-native\0")
        for url in urls:
            value = url.encode("utf-8")
            digest.update(len(value).to_bytes(8, "big"))
            digest.update(value)
        for text in texts:
            value = text.encode("utf-8")
            digest.update(len(value).to_bytes(8, "big"))
            digest.update(value)
        signature = digest.hexdigest()
        compiled = None
        try:
            with open(DARKELF_COMPILED_FILTER, "r", encoding="utf-8") as stream:
                source_header = stream.readline().rstrip("\n")
                payload_header = stream.readline().rstrip("\n")
                payload = stream.read()
            expected_payload = "! Darkelf payload SHA256: " + hashlib.sha256(payload.encode("utf-8")).hexdigest()
            if source_header == "! Darkelf source SHA256: " + signature and payload_header == expected_payload:
                compiled = payload
        except (OSError, UnicodeError):
            pass

        cache_hit = compiled is not None
        if not cache_hit:
            stage(57, "Merging updated filter lists...")
            compiled = compile_filterlists(texts)
            payload_hash = hashlib.sha256(compiled.encode("utf-8")).hexdigest()
            write_compiled_filter(
                DARKELF_COMPILED_FILTER,
                f"! Darkelf source SHA256: {signature}\n! Darkelf payload SHA256: {payload_hash}\n" + compiled,
            )
        merged = time.perf_counter()
        stage(59, "Compiling filter rules...")
        self._native_engine = NativeFilterEngine(compiled)
        self._native_cosmetic = CosmeticEngine(compiled)
        if not hasattr(self._native_engine, "evaluate_request"):
            raise RuntimeError("Unified native request API required")
        self.network_rules = range(len(self._native_engine))
        self.cosmetic = {"*": range(len(self._native_cosmetic))}
        stage(63, "Native filter indexes ready")
        print("[Darkelf] Mandatory unified native runtime initialized")
        print(
            f"[Darkelf] Filter startup: lists={fetched - started:.2f}s, merge={merged - fetched:.2f}s, "
            f"parse={time.perf_counter() - merged:.2f}s"
        )
        print(
            f"[Darkelf] Compiled filter ready: {len(self.network_rules)} network rules, "
            f"{len(self._native_cosmetic)} cosmetic rules"
        )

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

        if not req_host or not req_type:
            return False

        if req_type == "document":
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
            registrable_domain(req_host),
            registrable_domain(fp_host),
        )
        return blocked

    def _cosmetic_count(self):
        return len(self._native_cosmetic) if self._native_cosmetic is not None else 0

    def css_for_host(self, host):
        if self._native_cosmetic is None:
            raise RuntimeError("Native cosmetic engine not initialized")
        return self._native_cosmetic.css_for_host(host or "")
