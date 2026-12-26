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

The release workflow built the four Rust wheels. For 8.0.0 the Windows and Linux Qt wheels came from successful jobs in [run 84](https://github.com/Darkelf-Labs/Darkelf-Shadow-CE/actions/runs/51964011494). The macOS job was cancelled. The macOS bridge and universal browser wheel were built locally.

Before publication, make all nine wheels and the native provenance available on the tagged release. The publication workflow checks that main and the tag identify the same commit. [Run 488](https://github.com/Darkelf-Labs/Darkelf-Shadow-CE/actions/runs/51965227303) published the packages.
