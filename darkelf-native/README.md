# Darkelf Native 6.0.5

Native Rust extension for Darkelf Shadow CE, with native SVG icon geometry and batched MiniAI URL indicator matching.

## Architecture

Rust handles subscription downloading, rule compilation, network and cosmetic matching, request policy, URL/domain classification, tracking-query filtering, merged-cache management, Script Shield policy, MiniAI matching, Sentinel counters, SHA3-512/HMAC and observation state. Version 1.2.0 adds native scriptlet generation, injection planning, Canvas policy, seven embedded fingerprint templates, video script storage and shared registration planning.

Python retains Qt integration, settings persistence, session orchestration and browser UI. Chromium executes JavaScript. The unified `shadow/script_runtime.py` replaces the retired scriptlets, anti_adblock and video_adblock Python adapters. Video installation remains disabled by default. PQ request fingerprint byte assembly, chain hashing and canvas-seed conversion are native in 1.5.0. Python retains header sorting/encoding, time buckets, random seed generation, per-tab state and session lifecycle. Browser fingerprint randomization and iframe harmonization remain unchanged.

## Native keyboard shortcuts

Native 6.0.5 exports the NativeShortcutEngine and shortcut_registry
interfaces. Shortcut recognition resides in Rust while Qt event handling
and application actions remain integrated through Python.

## Build on macOS ARM64

Activate the browser CPython 3.14 virtual environment and run from this crate directory:

```bash
cargo fmt --all -- --check
cargo check --locked
cargo clippy --locked --all-targets -- -D warnings
cargo test --locked
cargo audit
maturin develop --release --locked
python smoke_test.py
python -O smoke_test.py
maturin build --release --locked --target aarch64-apple-darwin --interpreter python --out target/wheels
```

Keep Cargo.lock. Distribution: `darkelf-native`; import: `darkelf_native`. Include `--include-module=darkelf_native` in the Nuitka build. Preserve custom Qt, signing and notarization settings. Validate the installed wheel and packaged browser independently.

## Validation and license

The icon, MiniAI and PQ Preview 1 changes passed local checks as reported by the maintainer. Native 6.0.5 wheels and the packaged browser require release validation. LGPL-3.0-only; see repository LICENSE and THIRD_PARTY_NOTICES.md. Dependencies retain their own licenses.

Native anomaly windows preserve the existing tracker and request thresholds.
