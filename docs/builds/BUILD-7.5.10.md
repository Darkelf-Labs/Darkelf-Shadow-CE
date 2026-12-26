# Darkelf Shadow CE 7.5.10

## Release configuration

- Darkelf Shadow CE: 7.5.10
- Darkelf Native Rust: 6.0.3
- Darkelf Qt bridge: 1.0.0
- PySide6 and Qt: 6.12.1
- Python: 3.14
- macOS ARM64 CI runner: macos-26

## Build and validation

See the current pyproject.toml, Cargo.lock, pinned CI requirements
and GitHub Actions workflows.

Run the native Rust tests:

    cargo test --locked --manifest-path darkelf-native/Cargo.toml

## macOS build

See [Release build script](https://github.com/Darkelf-Labs/Darkelf-Shadow-CE/blob/d458141cc6717daf369f3b026dd07901c78067d6/scripts/release/archive/release-darkelf-shadow-7.5.10-custom-qt6121-native603.sh).

## Release security

Releases must pass CI and security validation before distribution.
GitHub Actions generates and verifies native wheel SLSA provenance.
The release publishing workflow attaches the native wheels and
their verified provenance to the GitHub release.

PyPI publication uses GitHub Trusted Publishing.
