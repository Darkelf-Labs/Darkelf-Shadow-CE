# 🕶️ Darkelf Shadow CE

**Latest Release: 7.1.5** | macOS Apple Silicon (ARM64)

Darkelf Shadow CE is a privacy-focused macOS browser built with Python, PySide6 and a customized, Rust-enabled QtWebEngine/Chromium engine maintained by Darkelf Labs.

## ✨ What's New in 7.1.5

- Introduced native Rust integration within the customized Chromium engine.
- Enabled Rust PNG support, C++/Rust interoperability and V8 Temporal support.
- Integrated Rust-based font processing, JSON parsing, graphics and internationalization components.
- Updated Chromium to 140.0.7339.264.
- Improved live accent-color synchronization across settings, dialogs, menus and Runtime Monitoring.
- Retained Darkelf Script Shield, per-site permissions and independent JavaScript controls.
- Retained canvas fingerprinting protection, WebRTC blocking, native WebAuthn, Touch ID, local passkeys and proprietary media codec support.
- Verified native Rust symbols in the distributed ARM64 engine, application code signing, Apple notarization and Gatekeeper acceptance.

## 🦀 Native Rust Integration

Darkelf Shadow CE uses a hybrid C++/Rust Chromium engine compiled natively for Apple Silicon with Rust 1.100.1. Selected Rust components reduce exposure to memory-safety errors in the engine paths that use them.

| Component | Purpose |
|---|---|
| Rust PNG | PNG image processing and decoding |
| Skia Rust / C++ bridge | Graphics integration and native interoperability |
| Read Fonts | Parsing OpenType and TrueType font data |
| Skrifa | Glyph outlines, metrics and font processing |
| Font Types | Strongly typed binary font structures |
| Serde JSON Lenient | Structured JSON data parsing |
| Temporal RS / Temporal CAPI | Date, time, calendar and time-zone calculations |
| ICU Calendar / ICU Locale | Internationalization and locale processing |
| Adler2 / CRC32Fast | Non-cryptographic data checksums |
| Hashbrown | Efficient hash-table data structures |
| Bytemuck | Checked conversions between compatible binary data types |

### Rust Build Configuration

| Feature | Status |
|---|---|
| Native Rust compilation | Enabled |
| C++/Rust interoperability | Enabled |
| Rust PNG | Enabled |
| V8 Temporal support | Enabled |
| Adler2 | Enabled |
| Dedicated PDF Fontations | Disabled |

The engine build produced 182 Rust library artifacts. Inspection of the distributed QtWebEngineCore binary returned 12,886 Rust-related symbol matches, with matching component counts after the theme synchronization rebuild.

Rust is compiled into the distributed engine; users do not need to install Rust or Cargo. Symbol matches demonstrate compiled integration, not the number of unique Rust functions or proof that every component is exercised at runtime. Rust does not eliminate all vulnerabilities or make the entire Chromium engine memory-safe.

## 🛡️ Darkelf Script Shield

Application-level network script filtering with three modes:

| Mode | Purpose |
|---|---|
| Standard | Maximum compatibility; Shield site rules are paused. |
| Enhanced | Selective script restrictions. |
| Strict | Aggressive network-level script restrictions. |

Website permissions include temporary session trust, permanent trust, external script blocking and resetting to the global mode.

Script Shield operates separately from the global JavaScript toggle. Network-level filtering does not guarantee blocking of inline JavaScript. Restrictive modes may affect website functionality and video playback.

## 🎨 Interface & Personalization

- Live accent-color synchronization across supported interface components.
- Updated settings pages, dialogs, submenu indicators and Runtime Monitoring accents.
- Refined translucent menus, submenu positioning and macOS-inspired interface.

## 🔧 Architecture

| Component | Version / Technology |
|---|---|
| Application | 7.1.5 |
| Python | 3.14.8 |
| PySide6 / Qt application libraries | 6.12.1 |
| Custom engine build SDK | Qt 6.12.1 |
| Customized QtWebEngine | 6.140.0 |
| Chromium | 140.0.7339.264 |
| Rust compiler | 1.100.1 |
| Nuitka | 4.1.3 |
| Platform | macOS ARM64 |

The independently compiled, Rust-enabled Darkelf QtWebEngine framework replaces the standard bundled QtWebEngineCore framework during release packaging.

## 🔐 Privacy & Security

- Sentinel content and tracker filtering.
- Script Shield and independent JavaScript execution controls.
- Canvas fingerprinting protection.
- WebRTC disabled at the custom engine build level.
- Chromium renderer sandbox architecture and macOS Hardened Runtime.
- Native Rust memory-safety protections in selected engine components.
- Native WebAuthn/FIDO2 and macOS Touch ID authentication.
- Local, device-bound passkeys stored using a dedicated macOS Keychain access group.
- Proprietary media codec support.
- Developer ID signing, Apple notarization and SHA-256 release verification workflow.

Darkelf does not provide a traditional password vault or cloud-based passkey synchronization. Local passkeys may persist independently of browsing-data cleanup and are separate from Apple Passwords credentials.

No browser guarantees complete anonymity or protection against every vulnerability. Fingerprinting tests are indicative and do not establish universal resistance.

## ✅ Release Validation

| Check | Result |
|---|---|
| Distributed engine architecture | Native ARM64 |
| Rust-related symbol matches | 12,886 |
| Rust symbol count retention after rebuild | Exact match |
| Canvas protection detection (BrowserLeaks) | Detected |
| WebRTC leak testing | Blocked in testing |
| DMG disk image integrity | Verified |
| Application code signature | Valid |
| Nested Qt frameworks and WebEngine helper | Validated |
| Application notarization ticket | Validated |
| macOS Gatekeeper | Accepted — Notarized Developer ID |

These results reflect release validation and observed tests, not an independent security audit or a guarantee against vulnerabilities.

## 📦 Installation

1. Download `Darkelf-Shadow-7.1.5.dmg` and its accompanying checksum from [GitHub Releases](https://github.com/Darkelf-Labs/Darkelf-Shadow-CE/releases).
2. Verify the download using the checksum command below.
3. Open the disk image and drag Darkelf Shadow into Applications.
4. Launch the application.

```bash
shasum -a 256 -c Darkelf-Shadow-7.1.5.dmg.sha256
```

Use the checksum accompanying the exact DMG revision you downloaded.

To verify the installed application:

```bash
APP="/Applications/Darkelf Shadow.app"
codesign --verify --deep --strict --verbose=2 "$APP"
xcrun stapler validate "$APP"
spctl --assess --type execute --verbose=4 "$APP"
```

## 📄 Licensing

Third-party components, including Rust libraries, remain subject to their respective licenses. See `LICENSE`, `LICENSE.LGPL21`, `GPL-3.0.txt`, `THIRD_PARTY_NOTICES.txt`, `QT_SOURCE.md` and `QT_RELINKING.md` for details.

## 🔗 Project Links

- [Darkelf Labs](https://github.com/Darkelf-Labs)
- [Darkelf Shadow CE](https://github.com/Darkelf-Labs/Darkelf-Shadow-CE)
- [Releases](https://github.com/Darkelf-Labs/Darkelf-Shadow-CE/releases)

---

**Developed by Darkelf Labs.**
