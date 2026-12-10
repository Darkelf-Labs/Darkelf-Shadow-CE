# Darkelf Shadow CE 7.1.9

**Privacy-focused browsing with hardened off-the-record sessions, native Rust filtering and a customized Chromium engine.**

[Website](https://darkelfbrowser.com/) · [Downloads](https://github.com/Darkelf-Labs/Darkelf-Shadow-CE/releases) · [PyPI](https://pypi.org/project/darkelf-shadow/) · [Report an issue](https://github.com/Darkelf-Labs/Darkelf-Shadow-CE/issues)

## What's new in 7.1.9

- Darkelf Native 1.0.0 stable is now the mandatory Rust filtering engine.
- Removed the legacy `shadow/filters.py` module and Python filtering fallback.
- Native filter list downloading, compilation, network matching, cosmetic rule processing and unified request evaluation.
- Direct browser startup through `shadow/cli.py`, without the legacy boot module or splash screen.
- Updated release packaging to validate and bundle the native ARM64 wheel.
- Retained customized macOS QtWebEngine integration and native WebAuthn support.

The Python `shadow/filter_runtime.py` module coordinates the native engine. The Qt request interceptor and browser GUI remain Python-based.

### Filtering performance

Development measurements showed filter initialization decreasing from 8.34 seconds with the legacy Python backend to 3.19 seconds with Darkelf Native 1.0.0 (approximately 62% less initialization time), with 581,628 network rules and 114,777 cosmetic rules in the measured native run. These figures are not total browser startup or packaged DMG benchmarks; results vary with hardware, cache state and filter lists.

## Features

- Hardened off-the-record browsing.
- Network advertisement and tracker filtering, with cosmetic filtering.
- Mandatory native Rust network and cosmetic filtering, without a Python fallback.
- Darkelf Script Shield with Standard, Enhanced and Strict (network-only) modes.
- Website-specific script permissions and independent global JavaScript controls.
- Canvas fingerprinting protection.
- MiniAI Sentinel.
- Native macOS WebAuthn/FIDO2, Touch ID and passkey integration in the custom macOS build.

## Release configuration

| Component | Version / configuration |
| --- | --- |
| Darkelf Shadow CE | 7.1.9 |
| Darkelf Native | 1.0.0 |
| Native package minimum Python | 3.11 (compatible native build required) |
| macOS release runtime | CPython 3.14 |
| PySide6 / Qt | 6.12.1 |
| Custom QtWebEngine | 6.140.0 |
| Chromium | 140.0.7339.264 |
| Nuitka | 4.1.3 |
| Official macOS DMG | Apple Silicon ARM64 |
| Official native wheel | CPython 3.14, macOS ARM64 |

## Installation

### macOS — Apple Silicon

Download the DMG and its SHA-256 checksum from [GitHub Releases](https://github.com/Darkelf-Labs/Darkelf-Shadow-CE/releases).

To verify the download, place both files in the same directory and run:

```bash
shasum -a 256 -c Darkelf-Shadow-7.1.9.dmg.sha256
```

Open the DMG and drag Darkelf Shadow into Applications.

The official DMG is the distribution intended for the customized QtWebEngine runtime, native macOS passkeys and packaged media compatibility.

### Python package

Once the browser and compatible native dependency are published to PyPI, install on Apple Silicon using CPython 3.14:

```bash
pipx install darkelf-shadow==7.1.9 --python python3.14
```

Launch:

```bash
darkelf-shadow
```

Darkelf Native 1.0.0 is required. Environments without a compatible native wheel must build the extension from source; there is no Python filtering fallback. Standard PySide6 installations do not include the custom DMG's QtWebEngine patches. The official DMG is the recommended distribution for macOS.

## Development

```bash
git clone https://github.com/Darkelf-Labs/Darkelf-Shadow-CE.git
cd Darkelf-Shadow-CE
python3.14 -m venv .venv
source .venv/bin/activate
python -m pip install maturin
```

Install Rust. The native source is included in the repository under `darkelf-native/`. With the browser virtual environment active, run:

```bash
cd darkelf-native
cargo fmt --all -- --check
cargo check --locked
cargo test --locked
maturin develop --release --locked
python smoke_test.py
```

If the source distribution does not include `Cargo.lock`, generate it with `cargo generate-lockfile` before running the locked commands.

Return to the browser repository root and install the browser:

```bash
cd ..
python -m pip install -e .
python main.py
```

To build a distributable native wheel on Apple Silicon, run from the native source directory:

```bash
maturin build --release --locked \
  --interpreter "$(command -v python)" \
  --target aarch64-apple-darwin
```

The resulting Darkelf Native 1.0.0 wheel must match the target Python ABI and architecture.

### Diagnostics

Enable filtering diagnostics:

```bash
DARKELF_DIAGNOSTICS=1 python main.py
```

Successful native initialization is indicated by the startup log message `Mandatory unified native runtime initialized`. A missing or incompatible native extension must be corrected before launching the browser.

For the installed macOS application, use `/Applications/Darkelf Shadow.app/Contents/MacOS/main` instead of `python main.py`.

## Privacy and compatibility

Darkelf Shadow CE aims to reduce tracking and unwanted network requests while maintaining practical website compatibility. No browser can guarantee complete anonymity or protection against every tracking technique. Website functionality may vary depending on filter lists, script permissions and the underlying engine.

## License

Darkelf Shadow CE is distributed under the GNU Lesser General Public License v3. See [LICENSE](LICENSE) for the applicable terms and the repository's third-party notices and Qt source/relinking documentation for component-specific information.

## Project

Developed by **Dr. Kevin Moore — Darkelf Labs**.

- Website: https://darkelfbrowser.com/
- Source: https://github.com/Darkelf-Labs/Darkelf-Shadow-CE
- Native package: https://pypi.org/project/darkelf-native/
