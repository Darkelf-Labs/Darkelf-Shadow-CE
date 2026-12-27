# Darkelf Shadow CE 8.0.0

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

## What's new in 8.0.0

- Moves the toolbar, settings, Inspector and additional presentation controls into C++ and Qt.
- Adds a standalone Rust C ABI for native integration. Python still coordinates browser sessions and Qt events.
- Uses Darkelf Native 6.0.6 and the Darkelf Qt 1.0.1 bridge for Python installations.
- Packages the Apple Silicon DMG with custom QtWebEngine 6.140.0 and Qt 6.12.1.

[Release notes](docs/releases/RELEASE-NOTES-8.0.0.md) · [Build instructions](docs/builds/BUILD-8.0.0.md)

## Core architecture

| Component | Version |
| --- | --- |
| Darkelf Shadow CE | 8.0.0 |
| Darkelf Native | 6.0.6 |
| Python | CPython 3.14.11 |
| PySide6 | 6.12.1 |
| Qt | 6.12.1 |
| Custom QtWebEngine | 6.140.0 |
| Chromium | 140.0.7339.264 |
| Security patches through (custom macOS source) | 157.0.8103.50 |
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
bridge are mandatory in Darkelf Shadow CE 8.0.0.

The native Qt bridge is implemented in C++ and Objective-C++
and built against Qt 6.12.1.

There is no legacy Python filtering or Qt bridge fallback.

## Privacy and security

- Memory-only HTTP/HTTPS caching and non-persistent cookies.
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

Darkelf Native 6.0.6 provides:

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

- Darkelf-Shadow-8.0.0.dmg
- Darkelf-Shadow-8.0.0.dmg.sha256

From:

https://github.com/Darkelf-Labs/Darkelf-Shadow-CE/releases

Verify the downloaded DMG:

    shasum -a 256 -c Darkelf-Shadow-8.0.0.dmg.sha256

Open the DMG and drag Darkelf Shadow into Applications.

The official DMG includes the customized QtWebEngine
runtime and packaged macOS integrations.

### Python packages

Use a CPython 3.14 virtual environment on a supported platform.

```bash
python -m pip install darkelf-shadow==8.0.0
python -m pip check
darkelf-shadow
```

[Shadow 8.0.0](https://pypi.org/project/darkelf-shadow/8.0.0/) pins
[Native 6.0.6](https://pypi.org/project/darkelf-native/6.0.6/) and
[Qt 1.0.1](https://pypi.org/project/darkelf-qt/1.0.1/).
The Qt bridge wheels target macOS 26 ARM64, Windows x64 and Linux
x64 or ARM64 with glibc 2.38 or newer. The bridge sets a higher
minimum platform version than the Rust wheel on macOS and Linux.
The custom macOS web engine is distributed separately in the DMG.

## Development

The following source build uses macOS ARM64 and a matching Qt SDK.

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
    PYTHONPATH="$PWD" python native-build/smoke-native.py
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

Check toolbar behavior directly from the repository root in a graphical session.

    PYTHONPATH="$PWD" python native-build/smoke-toolbar-native.py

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
