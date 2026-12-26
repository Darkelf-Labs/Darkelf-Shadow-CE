# Development Setup

## Requirements

- Git.
- Supported Python version.
- Rust and Cargo.
- Compatible Qt dependencies.
- Platform-native compiler and build tools.

Consult [BUILD-7.5.12.md](../builds/BUILD-7.5.12.md) and the current pyproject.toml
and workflow definitions for version requirements.

## Source setup

    git clone https://github.com/Darkelf-Labs/Darkelf-Shadow-CE.git
    cd Darkelf-Shadow-CE
    python3.14 -m venv .venv
    source .venv/bin/activate

The Windows activation procedure differs.

## Native Rust validation

    cargo test --locked --manifest-path darkelf-native/Cargo.toml

Use the platform-specific pinned requirements in
ci/requirements/ and the native build instructions
from .github/workflows/python-app.yml.

The application requires compatible native Rust
and Qt bridge components before it can launch.

## Application testing

After installing compatible dependencies:

    python -m pip install -e .
    python -m pip check
    darkelf-shadow

## CI

Use the GitHub Actions workflows as the reference
for platform-specific automated build and test steps.

See [Testing](TESTING.md) and [Contributing](../../CONTRIBUTING.md).
