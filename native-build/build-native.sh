#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
SDK="${QT_SDK:-$HOME/Desktop/darkelf-qt612-build/qt-6.12/6.12.1/macos}"
[[ $(uname -s) == Darwin && $(uname -m) == arm64 ]]
mkdir -p shadow/_native
OUT=shadow/_native/libdarkelf_qt_bridge.dylib
TMP="$OUT.tmp"
trap 'rm -f "$TMP"' EXIT
xcrun clang++ -std=c++17 -O2 -arch arm64 -mmacosx-version-min=14.4 -dynamiclib -F"$SDK/lib" -framework QtSvg -framework QtWidgets -framework QtGui -framework QtCore -framework AppKit -framework QuartzCore -install_name @rpath/libdarkelf_qt_bridge.dylib darkelf-native/cpp/qt_*_bridge.cpp darkelf-native/cpp/qt_corners_bridge.mm -o "$TMP"
lipo -verify_arch arm64 "$TMP"
otool -L "$TMP"
if otool -L "$TMP" | grep -E '^[[:space:]]+(/Users/|/opt/homebrew/|/usr/local/)'; then exit 1; fi
mv "$TMP" "$OUT"
