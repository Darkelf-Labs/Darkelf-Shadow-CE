# Darkelf Shadow CE Changelog

## 8.0.0

- Moves the toolbar, settings, Inspector and additional presentation controls into C++ and Qt.
- Adds a standalone Rust C ABI for native integration. Python still coordinates browser sessions and Qt events.
- Uses Darkelf Native 6.0.6 and the Darkelf Qt 1.0.1 bridge for Python installations.
- Packages the Apple Silicon DMG with custom QtWebEngine 6.140.0 and Qt 6.12.1.

- **Chromium base:** 140.0.7339.264
- **Security patches through:** 157.0.8103.50

The patch level comes from the custom macOS QtWebEngine source file `CHROMIUM_VERSION`.
It describes backports to Chromium 140. Standard PySide6 installations may use a different engine.

## 7.5.12

- Updated mandatory Darkelf Native Rust backend to 6.0.5.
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
- Retained Qt 6.12.1 and Chromium 140.0.7339.264.
- Retained Darkelf Qt 1.0.0.
- Release publication requires successful CI and artifact verification.

## 7.5.11

- Updated mandatory Darkelf Native Rust backend to 6.0.4.
- Expanded native browser privacy and security policies.
- Consolidated request interception eligibility in Rust.
- Consolidated filtering configuration and eligibility.
- Expanded native PQ lifecycle and status coordination.
- Expanded native MiniAI event and report processing.
- Migrated browser platform and storage utility policies.
- Added interceptor evaluation-order and PQ parity tests.
- Protected the historical PQ reference with SHA256 verification.
- Preserved regression checks under optimized Python execution.
- Addressed Ruff and Bandit findings without blanket suppressions.
- Retained Qt 6.12.1 and Chromium 140.0.7339.264.
- Retained Darkelf Qt 1.0.0.
- Local macOS ARM64 DMG signed, notarized and verified.

## 7.5.10

- Updated mandatory Darkelf Native Rust backend to 6.0.3.
- Completed source copyright and SPDX attribution.
- Preserved embedded JavaScript and HTML runtime parity.
- Added source-notice regression testing.
- Strengthened CI validation and release provenance.
- Optimized native CI parallel execution.
- Separated cross-platform previews from routine pull requests.
- Retained Qt 6.12.1 and Chromium 140.0.7339.264.

## 7.5.9

- Updated browser candidate source and Native 6.0.2.
- CI-built native wheel release attestations and verified provenance publishing.
- Qt 1.0.0 remains unchanged.

## 7.5.8

- Cocoa-inspired native AppKit application menu with accent-aware custom link rows.
- Native Qt About panel, existing Settings integration, and browser-local project links.
- Extended native build and sanitizer smoke coverage.
- Source candidate; macOS build and runtime validation pending.

## 7.5.5

### Native Architecture
- Unified C++ and Objective-C++ Qt bridge.
- Native download row construction and progress presentation.
- Native status badge rendering.
- Native toolbar, tabs, menus, panels and icons.
- Native palette and stylesheet management.
- Native macOS window corners and arrangement.
- Mandatory native filtering runtime.
- Expanded native smoke-test infrastructure.

### Runtime
- Darkelf Native 6.0.1
- CPython 3.14.10
- PySide6 6.12.1
- Qt 6.12.1
- Custom QtWebEngine 6.140.0
- Chromium 140.0.7339.264
- Nuitka 4.1.3
- macOS ARM64

### Distribution
- Native Apple Silicon application.
- Signed and notarized DMG.
- Platform-specific browser wheel packaging pending validation.
- Existing Darkelf Native 6.0.1 wheels remain unchanged.
