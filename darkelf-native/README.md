# Darkelf Native 1.0.0

Mandatory Rust filtering extension for Darkelf Shadow CE 7.1.9. Native code handles subscription downloading, rule compilation, network matching, cosmetic rules and unified request evaluation. Python retains Qt integration, URL handling, site classification and cache orchestration.

## Build on macOS ARM64

Activate the browser's CPython 3.14 virtual environment and run from this directory:

```bash
python -m pip install "maturin>=1.9,<2.0"
cargo fmt --all -- --check
cargo check --locked
cargo test --locked
maturin develop --release --locked
python smoke_test.py
python -O smoke_test.py
maturin build --release --locked --target aarch64-apple-darwin --interpreter python
```

Retain Cargo.lock for reproducible builds. Install the resulting wheel in the intended browser environment. Verify with `python -m pip show darkelf-native`.

## Browser integration

The active Python integration lives in `../shadow/filter_runtime.py` and `../shadow/interceptor.py`. Direct startup uses `../shadow/cli.py`. Do not restore the removed filters, boot or splash modules. No duplicate Python integration files are needed in this crate directory. The distribution is `darkelf-native`; the Python import is `darkelf_native`.

## Production packaging

Include `--include-module=darkelf_native` in the Nuitka build. Preserve custom Qt, signing and notarization settings. Verify the bundled native extension and test the installed application independently of the development environment.

## Validation

Development logs reported 581,628 network rules, 114,777 cosmetic rules and 3.19 seconds of filter initialization for version 1.0.0. These are not packaged DMG benchmarks. GitHub Actions builds and tests the macOS ARM64 native wheel; successful publication and packaged runtime testing must be verified separately.

## License

LGPL-3.0-only. See the repository LICENSE and THIRD_PARTY_NOTICES.md. Dependencies retain their own licenses.
