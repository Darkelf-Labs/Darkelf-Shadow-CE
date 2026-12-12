# shadow/utils.py

import os
import secrets
import time

# PySide6 imports AFTER Chromium flags are set
from PySide6.QtCore import QUrl
from darkelf_native import download_compose_filename
from darkelf_native import is_domain as _native_is_domain
from darkelf_native import chromium_startup_flags, download_filename_parts, strip_tracking_query


def is_domain(host: str, domain: str) -> bool:
    """
    Returns True if host matches domain or is a subdomain of it.
    Example:
        youtube.com → youtube.com ✅
        www.youtube.com → youtube.com ✅
        evil-youtube.com → youtube.com ❌
    """
    return _native_is_domain(host or "", domain or "")


# ===================== Secure No-Trace Downloads =====================


def _safe_download_dir() -> str:
    desktop = os.path.join(os.path.expanduser("~"), "Desktop")
    folder = os.path.join(desktop, "Darkelf Temp Folder")
    os.makedirs(folder, exist_ok=True)
    return folder


def _randomized_filename(suggested: str) -> str:
    base, ext = download_filename_parts(suggested or "download")
    token = secrets.token_hex(6)
    return download_compose_filename(base, ext, token)


# ===================== URL Sanitization =====================


def sanitize_url_clearurls(url: str) -> str:
    clear_params = [
        "utm_source",
        "utm_medium",
        "utm_campaign",
        "utm_term",
        "utm_content",
        "utm_id",
        "fbclid",
        "gclid",
        "mc_campaign",
        "mc_eid",
        "mc_cid",
        "pk_campaign",
        "pk_kwd",
    ]

    url_parts = QUrl(url)
    query = url_parts.query()

    new_query = strip_tracking_query(query, clear_params)

    url_parts.setQuery(new_query)
    return url_parts.toString()


# ===================== Session / Rotation =====================

SESSION_SEED = secrets.token_hex(16)
_last_rotation = 0


def rotate_internal_seed():
    global SESSION_SEED
    SESSION_SEED = secrets.token_hex(16)
    print("[Darkelf] 🔁 Internal seed rotated")


def should_rotate():
    global _last_rotation
    now = time.time()
    if now - _last_rotation > 10:
        _last_rotation = now
        return True
    return False


# ===================== Browser Seeds =====================

BOOTUP_CANVAS_SEED = secrets.randbits(32) & 0xFFFFFFFF


# ===================== Search Endpoints =====================

DUCK_LITE_HTTPS = "https://duckduckgo.com/lite/"

# ===================== Chromium Flags (SAFE INIT) =====================


def apply_chromium_flags():
    os.environ["QTWEBENGINE_CHROMIUM_FLAGS"] = chromium_startup_flags()
