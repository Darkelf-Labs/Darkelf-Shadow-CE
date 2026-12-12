# Darkelf Shadow CE 7.1.11

Privacy-focused browsing with a hybrid Rust, C++, Python and Chromium architecture.

[Website](https://darkelfbrowser.com/) |
[Downloads](https://github.com/Darkelf-Labs/Darkelf-Shadow-CE/releases) |
[PyPI](https://pypi.org/project/darkelf-shadow/) |
[Issues](https://github.com/Darkelf-Labs/Darkelf-Shadow-CE/issues)

## What's new in 7.1.11

- Mandatory Darkelf Native 4.4.0 backend.
- Expanded native Rust application and browser services.
- Native browser state and tab management.
- Native navigation and URL classification.
- Native bookmark and download state management.
- Native homepage generation and SVG icon geometry.
- Native Inspector history and statistics processing.
- Expanded MiniAI Sentinel state and threat classification.
- Native cryptographic session and observation state management.
- Native C++ Qt window and toolbar configuration bridges.
- Consolidated native filtering and script registration services.
- Reduced Python backend responsibilities while retaining Qt integration.

## Hybrid architecture

| Language | Responsibilities |
| --- | --- |
| Rust | Network filtering, browser services, state management, security policies and processing |
| C++ | Native Qt window and toolbar configuration |
| Python | PySide6 integration, application orchestration and browser UI |
| JavaScript | Chromium content scripts and browser-side protection |
| HTML | Native homepage template |

Rust filtering is mandatory. The C++ bridges support Python-based
fallback configuration when compatible native bridge libraries are
unavailable.

## Features

- Hardened off-the-record browsing.
- Native network advertisement and tracker filtering.
- Cosmetic content filtering.
- Standard, Enhanced and Strict Script Shield modes.
- Website-specific script permissions.
- Canvas fingerprinting protection.
- MiniAI Sentinel security monitoring.
- Native browser and tab state management.
- Session-only bookmark management.
- Native Inspector processing.
- Native macOS WebAuthn, FIDO2 and passkey integration in the custom DMG.
- Customized QtWebEngine and Chromium runtime.

Cryptographic fingerprint and session-state features do not constitute
post-quantum TLS or independently guarantee protection against
man-in-the-middle attacks.

## Release configuration

| Component | Version |
| --- | --- |
| Darkelf Shadow CE | 7.1.11 |
| Darkelf Native | 4.4.0 |
| Release Python runtime | CPython 3.14 |
| PySide6 / Qt | 6.12.1 |
| Custom QtWebEngine | 6.140.0 |
| Chromium | 140.0.7339.264 |
| Nuitka | 4.1.3 |
| Rust edition | 2024 |
| Official macOS architecture | Apple Silicon ARM64 |
| Application license | LGPL-3.0-only |

## Installation

### macOS Apple Silicon

Once published, download the official DMG and SHA-256 checksum from
GitHub Releases.

Verify the download:

    shasum -a 256 -c Darkelf-Shadow-7.1.11.dmg.sha256

Open the DMG and drag Darkelf Shadow into Applications.

The official DMG is the intended distribution for the custom
QtWebEngine runtime, native macOS passkeys and packaged C++ bridges.

### Python package

After publication of both compatible packages:

    pipx install darkelf-shadow==7.1.11 --python python3.14

Launch:

    darkelf-shadow

The Python distribution requires darkelf-native 4.4.0.

Standard PySide6 installations do not include the custom QtWebEngine
patches distributed with the official DMG. Native C++ bridge
availability depends on the installed distribution.

## Development

Clone the repository:

    git clone https://github.com/Darkelf-Labs/Darkelf-Shadow-CE.git
    cd Darkelf-Shadow-CE
    python3.14 -m venv .venv
    source .venv/bin/activate
    python -m pip install --upgrade pip
    python -m pip install maturin ruff build twine

Build and validate the native Rust backend:

    cd darkelf-native
    cargo fmt --all -- --check
    cargo check --locked
    cargo clippy --locked --all-targets -- -D warnings
    cargo test --locked
    maturin develop --release --locked
    python smoke_test.py
    python -O smoke_test.py

Install and validate the browser:

    cd ..
    python -m pip install -e .
    ruff check .
    python -m compileall -q shadow
    python main.py

The C++ bridge sources are located in darkelf-native/cpp/.
They require a compatible Qt SDK and matching runtime libraries.

## Diagnostics

Enable filtering diagnostics:

    DARKELF_DIAGNOSTICS=1 python main.py

Successful mandatory native initialization is indicated by:

    Mandatory unified native runtime initialized

When compatible C++ bridges are installed, successful activation
is indicated by:

    Native C++ window configured
    Native C++ toolbar configured

## Source and licensing

Darkelf Shadow CE and its original native extension are distributed
under LGPL-3.0-only.

See LICENSE, QT_SOURCE.md and THIRD_PARTY_NOTICES.md for licensing,
third-party components and corresponding-source information.

Third-party dependencies retain their respective licenses.

No new performance benchmark or independent security certification
is claimed for this release.
