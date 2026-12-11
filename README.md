# Darkelf Shadow CE 7.1.10

**Privacy-focused browsing with hardened off-the-record sessions, native Rust filtering and a customized Chromium engine.**

[Website](https://darkelfbrowser.com/) · [Downloads](https://github.com/Darkelf-Labs/Darkelf-Shadow-CE/releases) · [PyPI](https://pypi.org/project/darkelf-shadow/) · [Report an issue](https://github.com/Darkelf-Labs/Darkelf-Shadow-CE/issues)

## What's new in 7.1.10

- Mandatory Darkelf Native 1.2.0 stable engine, including native URL policies, Script Shield decisions, Sentinel state, cryptographic helpers and merged-cache management.
- Native scriptlet, fingerprint and video script registries, Canvas policy and shared script registration plans.
- Consolidated Python script adapters into `shadow/script_runtime.py`; retired three redundant modules.
- Existing JavaScript algorithms and Qt integration retained; video script installation remains disabled by default.
- Native macOS WebAuthn and custom QtWebEngine configuration retained.

Python remains responsible for Qt integration and application lifecycle; Chromium executes JavaScript. No new performance benchmark is claimed for this release.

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
| Darkelf Shadow CE | 7.1.10 |
| Darkelf Native | 1.2.0 |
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
shasum -a 256 -c Darkelf-Shadow-7.1.10.dmg.sha256
```

Open the DMG and drag Darkelf Shadow into Applications.

The official DMG is the distribution intended for the customized QtWebEngine runtime, native macOS passkeys and packaged media compatibility.

### Python package

Once the browser and compatible native dependency are published to PyPI, install on Apple Silicon using CPython 3.14:

```bash
pipx install darkelf-shadow==7.1.10 --python python3.14
```

Launch:

```bash
darkelf-shadow
```

Darkelf Native 1.2.0 is required. Environments without a compatible native wheel must build the extension from source; there is no Python filtering fallback. Standard PySide6 installations do not include the custom DMG's QtWebEngine patches. The official DMG is the recommended distribution for macOS.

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

The resulting Darkelf Native 1.2.0 wheel must match the target Python ABI and architecture.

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
