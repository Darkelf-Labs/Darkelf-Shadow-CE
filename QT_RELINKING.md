# Replacing LGPL Qt Libraries in Darkelf Shadow CE 7.5.10 (macOS)

Darkelf Shadow CE 7.5.10 uses dynamically linked Qt / PySide6 6.12.1 and custom QtWebEngine 6.140.0 (Chromium 140.0.7339.264) on macOS ARM64. The standalone application is packaged using Python 3.14.10 and Nuitka 4.1.3. This document describes a developer-controlled replacement procedure, not a verified end-to-end relinking test.

## Source and build

Obtain the corresponding sources and actual Darkelf modifications described in `QT_SOURCE.md`. Build replacement libraries using compatible Qt 6.12.1 ABI, ARM64 architecture, deployment target, compiler settings and matching QtWebEngine 6.140.0 components. Preserve the applicable custom engine configuration, including Rust support, where required for equivalent functionality. Do not mix incompatible QtWebEngine frameworks, helper executables or resources.

## Replacement procedure

1. Preserve the original signed DMG and create a separate writable copy of `Darkelf Shadow.app`. Quit the application before modifying it.
2. Identify the embedded frameworks, helpers and resources using the read-only commands below.
3. Replace the relevant LGPL libraries with compatible builds. Preserve framework version directories, symlinks, install names, helper executables, V8 snapshots and other matching resources. Replace companion WebEngine/PDF frameworks together where necessary.
4. Inspect dynamic dependencies and runtime search paths using `otool`. Resolve incompatible or missing dependencies in the working copy only.
5. Re-sign modified nested binaries, helper applications and frameworks before signing the main executable and outer app, using a suitable local identity and authorized entitlements. The original Developer ID signature and notarization will no longer apply. Do not disable Chromium sandboxing or system-wide security protections to make the replacement work.
6. Launch the working copy and verify page loading, rendering, WebGL, H.264 playback, native filtering, sandbox behavior and WebAuthn where authorized. Record any failures.

## Read-only inspection

```sh
APP="/path/to/working-copy/Darkelf Shadow.app"
FW="$APP/Contents/Frameworks/PySide6/Qt/lib/QtWebEngineCore.framework"
find "$APP/Contents" \( -name 'QtWebEngineCore.framework' -o -name 'QtWebEngineProcess.app' -o -name '*darkelf_native*.so' \) -print
file "$FW/Versions/A/QtWebEngineCore"
otool -L "$FW/Versions/A/QtWebEngineCore"
otool -l "$FW/Versions/A/QtWebEngineCore"
codesign --verify --deep --strict --verbose=2 "$APP"
```

Adjust the example paths to match the actual bundle. After replacement and local signing, repeat the checks and inspect the runtime startup output. Confirm that renderer processes do not use `--no-sandbox` and that QtWebEngine does not report sandboxing disabled.

## Separate native filtering extension

The bundled `darkelf_native` 6.0.3 extension is separate from QtWebEngine. It is built from locked Rust source for CPython 3.14 ARM64. Qt library replacement does not ordinarily require rebuilding this extension. If replacing it separately, use a compatible Python ABI, preserve the bundle layout and re-sign the modified application. The startup message `Mandatory native filtering engines initialized` indicates initialization of the native filtering backend, but does not prove full filtering equivalence.

## Touch ID and signing limitations

The official custom WebAuthn integration uses Keychain access group `C7352X2Z2S.com.darkelfbrowser.shadow`. Independently signed copies may not be authorized to access that group or existing passkeys. Use an authorized group and matching entitlements where applicable. A failed Touch ID test alone does not establish that library replacement failed.

## Licensing and verification status

Follow the applicable LGPL, GPL and third-party license conditions and the bundled license notices. These instructions do not restrict rights granted by those licenses, including modification and reverse engineering for debugging such modifications. Provide any additional corresponding application code, installation information or other materials required by the applicable licenses.

**Verification outstanding:** End-to-end replacement, local re-signing and successful launch of a modified 7.5.10 application have not been independently tested. Exact corresponding-source availability must also be confirmed as described in `QT_SOURCE.md`.
