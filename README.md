# Darkelf Shadow CE 7.5.12

[![OpenSSF Best Practices](https://www.bestpractices.dev/projects/18499/badge)](https://www.bestpractices.dev/projects/18499)
[![OpenSSF Scorecard](https://api.scorecard.dev/projects/github.com/Darkelf-Labs/Darkelf-Shadow-CE/badge)](https://scorecard.dev/viewer/?uri=github.com/Darkelf-Labs/Darkelf-Shadow-CE)

Privacy-focused browsing with a hybrid Rust, C++, Objective-C++, Python,
JavaScript and Chromium architecture.

[Website](https://darkelfbrowser.com/) |
[Downloads](https://github.com/Darkelf-Labs/Darkelf-Shadow-CE/releases) |
[PyPI](https://pypi.org/project/darkelf-shadow/) |
[Native PyPI](https://pypi.org/project/darkelf-native/) |
[Documentation](docs/README.md) |
[Release Scripts](scripts/release/) |
[Issues](https://github.com/Darkelf-Labs/Darkelf-Shadow-CE/issues)

## Release 7.5.12

Release 7.5.12 introduces native Rust keyboard shortcut recognition, improved browser focus handling and a redesigned Darkelf Inspector, Help and Keyboard Shortcuts interface. The mandatory native filtering and Qt bridge architecture remains in place. Distribution is subject to successful release validation.

Darkelf Shadow CE 7.5.12 integrates the mandatory
Darkelf Native 6.0.5 Rust backend.

The application combines native filtering, browser services,
security policies, subscription management and Qt integration
with a customized Chromium runtime in the official macOS DMG.

### New in 7.5.12

- Migrated keyboard shortcut recognition and the shortcut registry to Rust.
- Retained Python Qt event dispatch and browser action execution.
- Added a native registry of 15 keyboard shortcuts.
- Added immediate shortcut handling for Chromium webpage focus.
- Prevented duplicate shortcut dispatch between Qt event stages.
- Restored keyboard focus on browser startup.
- Restored shortcut functionality after minimizing and reopening from the Dock.
- Redesigned Darkelf Inspector, Help and Keyboard Shortcuts panels.
- Improved panel sizing, button proportions and accent color synchronization.
- Added an interactive keyboard shortcut tester.
- Removed the HTTP Blocks statistic from the visible MiniAI panel without removing underlying security policies.
- Retained the existing custom Chromium and native Qt runtime.

## Core architecture

| Component | Version |
| --- | --- |
| Darkelf Shadow CE | 7.5.12 |
| Darkelf Native | 6.0.5 |
| Python | CPython 3.14.11 |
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
| Rust | Filtering, security policies, shortcut recognition, browser services, state management and native processing |
| C++ | Native Qt UI, widgets, downloads, menus, tabs, panels, icons, palettes and stylesheets |
| Objective-C++ | Native macOS window integration and corners |
| Python | PySide6 integration, application orchestration and UI |
| JavaScript | Chromium content scripts and browser-side protection |
| HTML | Native homepage template |

Both the Rust filtering backend and the unified native Qt
bridge are mandatory in Darkelf Shadow CE 7.5.12.

The native Qt bridge is implemented in C++ and Objective-C++
and built against Qt 6.12.1.

There is no legacy Python filtering or Qt bridge fallback.

## Privacy and security

- Memory-based HTTP caching and non-persistent cookies.
- Off-the-record profile for source-based launches.
- Dedicated browser profile in the official macOS application.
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

Darkelf Native 6.0.5 provides:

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
- Native keyboard shortcut registry and recognition.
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

- Darkelf-Shadow-7.5.12.dmg
- Darkelf-Shadow-7.5.12.dmg.sha256

From:

https://github.com/Darkelf-Labs/Darkelf-Shadow-CE/releases

Verify the downloaded DMG:

    shasum -a 256 -c Darkelf-Shadow-7.5.12.dmg.sha256

Open the DMG and drag Darkelf Shadow into Applications.

The official DMG includes the customized QtWebEngine
runtime and packaged macOS integrations.

### Python package availability

Darkelf Shadow CE 7.5.12 requires a platform-specific
native Qt bridge in addition to Darkelf Native 6.0.5.

The Python distribution uses the mandatory native Rust backend
and platform-specific Darkelf Qt 1.0.0 bridge. Consult current
PyPI availability and platform compatibility before installation.

Darkelf Native 6.0.5 targets macOS ARM64, Windows x64,
Linux x64 and Linux ARM64. Release availability is determined
by the verified CI publication results.

Native Rust wheel availability does not imply full browser
compatibility on every platform.

The validated application distribution targets macOS ARM64.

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

Install the browser:

    cd ..
    python -m pip install -e .
    export QT_SDK="/path/to/Qt/6.12.1/macos"
    bash native-build/build-native.sh
    export DYLD_FRAMEWORK_PATH="$QT_SDK/lib"
    python native-build/smoke-native.py
    python main.py

The custom Chromium runtime additionally requires the
matching Darkelf QtWebEngine build and runtime configuration.

The official release script uses the developer's local
build environment and requires the corresponding Qt SDK,
engine staging directory and signing configuration.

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

Successful native initialization includes:

    Mandatory native filtering engines initialized
    Native C++ toolbar buttons styled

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
- [THIRD_PARTY_NOTICES.txt](THIRD_PARTY_NOTICES.txt)
- [QT_RELINKING.md](QT_RELINKING.md)
- [CHANGELOG.md](CHANGELOG.md)
- [Darkelf Native](darkelf-native/README.md)
- [Native Release Notes](darkelf-native/RELEASE_NOTES.md)

Third-party components retain their respective licenses.

No independent security certification or new performance
benchmark is claimed for this release.

Copyright © 2026 Darkelf Labs and contributors.
