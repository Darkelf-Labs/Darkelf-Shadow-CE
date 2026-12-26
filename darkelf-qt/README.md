# Darkelf Qt 1.0.1

Darkelf Qt supplies the compiled Qt bridge for [Darkelf Shadow CE 8.0.0](https://github.com/Darkelf-Labs/Darkelf-Shadow-CE/releases/tag/v8.0.0). Its C++ code builds and styles the browser toolbar, menus, Settings, Inspector, bookmarks, find bar, download shelf and arrangement controls. Objective-C++ provides macOS integration.

## Installation

Use CPython 3.14 in a virtual environment. Installing the browser brings in this bridge and the Rust extension.

```bash
python -m pip install darkelf-shadow==8.0.0
python -m pip check
python -c 'from darkelf_qt import library_path; print(library_path())'
```

The last command prints the library path. The browser loads it on the Qt GUI thread and checks that the runtime Qt version matches the build.

## Published wheels

| Platform | Wheel target |
| --- | --- |
| macOS | Apple Silicon, macOS 26 or later |
| Windows | x86-64 |
| Linux | x86-64 or ARM64, manylinux 2.38 |

The bridge requires PySide6 6.12.1. The separately packaged macOS DMG uses a custom QtWebEngine build. Installing this wheel does not replace PySide6's web engine.

## Source and tests

The [bridge sources](https://github.com/Darkelf-Labs/Darkelf-Shadow-CE/tree/v8.0.0/darkelf-native/cpp) and [build and smoke tests](https://github.com/Darkelf-Labs/Darkelf-Shadow-CE/tree/v8.0.0/native-build) are in the application repository. The Python package exposes `darkelf_qt.library_path()`.

License is LGPL-3.0-only. See the [third-party notices](https://github.com/Darkelf-Labs/Darkelf-Shadow-CE/blob/v8.0.0/THIRD_PARTY_NOTICES.md).
