# Copyright Darkelf Shadow CE contributors.
# SPDX-License-Identifier: LGPL-3.0-only

"""Native compatibility adapter: bounded rules, background refresh, safe resources."""

import os
from pathlib import Path
from threading import Lock, Thread

import darkelf_native as native

_ROOT = Path.home() / ".darkelf"
_LIMIT = 256 * 1024
_LOCK = Lock()
_STARTED = False
_RULES = ""
_SOURCES = ("ublock-filters", "ublock-quick-fixes")


def _procedural_allowed(host):
    return native.compatibility_procedural_allowed(host)


def _read_local():
    try:
        with (_ROOT / "compatibility-rules.txt").open("rb") as stream:
            data = stream.read(_LIMIT + 1)
        return data.decode("utf-8") if len(data) <= _LIMIT else ""
    except OSError, UnicodeError:
        return ""


def _refresh():
    global _RULES
    try:
        directory = _ROOT / "compatibility-cache"
        directory.mkdir(parents=True, exist_ok=True)
        parts = []
        for source in _SOURCES:
            try:
                path = str(directory / (source + ".txt"))
                refresh = native.cache_needs_refresh(path, 6 * 3600)
                data, warning = native.compatibility_update(source, path, refresh)
                # Only the native audited registry can turn rules into code.
                if len(data.encode("utf-8")) <= 7 * 1024 * 1024:
                    parts.append(data)
                print(f"[Darkelf Compatibility] update={source} refresh={refresh} warning={warning or 'none'}")
            except Exception as error:
                print(f"[Darkelf Compatibility] update={source} error={error}")
        with _LOCK:
            _RULES = "\n".join(parts)
    except Exception as error:
        print(f"[Darkelf Compatibility] refresh error={error}")


def install_compatibility(page):
    from PySide6.QtWebEngineCore import QWebEngineScript

    global _STARTED
    if os.environ.get("DARKELF_COMPATIBILITY_PREVIEW") == "0":
        return
    with _LOCK:
        if not _STARTED:
            _STARTED = True
            Thread(target=_refresh, name="darkelf-compatibility", daemon=True).start()
            from importlib.metadata import version

            print(f"[Darkelf Compatibility] Native {version('darkelf-native')} enabled; native refresh scheduled")

    def apply(ok):
        if not ok:
            return
        try:
            url = page.url()
            decision = native.compatibility_document_policy(url.scheme(), url.host(), url.toString(), url.path())
            if decision is None:
                return
            host, policy, classification = decision
            if classification != "ordinary" or policy != "trusted-scriptlets-only":
                print(f"[Darkelf Compatibility] {host} policy={policy} class={classification}; existing behavior preserved")
                return
            with _LOCK:
                rules = _RULES
            rules += "\n" + _read_local()
            scripts = native.compatibility_scriptlets(host, rules)
            # Local rules only; never queue expanded programs with legacy scripts.
            if _expanded_allowed(host):
                for source in native.compatibility_expanded_plan(host, _read_local()):
                    page.runJavaScript(source, QWebEngineScript.ScriptWorldId.ApplicationWorld.value)
                    print(f"[Darkelf Compatibility] expanded dispatched host={host}")
            scripts = native.compatibility_legacy_plan(
                host,
                url.toString(),
                rules,
                scripts,
                os.environ.get("DARKELF_PROCEDURAL", ""),
            )
            for source in scripts:
                page.runJavaScript(source, QWebEngineScript.ScriptWorldId.ApplicationWorld.value)
            print(f"[Darkelf Compatibility] {host} policy={policy} class={classification} scriptlets={len(scripts)}")
        except Exception as error:
            print(f"[Darkelf Compatibility] page integration error={error}")

    page.loadFinished.connect(apply)


def _guard_source(host, source):
    return native.compatibility_guard_source(host, source)


def _procedural_source(rules, expected_url):
    return native.compatibility_procedural_source(rules, expected_url)


def _expanded_allowed(host):
    """Explicit exact-host execution opt-in for local rules only."""
    return native.compatibility_expanded_allowed(
        host,
        os.environ.get("DARKELF_EXPANDED_SCRIPTLETS", ""),
        os.environ.get("DARKELF_EXPANDED_HOSTS", ""),
    )


def _expanded_source(host, program):
    return native.compatibility_expanded_source(host, program)
