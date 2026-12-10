"""Experimental domain-scoped dual-world compatibility controller."""

import os

from PySide6.QtWebEngineCore import QWebEngineScript

from shadow.scriptlets import build_script


def enabled(name, default="0"):
    return os.getenv(name, default).strip().lower() in {"1", "true", "yes", "on"}


def install_anti_adblock(page):
    scripts = page.scripts()
    for old in list(scripts.toList()):
        if old.name().startswith("DarkelfAntiAdblock"):
            scripts.remove(old)
    if not enabled("DARKELF_ANTI_ADBLOCK", "1"):
        return
    diagnostics = enabled("DARKELF_DIAGNOSTICS")
    worlds = [("application", QWebEngineScript.ApplicationWorld)]
    if enabled("DARKELF_ANTI_ADBLOCK_MAIN", "1"):
        worlds.append(("main", QWebEngineScript.MainWorld))
    phases = (
        ("creation", QWebEngineScript.DocumentCreation),
        ("ready", QWebEngineScript.DocumentReady),
    )
    for name, world in worlds:
        source = build_script(name, diagnostics)
        for phase, point in phases:
            script = QWebEngineScript()
            script.setName("DarkelfAntiAdblockV5-" + name + "-" + phase)
            script.setInjectionPoint(point)
            script.setWorldId(world)
            script.setRunsOnSubFrames(False)
            script.setSourceCode(source)
            scripts.insert(script)
    if diagnostics:
        print(
            "[DarkelfAntiAdblock] V5 registered; private:",
            page.profile().isOffTheRecord(),
            "worlds:",
            ", ".join(n for n, _ in worlds),
            flush=True,
        )
