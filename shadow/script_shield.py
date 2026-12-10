"""Profile-scoped active-content policy; no Qt calls on interceptor threads."""

from threading import RLock
from PySide6.QtCore import QSettings


class ScriptShield:
    MODES = ("standard", "enhanced", "strict")
    ACTIVE = frozenset(("script", "worker", "serviceworker", "subdocument", "object"))

    def __init__(self):
        self._lock = RLock()
        self._settings = QSettings("Darkelf", "ScriptShield")
        mode = self._settings.value("mode", "standard", type=str)
        self._mode = mode if mode in self.MODES else "standard"
        self._trusted = set(self._settings.value("trusted", [], type=list))
        self._blocked = set(self._settings.value("blocked", [], type=list))
        self._temporary = set()

    @property
    def mode(self):
        with self._lock:
            return self._mode

    def set_mode(self, mode):
        if mode not in self.MODES:
            raise ValueError(mode)
        with self._lock:
            self._mode = mode
            self._settings.setValue("mode", mode)

    def permission(self, host):
        with self._lock:
            if host in self._blocked:
                return "blocked"
            if host in self._trusted:
                return "trusted"
            if host in self._temporary:
                return "temporary"
            return "default"

    def set_permission(self, host, permission):
        if not host or permission not in ("default", "trusted", "temporary", "blocked"):
            return
        with self._lock:
            self._trusted.discard(host)
            self._blocked.discard(host)
            self._temporary.discard(host)
            if permission != "default":
                getattr(self, "_" + permission).add(host)
            self._settings.setValue("trusted", sorted(self._trusted))
            self._settings.setValue("blocked", sorted(self._blocked))

    def allows_javascript(self, host):
        with self._lock:
            if self._mode == "standard":
                return True
            permission = self.permission(host)
            return permission != "blocked" and (self._mode != "strict" or permission in ("trusted", "temporary"))

    def allows_request(self, first, target, kind):
        if kind not in self.ACTIVE:
            return True
        with self._lock:
            if self._mode == "standard":
                return True
            if self.permission(target) == "blocked" or self.permission(first) == "blocked":
                return False
            if self._mode == "standard" or self.permission(first) in ("trusted", "temporary"):
                return True
            if not self.allows_javascript(first):
                return False
            return bool(target and (target == first or self.permission(target) in ("trusted", "temporary")))
