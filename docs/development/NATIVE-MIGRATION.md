# Darkelf Shadow native migration

- Moves the toolbar, settings, Inspector and additional presentation controls into C++ and Qt.
- Adds a standalone Rust C ABI for native integration. Python still coordinates browser sessions and Qt events.
- Uses Darkelf Native 6.0.6 and the Darkelf Qt 1.0.1 bridge for Python installations.
- Packages the Apple Silicon DMG with custom QtWebEngine 6.140.0 and Qt 6.12.1.

## Phase 1: Inspector presentation

* Quantum, MiniAI, Shortcuts and Help widget creation and layout are
  implemented in C++ through the existing Qt bridge.
* Rust remains the source of truth for browser shortcut recognition and
  registry entries. Python still dispatches Qt events and binds the
  status, console, network and dashboard update callbacks.
* Changes preserve the existing sections, MiniAI's removal of HTTP
  Blocks, macOS app shortcut listing, and accent synchronization.
* No Qt version upgrade or filtering-policy changes are included.

Build the Qt bridge against the same Qt SDK used by PySide6.
For local Apple Silicon source-tree testing, embed the actual framework path
during linking (do not pass this option to a distribution build):

```bash
QT_LIB="$("$PYTHON" -c 'import PySide6; from pathlib import Path; print(Path(PySide6.__file__).resolve().parent / "Qt/lib")')"
DARKELF_QT_RUNTIME_LIB="$QT_LIB" bash native-build/build-native.sh
PYTHONPATH="$PWD" "$PYTHON" -X faulthandler native-build/smoke-inspector-native.py
PYTHONPATH="$PWD" "$PYTHON" -X faulthandler native-build/smoke-settings-native.py
```

Here `PYTHON` must point to the existing compatible Python 3.14
environment with PySide6 6.12.1 and Darkelf Native 6.0.6.
The cross-platform preview workflow installs its own freshly built Qt
bridge wheel and tests the installed application. Do not distribute a
changed bridge under the existing PyPI 1.0.0 version.

## Phase 2: Settings presentation

* All four Settings pages (Appearance, Privacy & Security, Quantum and
  About) are constructed and styled by native C++ Qt code.
* Native widgets expose named labels, actions and buttons; Python retains
  the existing profile/engine status collection, navigation, accent and
  homepage-theme persistence callbacks. No browser security policy changed.
* Unused Python-only Settings widget classes were removed. The native
  C++ row, badge, header and style helpers remain available.
* The preview test covers private/named profiles, Quantum state, missing
  profiles, accent refresh, native theme card clicks and About navigation.

## Phase 3: Inspector shell, console and theme

* The native C++ Qt bridge constructs the complete Inspector shell,
  tabs, header, status strip, console splitter, command controls and
  hidden network log.
* The C++ bridge configures editor fonts, read-only state, log limits,
  status pill styling, and accent changes. The floating Inspector
  surface uses the existing transparent background.
* Python still dispatches command input, WebEngine JavaScript calls,
  refresh timers and runtime telemetry. Existing Rust history,
  network counters and shortcut matching are retained.
* Smoke coverage includes real Run, Enter and Clear actions, command
  history navigation, hidden network logging and counters, accent changes,
  and status updates. No new visible Network tab or HTTP Blocks card.

## Phase 4: Browser toolbar and menus

* The C++ bridge constructs the toolbar, navigation actions, address
  field, bookmark button, main menu and Script Shield popup. Native Qt
  handles the clear button, popup placement and submenu arrow styling.
* Page and address context menus and Script Shield menu presentation
  are implemented in C++. Python binds existing browser callbacks and
  provides current policy and selection state; Rust remains the source
  of filtering policy, permissions and shortcut matching.
* Existing Rust-backed icon rendering, the native color palette and
  the native macOS application menu remain in use.
* Preview coverage checks navigation/action dispatch, address input
  and clearing, context menu enablement, menu accent synchronization,
  and Script Shield mode, permission and JavaScript callbacks.

## Phase 5 — Presentation controls

The C++ presentation bridge constructs the find bar, bookmark manager and cards, download shelf and arrangement tiles. Python binds their actions and coordinates the browser state.

## Phase 6 — Shared Rust logic

The standalone static library exposes a C ABI for tab selection and closing, navigation targets, shortcut matching, download percentages and bookmark checks. The Rust extension and static library share four source modules. The ABI crate depends on `regex`.

[Run the C++ smoke test](../../darkelf-native/README.md) to exercise the ABI without starting Python. Shadow 8.0.0 still uses Python for startup, browser sessions, Qt callbacks and request interception.

## Remaining work

Moving application startup, tab and window lifecycles and WebEngine integration out of Python requires equivalent behavior for focus, filtering, script injection and off-the-record sessions. Keep the regression suite in place during the transition.
