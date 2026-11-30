# 🕶️ Darkelf Shadow CE

**Latest Release: 7.1.3** | macOS Apple Silicon (ARM64)

Darkelf Shadow CE is a privacy-focused macOS browser built with Python, PySide6 and a customized QtWebEngine/Chromium engine maintained by Darkelf Labs.

## ✨ What's New in 7.1.3

- Introduced Darkelf Script Shield with three security modes and per-site permissions.
- Retained independent global JavaScript controls.
- Refined translucent menus, submenu positioning and macOS-inspired interface.
- Retained custom WebAuthn, Touch ID, local passkeys and proprietary media codec support.
- Continued use of the customized QtWebEngine framework and release integrity verification workflow.

## 🛡️ Darkelf Script Shield

Application-level network script filtering with three modes:

| Mode | Purpose |
|---|---|
| Standard | Maximum compatibility; Shield site rules are paused. |
| Enhanced | Selective script restrictions. |
| Strict | Aggressive network-level script restrictions. |

Website permissions include temporary session trust, permanent trust, external script blocking and resetting to the global mode.

Script Shield operates separately from the global JavaScript toggle. Network-level filtering does not guarantee blocking of inline JavaScript. Restrictive modes may affect website functionality and video playback.

## 🔧 Architecture

| Component | Version / Technology |
|---|---|
| Application | 7.1.3 |
| Python | 3.14 |
| PySide6 / Qt application libraries | 6.12.0 |
| Custom engine build SDK | Qt 6.12.1 |
| Customized QtWebEngine | 6.140.0 |
| Chromium | 140.0.7339.225 |
| Nuitka | 4.1.3 |
| Platform | macOS ARM64 |

The independently compiled Darkelf QtWebEngine framework replaces the standard bundled QtWebEngineCore framework during release packaging.

## 🔐 Privacy & Security

- Sentinel content and tracker filtering.
- Script Shield and independent JavaScript execution controls.
- WebRTC disabled at the custom engine build level.
- Chromium subprocess sandboxing and macOS Hardened Runtime.
- Native WebAuthn/FIDO2 and macOS Touch ID authentication.
- Local, device-bound passkeys stored using a dedicated macOS Keychain access group.
- Proprietary media codec support.
- Developer ID signing, Apple notarization and SHA-256 release verification workflow.

Darkelf does not provide a traditional password vault or cloud-based passkey synchronization. Local passkeys may persist independently of browsing-data cleanup and are separate from Apple Passwords credentials.

No browser guarantees complete anonymity or protection against every vulnerability.

## 📦 Installation

1. Download `Darkelf-Shadow-7.1.3.dmg` from [GitHub Releases](https://github.com/Darkelf-Labs/Darkelf-Shadow-CE/releases).
2. Open the disk image and drag Darkelf Shadow into Applications.
3. Launch the application.

Verify the download using the accompanying checksum file:

```bash
shasum -a 256 -c Darkelf-Shadow-7.1.3.dmg.sha256
```

## 📄 Licensing

Third-party components remain subject to their respective licenses. See `LICENSE`, `LICENSE.LGPL21`, `GPL-3.0.txt`, `THIRD_PARTY_NOTICES.txt`, `QT_SOURCE.md` and `QT_RELINKING.md` for details.

## 🔗 Project Links

- [Darkelf Labs](https://github.com/Darkelf-Labs)
- [Darkelf Shadow CE](https://github.com/Darkelf-Labs/Darkelf-Shadow-CE)
- [Releases](https://github.com/Darkelf-Labs/Darkelf-Shadow-CE/releases)

---

**Developed by Darkelf Labs.**

*Privacy-focused browsing. Customized browser technology. Native macOS integration.*
