# Darkelf Shadow CE 8.0.0 build

Use the release tag v8.0.0. The macOS build targets ARM64 and macOS 26.
It requires the custom Qt SDK and staged QtWebEngine, CPython 3.14,
the Developer ID profile, the notary keychain entry and the signing identity
configured in the [packaging script](../../scripts/release/release-darkelf-shadow-8.0.0-custom-qt6121-native606.sh).
Review the paths and signing settings before running the script.

Build the Rust wheel from darkelf-native with `maturin build --release --locked --interpreter python3.14`.
Export DARKELF_NATIVE_SRC, DARKELF_NATIVE_WHEEL and DARKELF_NATIVE_WHEEL_SHA256
for the exact source directory, wheel path and SHA-256. Run the packaging script
from a clean, isolated checkout. Complete the interactive checks and verify the
DMG checksum and stapled ticket. The custom engine is specific to the DMG.

The release workflow builds four Rust wheels. The cross-platform workflow
tests the Qt wheels and universal browser wheel. Publish the verified assets
through python-app.yml on main with publish_qt enabled after tagging.
