# Copyright Darkelf Shadow CE contributors.
# SPDX-License-Identifier: LGPL-3.0-only

"""Native compatibility adapter: bounded rules, background refresh, safe resources."""

import json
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


_PROTECTED_DOMAINS = (
    "youtube.com",
    "youtube-nocookie.com",
    "youtu.be",
    "googlevideo.com",
    "youtubei.googleapis.com",
    "ytimg.com",
    "youtube.googleapis.com",
)


def _procedural_allowed(host):
    host = host.lower().rstrip(".")
    return (
        bool(host)
        and not any(host == domain or host.endswith("." + domain) for domain in _PROTECTED_DOMAINS)
        and native.compatibility_site_policy(host) == "trusted-scriptlets-only"
    )


def _read_local():
    try:
        with (_ROOT / "compatibility-rules.txt").open("rb") as stream:
            data = stream.read(_LIMIT + 1)
        return data.decode("utf-8") if len(data) <= _LIMIT else ""
    except (OSError, UnicodeError):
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
            if url.scheme() not in ("http", "https"):
                return
            host = url.host().lower().rstrip(".")
            if not host or native.compatibility_bypass(url.toString(), host, host):
                return
            classification = native.youtube_compatibility_class(host, url.path())
            policy = native.compatibility_site_policy(host)
            if classification != "ordinary" or policy != "trusted-scriptlets-only":
                print(f"[Darkelf Compatibility] {host} policy={policy} class={classification}; existing behavior preserved")
                return
            with _LOCK:
                rules = _RULES
            rules += "\n" + _read_local()
            scripts = native.compatibility_scriptlets(host, rules)
            # Local rules only; never queue expanded programs with legacy scripts.
            if _expanded_allowed(host):
                selected = native.expanded_scriptlets(host, _read_local())
                for program in selected:
                    source = _expanded_source(host, program)
                    if source is not None:
                        page.runJavaScript(source, QWebEngineScript.ScriptWorldId.ApplicationWorld.value)
                        print(f"[Darkelf Compatibility] expanded dispatched host={host}")
            if os.environ.get("DARKELF_PROCEDURAL") == "1" and _procedural_allowed(host):
                # Keep the validated single-operator executor; defer new native syntax.
                selected = [
                    (base, op, arg)
                    for base, op, arg in native.procedural_rules(host, rules)
                    if op != "chain" and not (op == "has-text" and arg.startswith("/"))
                ]
                if selected:
                    scripts.append(_procedural_source(selected, url.toString()))
            for source in scripts:
                # Recheck the actual document in the isolated world, not just Qt's URL.
                page.runJavaScript(_guard_source(host, source), QWebEngineScript.ScriptWorldId.ApplicationWorld.value)
            print(f"[Darkelf Compatibility] {host} policy={policy} class={classification} scriptlets={len(scripts)}")
        except Exception as error:
            print(f"[Darkelf Compatibility] page integration error={error}")

    page.loadFinished.connect(apply)


def _guard_source(host, source):
    return (
        "(() => { const expected = "
        + json.dumps(host)
        + ";"
        + r"""
    const h = location.hostname.toLowerCase().replace(/\.$/, '');
    const protectedDomains = ['youtube.com', 'youtube-nocookie.com', 'youtu.be',
      'googlevideo.com', 'youtubei.googleapis.com', 'ytimg.com', 'youtube.googleapis.com'];
    if (window !== window.top || h !== expected ||
        protectedDomains.some(d => h === d || h.endsWith('.' + d)) ||
        document.querySelector('video, audio, iframe')) return;
    """
        + source
        + "\n})();"
    )


def _procedural_source(rules, expected_url):
    # JSON data only, interpreted by a fixed isolated-world program.
    return (
        "(() => { const rules = "
        + json.dumps(rules, ensure_ascii=True)
        + "; const expectedUrl = "
        + json.dumps(expected_url)
        + ";"
        + r"""
    const expected = new URL(expectedUrl);
    if (window !== window.top || location.origin !== expected.origin ||
        location.pathname !== expected.pathname || location.search !== expected.search ||
        document.querySelector('video, audio, iframe')) return;
    if (globalThis.__darkelfProcedural) return;
    globalThis.__darkelfProcedural = true;
    const apply = () => {
      if (document.querySelector('video, audio, iframe')) return;
      let budget = 2000;
      for (const [base, op, arg] of rules) {
        try {
          for (const node of document.querySelectorAll(base)) {
            if (--budget < 0) return;
            let target = node, match = false;
            if (op === 'has') match = !!node.querySelector(arg);
            if (op === 'not') match = !node.matches(arg);
            if (op === 'min-text-length') match = (node.textContent || '').length >= Number(arg);
            if (op === 'has-text') match = (node.textContent || '').slice(0,8192).includes(arg);
            if (op === 'matches-attr') {
              const i = arg.indexOf('=');
              match = node.getAttribute(arg.slice(0,i)) === arg.slice(i+1);
            }
            if (['matches-css','matches-css-before','matches-css-after'].includes(op)) {
              const i = arg.indexOf(':');
              const pseudo = op === 'matches-css-before' ? '::before' :
                op === 'matches-css-after' ? '::after' : null;
              match = getComputedStyle(node, pseudo).getPropertyValue(arg.slice(0,i).trim()).trim()
                === arg.slice(i+1).trim();
            }
            if (op === 'upward') {
              if (/^\d+$/.test(arg)) {
                for (let i=0; i<Number(arg) && target; i++) target=target.parentElement;
              } else target = node.parentElement?.closest(arg);
              match=!!target;
            }
            if (match && target && target !== document.body
                && target !== document.documentElement && target instanceof HTMLElement
                && !target.closest('video, audio, iframe')
                && !target.querySelector('video, audio, iframe'))
              target.style.setProperty('display','none','important');
          }
        } catch (_) {}
      }
    };
    apply();
    })();"""
    )


def _expanded_allowed(host):
    """Explicit exact-host execution opt-in for local rules only."""
    if os.environ.get("DARKELF_EXPANDED_SCRIPTLETS") != "1":
        return False
    allowed = {h.strip().lower().rstrip(".") for h in os.environ.get("DARKELF_EXPANDED_HOSTS", "").split(",") if h.strip()}
    return host in allowed and native.compatibility_site_policy(host) == "trusted-scriptlets-only"


_EXPANDED_CSS = (
    "[data-sponsored=true]{display:none!important}",
    "[data-ad-slot]{display:none!important}",
)


def _expanded_source(host, program):
    # Accept only the two exact audited native programs. Never execute arbitrary code.
    for css in _EXPANDED_CSS:
        expected = (
            "(()=>{const s=document.createElement('style');s.textContent="
            + json.dumps(css)
            + ";(document.head||document.documentElement)?.append(s);})();"
        )
        if program == expected:
            break
    else:
        return None
    selector = css.split("{", 1)[0]
    # One bounded pass, no persistent CSS or observers, no page-global hooks.
    source = (
        "const selector = "
        + json.dumps(selector)
        + ";"
        + r"""
    if (document.readyState !== 'complete') return;
    let count = 0;
    for (const node of document.querySelectorAll(selector)) {
      if (++count > 100) break;
      if (!(node instanceof HTMLElement) || node === document.body ||
          node === document.documentElement || node.closest('video,audio,iframe') ||
          node.querySelector('video,audio,iframe')) continue;
      node.style.setProperty('display', 'none', 'important');
    }
    """
    )
    return _guard_source(host, source)
