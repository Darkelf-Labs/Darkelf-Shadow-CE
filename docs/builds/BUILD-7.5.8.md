# Darkelf Shadow CE 7.5.8 — source candidate

Based on the supplied 7.5.5 GitHub source archive. Rust sources and dependency versions are unchanged. The new AppKit application submenu follows Cocoa's About, license, PyPI, GitHub, Hide, Hide Others and Quit ordering, with Settings added. Custom accent-painted rows are used for About and project links; standard AppKit items retain keyboard shortcuts for Settings, Hide and Quit. The app does not write global or application-domain AppleAccentColor preferences: custom rows use the exact current browser accent directly. The About panel uses the existing logo and updates its title and border on accent changes. Links open inside Shadow.

## Local validation (macOS ARM64)

Extract the top-level `darkelf-7.5.8-native` directory into `~/Desktop/darkelf_backup_release`. Run:

```bash
cd ~/Desktop/darkelf_backup_release/darkelf-7.5.8-native
QTROOT="$HOME/Desktop/darkelf-qt612-build"
source "$QTROOT/shadow-py314-nuitka413/bin/activate"
export QT_SDK="$QTROOT/qt-6.12/6.12.1/macos"
export DYLD_FRAMEWORK_PATH="$QTROOT/qtwebengine-rust-264-stage/lib:$QT_SDK/lib"
bash native-build/build-native.sh
python -X faulthandler -u native-build/smoke-native.py
```

Manually launch the browser using the existing custom Qt environment and check application menu installation after startup, focus changes, About, Settings (including Command-comma), link navigation, accent hover and About refresh, Hide/Hide Others, and graceful Quit. Run the sanitizer workflow on a development branch before release. Do not publish or reuse a previous Nuitka build until these checks pass. The release script is updated for 7.5.8; its normal signing and notarization steps remain unchanged.

## Validation status

Python syntax and shell syntax checked in Linux. Native Objective-C++/Qt compilation, AppKit menu ownership, shortcut behavior, GUI smoke tests, sanitizer execution, DMG signing and notarization have not been tested here. Qt SDK and native runtime must be verified on macOS. Existing Qt source/relinking verification obligations remain outstanding.

## Archived release script

[Release build script](https://github.com/Darkelf-Labs/Darkelf-Shadow-CE/blob/d458141cc6717daf369f3b026dd07901c78067d6/scripts/release/archive/release-darkelf-shadow-7.5.8-custom-qt6121-native601.sh)
