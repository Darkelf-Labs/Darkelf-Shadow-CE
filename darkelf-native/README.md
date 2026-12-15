# Darkelf Native 6.0.1

Mandatory native Rust backend for Darkelf Shadow CE 7.3.0.

## Architecture

Darkelf Native provides native processing for:

- Subscription downloading and catalog management.
- Filter compilation and indexing.
- Network and cosmetic matching.
- Unified request policy.
- URL and domain classification.
- Tracking parameter removal.
- Native resource redirection.
- Procedural cosmetic filtering.
- Scriptlet generation and registration planning.
- Subscription refresh and cache planning.
- Script Shield policies.
- MiniAI matching.
- Sentinel counters and anomaly processing.
- Native browser and tab services.
- Native SVG icon geometry.
- Cryptographic hashing and fingerprint processing.
- Canvas policy and fingerprint templates.
- Qt integration and bridge configuration.

Python retains Qt integration, GUI orchestration,
settings persistence and session lifecycle management.

Chromium executes browser-side JavaScript.

## Package configuration

| Component | Value |
| --- | --- |
| Native version | 6.0.1 |
| Browser version | 7.3.0 |
| Distribution | darkelf-native |
| Python import | darkelf_native |
| Rust edition | 2024 |
| Python release ABI | CPython 3.14 |
| Build backend | Maturin / PyO3 |
| License | LGPL-3.0-only |

## Native wheel build targets

| Platform | Target |
| --- | --- |
| macOS ARM64 | aarch64-apple-darwin |
| Windows x64 | x86_64-pc-windows-msvc |
| Linux x64 | x86_64-unknown-linux-gnu |
| Linux ARM64 | aarch64-unknown-linux-gnu |

Native wheel availability is subject to successful
platform validation and publication.

## Development build

Activate a CPython 3.14 virtual environment.

    python -m pip install maturin twine

Validate the Rust source:

    cargo fmt --all -- --check
    cargo check --locked
    cargo clippy --locked --all-targets -- -D warnings
    cargo test --locked

Audit dependencies:

    cargo audit

Install the development extension:

    maturin develop --release --locked

Run native tests:

    python smoke_test.py
    python -O smoke_test.py
    python compatibility_smoke.py
    python precedence_smoke.py
    python removeparam_smoke.py
    python redirect_smoke.py
    python procedural_smoke.py
    python scriptlet_isolation_smoke.py
    python plan_metadata_smoke.py
    python catalog_smoke.py
    python cap_policy_smoke.py
    python refresh_policy_smoke.py
    python refresh_count_smoke.py
    python ordered_subscription_smoke.py
    python lockdown_timeout_smoke.py

## macOS ARM64 wheel

    maturin build --release --locked --target aarch64-apple-darwin --interpreter python --out wheelhouse

## Windows x64 wheel

Run on a compatible Windows build environment:

    maturin build --release --locked --target x86_64-pc-windows-msvc --interpreter python --out wheelhouse

## Linux wheels

Portable Linux wheels are built using the repository
Maturin GitHub Actions configuration and manylinux 2.28.

## Nuitka integration

The packaged browser includes the native module using:

    --include-module=darkelf_native

Preserve the compatible Qt runtime, native bridge
configuration, signing and notarization settings.

## Validation

All published wheels should pass their configured
native smoke tests.

Exact scriptlet output parity must be maintained across
platforms. A successful Rust compilation alone does
not establish complete runtime compatibility.

The official macOS browser package and native wheels
require independent release validation.

## Licensing

LGPL-3.0-only.

See the repository LICENSE and THIRD_PARTY_NOTICES.md.

Third-party Rust dependencies retain their respective
licenses.

Copyright © 2026 Darkelf Labs and contributors.
