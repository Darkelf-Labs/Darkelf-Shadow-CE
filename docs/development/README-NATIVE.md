# Darkelf Shadow CE — Native Architecture

## Current release: 7.5.12

- Native Rust backend: 6.0.5
- Qt bridge: 1.0.0
- Qt and PySide6: 6.12.1

See [BUILD-7.5.12.md](../builds/BUILD-7.5.12.md) for current build requirements.

## Historical development and migration notes

# Darkelf Shadow 7.4.9 native consolidation candidate
One ARM64 Qt library and one Python adapter replace six libraries and seven adapters. Build with `bash native-build/build-native.sh`, then run `python native-build/smoke-native.py` in the existing Qt environment. The release script performs both automatically. Extract to ~/Desktop/darkelf_backup_release/darkelf-7.4.9-native. Native 6.0.1 wheel and custom Chromium remain unchanged. New C++ settings row/header/chip construction and badge/accent styling retain Python callbacks. macOS compilation and visual regression testing are required; this archive is source only.

## 7.4.9 migration
42 static/dynamic UI stylesheet templates moved to the unified Qt C++ library, covering bookmarks, find bar, inspector, settings, window arrangement, context menu and download palette. Python retains dynamic argument evaluation and signals. Download row layout and initial progress range are now configured in C++. Existing Rust filtering and custom Chromium are unchanged. The obsolete unified startup marker is removed; the genuine toolbar marker remains mandatory. The integrated smoke runner discovers smoke-ui.py, which checks exact stylesheet output hashes and download widget parenting. Native compilation and runtime verification must be performed on macOS; only Python parsing, shell syntax and archive integrity were checked during preparation.

## 7.5.1 development
Based on 7.5.0. Window arrangement popup placement, hover hit testing and tiling now execute in C++. Native window edge detection and link preview geometry/elision now execute in C++; tab cycling retains Rust index policy and Python focus/lifecycle handling. Added native functional smoke checks. Native 6.0.1 and Chromium unchanged. Extract into ~/Desktop/darkelf_backup_release/darkelf-7.5.1-native. macOS build and visual checks pending. Legal files must be available in the release root or parent as required by the release script.

## 7.5.2
Rounded Qt masks and macOS AppKit/Core Animation corner clipping, border and shadow operations migrated to the unified bridge. Removed shadow/window_corners.py; Python retains event scheduling and thin bridge calls. macOS compilation and visual validation required.

## 7.5.3
Floating panel construction, drag handling, geometry, styling and show/resize events migrated to C++. Removed shadow/shadow_panels.py; panel_controller.py retains settings/inspector Python orchestration. Native SVG rasterization and pixmap caching moved to C++/QtSvg; Rust SVG generation unchanged. Added panel/icon smoke test. Extract into ~/Desktop/darkelf_backup_release/darkelf-7.5.3-native. Python and shell syntax checked; macOS native compilation and visual tests pending. Language targets not yet reached.

## 7.5.4
Native color palette construction, lock and clear icon painting, accent palette and shield submenu geometry. Includes 7.5.3 QPixmapCache and QtSvg packaging fixes. macOS compilation and smoke tests pending. Language targets not reached.

## 7.5.5
Download row widget construction and progress display, plus StatusBadge layout and child construction, moved to the existing C++ bridge. Python callbacks and Rust download-state logic retained. Existing icon rendering is already native. Extract to ~/Desktop/darkelf_backup_release/darkelf-7.5.5-native. Native compilation and runtime checks remain required on macOS. No language percentage target is claimed.

## 7.5.12 native shortcut migration

Keyboard shortcut recognition and registry processing execute
in Rust. Python retains the Qt event adapter, browser operations and
application lifecycle coordination.
