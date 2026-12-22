# Copyright Darkelf Shadow CE contributors.
# SPDX-License-Identifier: LGPL-3.0-only

"""Qt persistence adapter for the mandatory native Script Shield policy."""

from threading import RLock

from darkelf_native import NativeScriptShield
from PySide6.QtCore import QSettings


class ScriptShield:
    MODES = ("standard", "enhanced", "strict")
    ACTIVE = frozenset(("script", "worker", "serviceworker", "subdocument", "object"))

    def __init__(self):
        self._lock = RLock()
        self._settings = QSettings("Darkelf", "ScriptShield")
        self._native = NativeScriptShield(
            self._settings.value("mode", "standard", type=str),
            self._settings.value("trusted", [], type=list),
            self._settings.value("blocked", [], type=list),
        )

    @property
    def mode(self):
        with self._lock:
            return self._native.mode

    def set_mode(self, mode):
        with self._lock:
            self._settings.setValue("mode", self._native.update_mode(mode))

    def permission(self, host):
        with self._lock:
            return self._native.permission(host or "")

    def set_permission(self, host, permission):
        with self._lock:
            snapshot = self._native.update_permission(host or "", permission)
            if snapshot is not None:
                trusted, blocked = snapshot
                self._settings.setValue("trusted", trusted)
                self._settings.setValue("blocked", blocked)

    def allows_javascript(self, host):
        with self._lock:
            return self._native.allows_javascript(host or "")

    def allows_request(self, first, target, kind):
        with self._lock:
            return self._native.allows_request(first or "", target or "", kind)
