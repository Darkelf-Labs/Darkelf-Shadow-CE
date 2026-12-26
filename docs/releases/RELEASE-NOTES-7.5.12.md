# Darkelf Shadow CE 7.5.12

## Native Rust 6.0.5 and browser improvements

- Migrated keyboard shortcut recognition and the shortcut registry to Rust.
- Retained Python Qt event dispatch and browser action execution.
- Added a native registry of 15 keyboard shortcuts.
- Added immediate shortcut handling for Chromium webpage focus.
- Prevented duplicate shortcut dispatch between Qt event stages.
- Restored keyboard focus on browser startup.
- Restored shortcut functionality after minimizing and reopening from the Dock.
- Redesigned Darkelf Inspector, Help and Keyboard Shortcuts panels.
- Improved panel sizing, button proportions and accent color synchronization.
- Added an interactive keyboard shortcut tester.
- Removed the HTTP Blocks statistic from the visible MiniAI panel without removing underlying security policies.
- Retained the existing custom Chromium and native Qt runtime.

## Runtime configuration

- Darkelf Native Rust 6.0.5
- Darkelf Qt 1.0.0
- CPython 3.14.11
- Qt and PySide6 6.12.1
- Custom QtWebEngine 6.140.0
- Chromium 140.0.7339.264
- Nuitka 4.1.3

## Distribution

- macOS Apple Silicon ARM64 DMG
- Universal Python browser wheel
- CPython 3.14 native wheels for macOS ARM64, Windows x64,
  Linux x64 and Linux ARM64
- SHA-256 checksum and signed native build provenance

Native wheel and PyPI availability depend on successful release workflows.
The native Qt bridge remains at version 1.0.0.
