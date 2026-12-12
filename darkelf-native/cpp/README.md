# Darkelf Native C++ Qt Bridges

Part of Darkelf Native 4.4.0 and Darkelf Shadow CE 7.1.11.

## Components

- qt_window_bridge.cpp
- qt_toolbar_bridge.cpp

## Build requirements

- macOS ARM64.
- Compatible C++ compiler.
- Qt 6.12.1 SDK.
- Matching PySide6 and Qt runtime.
- C++17 or compatible compiler configuration.

## Development build

The following commands assume the maintainer's custom Qt SDK
directory. Adjust QT_SDK for other development environments.

    QT_SDK="$HOME/Desktop/darkelf-qt612-build/qt-6.12/6.12.1/macos"

    mkdir -p ../../shadow/_native

    for bridge in window toolbar; do
      clang++ -std=c++17 -O3 -dynamiclib \
        -arch arm64 \
        -mmacosx-version-min=11.0 \
        -F"$QT_SDK/lib" \
        -I"$QT_SDK/lib/QtCore.framework/Headers" \
        -I"$QT_SDK/lib/QtGui.framework/Headers" \
        -I"$QT_SDK/lib/QtWidgets.framework/Headers" \
        -framework QtCore \
        -framework QtGui \
        -framework QtWidgets \
        -Wl,-headerpad_max_install_names \
        -Wl,-rpath,"$QT_SDK/lib" \
        "qt_${bridge}_bridge.cpp" \
        -o "../../shadow/_native/libdarkelf_qt_${bridge}_bridge.dylib"
    done

These commands are intended to be run from darkelf-native/cpp/.

## Release packaging

The standalone application must link the bridge libraries
to its packaged Qt runtime rather than the developer's SDK.

Inspect the final libraries using otool -L and otool -l.

Complete linkage repair before signing and notarization.

The packaged application must successfully activate both
native C++ bridges without loading a duplicate Qt runtime.

The Rust wheel does not automatically compile these libraries.

## Runtime fallback

Python retains compatible window and toolbar configuration
when native C++ bridge libraries cannot be loaded.

This fallback does not replace mandatory Rust filtering.
