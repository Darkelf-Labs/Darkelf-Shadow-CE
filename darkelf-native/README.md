# Darkelf Native 4.4.0

Native Rust backend and C++ Qt integration sources for
Darkelf Shadow CE 7.1.11.

## Architecture

Darkelf Native provides the mandatory native filtering engine
and expanded browser backend services through PyO3.

### Rust backend

- Network and cosmetic filtering.
- Subscription downloading and cache management.
- URL classification and navigation policies.
- Tracking-query filtering.
- Script Shield and script registration policies.
- Browser state and tab management.
- Bookmark and download state management.
- Homepage generation and SVG icon geometry.
- Inspector history, command history and statistics.
- MiniAI Sentinel counters and threat classification.
- Native anomaly windows and domain observation.
- Cryptographic fingerprint and session-state processing.
- Native Qt bridge loading and diagnostics.

### C++ integration

The cpp directory contains:

- qt_toolbar_bridge.cpp
- qt_window_bridge.cpp

These bridges configure selected Qt toolbar and window properties.

The Rust bridge loader validates the compatible Qt runtime before
invoking the native C++ operations.

Python retains fallback configuration for these UI operations.
The mandatory Rust filtering engine has no Python filtering fallback.

### Python integration

Python retains PySide6 integration, application orchestration,
Qt callbacks, UI construction and selected filesystem and
platform-specific operations.

Chromium executes the browser-side JavaScript protection scripts.

## Build requirements

- CPython 3.14 for the official release wheel.
- Rust stable with edition 2024 support.
- Maturin.
- Apple Silicon ARM64 for the official macOS release.
- Compatible Qt SDK for optional C++ bridge compilation.

## Build and validation

Activate the browser virtual environment and run from this directory:

    cargo fmt --all -- --check
    cargo check --locked
    cargo clippy --locked --all-targets -- -D warnings
    cargo test --locked
    cargo audit
    maturin develop --release --locked
    python smoke_test.py
    python -O smoke_test.py

Build the macOS ARM64 wheel:

    maturin build --release --locked \
      --target aarch64-apple-darwin \
      --interpreter python \
      --out target/wheels

Verify the backend:

    python -c 'import darkelf_native as n; print(n.browser_backend_info())'

Expected:

    ('4.4.0', 1, False)

## Distribution

Distribution name: darkelf-native

Python import: darkelf_native

The Rust wheel and C++ bridge libraries are separate build components.
Building the Rust wheel alone does not compile or package the
C++ Qt bridges.

The official standalone browser build must stage compatible C++
libraries, validate runtime linkage and complete signing and
notarization.

## License

LGPL-3.0-only.

See the repository LICENSE, QT_SOURCE.md and THIRD_PARTY_NOTICES.md.

Dependencies retain their own licenses.
