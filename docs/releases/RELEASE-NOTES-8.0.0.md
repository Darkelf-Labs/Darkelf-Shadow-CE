# Darkelf Shadow CE 8.0.0

- Moves the toolbar, settings, Inspector and additional presentation controls into C++ and Qt.
- Adds a standalone Rust C ABI for native integration. Python still coordinates browser sessions and Qt events.
- Uses Darkelf Native 6.0.6 and the Darkelf Qt 1.0.1 bridge for Python installations.
- Packages the Apple Silicon DMG with custom QtWebEngine 6.140.0 and Qt 6.12.1.

## Custom macOS engine

- **Chromium base:** 140.0.7339.264
- **Security patches through:** 157.0.8103.50

The patch level comes from the custom macOS QtWebEngine source file `CHROMIUM_VERSION`.
It describes backports to Chromium 140. Standard PySide6 installations may use a different engine.

## Installation

On Apple Silicon with macOS 26 or later, download the DMG and its matching .sha256 file and run
`shasum -a 256 -c Darkelf-Shadow-8.0.0.dmg.sha256` before opening the image.
For Python 3.14, use `python3.14 -m pip install darkelf-shadow==8.0.0` on a platform with compatible Native and Qt wheels.
