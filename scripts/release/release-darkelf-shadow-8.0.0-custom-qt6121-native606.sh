#!/bin/bash
# Copyright Darkelf Shadow CE contributors.
# SPDX-License-Identifier: LGPL-3.0-only

# Darkelf Shadow CE 8.0.0 — Native hybrid backend 6.0.6 / Rust-enabled Chromium / PySide6/Qt 6.12.1 / custom QtWebEngine 6.140.0 built against Qt 6.12.1.
# Based on Sign-Darkelf-Steps-Master-7.0.27-ORIGINAL-WORKFLOW-TOUCHID-FIXED.py.
set -Eeuo pipefail
# Use --resume-after-build to reuse an existing Nuitka-built 8.0.0 app.
RESUME_AFTER_BUILD=false
if [[ "${1:-}" == "--resume-after-build" && $# -eq 1 ]]; then RESUME_AFTER_BUILD=true
elif (( $# != 0 )); then echo "Usage: $0 [--resume-after-build]" >&2; exit 2; fi
IFS=$'\n\t'
unset DYLD_FRAMEWORK_PATH DYLD_LIBRARY_PATH DYLD_FALLBACK_FRAMEWORK_PATH DYLD_FALLBACK_LIBRARY_PATH DYLD_INSERT_LIBRARIES
unset QTWEBENGINEPROCESS_PATH QTWEBENGINE_RESOURCES_PATH QTWEBENGINE_LOCALES_PATH

BASE="$HOME/Desktop/darkelf_backup_release"
ROOT="$(cd "$(dirname "$0")/../.." && pwd -P)"
VERSION="8.0.0"
IDENTITY="Developer ID Application: KEVIN JAMES MOORE (C7352X2Z2S)"
TEAM="C7352X2Z2S"
BUNDLE_ID="com.darkelfbrowser.shadow"
KEYCHAIN_GROUP="$TEAM.$BUNDLE_ID.webauthn"
NOTARY_PROFILE="Darkelf"
QT_ROOT="$HOME/Desktop/darkelf-qt612-build"
CUSTOM_SDK="$QT_ROOT/qt-6.12/6.12.1/macos"
RUST_STAGE="$QT_ROOT/qtwebengine-rust-264-stage"
EXPECTED_CHROMIUM="140.0.7339.264"
EXPECTED_STAGE_SHA="bae719b47bcddc32d938541c73e39cd1f6356b3f2059afdc6ef5f61cf98bbb0a"
CUSTOM="$RUST_STAGE/lib/QtWebEngineCore.framework"
PYTHON="$HOME/Desktop/darkelf-qt612-build/shadow-py314-portable-macos15/bin/python"
export MACOSX_DEPLOYMENT_TARGET=26.0
NATIVE_SRC="${DARKELF_NATIVE_SRC:-$ROOT/darkelf-native}"
NATIVE_VERSION="6.0.6"
NATIVE_WHEEL="${DARKELF_NATIVE_WHEEL:?Supply the newly built native wheel}"
BUILD="$ROOT/build-qt6121-web61400-rust-$VERSION-native606-macos26"
STAGING="$ROOT/dmg-qt6121-web61400-rust-$VERSION-native606-macos26"
APP="$BUILD/main.app"
FW="$APP/Contents/Frameworks/PySide6/Qt/lib/QtWebEngineCore.framework"
HELPER="$FW/Helpers/QtWebEngineProcess.app"
MAIN="$APP/Contents/MacOS/main"
DMG="$ROOT/Darkelf-Shadow-$VERSION.dmg"
ZIP="$BUILD/main.zip"

log() { printf '\n\033[1;36m==> %s\033[0m\n' "$*"; }
die() { printf '\n\033[1;31mSTOP: %s\033[0m\n' "$*" >&2; exit 1; }
trap 'printf "\nFAILED at line %s: %s\n" "$LINENO" "$BASH_COMMAND" >&2' ERR
require() { command -v "$1" >/dev/null 2>&1 || die "Missing command: $1"; }
confirm() { local answer; read -r -p "$1 Type YES to continue: " answer || die "Input cancelled"; [[ "$answer" == YES ]] || die "Cancelled"; }
check_notary() {
  local file="$1" output status
  log "Submitting $(basename "$file") to Apple notarization"
  output=$(xcrun notarytool submit "$file" --keychain-profile "$NOTARY_PROFILE" --wait --output-format json) || die "Notarytool submission failed: $output"
  printf '%s\n' "$output"
  status=$(printf '%s' "$output" | /usr/bin/python3 -c 'import json,sys; print(json.load(sys.stdin).get("status","UNKNOWN"))')
  [[ "$status" == Accepted ]] || die "Apple notarization status: $status. Retrieve submission log; do not proceed."
}

[[ "$(uname -s)" == Darwin ]] || die "Run this script on macOS"
[[ -d "$ROOT/shadow" && -f "$ROOT/main.py" ]] || die "Project root missing: $ROOT"
[[ -x "$PYTHON" ]] || die "Python missing: $PYTHON"
"$PYTHON" -c 'import sys,PySide6; from PySide6.QtCore import qVersion; assert sys.version_info[:2] == (3,14),sys.version; assert PySide6.__version__ == "6.12.1",PySide6.__version__; assert qVersion() == "6.12.1",qVersion()' || die 'Expected Python 3.14 and PySide6/Qt 6.12.1 in the isolated environment. Custom WebEngine remains built against Qt 6.12.1.'
"$PYTHON" -c 'from PySide6.QtWebEngineCore import qWebEngineVersion,qWebEngineChromiumVersion; w=qWebEngineVersion(); c=qWebEngineChromiumVersion(); print("QtWebEngine:",w,"Chromium:",c); assert w == "6.140.0",w; assert c == "140.0.7339.264",c' || die 'Unexpected build-environment WebEngine or Chromium version'
NUITKA_VERSION=$("$PYTHON" -m nuitka --version | sed -n '1p')
[[ "$NUITKA_VERSION" == "4.1.3" ]] || die "Expected verified Nuitka 4.1.3; got $NUITKA_VERSION"

# IMPORTANT: This release uses the Python 3.14 environment above, NOT clean_env
# (Python 3.11). Inspect and patch the Nuitka plugin in the actual build venv.
log 'Verify Nuitka macOS QtWebEngine sandbox configuration in build environment'
"$PYTHON" - <<'PY_NUITKA_SANDBOX'
from pathlib import Path
import nuitka

plugin = Path(nuitka.__file__).resolve().parent / 'plugins/standard/PySidePyQtPlugin.py'
if not plugin.is_file():
    raise SystemExit(f'STOP: Nuitka PySide plugin not found: {plugin}')
source = plugin.read_text()
assignment = 'os.environ["QTWEBENGINE_DISABLE_SANDBOX"]="1"'
count = source.count(assignment)
if count > 1:
    raise SystemExit(f'STOP: Unexpected {count} sandbox assignments in {plugin}; inspect manually')
if count == 1:
    backup = plugin.with_name(plugin.name + '.darkelf-sandbox-original')
    if backup.exists() and assignment not in backup.read_text():
        raise SystemExit(f'STOP: Existing backup does not contain expected original assignment: {backup}')
    if not backup.exists():
        backup.write_text(source)
    plugin.write_text(source.replace(assignment, '', 1))
    print(f'Patched Nuitka macOS QtWebEngine sandbox override: {plugin}')
    print(f'Original plugin backed up to: {backup}')
else:
    print(f'Nuitka plugin has no known sandbox-disabling assignment: {plugin}')
# Do not silently accept a different spelling or an altered Nuitka implementation.
remaining = [line.strip() for line in plugin.read_text().splitlines()
             if 'QTWEBENGINE_DISABLE_SANDBOX' in line and not line.lstrip().startswith('#')]
if remaining:
    raise SystemExit(f'STOP: Review remaining sandbox references: {remaining}')
PY_NUITKA_SANDBOX

[[ -d "$CUSTOM" ]] || die "Custom QtWebEngine 6.140.0 framework missing: $CUSTOM"

[[ "$(uname -m)" == arm64 ]] || die 'Native Apple Silicon required'
[[ "$(lipo -archs "$CUSTOM/Versions/A/QtWebEngineCore")" == arm64 ]] || die 'Rust engine is not ARM64-only'
RUST_SYMBOLS=$(mktemp /tmp/darkelf-rust-symbols.XXXXXX)
/usr/bin/nm "$CUSTOM/Versions/A/QtWebEngineCore" > "$RUST_SYMBOLS" 2>/dev/null || { rm -f "$RUST_SYMBOLS"; die 'Cannot inspect Rust engine symbols'; }
if ! grep -E 'skrifa|read_fonts|serde_json_lenient|skia_cbridge_urust_uside' "$RUST_SYMBOLS" >/dev/null; then
  rm -f "$RUST_SYMBOLS"
  die 'Expected Rust symbols not found; inspect staged engine manually'
fi
rm -f "$RUST_SYMBOLS"
log 'Staged ARM64 Rust engine symbols verified'
[[ "$("$CUSTOM_SDK/bin/qtpaths6" --query QT_VERSION)" == 6.12.1 ]] || die 'Custom Qt SDK must be 6.12.1'
verify_darkelf_patch() {
  local binary="$1" marker
  for marker in '.darkelf-webauthn-secret' "$KEYCHAIN_GROUP"; do
    /usr/bin/strings "$binary" | grep -Fx -- "$marker" >/dev/null || die "Missing compiled Darkelf marker: $marker in $binary"
  done
}
verify_chromium() {
  local binary="$1" versions
  [[ -f "$binary" ]] || die "Missing Chromium binary: $binary"
  versions=$(/usr/bin/strings "$binary" | awk '/^140\.0\.7339\.[0-9]+$/ {print}' | sort -u)
  [[ "$versions" == "$EXPECTED_CHROMIUM" ]] || die "Unexpected embedded Chromium version in $binary: $versions"
  log "Verified Chromium $EXPECTED_CHROMIUM: $binary"
}
verify_chromium "$CUSTOM/Versions/A/QtWebEngineCore"
[[ "$(shasum -a 256 "$CUSTOM/Versions/A/QtWebEngineCore" | awk '{print $1}')" == "$EXPECTED_STAGE_SHA" ]] || die 'Staged engine differs from verified .264 build; review before updating checksum'
# Preserve the original WebAuthn gate: a fresh upstream build may lack these patches.
verify_darkelf_patch "$CUSTOM/Versions/A/QtWebEngineCore"
log 'Custom Qt 6.12.1 SDK and compiled Darkelf WebAuthn markers verified'

[[ "$(/usr/libexec/PlistBuddy -c 'Print :CFBundleVersion' "$CUSTOM/Versions/A/Resources/Info.plist")" == '6.140.0' ]] || die 'Unexpected custom framework version'
[[ -x "$CUSTOM/Versions/A/Helpers/QtWebEngineProcess.app/Contents/MacOS/QtWebEngineProcess" ]] || die 'Custom QtWebEngine helper missing'
[[ -s "$CUSTOM/Versions/A/Resources/v8_context_snapshot.arm64.bin" ]] || die 'Custom QtWebEngine ARM64 V8 snapshot missing'
[[ -f "$ROOT/entitlements.plist" && -f "$ROOT/helper-entitlements.plist" ]] || die "Signing entitlements missing"
LEGAL_FILES=(
  LICENSE
  third_party/licenses/FFmpeg-LGPL-2.1.txt
  third_party/licenses/GPL-3.0.txt
  THIRD_PARTY_NOTICES.txt
  THIRD_PARTY_NOTICES.md
  QT_SOURCE.md
  QT_RELINKING.md
)
for legal_file in "${LEGAL_FILES[@]}"; do
  [[ -s "$ROOT/$legal_file" ]] || die "Required legal document missing or empty: $ROOT/$legal_file"
done
cmp -s "$ROOT/THIRD_PARTY_NOTICES.md" "$ROOT/THIRD_PARTY_NOTICES.txt" || die "Third-party notices differ"

verify_legal_files() {
  local resources="$1" legal_file
  for legal_file in "${LEGAL_FILES[@]}"; do
    [[ -s "$resources/$legal_file" ]] || die "Legal document not bundled: $legal_file"
    cmp -s "$ROOT/$legal_file" "$resources/$legal_file" || die "Bundled legal document differs: $legal_file"
  done
}

[[ -f "$ROOT/shadow/assets/Darkelf.icns" ]] || die "App icon missing"
for cmd in codesign xcrun spctl hdiutil ditto plutil otool fileicon shasum; do require "$cmd"; done
cd "$ROOT"
log "Darkelf Shadow $VERSION — preflight"
/usr/libexec/PlistBuddy -c 'Print :keychain-access-groups:0' entitlements.plist | grep -Fx "$KEYCHAIN_GROUP" >/dev/null || die "Unexpected WebAuthn keychain group in entitlements.plist"
[[ ! -e "$DMG" && ! -e "$DMG.sha256" ]] || die "Existing release output; move it manually before proceeding"
if [[ "$RESUME_AFTER_BUILD" == true ]]; then
  [[ -f "$BUILD/native-release-version" && "$(cat "$BUILD/native-release-version")" == "$NATIVE_VERSION" ]] || die "Cannot resume: build lacks verified native 6.0.6 marker; rebuild from scratch"
  [[ -x "$MAIN" && -f "$APP/Contents/Info.plist" ]] || die 'Cannot resume: existing Nuitka app missing'
  [[ "$(/usr/libexec/PlistBuddy -c 'Print :CFBundleShortVersionString' "$APP/Contents/Info.plist")" == "$VERSION" ]] || die 'Cannot resume: built app version mismatch'
  [[ -f "$BUILD/about-release-version" && "$(cat "$BUILD/about-release-version")" == "$VERSION" ]] || die 'Cannot resume: About version was not synchronized before compilation; fresh build required'
  printf '%s\n' 'WARNING: Resume does not rebuild Nuitka-generated initialization code.'
  confirm 'Reuse existing v8.0.0 Nuitka app and continue with framework installation/signing?'
else
  [[ ! -e "$DMG" ]] || die "Output DMG already exists; move it manually before rebuilding: $DMG"
  confirm "This will clear only ${BUILD##*/}/ and ${STAGING##*/}/ then build $VERSION."
fi
if [[ "$RESUME_AFTER_BUILD" == false ]]; then

log 'Remove isolated QtWebEngine 6.140.0 build staging only'
rm -rf -- "$BUILD" "$STAGING"
[[ ! -e "$DMG.sha256" ]] || die "Existing checksum file: $DMG.sha256"

log 'Validate and install local native Rust filtering wheel'
[[ -f "$NATIVE_SRC/Cargo.toml" && -f "$NATIVE_SRC/Cargo.lock" ]] || die 'Native Rust project or lockfile missing'
[[ -f "$NATIVE_WHEEL" ]] || die "Local native wheel missing: $NATIVE_WHEEL"
"$PYTHON" - "$NATIVE_SRC" "$NATIVE_VERSION" <<'PY_NATIVE_SOURCE_VERSION'
import sys
import tomllib
from pathlib import Path
root, expected = Path(sys.argv[1]), sys.argv[2]
for filename, table in (("Cargo.toml", "package"), ("pyproject.toml", "project")):
    actual = tomllib.loads((root / filename).read_text())[table]["version"]
    if actual != expected:
        raise SystemExit(f"Native source version mismatch in {filename}: {actual} != {expected}")
PY_NATIVE_SOURCE_VERSION
require cargo
require lipo
(
  cd "$NATIVE_SRC"
  cargo fmt --all -- --check
  cargo check --locked --all-targets
  cargo clippy --locked --all-targets -- -D warnings
  cargo test --locked --all-targets
  cargo test --release --locked
  cargo audit
)
WHEEL_DIR="$BUILD/native-wheels"
mkdir -p "$WHEEL_DIR"
cp "$NATIVE_WHEEL" "$WHEEL_DIR/"
WHEEL="$WHEEL_DIR/$(basename "$NATIVE_WHEEL")"
[[ -n "${DARKELF_NATIVE_WHEEL_SHA256:-}" ]] || die "Expected native wheel SHA256 not supplied"
[[ "$(shasum -a 256 "$WHEEL" | awk '{print $1}')" == "$DARKELF_NATIVE_WHEEL_SHA256" ]] || die "Native wheel checksum mismatch"
shasum -a 256 "$WHEEL"
"$PYTHON" -m pip install --force-reinstall --no-deps "$WHEEL"
"$PYTHON" -c 'import sys, importlib.metadata as m; import darkelf_native as n; assert m.version("darkelf-native") == sys.argv[1]; assert n.browser_backend_info() == (sys.argv[1], 1, False); print(n.__file__); assert n.TokenMatcher(["abc"]).match_tokens("abc") == ["abc"]; assert callable(n.NativeFilterEngine.evaluate_request)' "$NATIVE_VERSION"
# Verify the native-only adapter and actual integration in the release environment.
[[ ! -e "$ROOT/shadow/filters.py" ]] || die 'Remove legacy shadow/filters.py before release'
"$PYTHON" - <<'PY_NATIVE_DEFAULT'
import ast
from pathlib import Path
from shadow.filter_runtime import NativeFilterRuntime, EASYLIST_URLS
import darkelf_native as native
assert callable(native.NativeFilterEngine.evaluate_request)
assert list(EASYLIST_URLS) == list(native.core_subscription_urls())
assert len(EASYLIST_URLS) == 9
assert callable(NativeFilterRuntime.should_block)
for name in ('cli.py', 'interceptor.py'):
    tree = ast.parse((Path('shadow') / name).read_text())
    assert any(isinstance(n, ast.ImportFrom) and n.module == 'shadow.filter_runtime'
               and any(a.name == 'NativeFilterRuntime' for a in n.names)
               for n in ast.walk(tree)), f'Missing native adapter import: {name}'
for path in [Path('main.py'), *Path('shadow').rglob('*.py')]:
    for node in ast.walk(ast.parse(path.read_text())):
        if isinstance(node, ast.ImportFrom):
            if node.module == 'shadow.filters' or (node.level and node.module == 'filters') or (node.module == 'shadow' and any(a.name == 'filters' for a in node.names)):
                raise SystemExit(f'Legacy filter import: {path}')
        if isinstance(node, ast.Import) and any(a.name == 'shadow.filters' for a in node.names):
            raise SystemExit(f'Legacy filter import: {path}')
print('Mandatory native adapter and imports verified')
PY_NATIVE_DEFAULT
"$PYTHON" "$NATIVE_SRC/smoke_test.py"
"$PYTHON" -O "$NATIVE_SRC/smoke_test.py"
log 'Validate Native 6.0.6 advanced filtering APIs and smoke tests'
"$PYTHON" -c 'import darkelf_native as n; names=("RemoveParamEngine", "RedirectEngine", "procedural_rules", "expanded_scriptlets", "compatibility_scriptlets", "subscription_cache_name", "subscription_plan_metadata", "subscription_refresh_count", "subscription_cache_needs_refresh", "subscription_fetch_ordered", "subscription_unique_urls", "core_subscription_urls", "subscription_refresh_hours", "subscription_max_bytes"); missing=[name for name in names if not callable(getattr(n,name,None))]; assert not missing, missing'
for test in compatibility_smoke precedence_smoke removeparam_smoke redirect_smoke procedural_smoke scriptlet_isolation_smoke catalog_smoke refresh_policy_smoke cap_policy_smoke ordered_subscription_smoke refresh_count_smoke plan_metadata_smoke lockdown_timeout_smoke; do
  "$PYTHON" "$NATIVE_SRC/$test.py"
  "$PYTHON" -O "$NATIVE_SRC/$test.py"
done
cd "$ROOT"
log 'Compile unified native Qt library and run smoke suite'
DARKELF_QT_RUNTIME_LIB="$("$PYTHON" -c 'import PySide6; from pathlib import Path; print(Path(PySide6.__file__).parent / "Qt" / "lib")')"
export DARKELF_QT_RUNTIME_LIB
QT_SDK="$CUSTOM_SDK" bash "$ROOT/native-build/build-native.sh"
(
    export DYLD_FRAMEWORK_PATH="$RUST_STAGE/lib:$CUSTOM_SDK/lib"
 PYTHONPATH="$ROOT${PYTHONPATH:+:$PYTHONPATH}" "$PYTHON" -X faulthandler -u "$ROOT/native-build/smoke-native.py"
)
log 'Synchronize Settings About version and Python package metadata'
"$PYTHON" - "$VERSION" "$NATIVE_VERSION" <<'PY_RELEASE_VERSION'
import ast
import sys
import tomllib
from pathlib import Path

version, native = sys.argv[1:]

settings = Path("shadow/settings_pages.py")
menu = Path("shadow/app_menu.py")
project = Path("pyproject.toml")
bridge = Path("darkelf-native/cpp/qt_settings_pages_bridge.cpp")

settings_tree = ast.parse(settings.read_text())
menu_tree = ast.parse(menu.read_text())

# Verify migrated native Settings About version.
chips = [
    node.args[0].value
    for node in ast.walk(settings_tree)
    if isinstance(node, ast.Call)
    and isinstance(node.func, ast.Attribute)
    and node.func.attr == "setText"
    and ast.unparse(node.func.value) == "versions[0]"
    and len(node.args) == 1
    and isinstance(node.args[0], ast.Constant)
    and isinstance(node.args[0].value, str)
]

if chips != [f"Version {version}"]:
    raise SystemExit(f"Native Settings version mismatch: {chips}")

# Verify native macOS About menu version.
versions = [
    node.value.value
    for node in menu_tree.body
    if isinstance(node, ast.Assign)
    and any(
        isinstance(target, ast.Name)
        and target.id == "APP_VERSION"
        for target in node.targets
    )
    and isinstance(node.value, ast.Constant)
]

if versions != [version]:
    raise SystemExit(f"Application menu version mismatch: {versions}")

# Verify the native Qt version-chip property.
marker = 'setProperty("darkelfVersionChip", true)'

if bridge.read_text().count(marker) != 1:
    raise SystemExit("Native Qt version chip missing or duplicated")

# Verify Python package metadata and native dependency.
metadata = tomllib.loads(project.read_text())["project"]

if metadata["version"] != version:
    raise SystemExit("Python package version mismatch")

if f"darkelf-native=={native}" not in metadata["dependencies"]:
    raise SystemExit("Native dependency version mismatch")

print(f"PASS: Native Settings About version {version}")
print(f"PASS: Application About menu version {version}")
print("PASS: Native C++ Qt version chip")
print(f"PASS: Python package version {version}")
print(f"PASS: Darkelf Native dependency {native}")

PY_RELEASE_VERSION

# Set safe defaults before application imports, including Finder launches.
# Explicit environment overrides remain available for diagnostics.
log 'Configure packaged native filtering defaults'
"$PYTHON" - <<'PY_FEATURE_DEFAULTS'
import ast
from pathlib import Path
p = Path('main.py')
s = p.read_text()
start = '# BEGIN DARK ELF RELEASE FEATURE DEFAULTS'
end = '# END DARK ELF RELEASE FEATURE DEFAULTS'
block = start + "\n" + """import os as _darkelf_release_os
_darkelf_release_os.environ.setdefault('DARKELF_COMPATIBILITY_PREVIEW', '1')
_darkelf_release_os.environ.setdefault('DARKELF_ADVANCED_PRECEDENCE', '1')
_darkelf_release_os.environ.setdefault('DARKELF_REMOVEPARAM', '1')
_darkelf_release_os.environ.setdefault('DARKELF_REDIRECT', '1')
_darkelf_release_os.environ.setdefault('DARKELF_PROCEDURAL', '1')
_darkelf_release_os.environ.setdefault('DARKELF_DYNAMIC_PROCEDURAL', '0')
_darkelf_release_os.environ.setdefault('DARKELF_EXPANDED_SCRIPTLETS', '0')
del _darkelf_release_os
""" + end + "\n"
if start in s or end in s:
    if s.count(start) != 1 or s.count(end) != 1 or s.index(start) > s.index(end):
        raise SystemExit('Malformed existing release feature defaults')
    a = s.index(start)
    b = s.index(end) + len(end)
    s = s[:a] + s[b:].lstrip('\n')
tree = ast.parse(s)
lines = s.splitlines(keepends=True)
# Keep shebang, encoding declarations, module docstring and future imports intact.
idx = tree.body[0].lineno - 1 if tree.body else len(lines)
for i, node in enumerate(tree.body):
    if (i == 0 and isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant)
            and isinstance(node.value.value, str)) or (isinstance(node, ast.ImportFrom) and node.module == '__future__'):
        idx = node.end_lineno
    else:
        break
updated = ''.join(lines[:idx]) + block + ''.join(lines[idx:])
ast.parse(updated)
backup = p.with_name('main.py.pre-release-8.0.0.bak')
if not backup.exists():
    backup.write_text(p.read_text())
p.write_text(updated)
print('Release defaults verified; dynamic procedural execution and expanded scriptlets disabled by default')
PY_FEATURE_DEFAULTS

log 'Build with Nuitka'
"$PYTHON" -m nuitka \
  --standalone --macos-create-app-bundle --enable-plugin=pyside6 \
  --include-package=certifi --include-package-data=certifi --include-package=shadow --include-module=darkelf_native --include-distribution-metadata=darkelf-native --include-data-dir=shadow/assets=shadow/assets \
  --output-dir="$BUILD" --macos-app-name='Darkelf Shadow' \
  --macos-app-icon="$ROOT/shadow/assets/Darkelf.icns" \
  --macos-app-version="$VERSION" \
  --macos-sign-identity="$IDENTITY" main.py
[[ -d "$APP" ]] || die "Nuitka did not produce $APP"

log 'Update Info.plist'
PLIST="$APP/Contents/Info.plist"
/usr/libexec/PlistBuddy -c "Set :CFBundleIdentifier $BUNDLE_ID" "$PLIST"
/usr/libexec/PlistBuddy -c 'Set :CFBundleDisplayName Darkelf Shadow' "$PLIST"
/usr/libexec/PlistBuddy -c 'Set :CFBundleName Darkelf Shadow' "$PLIST"
/usr/libexec/PlistBuddy -c 'Set :CFBundleExecutable main' "$PLIST"
for key in CFBundleURLTypes CFBundleDocumentTypes LSApplicationCategoryType NSPrincipalClass NSHighResolutionCapable NSSupportsAutomaticGraphicsSwitching CFBundleGetInfoString NSBluetoothAlwaysUsageDescription; do
  /usr/libexec/PlistBuddy -c "Delete :$key" "$PLIST" 2>/dev/null || true
done
/usr/libexec/PlistBuddy -c 'Add :CFBundleURLTypes array' "$PLIST"
/usr/libexec/PlistBuddy -c 'Add :CFBundleURLTypes:0 dict' "$PLIST"
/usr/libexec/PlistBuddy -c 'Add :CFBundleURLTypes:0:CFBundleURLName string Darkelf Shadow' "$PLIST"
/usr/libexec/PlistBuddy -c 'Add :CFBundleURLTypes:0:CFBundleTypeRole string Viewer' "$PLIST"
/usr/libexec/PlistBuddy -c 'Add :CFBundleURLTypes:0:CFBundleURLSchemes array' "$PLIST"
/usr/libexec/PlistBuddy -c 'Add :CFBundleURLTypes:0:CFBundleURLSchemes:0 string http' "$PLIST"
/usr/libexec/PlistBuddy -c 'Add :CFBundleURLTypes:0:CFBundleURLSchemes:1 string https' "$PLIST"
/usr/libexec/PlistBuddy -c 'Add :CFBundleDocumentTypes array' "$PLIST"
/usr/libexec/PlistBuddy -c 'Add :CFBundleDocumentTypes:0 dict' "$PLIST"
/usr/libexec/PlistBuddy -c 'Add :CFBundleDocumentTypes:0:CFBundleTypeName string HTML Document' "$PLIST"
/usr/libexec/PlistBuddy -c 'Add :CFBundleDocumentTypes:0:CFBundleTypeRole string Viewer' "$PLIST"
/usr/libexec/PlistBuddy -c 'Add :CFBundleDocumentTypes:0:LSHandlerRank string Default' "$PLIST"
/usr/libexec/PlistBuddy -c 'Add :CFBundleDocumentTypes:0:LSItemContentTypes array' "$PLIST"
/usr/libexec/PlistBuddy -c 'Add :CFBundleDocumentTypes:0:LSItemContentTypes:0 string public.html' "$PLIST"
/usr/libexec/PlistBuddy -c 'Add :CFBundleDocumentTypes:0:LSItemContentTypes:1 string public.xhtml' "$PLIST"
/usr/libexec/PlistBuddy -c 'Add :LSApplicationCategoryType string public.app-category.productivity' "$PLIST"
/usr/libexec/PlistBuddy -c 'Add :NSPrincipalClass string NSApplication' "$PLIST"
/usr/libexec/PlistBuddy -c 'Add :NSHighResolutionCapable bool true' "$PLIST"
/usr/libexec/PlistBuddy -c 'Add :NSSupportsAutomaticGraphicsSwitching bool true' "$PLIST"
/usr/libexec/PlistBuddy -c 'Add :CFBundleGetInfoString string Darkelf Shadow Web Browser' "$PLIST"
/usr/libexec/PlistBuddy -c 'Add :NSBluetoothAlwaysUsageDescription string Darkelf Shadow uses Bluetooth only when a website requests a Bluetooth-enabled security key or device.' "$PLIST"
/usr/libexec/PlistBuddy -c "Delete :LSMinimumSystemVersion" "$PLIST" 2>/dev/null || true
/usr/libexec/PlistBuddy -c "Add :LSMinimumSystemVersion string 26.0" "$PLIST"
plutil -lint "$PLIST"
printf '%s\n' "$NATIVE_VERSION" > "$BUILD/native-release-version"
printf '%s\n' "$VERSION" > "$BUILD/about-release-version"
fi # end of full Nuitka build; resume starts at custom framework install

log 'Verify bundled native filtering extension'
NATIVE_BINARIES=()
while IFS= read -r -d '' binary; do
  NATIVE_BINARIES+=("$binary")
done < <(find "$APP/Contents" -type f -name '*darkelf_native*.so' -print0)
[[ ${#NATIVE_BINARIES[@]} -gt 0 ]] || die 'Native filtering extension missing from Nuitka bundle'
for binary in "${NATIVE_BINARIES[@]}"; do
  [[ "$(lipo -archs "$binary")" == arm64 ]] || die "Native extension is not ARM64: $binary"
  otool -L "$binary"
  if otool -L "$binary" | grep -E '^[[:space:]]+(/Users/|/opt/homebrew/|/usr/local/)' >/dev/null; then
    die "Native extension has external runtime dependency: $binary"
  fi
done
# The adapters resolve libraries relative to their compiled module __file__.
# Nuitka standalone macOS places the Python package tree beside the executable.
log 'Stage and verify application-local Qt bridges'
BRIDGE_DIR="$APP/Contents/MacOS/shadow/_native"
mkdir -p "$BRIDGE_DIR"
BRIDGE_BINARIES=()
{
  name="libdarkelf_qt_bridge.dylib"
  src="$ROOT/shadow/_native/$name"
  [[ -f "$src" && ! -L "$src" ]] || die "Missing native bridge: $src"
  dest="$BRIDGE_DIR/$name"
  cp -f "$src" "$dest"
  [[ "$(lipo -archs "$dest")" == arm64 ]] || die "Bridge is not ARM64: $dest"
  otool -L "$dest"
  if otool -L "$dest" | grep -E '^[[:space:]]+(/Users/|/opt/homebrew/|/usr/local/)' >/dev/null; then
    die "Bridge has external runtime dependency: $dest"
  fi
  BRIDGE_BINARIES+=("$dest")
}

log 'Install staged Rust-enabled ARM64 QtWebEngine 6.140.0'
rm -rf -- "$FW"
cp -a "$CUSTOM" "$FW"
# Keep any other bundled WebEngine/PDF frameworks from the same build.
EXTRA_FRAMEWORKS=()
for name in QtWebEngineWidgets QtWebEngineQuick QtWebEngineQuickDelegatesQml QtPdf QtPdfWidgets QtPdfQuick; do
  dest="${FW%/*}/$name.framework"
  if [[ -d "$dest" ]]; then
    src="$RUST_STAGE/lib/$name.framework"
    [[ -d "$src" ]] || die "Matching staged framework missing: $src"
    rm -rf -- "$dest"
    cp -a "$src" "$dest"
    EXTRA_FRAMEWORKS+=("$dest")
  fi
done
verify_chromium "$FW/Versions/A/QtWebEngineCore"
verify_darkelf_patch "$FW/Versions/A/QtWebEngineCore"
[[ "$(shasum -a 256 "$CUSTOM/Versions/A/QtWebEngineCore" | awk '{print $1}')" == "$(shasum -a 256 "$FW/Versions/A/QtWebEngineCore" | awk '{print $1}')" ]] || die 'Custom QtWebEngineCore binary differs from source'
[[ -L "$FW/Helpers" && -x "$FW/Helpers/QtWebEngineProcess.app/Contents/MacOS/QtWebEngineProcess" ]] || die 'QtWebEngine helper missing or symlink invalid'
[[ -L "$FW/Versions/Current" && "$(readlink "$FW/Versions/Current")" == A ]] || die 'QtWebEngine Current symlink invalid'
HELPERBIN="$HELPER/Contents/MacOS/QtWebEngineProcess"
otool -l "$HELPERBIN" | grep -F '@loader_path/../../../../../../..' >/dev/null || die 'QtWebEngine helper runtime path missing'
# Inspect only dynamic-loader path/name entries. Other otool metadata is not a runtime dependency.
# Show the exact offending entry instead of reporting a generic failure.
EXTERNAL_LOADS=$(otool -l "$FW/Versions/A/QtWebEngineCore" | awk '
  /cmd LC_RPATH/ { kind="rpath"; next }
  /cmd LC_LOAD_DYLIB/ || /cmd LC_LOAD_WEAK_DYLIB/ || /cmd LC_REEXPORT_DYLIB/ || /cmd LC_LOAD_UPWARD_DYLIB/ { kind="dylib"; next }
  /cmd LC_/ { kind=""; next }
  kind == "rpath" && $1 == "path" { print "LC_RPATH " $2; kind="" }
  kind == "dylib" && $1 == "name" { print "LC_LOAD_DYLIB " $2; kind="" }
' | grep -E '/Users/kevinmoore|Qt-Darkelf|/opt/homebrew|pqcrypto' || true)
if [[ -n "$EXTERNAL_LOADS" ]]; then
  printf 'External runtime entries found:\n%s\n' "$EXTERNAL_LOADS" >&2
  die 'Custom QtWebEngine contains external loader paths; STOP (do not strip paths automatically)'
fi
[[ "$(/usr/libexec/PlistBuddy -c 'Print :CFBundleVersion' "$FW/Versions/A/Resources/Info.plist")" == '6.140.0' ]] || die 'Bundled framework version mismatch'
log 'Custom QtWebEngine loader paths and framework metadata verified'

log 'Embed verified Developer ID provisioning profile'
PROFILE="$HOME/Downloads/Darkelf_Shadow_Developer_ID.provisionprofile"
[[ -f "$PROFILE" ]] || PROFILE="$BASE/build_test709/main.app/Contents/embedded.provisionprofile"
[[ -s "$PROFILE" ]] || die 'Provisioning profile not found'
PROFILE_INFO=$(mktemp /tmp/darkelf-shadow-profile.XXXXXX)
security cms -D -i "$PROFILE" > "$PROFILE_INFO"
[[ "$(/usr/libexec/PlistBuddy -c 'Print :TeamIdentifier:0' "$PROFILE_INFO")" == "$TEAM" ]] || die 'Wrong provisioning Team ID'
[[ "$(/usr/libexec/PlistBuddy -c 'Print :Entitlements:com.apple.application-identifier' "$PROFILE_INFO")" == "$TEAM.$BUNDLE_ID" ]] || die 'Wrong provisioning App ID'
GROUP=$(/usr/libexec/PlistBuddy -c 'Print :Entitlements:keychain-access-groups:0' "$PROFILE_INFO")
case "$GROUP" in "$TEAM".*) ;; *) die 'Provisioning keychain group is not authorized' ;; esac
printf 'Profile expires: %s\n' "$(/usr/libexec/PlistBuddy -c 'Print :ExpirationDate' "$PROFILE_INFO")"
rm -f -- "$PROFILE_INFO"
cp "$PROFILE" "$APP/Contents/embedded.provisionprofile"
mkdir -p "$APP/Contents/Resources"
for legal_file in "${LEGAL_FILES[@]}"; do
  dest="$APP/Contents/Resources/$legal_file"
  mkdir -p "$(dirname "$dest")"
  cp -- "$ROOT/$legal_file" "$dest"
done
verify_legal_files "$APP/Contents/Resources"

log 'Sign matching staged companion frameworks'
if [[ -n "${EXTRA_FRAMEWORKS[0]:-}" ]]; then
  for companion in "${EXTRA_FRAMEWORKS[@]}"; do
    codesign --force --options runtime --timestamp --sign "$IDENTITY" "$companion"
    codesign --verify --deep --strict --verbose=2 "$companion"
  done
fi

log 'Repair bundled Qt bridge linkage'

QT_LIB="$APP/Contents/MacOS/PySide6/Qt/lib"

[[ -f "$APP/Contents/MacOS/QtWidgets" ]] \
  || die "Missing packaged QtWidgets"

for qt in QtCore QtGui; do
  [[ -f "$QT_LIB/$qt.framework/Versions/A/$qt" ]] \
    || die "Missing packaged $qt"
done

{
  lib="$APP/Contents/MacOS/shadow/_native/libdarkelf_qt_bridge.dylib"

  [[ -f "$lib" ]] || die "Missing bridge: $lib"

  install_name_tool \
    -change '@rpath/QtWidgets.framework/Versions/A/QtWidgets' \
    '@executable_path/QtWidgets' "$lib"

  install_name_tool \
    -change '@rpath/QtGui.framework/Versions/A/QtGui' \
    '@executable_path/PySide6/Qt/lib/QtGui.framework/Versions/A/QtGui' "$lib"

  install_name_tool \
    -change '@rpath/QtCore.framework/Versions/A/QtCore' \
    '@executable_path/PySide6/Qt/lib/QtCore.framework/Versions/A/QtCore' "$lib"

  [[ -f "$APP/Contents/MacOS/QtSvg" ]] || die "Missing packaged QtSvg"
  install_name_tool -change '@rpath/QtSvg.framework/Versions/A/QtSvg' '@executable_path/QtSvg' "$lib"

  old_rpath="$HOME/Desktop/darkelf-qt612-build/qt-6.12/6.12.1/macos/lib"

  if otool -l "$lib" | grep -F "$old_rpath" >/dev/null; then
    install_name_tool -delete_rpath "$old_rpath" "$lib"
  fi

  otool -L "$lib"

  if otool -l "$lib" | grep -F "$old_rpath" >/dev/null; then
    die "External SDK runtime path remains: $lib"
  fi
}

log 'Install and verify application icon'

mkdir -p "$APP/Contents/Resources"

cp "$ROOT/shadow/assets/Darkelf.icns" \
   "$APP/Contents/Resources/Darkelf.icns"

/usr/libexec/PlistBuddy \
    -c 'Delete :CFBundleIconFile' \
    "$APP/Contents/Info.plist" 2>/dev/null || true

/usr/libexec/PlistBuddy \
    -c 'Add :CFBundleIconFile string Darkelf.icns' \
    "$APP/Contents/Info.plist"

cmp "$ROOT/shadow/assets/Darkelf.icns" \
    "$APP/Contents/Resources/Darkelf.icns"

plutil -lint "$APP/Contents/Info.plist"

log 'Sign bundled native Qt bridges'
for binary in "${BRIDGE_BINARIES[@]}"; do
  codesign --force --options runtime --timestamp --sign "$IDENTITY" "$binary"
  codesign --verify --strict --verbose=2 "$binary"
done
log 'Sign bundled native filtering extension'
for binary in "${NATIVE_BINARIES[@]}"; do
  codesign --force --options runtime --timestamp --sign "$IDENTITY" "$binary"
  codesign --verify --strict --verbose=2 "$binary"
done
log 'Sign helper, framework, executable, and outer app in original order'
codesign --force --options runtime --timestamp --entitlements helper-entitlements.plist --sign "$IDENTITY" "$HELPER"
codesign --verify --deep --strict --verbose=2 "$HELPER"
codesign --force --options runtime --timestamp --sign "$IDENTITY" "$FW"
codesign --verify --deep --strict --verbose=2 "$FW"
codesign --force --options runtime --timestamp --entitlements entitlements.plist --sign "$IDENTITY" "$MAIN"
codesign --verify --strict --verbose=2 "$MAIN"
SIGNED_ENTITLEMENTS=$(mktemp /tmp/darkelf-shadow-entitlements.XXXXXX)
codesign -d --entitlements :- "$MAIN" 2>/dev/null > "$SIGNED_ENTITLEMENTS"
[[ "$(/usr/libexec/PlistBuddy -c 'Print :keychain-access-groups:0' "$SIGNED_ENTITLEMENTS")" == "$KEYCHAIN_GROUP" ]] || die 'Signed main executable has wrong WebAuthn keychain group'
rm -f -- "$SIGNED_ENTITLEMENTS"
[[ -s "$APP/Contents/embedded.provisionprofile" ]] || die 'Provisioning profile not embedded'
codesign --force --options runtime --timestamp --entitlements entitlements.plist --sign "$IDENTITY" "$APP"
codesign --verify --deep --strict --verbose=2 "$APP"

log 'MANDATORY runtime smoke test'
printf '%s\n' 'Launch the built app now. Check webpages, custom QtWebEngine helper, Settings/Inspector,' 'green-button window tiling, fullscreen, and your existing GitHub Touch ID passkey.' 'Test YouTube playback and ad blocking for at least 5 minutes, including playback beyond 43 seconds and navigation between sites.' 'Test ESPN or another known-working video in Script Shield Standard Mode using this packaged runtime. Verify playback again with the mandatory native runtime after DMG installation.' 'Verify Enhanced and Strict network filtering separately, then restore Standard Mode.' 'Quit the app normally before continuing.'
confirm 'Ready to launch the built application?'
# Launch under explicit sandbox-enabled environment; monitor the NEW build's
# helper process while it runs. An old installed app cannot satisfy this test.
SMOKE_PS_LOG=$(mktemp /tmp/darkelf-shadow-renderers.XXXXXX)
SMOKE_START_LOG=$(mktemp /tmp/darkelf-shadow-startup.XXXXXX)
log "Startup log: $SMOKE_START_LOG"
log "Renderer inspection log: $SMOKE_PS_LOG"
(
  unset DYLD_FRAMEWORK_PATH DYLD_LIBRARY_PATH DYLD_FALLBACK_FRAMEWORK_PATH DYLD_FALLBACK_LIBRARY_PATH DYLD_INSERT_LIBRARIES
  unset QTWEBENGINEPROCESS_PATH QTWEBENGINE_RESOURCES_PATH QTWEBENGINE_LOCALES_PATH
  unset QTWEBENGINE_DISABLE_SANDBOX
  unset QTWEBENGINE_CHROMIUM_FLAGS
  unset DARKELF_NATIVE_FILTERS
  unset DARKELF_ADVANCED_PRECEDENCE DARKELF_REMOVEPARAM DARKELF_REDIRECT
  unset DARKELF_PROCEDURAL DARKELF_EXPANDED_SCRIPTLETS DARKELF_EXPANDED_HOSTS
  unset DARKELF_DYNAMIC_PROCEDURAL DARKELF_DYNAMIC_HOSTS
  unset DARKELF_COMPATIBILITY_PREVIEW
  unset DARKELF_DISABLE_QT_TOOLBAR_BRIDGE DARKELF_DISABLE_QT_WINDOW_BRIDGE DARKELF_QT_TOOLBAR_BRIDGE
  PYTHONUNBUFFERED=1 QT_LOGGING_RULES='qt.webenginecontext.debug=true' "$MAIN" >"$SMOKE_START_LOG" 2>&1
) &
SMOKE_PID=$!
# Poll for up to 90 seconds. Open at least one website during this window.
FOUND_RENDERER=false
for (( attempt=0; attempt<45; attempt++ )); do
  if ! kill -0 "$SMOKE_PID" 2>/dev/null; then break; fi
  ps -axo command= -ww | awk -v app="$APP/Contents/" 'index($0,app) && index($0,"/QtWebEngineProcess.app/Contents/MacOS/QtWebEngineProcess") && $0 !~ /awk -v app=/' > "$SMOKE_PS_LOG" || true
  if grep -F -- '--no-sandbox' "$SMOKE_PS_LOG" >/dev/null; then
    printf '%s\n' 'Sandbox-disabling process detected:' >&2
    grep -F -- '--no-sandbox' "$SMOKE_PS_LOG" >&2
    die 'Chromium subprocess launched with --no-sandbox; release blocked'
  fi
  if grep -F -- '--type=renderer' "$SMOKE_PS_LOG" >/dev/null; then
    FOUND_RENDERER=true
    break
  fi
  sleep 2
done
if [[ "$FOUND_RENDERER" != true ]]; then
  die "No sandbox-enabled QtWebEngine renderer observed within smoke-test window. Check $SMOKE_START_LOG"
fi
if grep -F 'Sandboxing disabled by user.' "$SMOKE_START_LOG" >/dev/null; then
  die "QtWebEngine reported sandbox disabled; check $SMOKE_START_LOG"
fi
log 'Renderer observed without --no-sandbox; keep testing app, then quit normally'
# wait can return nonzero for a crashed app; preserve a clear error message.
wait "$SMOKE_PID" || die "Runtime test application exited with an error; inspect $SMOKE_START_LOG"
grep -F 'Mandatory native filtering engines initialized' "$SMOKE_START_LOG" >/dev/null || die "Native filtering activation not confirmed in $SMOKE_START_LOG"
for marker in 'Experimental removeparam:' 'Experimental redirect:' "[Darkelf Compatibility] Native $NATIVE_VERSION enabled"; do
  grep -F "$marker" "$SMOKE_START_LOG" >/dev/null || die "Expected native startup marker missing: $marker; inspect $SMOKE_START_LOG"
done
log 'Verify migrated native C++ toolbar construction and styling'
(
    export DYLD_FRAMEWORK_PATH="$RUST_STAGE/lib:$CUSTOM_SDK/lib"
    PYTHONPATH="$ROOT${PYTHONPATH:+:$PYTHONPATH}" "$PYTHON" -X faulthandler -u "$ROOT/native-build/smoke-toolbar-native.py"
)
confirm 'Did the packaged native toolbar display and function correctly, including navigation, address bar, bookmarks, menus and Script Shield?'
confirm "Did Settings > About display Version $VERSION in the built application?"
confirm 'Did ALL runtime checks pass, including traffic-light painting, window tiling, menu actions, popup positioning, native filtering, packaged video playback in Standard Mode, Script Shield mode checks, GitHub Touch ID, macOS sandbox checks, PNG rendering, font rendering, and packaged runtime QtWebEngine 6.140.0 / Chromium 140.0.7339.264 verification?'

log 'Final framework cleanup and re-sign (after smoke test)'
EXTRA="$FW/Versions/Resources"
[[ ! -L "$EXTRA" ]] || die 'Versions/Resources is a symlink; unsafe to remove'
if [[ -e "$EXTRA" ]]; then rmdir "$EXTRA" || die 'Versions/Resources not empty; STOP'; fi
[[ -d "$FW/Versions/A/Resources" && -L "$FW/Resources" ]] || die 'Framework resource structure invalid'
[[ "$(readlink "$FW/Resources")" == 'Versions/Current/Resources' ]] || die 'Framework Resources symlink invalid'
codesign --verify --deep --strict --verbose=2 "$HELPER"
codesign --force --options runtime --timestamp --sign "$IDENTITY" "$FW"
codesign --verify --deep --strict --verbose=2 "$FW"
codesign --force --options runtime --timestamp --entitlements entitlements.plist --sign "$IDENTITY" "$MAIN"
codesign --force --options runtime --timestamp --entitlements entitlements.plist --sign "$IDENTITY" "$APP"
[[ ! -e "$EXTRA" && ! -L "$EXTRA" ]] || die 'Versions/Resources reappeared'
codesign --verify --strict --verbose=2 "$MAIN"
codesign --verify --deep --strict --verbose=2 "$APP"

log 'ZIP, extract, and verify exact notarization input'
rm -f -- "$ZIP"
CHECKDIR="$BUILD/zip-check"
rm -rf -- "$CHECKDIR"
ditto -c -k --keepParent "$APP" "$ZIP"
mkdir -p "$CHECKDIR"
ditto -x -k "$ZIP" "$CHECKDIR"
CHECKAPP="$CHECKDIR/main.app"
verify_legal_files "$CHECKAPP/Contents/Resources"
CHECKFW="$CHECKAPP/Contents/Frameworks/PySide6/Qt/lib/QtWebEngineCore.framework"
[[ ! -e "$CHECKFW/Versions/Resources" && ! -L "$CHECKFW/Versions/Resources" ]] || die 'Invalid framework structure inside ZIP'
codesign --verify --strict --verbose=2 "$CHECKAPP/Contents/MacOS/main"
codesign --verify --deep --strict --verbose=2 "$CHECKAPP"
verify_chromium "$CHECKFW/Versions/A/QtWebEngineCore"
verify_darkelf_patch "$CHECKFW/Versions/A/QtWebEngineCore"
check_notary "$ZIP"

log 'Staple, validate, and assess app'
xcrun stapler staple "$APP"
xcrun stapler validate "$APP"
spctl --assess --type execute --verbose=4 "$APP"

log 'Create DMG with app and Applications shortcut'
mv "$APP" "$BUILD/Darkelf Shadow.app"
mkdir -p "$STAGING"
cp -a "$BUILD/Darkelf Shadow.app" "$STAGING/"
ln -s /Applications "$STAGING/Applications"
log 'Create disk image with custom mounted volume icon'

RW_DMG="$BUILD/Darkelf-Shadow-$VERSION-writable.dmg"

ICON_MOUNT=$(mktemp -d /tmp/darkelf-volume-icon.XXXXXX)

hdiutil create \
    -volname 'Darkelf Shadow' \
    -fs HFS+ \
    -srcfolder "$STAGING" \
    -format UDRW \
    -ov "$RW_DMG"

(
    trap 'hdiutil detach "$ICON_MOUNT" >/dev/null 2>&1 || true; rmdir "$ICON_MOUNT" 2>/dev/null || true' EXIT

    hdiutil attach \
        -readwrite \
        -nobrowse \
        -mountpoint "$ICON_MOUNT" \
        "$RW_DMG"

    cp "$ROOT/shadow/assets/Darkelf.icns" \
        "$ICON_MOUNT/.VolumeIcon.icns"

    SetFile -a V "$ICON_MOUNT/.VolumeIcon.icns"

    SetFile -a C "$ICON_MOUNT"

    cmp "$ROOT/shadow/assets/Darkelf.icns" \
        "$ICON_MOUNT/.VolumeIcon.icns"

    sync

    hdiutil detach "$ICON_MOUNT"
)

hdiutil convert "$RW_DMG" \
    -format UDZO \
    -imagekey zlib-level=9 \
    -o "$DMG"

fileicon set "$DMG" "$ROOT/shadow/assets/Darkelf.icns"

log 'Application, DMG file and mounted volume icons installed'

log 'Sign, notarize, staple, and assess DMG'
codesign --force --timestamp --sign "$IDENTITY" "$DMG"
codesign --verify --strict --verbose=4 "$DMG"
check_notary "$DMG"
xcrun stapler staple "$DMG"
xcrun stapler validate "$DMG"
spctl --assess --type open --context context:primary-signature --verbose=4 "$DMG"

log 'Verify actual signed DMG contents'
DMG_MOUNT=$(mktemp -d /tmp/darkelf-dmg-check.XXXXXX)
(
  trap 'hdiutil detach "$DMG_MOUNT" >/dev/null 2>&1 || true; rmdir "$DMG_MOUNT" 2>/dev/null || true' EXIT
  hdiutil attach -readonly -nobrowse -mountpoint "$DMG_MOUNT" "$DMG"
  DMG_APP="$DMG_MOUNT/Darkelf Shadow.app"

  [[ -s "$DMG_MOUNT/.VolumeIcon.icns" ]] || die 'Mounted volume icon missing'

  cmp "$ROOT/shadow/assets/Darkelf.icns" \
      "$DMG_MOUNT/.VolumeIcon.icns"

  cmp "$ROOT/shadow/assets/Darkelf.icns" \
      "$DMG_APP/Contents/Resources/Darkelf.icns"

  [[ -L "$DMG_MOUNT/Applications" ]] || die 'Applications shortcut missing'

  [[ "$(readlink "$DMG_MOUNT/Applications")" == /Applications ]] || die 'Invalid Applications shortcut'

  [[ "$(/usr/libexec/PlistBuddy -c 'Print :CFBundleIconFile' "$DMG_APP/Contents/Info.plist")" == Darkelf.icns ]] || die 'Application icon metadata mismatch'

  log 'Final DMG icon assets and Applications shortcut verified'
  verify_legal_files "$DMG_APP/Contents/Resources"
  DMG_CORE="$DMG_APP/Contents/Frameworks/PySide6/Qt/lib/QtWebEngineCore.framework/Versions/A/QtWebEngineCore"
  verify_chromium "$DMG_CORE"
  verify_darkelf_patch "$DMG_CORE"
  codesign --verify --deep --strict --verbose=2 "$DMG_APP"
  [[ "$(shasum -a 256 "$DMG_CORE" | awk '{print $1}')" == "$(shasum -a 256 "$STAGING/Darkelf Shadow.app/Contents/Frameworks/PySide6/Qt/lib/QtWebEngineCore.framework/Versions/A/QtWebEngineCore" | awk '{print $1}')" ]] || die 'DMG engine differs from signed staging engine'
)
log 'Create and verify SHA-256 checksum'
cd "$ROOT"
shasum -a 256 "$(basename "$DMG")" > "$(basename "$DMG").sha256"
shasum -a 256 -c "$(basename "$DMG").sha256"
log "SUCCESS: $DMG"
ls -lh "$DMG" "$DMG.sha256"
