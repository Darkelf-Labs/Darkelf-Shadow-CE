# Darkelf Shadow CE 7.1.8

**Privacy-focused browsing with hardened off-the-record sessions, native Rust filtering and a customized Chromium engine.**

[Website](https://darkelfbrowser.com/) · [Downloads](https://github.com/Darkelf-Labs/Darkelf-Shadow-CE/releases) · [PyPI](https://pypi.org/project/darkelf-shadow/) · [Report an issue](https://github.com/Darkelf-Labs/Darkelf-Shadow-CE/issues)

## What's new in 7.1.8

- Improved network filter validation to reject globally scoped, unqualified one- and two-character ASCII alphanumeric blocking rules.
- Resolved the identified video playback interference caused by the standalone `em` filter rule.
- Updated filter compilation cache format to regenerate previously compiled filter lists.
- Updated the native Rust filtering package to version 0.1.1.
- Synchronized the Settings and splash screen version labels.
- Retained the customized macOS QtWebEngine integration and native WebAuthn support.

The filter validation safeguard operates during Python filter compilation and Python network parsing. Compiled rules are sanitized before being supplied to the native engine during normal browser operation.

## Features

- Hardened off-the-record browsing.
- Network advertisement and tracker filtering, with cosmetic filtering.
- Rust-accelerated network filtering and token matching, with a Python fallback.
- Darkelf Script Shield with Standard, Enhanced and Strict (network-only) modes.
- Website-specific script permissions and independent global JavaScript controls.
- Canvas fingerprinting protection.
- MiniAI Sentinel.
- Native macOS WebAuthn/FIDO2, Touch ID and passkey integration in the custom macOS build.

## Release configuration

| Component | Version / configuration |
| --- | --- |
| Darkelf Shadow CE | 7.1.8 |
| Darkelf Native | 0.1.1 |
| Minimum Python | 3.11 |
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
shasum -a 256 -c Darkelf-Shadow-7.1.8.dmg.sha256
```

Open the DMG and drag Darkelf Shadow into Applications.

The official DMG is the distribution intended for the customized QtWebEngine runtime, native macOS passkeys and packaged media compatibility.

### Python package

Once the release is published to PyPI:

```bash
pipx install darkelf-shadow==7.1.8
```

For the official native filtering wheel on Apple Silicon, use CPython 3.14:

```bash
pipx install darkelf-shadow==7.1.8 --python python3.14
```

Launch:

```bash
darkelf-shadow
```

The Python package supports Python 3.11 and newer, subject to dependency availability. The native dependency is selected automatically for macOS ARM64 with CPython 3.14. Other supported environments use the Python filtering backend. Standard PySide6 installations do not include the custom DMG's QtWebEngine patches.

## Development

```bash
git clone https://github.com/Darkelf-Labs/Darkelf-Shadow-CE.git
cd Darkelf-Shadow-CE
python3.14 -m venv .venv
source .venv/bin/activate
python -m pip install -e .
python main.py
```

To build the native filtering wheel locally on Apple Silicon, install Rust and Maturin, then run:

```bash
cd darkelf_native
cargo fmt --all -- --check
cargo check --locked
cargo test --locked
maturin build --release --locked \
  --interpreter "$(command -v python3.14)" \
  --target aarch64-apple-darwin
```

Install the resulting 0.1.1 wheel into the intended Python 3.14 environment.

### Diagnostics

Enable filtering diagnostics:

```bash
DARKELF_DIAGNOSTICS=1 python main.py
```

Test the Python fallback independently:

```bash
DARKELF_NATIVE_FILTERS=0 DARKELF_DIAGNOSTICS=1 python main.py
```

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
