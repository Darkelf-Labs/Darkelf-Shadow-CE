# Darkelf Shadow CE 7.3.0

Privacy-focused browsing with a hybrid Rust, C++, Python,
JavaScript and Chromium architecture.

[Website](https://darkelfbrowser.com/) |
[Downloads](https://github.com/Darkelf-Labs/Darkelf-Shadow-CE/releases) |
[PyPI](https://pypi.org/project/darkelf-shadow/) |
[Native PyPI](https://pypi.org/project/darkelf-native/) |
[Issues](https://github.com/Darkelf-Labs/Darkelf-Shadow-CE/issues)

## Release 7.3.0

Darkelf Shadow CE 7.3.0 integrates the mandatory
Darkelf Native 6.0.1 Rust backend.

The application combines native filtering, browser services,
security policies, subscription management and Qt integration
with a customized Chromium runtime in the official macOS DMG.

## Core architecture

| Component | Version |
| --- | --- |
| Darkelf Shadow CE | 7.3.0 |
| Darkelf Native | 6.0.1 |
| Python | CPython 3.14 |
| PySide6 | 6.12.1 |
| Qt | 6.12.1 |
| Custom QtWebEngine | 6.140.0 |
| Chromium | 140.0.7339.264 |
| Nuitka | 4.1.3 |
| Rust edition | 2024 |
| Official DMG architecture | Apple Silicon ARM64 |
| License | LGPL-3.0-only |

## Hybrid architecture

| Language | Responsibilities |
| --- | --- |
| Rust | Filtering, security policies, browser services, state management and native processing |
| C++ | Native Qt window and toolbar bridges |
| Python | PySide6 integration, application orchestration and UI |
| JavaScript | Chromium content scripts and browser-side protection |
| HTML | Native homepage template |

Rust filtering is mandatory. Compatible C++ bridges are
used when available, with Python-based Qt configuration
available as a fallback for those bridges.

There is no legacy Python filtering engine fallback.

## Privacy and security

- Hardened off-the-record browsing.
- Mandatory native Rust network filtering.
- Advertisement and tracker filtering.
- Cosmetic and procedural filtering.
- Advanced network rule precedence.
- Important-rule handling.
- Tracking parameter removal.
- Signed URL safeguards.
- Native resource redirection.
- Scriptlet registry and compatibility policies.
- Standard, Enhanced and Strict Script Shield modes.
- Website-specific JavaScript permissions.
- Canvas fingerprinting protection.
- MiniAI Sentinel security monitoring.
- Native browser and tab state management.
- Session-only bookmarks.
- Native Inspector processing.
- Native subscription planning and cache management.
- Native cryptographic fingerprint processing.
- Custom macOS WebAuthn and passkey integration in the DMG.

Cryptographic fingerprinting and session-state features
do not constitute post-quantum TLS or independently
guarantee protection against man-in-the-middle attacks.

## Native filtering architecture

Darkelf Native 6.0.1 provides:

- Native filter subscription downloading.
- Subscription catalog management.
- Native refresh policy and cache planning.
- Filter compilation and indexing.
- Network and cosmetic matching.
- URL and domain classification.
- Native request evaluation.
- Script Shield policy processing.
- Scriptlet generation and registration planning.
- Native MiniAI matching.
- Sentinel counters and anomaly processing.
- Native browser services.
- SHA-256, SHA3-512 and HMAC processing.

Python retains Qt request interception, GUI orchestration,
settings integration and application lifecycle management.

Expanded scriptlets and dynamic procedural execution
remain subject to their configured safety policies.

## Platform build targets

| Platform | Architecture | Native wheel target |
| --- | --- | --- |
| macOS | ARM64 | aarch64-apple-darwin |
| Windows | x64 | x86_64-pc-windows-msvc |
| Linux | x64 | x86_64-unknown-linux-gnu |
| Linux | ARM64 | aarch64-unknown-linux-gnu |

The GitHub Actions matrix builds and validates native
CPython 3.14 wheels for these targets.

A native wheel build does not independently establish
full browser compatibility.

The official custom QtWebEngine DMG targets macOS
Apple Silicon.

Consult the latest GitHub Actions results and PyPI
wheel availability before installing on other platforms.

## Installation

### macOS Apple Silicon

Download the published release assets:

- Darkelf-Shadow-7.3.0.dmg
- Darkelf-Shadow-7.3.0.dmg.sha256

From:

https://github.com/Darkelf-Labs/Darkelf-Shadow-CE/releases

Verify the downloaded DMG:

    shasum -a 256 -c Darkelf-Shadow-7.3.0.dmg.sha256

Open the DMG and drag Darkelf Shadow into Applications.

The official DMG includes the customized QtWebEngine
runtime and packaged macOS integrations.

### Python package

After both compatible packages are published to PyPI:

    pipx install darkelf-shadow==7.3.0 --python python3.14

Launch:

    darkelf-shadow

Upgrade an existing installation:

    pipx upgrade darkelf-shadow

The Python distribution requires:

- CPython 3.14
- PySide6 >= 6.12.1
- Darkelf Native 6.0.1

Standard PySide6 installations do not automatically
include the custom QtWebEngine patches, native macOS
authentication integration or packaged C++ bridge
libraries distributed with the official DMG.

### Windows

Once compatible native and PySide6 wheels are published
and validated:

    pipx install darkelf-shadow==7.3.0 --python 3.14

### Linux

Once compatible native and PySide6 wheels are published
and validated:

    pipx install darkelf-shadow==7.3.0 --python python3.14

Linux native wheels target manylinux 2.28.

Platform-specific runtime dependencies may be required.

## Development

Clone the repository:

    git clone https://github.com/Darkelf-Labs/Darkelf-Shadow-CE.git
    cd Darkelf-Shadow-CE
    python3.14 -m venv .venv
    source .venv/bin/activate
    python -m pip install --upgrade pip
    python -m pip install maturin ruff build twine bandit

Build the mandatory native backend:

    cd darkelf-native
    cargo fmt --all -- --check
    cargo check --locked
    cargo clippy --locked --all-targets -- -D warnings
    cargo test --locked
    maturin develop --release --locked
    python smoke_test.py
    python -O smoke_test.py

Install the browser:

    cd ..
    python -m pip install -e .
    ruff check .
    python -m compileall -q shadow main.py
    python main.py

## Native regression tests

The repository contains regression tests covering:

- Network rule precedence.
- Subscription ordering.
- Subscription catalog management.
- Refresh policy.
- Download caps.
- Cache planning.
- Compatibility policies.
- URL parameter removal.
- Resource redirection.
- Procedural filtering.
- Scriptlet isolation and output parity.

See the darkelf-native directory and GitHub Actions
workflow for the configured test suite.

## Diagnostics

Enable diagnostics:

    DARKELF_DIAGNOSTICS=1 python main.py

Successful native initialization is indicated by:

    Mandatory unified native runtime initialized

When compatible C++ bridges are installed:

    Native C++ window configured
    Native C++ toolbar configured

## Custom QtWebEngine

The official macOS distribution uses a customized
QtWebEngine runtime built against Qt 6.12.1.

Custom engine capabilities are distribution-specific
and must not be assumed to exist in standard PySide6
installations.

See [QT_SOURCE.md](QT_SOURCE.md) for corresponding-source
information and release provenance requirements.

## Licensing

Darkelf Shadow CE and its original native extension
are distributed under LGPL-3.0-only.

See:

- [LICENSE](LICENSE)
- [QT_SOURCE.md](QT_SOURCE.md)
- [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)
- [Darkelf Native](darkelf-native/README.md)
- [Native Release Notes](darkelf-native/RELEASE_NOTES.md)

Third-party components retain their respective licenses.

No independent security certification or new performance
benchmark is claimed for this release.

Copyright © 2026 Darkelf Labs and contributors.
