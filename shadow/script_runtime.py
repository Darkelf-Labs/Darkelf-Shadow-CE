# Copyright Darkelf Shadow CE contributors.
# SPDX-License-Identifier: LGPL-3.0-only

"""Shared Qt adapter for native script registration plans."""

import os

from darkelf_native import (
    build_scriptlet,
    flag_enabled,
    native_script_plan,
    scriptlet_domains,
    video_adblock_name,
    video_adblock_script,
)
from PySide6.QtWebEngineCore import QWebEngineScript


def register_plan(scripts, plan):
    worlds = {"application": QWebEngineScript.ApplicationWorld, "main": QWebEngineScript.MainWorld}
    phases = {"creation": QWebEngineScript.DocumentCreation, "ready": QWebEngineScript.DocumentReady}
    for name, world, phase, source, subframes in plan:
        script = QWebEngineScript()
        script.setName(name)
        script.setInjectionPoint(phases[phase])
        script.setWorldId(worlds[world])
        script.setRunsOnSubFrames(subframes)
        script.setSourceCode(source)
        scripts.insert(script)


def enabled(name, default="0"):
    return flag_enabled(os.getenv(name, default))


def install_anti_adblock(page):
    scripts = page.scripts()
    for old in list(scripts.toList()):
        if old.name().startswith("DarkelfAntiAdblock"):
            scripts.remove(old)
    if not enabled("DARKELF_ANTI_ADBLOCK", "1"):
        return
    diagnostics = enabled("DARKELF_DIAGNOSTICS")
    plan = native_script_plan("anti_adblock", True, enabled("DARKELF_ANTI_ADBLOCK_MAIN", "1"), diagnostics)
    register_plan(scripts, plan)
    if diagnostics:
        print(
            "[DarkelfAntiAdblock] V5 registered; private:",
            page.profile().isOffTheRecord(),
            "worlds:",
            ", ".join(dict.fromkeys(world for _, world, _, _, _ in plan)),
            flush=True,
        )


SCRIPT_NAME = video_adblock_name()
VIDEO_ADBLOCK_JS = video_adblock_script()


def install_video_adblock(page, *, enabled: bool = True) -> None:
    """Register once per page; changes apply on the next document load."""
    scripts = page.scripts()

    for existing in scripts.find(SCRIPT_NAME):
        scripts.remove(existing)

    if not enabled:
        return

    register_plan(scripts, native_script_plan("video", True, False, False))


SUPPORTED_DOMAINS = tuple(scriptlet_domains())


def build_script(world, diagnostics=False):
    return build_scriptlet(world, bool(diagnostics))
