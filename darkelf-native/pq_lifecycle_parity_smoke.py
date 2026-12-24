# Copyright Darkelf Shadow CE contributors.
# SPDX-License-Identifier: LGPL-3.0-only

"""Differential PQ lifecycle tests against the pre-Phase 6C adapter."""

import hashlib
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Test-only reference preserved from commit 2aef24c.
# Keep this fixture byte-identical to the historical implementation.
import hashlib

reference_path = (
    Path(__file__).resolve().parent
    / "test_fixtures"
    / "pq_reference_2aef24c.py"
)

reference_bytes = reference_path.read_bytes()

if hashlib.sha256(reference_bytes).hexdigest() != "aa0d851b20d7eb5bedd2d153efd363e380cbb2264a6186480b0fe012844a9d9e":
    raise RuntimeError("PQ reference fixture integrity check failed")

original_source = reference_bytes.decode("utf-8")

current_source = (
    ROOT / "shadow/darkelf_pq.py"
).read_text()


class DeterministicEntropy:
    def __init__(self):
        self.counter = 0

    def token_bytes(self, size):
        self.counter += 1

        return hashlib.sha512(
            str(self.counter).encode()
        ).digest()[:size]

    def token_hex(self, size):
        return self.token_bytes(size).hex()


class Clock:
    def __init__(self):
        self.now = 1800000000.25

    def time(self):
        return self.now


def load_module(name, source):
    module = types.ModuleType(name)

    exec(
        compile(source, name, "exec"),
        module.__dict__,
    )

    # Replace only this isolated module's references.
    # Never modify global secrets or time modules.
    module.secrets = DeterministicEntropy()
    module.time = Clock()

    return module


old_module = load_module(
    "pq_original",
    original_source,
)

new_module = load_module(
    "pq_current",
    current_source,
)

old = old_module.DarkelfPQ()
new = new_module.DarkelfPQ()

STATUS_KEYS = [
    "status",
    "generation",
    "rekeys",
    "seed_age",
    "last_update",
    "requests",
    "tabs",
    "observed",
]

checks = 0


def equal(a, b, label):
    global checks

    assert type(a) is type(b), (
        label, type(a), type(b)
    )

    assert a == b, (
        label, a, b
    )

    checks += 1


def outcome(fn):
    try:
        return ("return", fn())
    except Exception as error:
        return (
            "exception",
            type(error).__name__,
            str(error),
        )


def call(method, *args):
    a = outcome(
        lambda: getattr(old, method)(*args)
    )

    b = outcome(
        lambda: getattr(new, method)(*args)
    )

    equal(a, b, method)

    return b


def advance(seconds):
    old_module.time.now += seconds
    new_module.time.now += seconds


def snapshot(label):
    a = old.status_info()
    b = new.status_info()

    equal(a, b, label)
    equal(list(a), STATUS_KEYS, "original key order")
    equal(list(b), STATUS_KEYS, "native key order")

    for key in STATUS_KEYS:
        equal(
            type(a[key]),
            type(b[key]),
            f"status type: {key}",
        )

    equal(old.chain, new.chain, "chain")
    equal(old.seen, new.seen, "observed set")

    equal(
        old._native_session.fingerprints(),
        new._native_session.fingerprints(),
        "FIFO ordering",
    )

    equal(
        old_module.secrets.counter,
        new_module.secrets.counter,
        "entropy consumption",
    )

    return b


print("===== INITIAL SESSION =====")

initial = snapshot("initial session")

assert initial["status"] == "standby"
assert initial["generation"] == 1
assert initial["rekeys"] == 0
assert initial["requests"] == 0
assert initial["tabs"] == 1
assert initial["observed"] == 0

boot = call("get_tab_seed", "boot")[1]

assert new.chain == hashlib.sha3_512(
    boot
).hexdigest()

print("PASS: Initial session and status dictionary")


print("===== TAB ISOLATION =====")

seeds = {}

for tab in [
    "boot",
    "tab-1",
    "tab-2",
    "tab-3",
    "",
    "日本語",
    "🔒",
]:
    seed = call("get_tab_seed", tab)[1]

    assert len(seed) == 32

    seeds[tab] = seed

    equal(
        call("get_tab_seed", tab)[1],
        seed,
        "stable tab seed",
    )

    canvas = call("canvas_seed", tab)[1]

    equal(
        canvas,
        int.from_bytes(seed[:4], "big"),
        "canvas seed",
    )

assert len(set(seeds.values())) == len(seeds)

assert call("canvas_seed", "missing-tab")[1] == 0

snapshot("tab creation")

print("PASS: Stable isolated tab seeds")


print("===== CHAIN TRANSITIONS =====")

for tab in seeds:
    for index in range(8):
        advance(0.25)

        url = (
            f"https://example.com/{index}"
            "?q=日本語"
        )

        call("update_chain", tab, url)

        snapshot("chain update")

assert new.status() == "active"

print("PASS: Exact chain transitions")


print("===== STATUS TIMESTAMP PARITY =====")

for delta in [
    0.0,
    0.125,
    0.75,
    1.0,
    9.9,
    60.0,
    3600.0,
    -120.5,
]:
    advance(delta)

    snapshot("timestamp variation")
    call("seed_age")

print("PASS: Status age and timestamp parity")


print("===== KEY DERIVATION =====")

for label in [
    b"session",
    b"canvas",
    b"network",
    bytes(range(256)),
    bytearray(b"mutable-label"),
    b"",
    "",
    None,
    123,
]:
    result = call("derive_key", label)

    if isinstance(label, (bytes, bytearray)) and label:
        assert result[0] == "return"
        assert len(result[1]) == 64
    else:
        assert result[0] == "exception"
        assert result[1] == "ValueError"

snapshot("key derivation")

print("PASS: Key derivation and invalid labels")


print("===== OBSERVATION POLICY =====")

for resource in [
    None,
    "",
    "document",
    "subdocument",
    "xmlhttprequest",
    "media",
    "script",
    "stylesheet",
    "image",
    "websocket",
    "MEDIA",
    "other",
]:
    before = new.total_requests

    call(
        "observe",
        "https://example.com/resource",
        resource,
        seeds["tab-1"],
    )

    expected_increment = int(
        resource in (
            "subdocument",
            "xmlhttprequest",
            "media",
        )
    )

    equal(
        new.total_requests,
        before + expected_increment,
        "request eligibility",
    )

    snapshot("observation policy")

print("PASS: Request eligibility and accounting")


print("===== DUPLICATE OBSERVATIONS =====")

for index in range(32):
    call(
        "observe",
        "https://example.com/duplicate",
        "media",
        seeds["tab-1"],
    )

snapshot("duplicate observations")

print("PASS: Duplicate request accounting")


print("===== BOUNDED OBSERVATION MEMORY =====")

call("reset")

seed = call("get_tab_seed", "boot")[1]

for index in range(5001):
    call(
        "observe",
        f"https://example.com/request/{index}",
        "xmlhttprequest",
        seed,
    )

    if index in (0, 2499, 4999, 5000):
        snapshot(f"FIFO boundary {index}")

bounded = snapshot("bounded memory")

assert bounded["requests"] == 5001
assert bounded["observed"] == 2500

expected_fifo = [
    new_module.darkelf_pq_fingerprint(
        f"https://example.com/request/{index}",
        seed=seed,
    )
    for index in range(2501, 5001)
]

equal(
    new._native_session.fingerprints(),
    expected_fifo,
    "exact FIFO retention",
)

print("PASS: 5,001 requests and exact FIFO trimming")


print("===== WATCHDOG HEALTH =====")

healthy = call("watchdog")[1]

assert healthy["healthy"] is True
assert healthy["issues"] == []

snapshot("healthy watchdog")

print("PASS: Healthy watchdog")


print("===== WATCHDOG RECOVERY =====")

for field, value in [
    ("chain", None),
    ("generation", 0),
    ("seed_created", 0.0),
]:
    setattr(old, field, value)
    setattr(new, field, value)

    result = call("watchdog")[1]

    assert result["healthy"] is False
    assert "auto_reinitialized" in result["issues"]

    snapshot(f"watchdog recovery: {field}")

    assert call("watchdog")[1]["healthy"] is True

print("PASS: Watchdog recovery transitions")


print("===== RESET AND REKEY =====")

for index in range(16):
    generation = new.generation
    rekeys = new.rekeys

    advance(1.0)

    call("reset")

    state = snapshot(f"reset {index}")

    assert state["generation"] == generation + 1
    assert state["rekeys"] == rekeys + 1
    assert state["status"] == "standby"
    assert state["tabs"] == 1
    assert state["requests"] == 0
    assert state["observed"] == 0

print("PASS: Reset and rekey counters")


print("===== SESSION DESTRUCTION =====")

call("destroy")

assert old.chain is None
assert new.chain is None

assert old._destroyed
assert new._destroyed

assert old.total_requests == 0
assert new.total_requests == 0

assert not old.seen
assert not new.seen

assert old._tabs.count() == 0
assert new._tabs.count() == 0

for method, args in [
    ("status", ()),
    ("status_info", ()),
    ("seed_age", ()),
    ("get_tab_seed", ("boot",)),
    ("canvas_seed", ("boot",)),
    ("derive_key", (b"test",)),
    ("update_chain", ("boot", "https://example.com")),
    ("observe", ("https://example.com", "media", b"x")),
]:
    result = call(method, *args)

    assert result == (
        "exception",
        "RuntimeError",
        "DarkelfPQ has been destroyed",
    )

# Ineligible observations return before the destroyed-state guard.
assert call(
    "observe",
    "https://example.com",
    "image",
    b"x",
) == ("return", None)

destroyed = call("watchdog")[1]

assert destroyed["healthy"] is False
assert destroyed["status"] == "destroyed"
assert "destroyed" in destroyed["issues"]
assert "auto_reinitialized" not in destroyed["issues"]

print("PASS: Destroyed-state behavior and exceptions")


print("===== SESSION REINITIALIZATION =====")

call("initialize")

state = snapshot("reinitialized session")

assert state["status"] == "standby"
assert state["tabs"] == 1
assert not new._destroyed

assert call("watchdog")[1]["healthy"] is True

call("destroy")

print("PASS: Session reinitialization")

print(
    f"PASS: PQ differential lifecycle parity "
    f"({checks:,} equality checks)"
)
