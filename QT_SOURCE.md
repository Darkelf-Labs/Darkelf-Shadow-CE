# Corresponding Qt / QtWebEngine Source — Darkelf Shadow CE 7.3.0

## Release configuration

- Platform: macOS ARM64 (Apple Silicon)
- Qt, PySide6 and Shiboken6: 6.12.1
- Custom QtWebEngine: 6.140.0, built against Qt 6.12.1
- Chromium: 140.0.7339.264
- Python: 3.14.10; Nuitka: 4.1.3
- Separate native Rust filtering extension: darkelf-native 6.0.1 (mandatory native filtering)

These versions describe the intended official DMG configuration, not the standard PySide6 installation from PyPI.

## Obtain corresponding source

The public application and native filtering source repository is:
https://github.com/Darkelf-Labs/Darkelf-Shadow-CE

Use the source revision corresponding to release 7.3.0, including the Darkelf Native 6.0.1 source under `darkelf-native/`, with `Cargo.toml`, `Cargo.lock`, `pyproject.toml` and `src/`.

Obtain Qt 6.12.1 sources from the [Qt archive](https://download.qt.io/archive/qt/6.12/6.12.1/) and the exact QtWebEngine 6.140.0 source archive used in the build (`qtwebengine-everywhere-src-6.140.0`). The archive location and checksum for the latter must be confirmed from the build records. Obtain matching PySide6 and Shiboken6 sources from the [Qt for Python repository](https://code.qt.io/cgit/pyside/pyside-setup.git/). Chromium, FFmpeg and Rust dependencies embedded in QtWebEngine must correspond to the actual engine source tree, not arbitrary upstream revisions.

## Darkelf modifications and build configuration

The custom engine includes macOS WebAuthn/Touch ID integration and Rust-enabled Chromium components. The release build checks compiled WebAuthn markers and Rust symbols. The intended engine configuration includes `FEATURE_webengine_rust_build=ON`, ARM64, Release mode, proprietary codec support and disabled WebRTC. Verify the effective configuration against the actual build cache and logs.

Supply the exact modified source tree or matching upstream sources plus the complete applicable patch series, including WebAuthn, Keychain integration and any WebGL changes actually shipped. Do not assume that an earlier patch series applies unchanged. Include scripts and configuration needed to build and install the corresponding libraries. The separate native filtering extension uses its own locked Cargo build; it is not part of Chromium's Rust implementation. In the current 7.3.0 architecture, the legacy Python filtering module (`shadow/filters.py`) and its fallback have been removed. `shadow/filter_runtime.py` integrates the mandatory native engine; Qt request interception and GUI orchestration remain Python-based. The application starts directly through `shadow/cli.py`, without the former boot and splash modules.

## Release provenance and source availability

Record and make available, as required by the applicable licenses:

- Exact upstream archive URLs, SHA-256 hashes and source revisions.
- Application revision, engine patch revision and all local modifications.
- Darkelf Native 6.0.1 source revision, locked Cargo dependencies, native wheel SHA-256 and build instructions.
- Final DMG SHA-256 and the release build script corresponding to the distributed binary.
- Effective build flags, compiler, Rust toolchain, SDK and deployment target.
- Matching Chromium/FFmpeg sources, dependency inventory and license notices.
- Build and installation scripts, and corresponding source or other materials required for replacement/relinking.

**Verification outstanding:** Exact engine archive hashes, patch revisions, complete source publication location and effective build provenance have not been independently established for the shipped 7.3.0 DMG. The public application repository and upstream links alone do not establish complete corresponding-source availability. Complete these records and provide the required source access before distribution.

See `LICENSE`, `THIRD_PARTY_NOTICES.md` and the corresponding source and relinking materials for the actual distributed build.


## Hybrid backend integration

Darkelf Shadow CE 7.3.0 includes Darkelf Native 6.0.1
and separate C++ Qt window and toolbar bridge sources
under darkelf-native/cpp/.

The native bridge libraries must be built against compatible
Qt headers and linked to the runtime libraries actually shipped.

The corresponding-source record must include the exact
custom QtWebEngine sources, applicable patches, build
configuration and distribution provenance.

Updating this document does not establish that these
outstanding compliance requirements have been satisfied.

## Native 6.0.1 filtering architecture

Darkelf Shadow CE 7.3.0 expands the separate native
Rust backend with:

- Advanced network rule precedence.
- URL tracking parameter removal.
- Regex-based parameter matching.
- Signed URL protection.
- Native resource redirection.
- Procedural cosmetic filtering.
- Scriptlet and resource registries.
- Media compatibility safeguards.

These application-level changes are separate from
the custom Chromium and QtWebEngine source tree.

Dynamic procedural observation and expanded scriptlet
execution remain disabled by default.


## Distribution boundaries

Darkelf Shadow CE 7.3.0 and Darkelf Native 6.0.1
are separate from the customized QtWebEngine source tree.

The native wheel build matrix targets:

- macOS ARM64.
- Windows x64.
- Linux x64.
- Linux ARM64.

These wheel targets do not imply that the custom macOS
QtWebEngine runtime is distributed for Windows or Linux.

The exact engine source, patch revision, build flags,
license texts and relinking materials must correspond
to the actual distributed DMG.

Documentation updates do not independently establish
license compliance or complete corresponding-source
availability.
