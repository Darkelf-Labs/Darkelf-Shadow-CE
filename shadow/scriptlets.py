"""Trusted local cosmetic script; no remote JavaScript execution."""

import json

SUPPORTED_DOMAINS = (
    "foxnews.com",
    "nypost.com",
    "mediaite.com",
    "factinate.com",
    "wral.com",
    "teamblind.com",
    "worldpopulationreview.com",
    "screenrant.com",
    "gamerant.com",
    "collider.com",
    "cbr.com",
    "cnbc.com",
    "cbssports.com",
    "rottentomatoes.com",
    "britannica.com",
    "usatoday.com",
    "invenglobal.com",
)

COSMETIC_TEMPLATE = r"""
(() => {
    const debug = __DEBUG__;
    const world = __WORLD__;
    if (debug) console.warn("[DarkelfAntiAdblock] entry: " + world
        + " phase=" + document.readyState + " host=" + location.hostname);
    const host = location.hostname.toLowerCase();
    if (location.protocol !== 'https:' || !__DOMAINS__.some(
        domain => host === domain || host.endsWith('.' + domain))) return;
    const title = new RegExp(
        'how to allow ads|allow ads|ad blocker detected|adblocker detected|' +
        'ad[ -]?block(?:er|ing)?|disable (?:your )?ad blocker|support (?:fox news|our journalism)', 'i');
    const message = /ad[ -]?block(?:er|ing)?|allow ads|whitelist/i;
    const roots = new Set();
    if (globalThis.__darkelfV5Started) return;
    globalThis.__darkelfV5Started = true;
    const captured = new WeakMap();
    __CAPTURE__
    if (debug) console.warn("[DarkelfAntiAdblock] execution: " + __WORLD__);
    const hidden = new WeakSet();
    let pending = false;
    function schedule() {
        if (!pending && !document.hidden) { pending = true; setTimeout(scan, 120); }
    }
    const observer = new MutationObserver(schedule);
    function observe(root) {
        if (roots.has(root)) return;
        roots.add(root);
        observer.observe(root, {subtree:true, childList:true, attributes:true,
            attributeFilter:['class','style','open','aria-modal']});
    }
    function parent(el) { return el.parentElement || el.getRootNode().host || null; }
    function hide(el) {
        if (el === document.body || el === document.documentElement
            || el.matches('main,article,[role=main]') || el.querySelector('main,article,[role=main]')) return false;
        if (!hidden.has(el) || el.style.getPropertyValue('display') !== 'none') {
            el.style.setProperty('display','none','important');
            hidden.add(el);
        }
        for (const root of [document.documentElement, document.body]) {
            if (root && getComputedStyle(root).overflowY === 'hidden') root.style.setProperty('overflow-y','auto','important');
        }
        return true;
    }
    function scan() {
        pending = false;
        if (document.hidden || !document.documentElement) return;
        // Release observer references to detached shadow trees.
        if ([...roots].some(root => root !== document && !root.host.isConnected)) {
            observer.disconnect();
            for (const root of [...roots]) {
                if (root !== document && !root.host.isConnected) roots.delete(root);
            }
            for (const root of roots) observer.observe(root, {subtree:true, childList:true,
                attributes:true, attributeFilter:['class','style','open','aria-modal']});
        }
        // Discover open shadow roots, including those attached after initial load.
        observe(document);
        for (const root of roots) {
            if (root !== document && !root.host.isConnected) { roots.delete(root); continue; }
            for (const el of root.querySelectorAll('*')) { const sr = el.shadowRoot || captured.get(el); if (sr) observe(sr); }
            for (const el of root.querySelectorAll('button,a,[role=button],h1,h2,h3,h4,[role=heading],' +
                'dialog,[role=dialog],[aria-modal=true],div,span,p')) {
                const text = (el.textContent || '').trim();
                if (text.length > 1200 || !title.test(text)) continue;
                let node = el;
                for (let i=0; node && i<16; i++,node=parent(node)) {
                    if (node === document.body || node === document.documentElement) break;
                    const css = getComputedStyle(node), r = node.getBoundingClientRect();
                    const modal = node.matches('dialog,[role=dialog],[aria-modal=true]');
                    const overlay = (css.position === 'fixed' || css.position === 'absolute')
                        && r.width >= innerWidth*.65 && r.height >= innerHeight*.65;
                    if ((modal || overlay) && (message.test(node.textContent || '') || message.test(text))) {
                        if (hide(node)) {
                            if (debug) console.warn('[DarkelfAntiAdblock] overlay hidden: ' + __WORLD__);
                            break;
                        }
                    }
                }
            }
        }
    }
    observe(document);
    if (debug) {
        setTimeout(() => {
            console.warn("[DarkelfAntiAdblock] frame count: " + document.querySelectorAll("iframe").length
                + " world=" + world);
        }, 4000);
    }
    schedule();
    document.addEventListener('DOMContentLoaded', schedule, {once:true});
    window.addEventListener('pageshow', schedule);
    document.addEventListener('visibilitychange', schedule);
    // Low-frequency fallback for late shadow-root attachment without DOM mutation.
    setInterval(() => { if (!document.hidden) schedule(); }, 2500);
})();
"""

# Only local, reviewed scriptlets are supported. No remote code evaluation.
CAPTURE = r"""
    const descriptor = Object.getOwnPropertyDescriptor(Element.prototype, 'attachShadow');
    if (descriptor && typeof descriptor.value === 'function') {
        const original = descriptor.value;
        try { Object.defineProperty(Element.prototype, 'attachShadow', { ...descriptor,
            value: function attachShadow(init) {
                const root = Reflect.apply(original, this, arguments);
                captured.set(this, root);
                return root;
            }
        }); } catch (_) {}
    }
"""


def build_script(world, diagnostics=False):
    if world not in ("main", "application"):
        raise ValueError("Unsupported scriptlet world")
    return (
        COSMETIC_TEMPLATE.replace("__DEBUG__", "true" if diagnostics else "false")
        .replace("__DOMAINS__", json.dumps(SUPPORTED_DOMAINS))
        .replace("__CAPTURE__", CAPTURE if world == "main" else "")
        .replace("__WORLD__", repr(world))
    )
