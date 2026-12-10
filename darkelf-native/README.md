# Darkelf Native 1.0.0

Stable source promotion of RC5, based on successful user-reported macOS tests and the RC5 runtime log. Rust implementation and Python runtime integration are unchanged. Python retains Qt URL handling, site classification, subscription configuration and cache orchestration. The native extension is mandatory. The original filters.py is not required by the updated integration.

## Build on macOS ARM64
Use the existing activated Python 3.14 environment with the custom PySide6 installation. From this crate directory:

```sh
cargo generate-lockfile && cargo fmt --all && cargo check && cargo test && maturin develop --release && python smoke_test.py
maturin build --release --locked --target aarch64-apple-darwin --interpreter python
```

Retain Cargo.lock for reproducible subsequent builds. Install the resulting wheel into the same environment used by the browser and Nuitka. Verify the installed version with `python -m pip show darkelf-native`.

## Browser integration
If RC5 is already installed, no Python integration files need replacing. Otherwise back up and copy filter_runtime.py, boot.py and interceptor.py into shadow together. Run Ruff, compileall and runtime tests. Do not restore filters.py into the active package.

## Production packaging
Add `--include-module=darkelf_native` to the existing Nuitka command. Preserve existing Qt, signing and notarization settings. Confirm the native extension is bundled and signed, and test the installed app independently of the development environment. The original release script was not supplied, so this is guidance rather than a replacement script.

## Validation limits
Source promotion only; no macOS wheel, signing, notarization or fresh download tests performed here. RC5 log reports 581628 network rules, 114777 cosmetic rules and 3.15 seconds summed initialization stages. These are RC5 measurements, not new stable benchmarks.
