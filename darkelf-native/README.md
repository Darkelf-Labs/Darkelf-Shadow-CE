# Darkelf Native 1.2.0 Stable

Native Rust extension for Darkelf Shadow CE, promoted from locally validated RC7 without algorithm or adapter changes.

## Architecture

Rust handles subscription downloading, rule compilation, network and cosmetic matching, request policy, URL/domain classification, tracking-query filtering, merged-cache management, Script Shield policy, MiniAI matching, Sentinel counters, SHA3-512/HMAC and observation state. Version 1.2.0 adds native scriptlet generation, injection planning, Canvas policy, seven embedded fingerprint templates, video script storage and shared registration planning.

Python retains Qt integration, settings persistence, session orchestration and browser UI. Chromium executes JavaScript. The unified `shadow/script_runtime.py` replaces the retired scriptlets, anti_adblock and video_adblock Python adapters. Video installation remains disabled by default. Fingerprint hashing, randomization and iframe harmonization are not migrated to Rust.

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

RC1–RC7 passed local validation as reported by the maintainer. Stable wheel, CI publication and packaged browser validation remain pending. LGPL-3.0-only; see repository LICENSE and THIRD_PARTY_NOTICES.md. Dependencies retain their own licenses.
