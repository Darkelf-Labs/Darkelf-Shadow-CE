# Darkelf Shadow CE 8.0.0

## Technical Whitepaper: Hybrid Native Browser Architecture, Privacy Engineering and Runtime Verification

| Publication record | Details |
| --- | --- |
| Project | Darkelf Shadow CE |
| Organization | Darkelf Labs |
| Developer | Dr. Kevin J. Moore |
| Release | 8.0.0 |
| Document revision | 1.0 |
| Date | 26 December 2026 |
| Release source | [v8.0.0](https://github.com/Darkelf-Labs/Darkelf-Shadow-CE/tree/v8.0.0) |
| Release commit | `dcce5897824c3fc127779208e366434d3b1a4a51` |
| Status | Developer technical whitepaper; not an independent security certification |
| Project website | [darkelfbrowser.com](https://darkelfbrowser.com/) |

## Abstract

Darkelf Shadow CE 8.0.0 is a privacy-focused desktop browser built around a hybrid Rust, C++, Objective-C++, Python and Chromium-based QtWebEngine architecture. The release expands the native presentation layer, retains mandatory Rust-based filtering and introduces a standalone Rust C application binary interface (ABI) as a foundation for future native integration. Python remains an active orchestration and event-integration layer rather than being removed from the application.

Inspection of the installed Apple Silicon application established that the browser loads its bundled Rust extension, C++ Qt bridge and QtWebEngine framework. Live process sampling observed Rust network-request evaluation, cosmetic rule processing, scriptlet parsing and navigation functions, C++ icon rendering, and QtWebEngine's Metal-backed rendering path. The two inspected Darkelf native libraries contain a combined 13,294 visible symbol entries. This measurement includes compiler-generated and dependency symbols and is not a count of independently authored functions.

A source comparison against 7.5.12 found a reduction of 1,128 net Python lines across the repository, alongside a net addition of 254 Rust lines and 1,759 C/C++ and Objective-C++ lines. The application-specific `shadow/` Python source decreased by 15.69% in bytes. Collectively, the evidence supports a substantial migration toward native implementation, while leaving exact custom-engine patch provenance, standalone ABI distribution, full behavioral coverage and reproducible-build verification as separate tasks.

---

## 1. Scope and objectives

Darkelf Shadow CE aims to provide privacy-oriented browsing by combining a mature web rendering framework with application-controlled native filtering, script policies and presentation components. Its architectural objectives include:

- Reducing exposure to advertising and tracking through a mandatory Rust filtering backend.
- Minimizing unnecessary persistence of browsing information.
- Moving appropriate UI and browser-service operations into native components while preserving existing behavior.
- Maintaining explicit integration boundaries between application code, browser-engine components and untrusted web content.
- Supporting source availability, transparent release records and systematic security maintenance.

This whitepaper covers the tagged 8.0.0 source, one installed macOS ARM64 application, developer-provided binary inspection and live sampling logs, and a separately dated post-release repository inspection. It does not claim that every feature has been independently security-tested.

## 2. Release and component inventory

| Component | Release configuration | Architectural role |
| --- | --- | --- |
| Darkelf Shadow CE | 8.0.0 | Browser application and lifecycle |
| Darkelf Native | 6.0.6 | Rust filtering, policy, state and browser-service logic |
| Darkelf Qt | 1.0.1 | Native Qt presentation bridge |
| Qt / PySide6 / Shiboken6 | 6.12.1 | UI framework and Python integration |
| Custom QtWebEngine (DMG) | 6.140.0 | Chromium-based web engine |
| Chromium base (documented DMG configuration) | 140.0.7339.264 | Web platform, rendering and browser-process services |
| CPython | 3.14.11 (documented DMG configuration) | Session, callback and event orchestration |
| Nuitka | 4.1.3 (documented DMG configuration) | Compiled Python application deployment |
| Apple Silicon | ARM64 | Official macOS DMG target |
| Licensing | LGPL-3.0-only project designation | Subject to applicable component-specific and third-party terms |

The release notes describe security backports through Chromium 157.0.8103.50 to the Chromium 140 base. This is the project's stated source-patch level, **not** an independently verified Chromium 157 engine version or proof that every relevant vulnerability is fixed. The runtime audit established bundled Qt and QtWebEngine versions; it did not independently query the Chromium revision or inspect the complete engine patch series.

The separately tested pipx package metadata identified Shadow 8.0.0, Darkelf Native 6.0.6 and Darkelf Qt 1.0.1. The package-version metadata is distinct from verification of the installed DMG's embedded versions.

Sources: [release README][release-readme], [release notes][release-notes], [Qt source record][qt-source].

## 3. System architecture

### 3.1 Component relationships

The following diagram is a conceptual architecture view, not a complete call graph. Solid connections indicate the principal integration paths described in source and release documentation; the dashed standalone ABI path represents a development interface rather than a verified production execution path.

```mermaid
flowchart TD
    U["User"] --> P["Shadow application: Python / Nuitka"]
    P --> R["Darkelf Native: Rust / PyO3"]
    P --> C["Darkelf Qt: C++ / Objective-C++"]
    P --> Q["PySide6 / Qt event integration"]
    C --> Q
    R --> F["Filtering, policies, browser services"]
    C --> UI["Toolbar, Settings, Inspector, presentation"]
    Q --> W["QtWebEngine 6.140.0: DMG configuration"]
    W --> H["Chromium-based web engine and helper processes"]
    H --> Web["Untrusted web content"]
    W --> M["Skia / Qt Quick / Apple Metal"]
    A["Standalone Rust C ABI"] -. shared core algorithms .-> R
    A -. native integration development .-> C
```

### 3.2 Responsibility by language

| Language | Primary responsibilities |
| --- | --- |
| Rust | Network filtering, cosmetic rules, rule parsing, URL and domain policies, shortcut recognition, native state and service algorithms |
| C++ | Qt widgets, toolbar, settings, Inspector presentation, menus, panels, icons and styling |
| Objective-C++ | macOS menu and native window integration |
| Python | Browser/session lifecycle, Qt event dispatch, callbacks, runtime integration and remaining application behavior |
| JavaScript | Browser-side content scripts and protection-related page integration |
| HTML | Homepage template and related web presentation |

QtWebEngine is the web rendering engine. Darkelf Native is a separate privacy/filtering backend; it is not a replacement renderer or the same component as Chromium's internal Rust dependencies.

### 3.3 Trust boundaries

The system receives untrusted web content, filter-list inputs and browser events. Native extensions and the standalone ABI introduce additional memory-ownership, error-handling and input-validation boundaries. Qt, Chromium, Python, Rust dependencies and the operating system remain within the overall maintenance scope. Native implementation alone does not eliminate vulnerabilities.

Source: [architecture documentation][architecture].

## 4. Native Rust privacy and browser services

The tagged source contains a dedicated Rust engine under `darkelf-native/src/`. The release documents mandatory native filtering without the former Python filtering fallback.

| Subsystem | Representative source / role |
| --- | --- |
| Network filtering | `engine.rs`, `matcher.rs`, `rules.rs`: request evaluation and rule matching |
| Rule processing | `parser.rs`, `index.rs`, `host_index.rs`: parsing and indexing |
| Cosmetic filtering | `cosmetic.rs`, `procedural.rs`: host-specific cosmetic and procedural rules |
| Tracking parameters | `removeparam.rs`, `url_policy.rs`: parameter and URL-related policy |
| Scriptlet support | `scriptlet_registry.rs`, `scriptlet_parser.rs`, `scriptlets.rs`: scriptlet registration and parsing |
| Subscription handling | `filterlists.rs`, `filter_updates.rs`, `subscription_catalog.rs`: filtering configuration and update services |
| Navigation and state | `navigation_core.rs`, `tab_core.rs`, `shortcut_core.rs`: shared browser algorithms |
| Privacy policy | `fingerprint.rs`, `canvas_policy.rs`, `request_policy.rs`, `script_shield.rs`: application-level policy and protection-related behavior |

These are source responsibilities, not guarantees of feature efficacy. The runtime evidence in Section 9 demonstrates active execution of several filtering and browser-service paths. Other paths must be evaluated using behavior-specific tests.

## 5. Native C++ and Qt presentation migration

The migration documentation describes four principal presentation phases:

| Phase | Native implementation | Retained application integration |
| --- | --- | --- |
| Inspector presentation | Widget construction, layout and presentation helpers | Python event dispatch, runtime telemetry and callbacks; Rust shortcut recognition |
| Settings presentation | Appearance, Privacy & Security, Quantum and About pages | Profile/status collection and persistence callbacks |
| Inspector shell and console | Shell, tabs, command controls, editor setup and accent styling | Python dispatch of commands, JavaScript requests and refresh timers |
| Toolbar and menus | Address field, navigation, bookmarks, context menu and Script Shield presentation | Python callback binding and state; Rust policy and permission logic |

Additional presentation bridge code covers icon rendering, downloads, panels, tab-related controls and native macOS menus. These components are not equivalent to a fully C++ browser lifecycle: the Python event and application integration layer remains active.

The live sample captured `darkelf_icon_render` inside the native bridge. Other presentation entry points were identified in exported-symbol inspection but were not all observed executing during the sample.

Source: [native migration record][migration].

## 6. Standalone Rust C ABI

The 8.0.0 source adds a separate Rust ABI project at `darkelf-native/abi/`, with a C header, Cargo manifest, lockfile and Rust implementation. Its C interface declares:

| Exported interface | Intended operation |
| --- | --- |
| `darkelf_abi_version` | ABI version identifier |
| `darkelf_tab_cycle` | Tab cycling |
| `darkelf_tab_close` | Tab-close selection algorithm |
| `darkelf_navigation_target` | Navigation target resolution |
| `darkelf_download_percent` | Download progress calculation |
| `darkelf_bookmark_can_add` | Bookmark eligibility |
| `darkelf_shortcut_match` | Shortcut matching |

The header specifies byte buffers, lengths, caller-supplied output storage and return conventions for applicable operations. The migration record describes direct linking of a C++ smoke executable to the Rust static library.

The ABI is a meaningful foundation for Python-independent native integration. However, the application sampled for this audit used the PyO3 Rust extension. The source and smoke-test design establish the existence of a standalone interface; neither the installed DMG's standalone ABI distribution nor use of that ABI in the production browser was established by this audit.

Source: [ABI header][abi-header], [ABI implementation][abi-impl].

## 7. Application privacy design and limitations

The project describes memory-based HTTP caching, non-persistent cookies, an off-the-record profile for source-based launches and a dedicated browser profile in the official macOS application. These configurations should not be conflated: the precise persistence behavior depends on launch mode, profile setup and actual runtime settings.

Other documented controls include native request filtering, cosmetic rules, tracking-parameter removal, signed-URL safeguards, resource redirection, scriptlet policies, website-specific JavaScript permissions, Script Shield modes, canvas fingerprinting protection, session-only bookmarks and MiniAI Sentinel monitoring. The project also documents custom macOS WebAuthn/passkey integration in the DMG configuration.

### Design objectives versus verified claims

| Objective or feature | Interpretation |
| --- | --- |
| Mandatory native filtering | Documented design; request evaluation was observed executing in the sample |
| Cosmetic and scriptlet processing | Native execution observed; blocking efficacy not measured |
| Browser privacy settings | Design documented; all runtime persistence paths not tested |
| Script Shield and fingerprinting controls | Source features; comprehensive web-platform compatibility and efficacy not established |
| Custom WebAuthn/passkey integration | Project-reported custom-build feature; end-to-end functionality not verified here |
| Quantum-related session/fingerprint features | Not equivalent to post-quantum TLS or a guarantee against network interception |

The system does not guarantee anonymity, absence of vulnerabilities, protection on a compromised operating system or elimination of every operating-system artifact. Downloaded and exported files may persist independently of browser-session policy. Blocking policies can affect website compatibility.

Source: [release README][release-readme], [security requirements][security-reqs].

## 8. Compiled binary and symbol verification

The developer's macOS binary audit used the actual Mach-O framework executables and native libraries, not similarly named header files.

| Binary | Architecture | Approximate disk usage | Defined external symbol entries | All visible symbol entries |
| --- | --- | ---: | ---: | ---: |
| `darkelf_native.so` | ARM64 | 5.8 MiB | 1 | 10,343 |
| `libdarkelf_qt_bridge.dylib` | ARM64 | 480 KiB | 94 | 2,951 |
| `QtWebEngineCore` | ARM64 | 388 MiB | 9,764 | 1,264,930 |
| `QtCore` | Universal (ARM64 / x86_64) | 12 MiB | 7,463 | 8,046 |
| **Combined recorded counts** | Mixed | — | **17,322** | **1,286,270** |

### The 12,800+ native symbol milestone

| Darkelf native component | Visible symbol entries |
| --- | ---: |
| Rust engine | 10,343 |
| C++ Qt bridge | 2,951 |
| **Combined** | **13,294** |

The two Darkelf binaries exceed 12,800 visible symbol entries. This is not necessarily the same historical measurement that introduced the 12,800+ figure. It is not an estimate of custom QtWebEngine modifications.

The counts come from `nm -gU BINARY | wc -l` and `nm BINARY | wc -l`. They can include linked libraries, internal implementation details, compiler-generated entries, data entries, undefined entries in unrestricted output and non-unique symbols. QtCore's recorded command did not explicitly select an architecture. Disk usage is rounded. Symbol counts establish binary characteristics, not ownership, code complexity, runtime speed or security.

## 9. Live runtime verification

### 9.1 Runtime library loading

Process inspection identified the bundled Rust extension, C++ Qt bridge, QtCore, QtWebEngineCore and PySide6 native bindings in the browser process. A QtWebEngine helper process also mapped the bundled web engine. Live sample frames established that the native libraries were more than unused packaged dependencies.

### 9.2 Observed Rust execution

| Sampled Rust function (readable form) | Operation | Evidence lines |
| --- | --- | ---: |
| `CosmeticEngine::css_for_host` | Host-specific cosmetic CSS processing | 1488–1513 |
| `compatibility_scriptlets` | Compatibility scriptlet processing | 1551–1560 |
| `scriptlet_parser::parse` | Native parser execution | 1554–1555, 1574–1575 |
| `compatibility_legacy_plan` | Compatibility planning | 1563–1565 |
| `procedural_rules` | Procedural rule processing | 1566–1573 |
| `NativeFilterEngine::evaluate_request` | Request evaluation | 1840–1842 |
| `NativeFilterEngine::evaluate` | Filtering evaluation | 1843 |
| `dispatch_navigation` | Navigation dispatch | 3380–3382 |
| `navigation_target` | Navigation target processing | 3558–3569 |

PyO3 trampolines connect the application to the Rust extension. The sole defined external symbol observed in the inspected Rust Python extension was `_PyInit_darkelf_native`; internal Rust execution is independently visible in the call graph.

### 9.3 Observed C++ execution

The sample records the following native bridge frame at line 1653; the machine address is omitted:

```text
4 darkelf_icon_render (in libdarkelf_qt_bridge.dylib)
```

Other compiled exports include `darkelf_inspector_dashboard`, `darkelf_inspector_console`, `darkelf_inspector_network`, `darkelf_inspector_editor`, `darkelf_panel_init`, `darkelf_panel_refresh`, `darkelf_presentation_bookmarks`, `darkelf_presentation_find`, `darkelf_download_progress`, `darkelf_appmenu_install` and `darkelf_accent_palette`. Their presence does not establish execution coverage for every feature.

### 9.4 Observed QtWebEngine and graphics execution

The sample identifies:

| Sampled operation | Evidence lines |
| --- | ---: |
| `RenderWidgetHostViewQtDelegateItem::updatePaintNode` | 84, 97, 110 |
| `NativeSkiaOutputDevice::swapFrame` | 85 |
| `NativeSkiaOutputDeviceMetal::texture` | 98 |
| `QtWebEngineCore::makeMetalTexture` | 99 |
| `WebEngineSettings::doApply` | 203 |

Metal command-buffer and AGX driver frames, alongside IOSurface texture processing, support the observation of native GPU-stack activity. The audit does not measure GPU throughput or prove that every frame is hardware accelerated.

## 10. Source migration: quantitative comparison

The following comparison uses the tagged releases 7.5.12 and 8.0.0. Source sizes are Git blob bytes, grouped by file extension; C/C++ includes Objective-C++ and headers. Net lines are computed using Git's non-rename-collapsed numstat output. These totals include tests and supporting code and are not identical to GitHub Linguist totals.

| Source group | 7.5.12 bytes | 8.0.0 bytes | Byte change | Relative change | Net lines |
| --- | ---: | ---: | ---: | ---: | ---: |
| Python | 546,994 | 519,419 | -27,575 | -5.04% | -1,128 |
| Rust | 252,088 | 259,992 | +7,904 | +3.14% | +254 |
| C/C++ and Objective-C++ | 100,392 | 176,026 | +75,634 | +75.34% | +1,759 |
| **Combined native groups** | **352,480** | **436,018** | **+83,538** | **+23.70%** | **+2,013** |

Within these three source groups, Python's share fell from 60.81% to 54.36%; the combined native share increased from 39.19% to 45.64%.

### Application-only Python

| Directory | 7.5.12 bytes | 8.0.0 bytes | Change |
| --- | ---: | ---: | ---: |
| `shadow/` Python | 332,721 | 280,530 | -52,191 (-15.69%) |

The application-specific reduction is larger than the repository-wide Python reduction because the release also added integration code and regression tests.

| Major changed Python file | Added lines | Removed lines | Net |
| --- | ---: | ---: | ---: |
| `shadow/settings_pages.py` | 77 | 958 | -881 |
| `shadow/darkelf_inspector.py` | 132 | 738 | -606 |
| `shadow/browser_ui.py` | 72 | 416 | -344 |
| `shadow/browser_features.py` | 30 | 214 | -184 |
| `shadow/native_qt.py` | 492 | 111 | +381 |

These changes illustrate the movement of presentation functionality and the corresponding growth of its integration layer; they do not establish that every removed line was directly ported into a single native function.

Source: [release comparison][comparison].

## 11. GitHub Linguist audit and the language-percentage effect

GitHub's language distribution is a repository source composition metric, not a measurement of the runtime's machine-code execution. Its denominator changes when scripts are deleted, paths are excluded or file classifications change.

The audit retrieved live GitHub language byte totals for the observed post-release main revision `7b31ee142bda36815ad2f3eff94533c68f786085`, and reproduced those totals from Git trees and classification rules. Historical figures are reconstructed using the same rules; they were not obtained from a standalone Ruby Linguist run.

| Language | v8.0.0 reconstructed bytes | v8.0.0 share | Audited main API bytes | Audited main share |
| --- | ---: | ---: | ---: | ---: |
| Python | 292,622 | 28.67% | 292,622 | 35.53% |
| Rust | 259,992 | 25.48% | 259,439 | 31.50% |
| C++ | 164,058 | 16.08% | 164,058 | 19.92% |
| Shell | 242,790 | 23.79% | 46,427 | 5.64% |
| JavaScript | 41,566 | 4.07% | 41,566 | 5.05% |
| Objective-C++ | 10,758 | 1.05% | 10,758 | 1.31% |
| HTML | 6,109 | 0.60% | 6,109 | 0.74% |
| CMake | 1,214 | 0.12% | 1,214 | 0.15% |
| C | 1,210 | 0.12% | 1,210 | 0.15% |
| Dockerfile | 208 | 0.02% | 208 | 0.03% |
| **Total** | **1,020,527** | **100%** | **823,611** | **100%** |

Rounding can prevent displayed percentages from adding to exactly 100%.

The post-release cleanup commit [9d06b7c][cleanup] removed five obsolete packaging scripts totaling 196,363 bytes and 3,414 shell lines, and a 553-byte unused Rust module. Counted Python bytes did not increase. This denominator effect increased Python's calculated share by approximately 6.86 percentage points.

The audited main snapshot contains 52.87% combined Rust, C++, C and Objective-C++ by counted source bytes. Historical percentage displays associated with other revisions or cached GitHub states are not independently substantiated by this audit.

The existing `.gitattributes` excludes designated smoke tests from Linguist totals. The rules did not change between the compared tags and audited main revision. Test code remains important and should not be deleted merely to alter the language sidebar.

Sources: [GitHub languages API][languages-api] (live endpoint, not a historical snapshot), [audited main commit][main-commit], [cleanup commit][cleanup].

## 12. Binary identities and signing

The following SHA-256 values were recorded from the installed signed Mach-O binaries during the developer audit. They identify this inspected installation, not the entire DMG or source tree.

| Binary | SHA-256 |
| --- | --- |
| QtWebEngineCore | `19911d6abe2276e7a52db035324fb8bdf66944708a26408b177811f53fcf97c9` |
| QtCore | `8a3d1167ca43d8e31bf15ffa76412a3167e64b3d6c174675025f9661bd13b05d` |
| Darkelf Native | `a89dbae49cf52461bbc0d2ce5e7baedda4273cd191beff2f54a218802eae5e56` |
| Darkelf Qt bridge | `e8be21bc827d5e30bae879250b74946ce0236f7d269fd0b2d39fa51ab125e71f` |

Apple Developer ID Application signature metadata was present on the four inspected binaries. The recorded Hardened Runtime flag `0x10000(runtime)` appeared on QtWebEngineCore, Darkelf Native and the Darkelf Qt bridge; QtCore's displayed metadata showed `0x0(none)`.

Signature metadata is distinct from complete signature validation and notarization verification. Hashes change when binaries are rebuilt, altered or re-signed. Independent confirmation of custom-build provenance requires trusted final artifact hashes and corresponding source/build records.

## 13. Runtime performance snapshot

| Observation | Recorded result |
| --- | --- |
| Sampled application | Shadow 8.0.0 |
| Architecture | ARM64 |
| Target | Live main application process |
| Requested sampling duration | 20 seconds |
| Sampling interval | 1 millisecond (reported) |
| Main browser-thread stack samples | 5,288 |
| Physical footprint | 1.2G (as reported by sample) |
| Peak physical footprint | 2.0G (as reported by sample) |
| Native GPU stack | Observed |
| Nuitka runtime frames | Observed |

This is one interactive process sample, not a controlled performance benchmark. Stack sample counts are not total function invocations. Memory figures refer to the sampled process rather than the full browser process tree. The audit does not establish a performance gain, memory leak, comparative latency or CPU/GPU utilization advantage.

A future benchmark should control device, operating system, browser build, page set, profile state, cache state, tab count and measurement duration; report repetitions and variability; and separate browser, renderer and GPU-process resources.

## 14. Distribution, repository hygiene and release engineering

The source repository uses separate packaging for Shadow, Darkelf Native and Darkelf Qt. The official macOS ARM64 release uses its documented custom QtWebEngine configuration; standard PySide6-based installations are not assumed to contain the same custom engine. Release notes provide the DMG checksum procedure. The build record describes a locked Rust wheel build, staged QtWebEngine and an Apple Developer ID packaging workflow.

The inspected post-release main revision had 306 tracked files and no matching tracked build artifacts such as DMG, wheel, shared-library, bytecode, backup, archive or cache outputs. Package declarations remained aligned with 8.0.0 / 6.0.6 / 1.0.1. A repository Markdown relative-link scan and a Git diff whitespace check found no issues in the tested scope.

At the separately audited main commit, six GitHub push workflows returned success:

| Workflow | Reported conclusion |
| --- | --- |
| Application and Native CI | Success |
| Repository integrity | Success |
| CodeQL Advanced | Success |
| Native Bridge Security | Success |
| Bandit | Success |
| Scorecard supply-chain security | Success |

This is a snapshot of CI status at that commit, not a guarantee of future builds or a substitute for independent testing. The source and dependency changes after the release tag are not automatically included in the previously audited signed DMG or published wheels.

Source: [8.0.0 build record][build-record], [audited main commit][main-commit].

## 15. Custom QtWebEngine provenance and corresponding source

The bundled QtWebEngine was confirmed loaded and executing. The release describes a custom build based on Chromium 140.0.7339.264, specific Rust-enabled components, macOS WebAuthn/passkey changes and backported security patches. The project's Qt source record explicitly states that exact archive hashes, patch revisions, complete source publication location and effective build provenance remain outstanding.

A complete corresponding-source and reproducibility record should identify:

1. Exact upstream source archives, revisions and SHA-256 checksums.
2. Applicable patch series and local modifications.
3. Effective QtWebEngine configuration and compiler/SDK/toolchain versions.
4. Native wheel/source linkage and final signed artifact fingerprints.
5. Dependency inventory, notices and applicable replacement/relinking information.
6. Published source location and instructions matching the binaries actually distributed.

The audit does not independently establish satisfaction of all corresponding-source or license obligations, notarization, or the content of the custom patch series. These are substantive release-assurance tasks, not merely cosmetic documentation items.

Source: [Qt source record][qt-source], [Qt relinking instructions][qt-relink].

## 16. Reproducible verification procedure

### 16.1 Binary audit on macOS

The commands below are read-only with respect to the application. They identify the exact framework executables and the Darkelf native libraries.

```bash
APP="/Applications/Darkelf Shadow.app"
QT="$APP/Contents/Frameworks/PySide6/Qt/lib"

for BIN in \
  "$APP/Contents/MacOS/darkelf_native/darkelf_native.so" \
  "$APP/Contents/MacOS/shadow/_native/libdarkelf_qt_bridge.dylib" \
  "$QT/QtWebEngineCore.framework/Versions/A/QtWebEngineCore" \
  "$QT/QtCore.framework/Versions/A/QtCore"
do
    test -f "$BIN" || { echo "Missing: $BIN"; continue; }
    file "$BIN"
    du -h "$BIN"
    shasum -a 256 "$BIN"
    nm -gU "$BIN" | wc -l
    nm "$BIN" | wc -l
    otool -L "$BIN"
    codesign -dv --verbose=2 "$BIN" 2>&1
done
```

### 16.2 Runtime sample

Launch the installed browser, navigate through pages and interact with the native interface while sampling. Invoke the system utility by absolute path to avoid command-name conflicts.

```bash
PID=$(pgrep -f '^/Applications/Darkelf Shadow.app/Contents/MacOS/main$' | head -1)

if [ -n "$PID" ]; then
    lsof -p "$PID" | grep -E 'darkelf_native|libdarkelf_qt_bridge|QtWebEngineCore|QtCore'
    /usr/bin/sample "$PID" 20 -file "$HOME/Desktop/darkelf-runtime-audit.txt"
else
    echo "Open Darkelf Shadow before sampling."
fi
```

### 16.3 Source-line comparison

Run from a clone containing both release tags.

```bash
git diff --no-renames --numstat v7.5.12 v8.0.0 | awk '
    $3 ~ /\.py$/ { lang="Python" }
    $3 ~ /\.rs$/ { lang="Rust" }
    $3 ~ /\.(cpp|cc|hpp|h|mm)$/ { lang="C/C++" }
    $3 !~ /\.(py|rs|cpp|cc|hpp|h|mm)$/ { next }
    { added[lang]+=$1; removed[lang]+=$2 }
    END {
        for (l in added)
            printf "%s added=%d removed=%d net=%d\n",
                l, added[l], removed[l], added[l]-removed[l]
    }
'
```

A full Linguist comparison uses its file classifications and exclusions; raw extension-based counts are not interchangeable with those results.

## 17. Evidence record and verification matrix

### Retained primary evidence

| Evidence | Content | SHA-256 of supplied evidence file |
| --- | --- | --- |
| Developer terminal transcript | Package metadata, symbol counts, binary hashes, signature metadata, runtime mappings | `86bfae3616dcaf4d2e484f5694c4c26c02f1e982681edbd0589e39909145ab7c` |
| `darkelf-runtime-audit.txt` | macOS live sampling header, call graph and binary images | `1f6cf0444c69a7c0f81d7222cf5d1fea4d9520a9795cf12d80b236d7321fa835` |

Binary hashes in Section 12 were checked against these developer-supplied logs; the underlying Mach-O binaries were not independently rehashed by the report reviewer. Raw process dumps are not included in this public whitepaper.

### Assurance matrix

| Claim | Evidence status |
| --- | --- |
| Running Shadow 8.0.0 is ARM64 | Confirmed by sample header |
| Rust native library present and loaded | Confirmed by binary and runtime records |
| Rust filter, cosmetics, scriptlets and navigation execute | Observed in live stack frames |
| Native C++ presentation bridge present and loaded | Confirmed by binary and runtime records |
| Native C++ icon rendering executes | Observed in live sample |
| Bundled QtWebEngine 6.140.0 executes | Confirmed by linkage metadata and live frames |
| Qt 6.12.1 linkage | Recorded in Mach-O inspection |
| Metal graphics activity | Observed |
| 13,294 Darkelf native visible symbol entries | Recorded from developer binary audit |
| Standalone Rust ABI source exists | Confirmed in tagged source |
| Production standalone ABI distribution and use | Not established |
| Exact custom QtWebEngine patch set and backport completeness | Pending independent verification |
| Full native function coverage and privacy efficacy | Not established |
| Independent security audit / penetration test | Not performed |
| Reproducible build equivalence and full artifact provenance | Pending |
| Comprehensive signature verification and notarization | Not assessed |
| Comparative performance advantage | Not benchmarked |

## 18. Conclusion and next steps

Darkelf Shadow CE 8.0.0 represents a documented transition toward native browser functionality without claiming a complete removal of Python. Compared with 7.5.12, Rust and C/C++ source expanded collectively by 23.70%, while application Python source decreased by 15.69%. These source changes are corroborated by direct runtime observations of native Rust, C++ and QtWebEngine execution.

The release's separate native filtering engine and native presentation bridge provide distinct functionality alongside the Chromium-based web engine. The standalone Rust C ABI is an additional architectural milestone for subsequent Python-independent integration; production lifecycle and event orchestration remain Python-based.

Future work should prioritize behavioral parity and regression testing, ABI ownership/error contracts, full production native integration, reproducible source-to-binary provenance, corresponding-source publication and measured performance. Language statistics should serve as transparent measurements, not as targets at the expense of functional source or test coverage.

The evidence supports describing Darkelf Shadow CE 8.0.0 as a **native-accelerated, hybrid privacy browser on Apple Silicon**, with the verification boundaries documented above.

---

## References

All source links are tied to the 8.0.0 tag or the specifically audited post-release commit unless explicitly identified as a live endpoint.

- [Darkelf Shadow CE v8.0.0 README][release-readme]
- [8.0.0 release notes][release-notes]
- [Architecture document][architecture]
- [Native migration record][migration]
- [Rust C ABI header][abi-header] and [implementation][abi-impl]
- [8.0.0 build and validation instructions][build-record]
- [Qt / QtWebEngine corresponding-source record][qt-source]
- [Qt relinking instructions][qt-relink]
- [Security requirements][security-reqs]
- [Git comparison: v7.5.12 to v8.0.0][comparison]
- [Post-release cleanup commit][cleanup]
- [Audited main commit][main-commit]
- [GitHub repository languages API][languages-api] (live)
- Developer-provided binary inspection transcript and runtime sample (fingerprints and references in Section 17).

[release-readme]: https://github.com/Darkelf-Labs/Darkelf-Shadow-CE/blob/v8.0.0/README.md
[release-notes]: https://github.com/Darkelf-Labs/Darkelf-Shadow-CE/blob/v8.0.0/docs/releases/RELEASE-NOTES-8.0.0.md
[architecture]: https://github.com/Darkelf-Labs/Darkelf-Shadow-CE/blob/v8.0.0/docs/development/ARCHITECTURE.md
[migration]: https://github.com/Darkelf-Labs/Darkelf-Shadow-CE/blob/v8.0.0/docs/development/NATIVE-MIGRATION.md
[abi-header]: https://github.com/Darkelf-Labs/Darkelf-Shadow-CE/blob/v8.0.0/darkelf-native/abi/darkelf_abi.h
[abi-impl]: https://github.com/Darkelf-Labs/Darkelf-Shadow-CE/blob/v8.0.0/darkelf-native/abi/src/lib.rs
[build-record]: https://github.com/Darkelf-Labs/Darkelf-Shadow-CE/blob/v8.0.0/docs/builds/BUILD-8.0.0.md
[qt-source]: https://github.com/Darkelf-Labs/Darkelf-Shadow-CE/blob/v8.0.0/QT_SOURCE.md
[qt-relink]: https://github.com/Darkelf-Labs/Darkelf-Shadow-CE/blob/v8.0.0/QT_RELINKING.md
[security-reqs]: https://github.com/Darkelf-Labs/Darkelf-Shadow-CE/blob/v8.0.0/docs/security/SECURITY-REQUIREMENTS.md
[comparison]: https://github.com/Darkelf-Labs/Darkelf-Shadow-CE/compare/v7.5.12...v8.0.0
[cleanup]: https://github.com/Darkelf-Labs/Darkelf-Shadow-CE/commit/9d06b7cdd6b859aea31d655e60d1d583ef6cff0b
[main-commit]: https://github.com/Darkelf-Labs/Darkelf-Shadow-CE/commit/7b31ee142bda36815ad2f3eff94533c68f786085
[languages-api]: https://api.github.com/repos/Darkelf-Labs/Darkelf-Shadow-CE/languages

---

Darkelf Labs — technical publication, release 8.0.0.
