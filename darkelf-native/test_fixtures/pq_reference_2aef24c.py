# Copyright Darkelf Shadow CE contributors.
# SPDX-License-Identifier: LGPL-3.0-only

"""
darkelf_pq.py

Centralized Post-Quantum state manager for Darkelf Shadow.
Enhanced: thread-safe state transitions, bounded memory, and stricter lifecycle controls.
"""

from __future__ import annotations

import secrets
import threading
import time

from darkelf_native import (
    NativePQSession,
    NativePQTabs,
    pq_derive,
    pq_sha3_512,
    pq_fingerprint_native,
    pq_chain_native,
)


def darkelf_pq_fingerprint(url: str, headers: dict | None = None, seed: bytes | None = None) -> str:
    parts = []
    if headers:
        for k, v in sorted(headers.items()):
            parts.extend((str(k).encode("utf-8", errors="ignore"), str(v).encode("utf-8", errors="ignore")))
    return pq_fingerprint_native(
        url.encode("utf-8", errors="ignore"),
        parts,
        str(int(time.time() // 10)).encode("utf-8"),
        seed or b"",
    )


def darkelf_pq_chain(seed: bytes, url: str, counter: int) -> bytes:
    return pq_chain_native(seed, url.encode("utf-8", errors="ignore"), counter)


def darkelf_pq_mix(url: str) -> str:
    nonce = secrets.token_hex(8)
    return pq_sha3_512((url + nonce + str(time.time())).encode("utf-8")).hex()


def darkelf_hkdf_sha3(
    key: bytes,
    salt: bytes = b"darkelf",
    info: bytes = b"pq-layer",
) -> bytes:
    return pq_derive(key, salt, info)


class DarkelfPQ:
    """Central PQ state container."""

    MAX_SEEN = 5000
    TRIM_TO = 2500
    TAB_ID_BOOT = "boot"

    def __init__(self):
        self._lock = threading.RLock()

        self._tabs = NativePQTabs()
        self._native_session = NativePQSession()

        self.chain: str | None = None

        self.initialize()

    @property
    def _destroyed(self):
        return self._native_session.destroyed

    @_destroyed.setter
    def _destroyed(self, value):
        self._native_session.destroyed = value

    @property
    def generation(self):
        return self._native_session.generation

    @generation.setter
    def generation(self, value):
        self._native_session.generation = value

    @property
    def rekeys(self):
        return self._native_session.rekeys

    @rekeys.setter
    def rekeys(self, value):
        self._native_session.rekeys = value

    @property
    def last_update(self):
        return self._native_session.last_update

    @last_update.setter
    def last_update(self, value):
        self._native_session.last_update = value

    @property
    def seed_created(self):
        return self._native_session.seed_created

    @seed_created.setter
    def seed_created(self, value):
        self._native_session.seed_created = value

    def _ensure_alive(self):
        if self._destroyed:
            raise RuntimeError("DarkelfPQ has been destroyed")

    def initialize(self):
        with self._lock:
            seed = secrets.token_bytes(32)
            self.chain = pq_sha3_512(seed).hex()

            self._tabs.initialize(seed)

            self._native_session.lifecycle_initialize(time.time())

    def get_tab_seed(self, tab_id: str) -> bytes:
        with self._lock:
            self._ensure_alive()
            seed = b"" if self._tabs.contains(tab_id) else secrets.token_bytes(32)
            return self._tabs.seed(tab_id, seed)

    def update_chain(self, tab_id: str, url: str):
        with self._lock:
            self._ensure_alive()
            self.get_tab_seed(tab_id)
            self.chain = self._tabs.update(tab_id, url.encode("utf-8", errors="ignore"))
            self._native_session.lifecycle_touch(time.time())

    def canvas_seed(self, tab_id: str) -> int:
        with self._lock:
            self._ensure_alive()
            return self._tabs.canvas_seed(tab_id)

    def observe(self, url: str, request_type: str | None, seed: bytes):
        if request_type not in ("xmlhttprequest", "subdocument", "media"):
            return

        with self._lock:
            self._ensure_alive()
            if not self.chain:
                return

            fp = darkelf_pq_fingerprint(url, seed=seed)

            self.chain = self._native_session.observe(self.chain, fp)
            self._native_session.lifecycle_touch(time.time())

    @property
    def seen(self) -> set[str]:
        with self._lock:
            return set(self._native_session.fingerprints())

    @property
    def total_requests(self) -> int:
        with self._lock:
            return self._native_session.total_requests

    def status(self) -> str:
        with self._lock:
            self._ensure_alive()
            if not self._tabs.active():
                return "standby"
            return "active"

    def seed_age(self) -> int:
        with self._lock:
            self._ensure_alive()
            return self._native_session.lifecycle_ages(time.time())[0]

    def derive_key(self, label: bytes) -> bytes:
        with self._lock:
            self._ensure_alive()
            if not isinstance(label, (bytes, bytearray)) or len(label) == 0:
                raise ValueError("label must be non-empty bytes")
            return darkelf_hkdf_sha3(
                self.get_tab_seed(self.TAB_ID_BOOT),
                info=bytes(label),
            )

    def status_info(self) -> dict:
        with self._lock:
            self._ensure_alive()
            seed_age, last_update = self._native_session.lifecycle_ages(time.time())
            return {
                "status": self.status(),
                "generation": self.generation,
                "rekeys": self.rekeys,
                "seed_age": seed_age,
                "last_update": last_update,
                "requests": self.total_requests,
                "tabs": self._tabs.count(),
                "observed": self._native_session.observed(),
            }

    def watchdog(self) -> dict:
        """
        Lightweight runtime integrity check.
        Returns health information without mutating state unless recovery is required.
        """
        with self._lock:
            issues, recover = self._native_session.lifecycle_watchdog(self.chain is None)
            healthy = not issues

            if recover:
                # Recover from transient corruption by starting a fresh session.
                self.initialize()
                issues.append("auto_reinitialized")

            return {
                "healthy": healthy,
                "issues": issues,
                "generation": self.generation,
                "status": self.status() if not self._destroyed else "destroyed",
            }

    def destroy(self):
        """
        Destroy all session-only Quantum state.

        This removes references to transient cryptographic state so it
        becomes eligible for garbage collection. No state is persisted.
        """
        with self._lock:
            self._tabs.clear()
            self._native_session.lifecycle_destroy()
            self.chain = None

    def reset(self):
        """
        Destroy existing state and begin a new Quantum session.
        """
        with self._lock:
            self._native_session.lifecycle_rekey()
            self.destroy()
            self.initialize()
