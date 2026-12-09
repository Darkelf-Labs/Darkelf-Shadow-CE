# 🕶️ Darkelf Shadow CE

**Latest Release: 7.1.7** | macOS Apple Silicon (ARM64)

Darkelf Shadow CE is a privacy-focused macOS browser built with Python, PySide6, a native Rust network filtering extension, and a customized, Rust-enabled QtWebEngine/Chromium engine maintained by Darkelf Labs.

Darkelf Shadow CE combines native application performance, privacy-oriented browsing, advanced content filtering, and macOS security technologies.

## ✨ What's New in 7.1.7

- Introduced the native Rust network filtering engine.
- Integrated native Aho-Corasick multi-pattern token matching.
- Added native network-rule parsing, indexing, candidate selection and filter evaluation.
- Optimized Python-to-Rust interoperability through PyO3.
- Enabled native network filtering by default when the extension is available.
- Retained automatic Python fallback during native engine initialization failures.
- Improved filter initialization speed and request-processing performance.
- Reduced filter-engine memory consumption compared with the hybrid implementation.
- Optimized request interception, domain classification and related-domain matching.
- Integrated automated Rust compilation, formatting, testing and native wheel validation through GitHub Actions.
- Resolved Bandit B110 exception-handling findings without security suppressions.
- Retained the customized Rust-enabled Chromium engine.
- Retained Darkelf Script Shield, per-site permissions and independent JavaScript controls.
- Retained canvas fingerprinting protection, WebRTC blocking, native WebAuthn, Touch ID, local passkeys and proprietary media codec support.

## 🦀 Dual Rust Architecture

Darkelf Shadow CE incorporates Rust at two independent architectural levels.

| Integration | Purpose |
|---|---|
| Rust-enabled Chromium | Selected browser-engine components |
| Darkelf Native Filtering | Application-level network filtering |
| PyO3 | Python/Rust interoperability |
| Aho-Corasick | Native multi-pattern token matching |
| Python | Application logic, interface and compatibility fallback |
| Qt / PySide6 | Native application interface and browser integration |

The customized Chromium engine and Darkelf native filtering extension are separate compiled components.

Users installing the official macOS application do not need to install Python, Rust, Cargo or Maturin separately.

## ⚡ Native Rust Network Filtering

Darkelf Shadow CE includes an independently developed native filtering extension:

- Module: `darkelf_native`
- Module version: 0.1.0
- Rust edition: 2024
- PyO3: 0.29.0
- Aho-Corasick: 1.1.5

The native filtering architecture accelerates:

- Network-rule parsing.
- Network-rule storage.
- Resource-type classification.
- Domain-based rule restrictions.
- First-party and third-party rule evaluation.
- Exception-rule processing.
- Multi-pattern token matching.
- Candidate-rule selection.
- Literal and supported domain-anchor matching.
- Network-filter evaluation.

Complex regular-expression matching can use the Python compatibility bridge where required.

Cosmetic filtering, subscription management, filter caching and application-level compatibility policies remain integrated with the Python application.

### Filtering Execution Modes

| Mode | Implementation |
|---|---|
| Native | Rust network filtering with Python compatibility integration |
| Hybrid | Python network filtering with native Rust token matching |
| Python | Python filtering without native acceleration |

Native filtering is enabled by default when the compiled extension is available.

Python compatibility paths remain available when native initialization or hybrid token matching fails.

### Native Filtering Architecture

```text
Network Request
       |
       v
Darkelf Request Interceptor
       |
       v
Privacy and Compatibility Policies
       |
       v
Darkelf Native Filtering Engine
       |
       +-- Rust Rule Parsing
       +-- Rust Rule Indexing
       +-- Aho-Corasick Token Matching
       +-- Domain and Resource Evaluation
       +-- Exception Processing
       +-- Python Regex Compatibility
       |
       v
Allow / Block Decision
```

The filtering engine preserves the supported Darkelf filtering semantics across its execution modes.

## 📊 Native Filtering Performance

Internal development benchmarks compared Python, hybrid and native Rust filtering implementations using the same compiled filtering ruleset.

### Filtering Capacity

| Component | Count |
|---|---:|
| Network filtering rules | 559,968 |
| Cosmetic filtering rules | 115,025 |
| Total compiled rules | 674,993 |
| Indexed native tokens | 554,661 |

Rule counts reflect the subscription snapshot used during testing. Counts may change when upstream subscriptions are refreshed.

### Network Request Evaluation

Representative optimized development benchmark:

| Engine | Requests per Second | Mean Evaluation Time |
|---|---:|---:|
| Python | 52 | 19,280.53 µs |
| Hybrid | 10,646 | 93.93 µs |
| Native Rust | 24,246 | 41.24 µs |

### Relative Performance

| Comparison | Measured Improvement |
|---|---:|
| Hybrid vs. Python | 205.26× |
| Native Rust vs. Python | 467.47× |
| Native Rust vs. Hybrid | 2.28× |

### Candidate Token Selection

| Implementation | Requests per Second |
|---|---:|
| Python | 53 |
| Native-assisted hybrid | 438,878 |

Native-assisted candidate token selection achieved an approximately 8,325× improvement over the Python token-selection baseline in this benchmark.

No filtering-decision or matched-rule discrepancies were reported in the sampled comparison.

### Extended Benchmark

A separate extended development benchmark evaluated 2,000 samples across five rounds using an earlier optimized build of the native filtering implementation.

| Engine | Requests per Second |
|---|---:|
| Python | 52 |
| Hybrid | 10,808 |
| Native Rust | 25,053 |

The extended benchmark reported zero sampled mismatches.

### Filter Engine Memory Consumption

| Metric | Python | Hybrid | Native Rust |
|---|---:|---:|---:|
| Post-index RSS | 859.08 MiB | 1,219.80 MiB | 813.09 MiB |
| Peak process RSS | 860.08 MiB | 1,230.19 MiB | 853.55 MiB |
| Combined filter construction | 5.59 s | 7.38 s | 3.57 s |

The native implementation demonstrated:

- Approximately 33.34% lower post-index memory consumption than the hybrid implementation.
- Approximately 5.35% lower post-index memory consumption than the Python implementation.
- Approximately 51.63% faster filter construction than the hybrid implementation.
- Approximately 36.14% faster filter construction than the Python implementation.

These measurements represent filter-engine benchmark processes, not total browser memory consumption.

### JavaScript Performance

Darkelf Shadow CE achieved the following observed JetStream 3 development benchmark result:

| Benchmark | Score |
|---|---:|
| JetStream 3 | 221.22 |

JetStream measures JavaScript and WebAssembly performance rather than network-filtering throughput.

All performance results are internal measurements obtained under specific development and testing conditions. Results vary according to hardware, operating system, filter subscriptions, workload, application packaging and browser configuration.

Synthetic filtering benchmarks do not represent equivalent improvements in overall website loading speed.

## 🦀 Rust-Enabled Chromium Engine

Darkelf Shadow CE uses a hybrid C++/Rust Chromium engine compiled natively for Apple Silicon.

Selected Rust components reduce exposure to memory-safety errors in the engine paths that use them.

| Component | Purpose |
|---|---|
| Rust PNG | PNG image processing and decoding |
| Skia Rust / C++ bridge | Graphics integration and native interoperability |
| Read Fonts | Parsing OpenType and TrueType font data |
| Skrifa | Glyph outlines, metrics and font processing |
| Font Types | Strongly typed binary font structures |
| Serde JSON Lenient | Structured JSON data parsing |
| Temporal RS / Temporal CAPI | Date, time, calendar and time-zone calculations |
| ICU Calendar / ICU Locale | Internationalization and locale processing |
| Adler2 / CRC32Fast | Non-cryptographic data checksums |
| Hashbrown | Efficient hash-table data structures |
| Bytemuck | Checked conversions between compatible binary data types |

### Chromium Rust Build Configuration

| Feature | Status |
|---|---|
| Native Rust compilation | Enabled |
| C++/Rust interoperability | Enabled |
| Rust PNG | Enabled |
| V8 Temporal support | Enabled |
| Adler2 | Enabled |
| Dedicated PDF Fontations | Disabled |

Engine build validation recorded 182 Rust library artifacts and 12,886 Rust-related symbol matches in the customized QtWebEngineCore binary.

These figures describe the underlying engine build rather than the separate Darkelf native filtering extension.

Symbol matches demonstrate compiled integration, not the number of unique Rust functions or proof that every component is exercised at runtime.

Rust does not eliminate all vulnerabilities or make the entire Chromium engine memory-safe.

## 🛡️ Darkelf Script Shield

Application-level network script filtering with three protection modes.

| Mode | Purpose |
|---|---|
| Standard | Maximum compatibility; Shield site rules are paused. |
| Enhanced | Selective script restrictions. |
| Strict | Aggressive network-level script restrictions. |

Website permissions include:

- Temporary session trust.
- Permanent website trust.
- External script blocking.
- Resetting to the global protection mode.

Script Shield operates separately from the global JavaScript toggle and the native network filtering engine.

Network-level filtering does not guarantee blocking of inline JavaScript.

Restrictive modes may affect website functionality and video playback.

## 🧠 Sentinel Privacy Protection

Darkelf Shadow CE integrates application-level privacy and content protection through its Sentinel filtering architecture.

Features include:

- Native Rust network filtering.
- Advertising and tracker filtering.
- Cosmetic filtering.
- Tracking-parameter removal.
- Declarative tracker-host restrictions.
- First-party and third-party request classification.
- Website compatibility policies.
- Subscription-based filtering.
- Locally compiled filtering rulesets.
- Cached filter subscriptions.
- Independent Script Shield controls.

### Filter Subscriptions

Darkelf Shadow CE supports externally maintained filtering subscriptions, including:

- EasyList.
- EasyPrivacy.
- Fanboy Annoyance List.
- Fanboy Social List.
- Adblock Plus Anti-Adblock Filters.
- AdGuard Tracking Protection.
- uBlock Origin Privacy Filters.
- uBlock Origin Unbreak Filters.
- uBlock Origin Badware Filters.

External filter subscriptions retain their respective copyrights and licensing terms.

Darkelf Shadow CE processes supported subscription rules through its own filtering implementation.

Not every filtering syntax or directive supported by other content blockers is implemented by Darkelf Shadow CE.

## 🎨 Interface & Personalization

- Live accent-color synchronization across supported interface components.
- Personalized settings pages and dialogs.
- Refined translucent menus.
- macOS-inspired interface components.
- Updated submenu positioning and indicators.
- Runtime Monitoring interface.
- Independent privacy and security controls.
- Native Apple Silicon application integration.

## 🔧 Architecture

| Component | Version / Technology |
|---|---|
| Application | 7.1.7 |
| Python | 3.14.8 |
| PySide6 | 6.12.1 |
| Shiboken6 | 6.12.1 |
| Qt application libraries | 6.12.1 |
| Custom engine build SDK | Qt 6.12.1 |
| Customized QtWebEngine | 6.140.0 |
| Chromium | 140.0.7339.264 |
| Native filtering extension | 0.1.0 |
| Rust edition | 2024 |
| PyO3 | 0.29.0 |
| Aho-Corasick | 1.1.5 |
| Nuitka | 4.1.3 |
| Native extension build system | Maturin / Cargo |
| Platform | macOS ARM64 |

The independently compiled, Rust-enabled Darkelf QtWebEngine framework replaces the standard bundled QtWebEngineCore framework during official macOS release packaging.

The native Rust filtering extension is compiled separately and included within the distributed application.

## 🔐 Privacy & Security

- Native Rust network filtering.
- Sentinel content and tracker filtering.
- Script Shield and independent JavaScript execution controls.
- Canvas fingerprinting protection.
- WebRTC disabled at the custom engine build level.
- Chromium renderer sandbox architecture.
- macOS Hardened Runtime.
- Native Rust memory-safety protections in selected components.
- Native WebAuthn/FIDO2 authentication.
- macOS Touch ID authentication.
- Local, device-bound passkeys.
- Dedicated macOS Keychain access group.
- Proprietary media codec support.
- Developer ID application signing.
- Apple notarization workflow.
- SHA-256 release verification.
- Automated Python and Rust source validation.

Darkelf Shadow CE does not provide a traditional password vault or cloud-based passkey synchronization.

Local passkeys may persist independently of browsing-data cleanup and are separate from Apple Passwords credentials.

No browser guarantees complete anonymity or protection against every vulnerability.

Fingerprinting tests are indicative and do not establish universal resistance.

## 🔑 Native WebAuthn / FIDO2

The customized Darkelf QtWebEngine framework includes native macOS WebAuthn integration.

Supported functionality includes:

- Touch ID authentication.
- WebAuthn/FIDO2 authentication.
- Local passkey registration.
- Local passkey authentication.
- macOS Keychain integration.
- Device-bound authentication credentials.

Native WebAuthn functionality depends on the customized engine, application signing, provisioning and applicable macOS entitlements.

The official macOS application includes the customized engine and associated application configuration.

## 🧪 Source Validation & Continuous Integration

Darkelf Shadow CE uses automated GitHub Actions workflows for source validation and native extension testing.

### Python Validation

- Ruff source linting.
- Python syntax compilation.
- Python package build validation.
- Bandit static security analysis.

### Rust Validation

- Cargo formatting validation.
- Cargo compilation checks.
- Cargo unit tests.
- Locked dependency builds.
- Native ARM64 wheel compilation.
- Native Python extension import validation.
- Native class availability verification.

### Static Security Scan

The corrected Python source passed local Bandit validation without introducing security suppressions.

Passing static analysis does not constitute an independent security audit or guarantee that the application contains no vulnerabilities.

## ✅ Release Validation

| Check | Result |
|---|---|
| Distributed engine architecture | Native ARM64 |
| Native filtering extension bundled | Verified |
| Native extension loaded into application process | Verified |
| Native network filtering initialization | Verified |
| Native network rule count during runtime testing | 559,968 |
| Cosmetic rule count during runtime testing | 115,025 |
| Sampled filtering consistency | Zero reported mismatches |
| Rust compilation and testing | Passed |
| Native wheel import validation | Passed |
| Python Ruff validation | Passed locally |
| Python syntax compilation | Passed locally |
| Bandit security scanning | Passed locally |

Official macOS release packaging includes application signing, nested framework validation, notarization, Gatekeeper assessment and checksum generation.

Release-specific signing and notarization results can be independently checked using the commands provided below.

These results reflect development validation and observed tests, not an independent security audit or guarantee against vulnerabilities.

## 📁 Source Repository Structure

```text
Darkelf-Shadow-CE/
├── .github/
│   └── workflows/
├── darkelf_native/
│   ├── Cargo.toml
│   ├── Cargo.lock
│   ├── pyproject.toml
│   └── src/
│       ├── engine.rs
│       ├── index.rs
│       ├── lib.rs
│       ├── matcher.rs
│       ├── parser.rs
│       └── rules.rs
├── shadow/
├── shadow-images/
├── main.py
├── pyproject.toml
├── requirements.txt
├── entitlements.plist
├── THIRD_PARTY_NOTICES.md
├── LICENSE
└── README.md
```

The `darkelf_native` directory contains the independently developed Rust network filtering extension.

Generated Cargo build artifacts, Python caches, local development environments and compiled release artifacts should not be committed to the source repository.

## 📦 Installation

### Official macOS Application

The official macOS ARM64 application is the recommended distribution for the complete Darkelf Shadow CE experience.

1. Download `Darkelf-Shadow-7.1.7.dmg` and its accompanying checksum from [GitHub Releases](https://github.com/Darkelf-Labs/Darkelf-Shadow-CE/releases).
2. Verify the download using the checksum command below.
3. Open the disk image.
4. Drag Darkelf Shadow into Applications.
5. Launch the application.

### Verify Download Integrity

```bash
shasum -a 256 -c Darkelf-Shadow-7.1.7.dmg.sha256
```

Use the checksum accompanying the exact DMG revision downloaded.

### Verify the Installed Application

```bash
APP="/Applications/Darkelf Shadow.app"

codesign --verify --deep --strict --verbose=2 "$APP"

xcrun stapler validate "$APP"

spctl --assess --type execute --verbose=4 "$APP"
```

### Verify the Native Filtering Extension

```bash
APP="/Applications/Darkelf Shadow.app"

find "$APP/Contents" -iname '*darkelf_native*'
```

The official native-enabled macOS distribution includes the compiled Darkelf native filtering extension.

To inspect the loaded native extension while Darkelf Shadow CE is running:

```bash
PID=$(pgrep -f '/Applications/Darkelf Shadow.app/Contents/MacOS/main' | head -n 1)

vmmap "$PID" | grep -i darkelf_native
```

A mapped native extension confirms that the compiled library is loaded into the application process.

Runtime initialization logs provide additional confirmation that native filtering has been initialized.

## 🛠️ Development Installation

Clone the repository:

```bash
git clone https://github.com/Darkelf-Labs/Darkelf-Shadow-CE.git

cd Darkelf-Shadow-CE
```

Create a Python development environment:

```bash
python3.14 -m venv .venv

source .venv/bin/activate

python -m pip install --upgrade pip

python -m pip install -r requirements.txt
```

### Build the Native Rust Extension

A Rust development toolchain is required when compiling the native extension from source.

Install the native extension build tools:

```bash
python -m pip install "maturin>=1.9,<2.0"
```

Build and install the native extension:

```bash
cd darkelf_native

cargo fmt --all -- --check

cargo check --locked

cargo test --locked

python -m maturin develop --release --locked

cd ..
```

Verify the native extension:

```bash
python -c "import darkelf_native; print(darkelf_native.__file__); print(darkelf_native.NativeFilterEngine)"
```

Launch Darkelf Shadow CE:

```bash
python main.py
```

### Native Filtering Configuration

Native filtering is enabled by default when the extension is available.

To explicitly enable native network filtering:

```bash
DARKELF_NATIVE_FILTERS=1 python main.py
```

To disable the full native network filtering engine:

```bash
DARKELF_NATIVE_FILTERS=0 python main.py
```

Disabling the full native engine may still permit native token-matching acceleration when the extension is installed.

### Development Distribution Limitations

A standard source installation using publicly distributed PySide6 packages does not automatically include the customized Darkelf QtWebEngine framework.

Features dependent on the custom engine, macOS signing, provisioning or application entitlements may differ from the official macOS distribution.

The official macOS DMG remains the recommended distribution for the complete browser configuration.

## 📄 Licensing

Darkelf Shadow CE is distributed under the GNU Lesser General Public License version 3.0 (LGPL-3.0).

Third-party components remain subject to their respective licenses.

These include:

- Qt.
- Qt WebEngine.
- Chromium.
- PySide6.
- Shiboken6.
- Python.
- PyO3.
- Aho-Corasick.
- Rust dependencies.
- FFmpeg.
- External filtering subscriptions.

See the repository's `LICENSE` and `THIRD_PARTY_NOTICES.md` files for additional information.

Consult the accompanying release licensing documents for applicable Qt source-code availability, third-party license texts and relinking information.

## 🌐 Official Website

[https://darkelfbrowser.com/](https://darkelfbrowser.com/)

## 🔗 Project Links

- [Darkelf Labs](https://github.com/Darkelf-Labs)
- [Darkelf Shadow CE](https://github.com/Darkelf-Labs/Darkelf-Shadow-CE)
- [GitHub Releases](https://github.com/Darkelf-Labs/Darkelf-Shadow-CE/releases)
- [GitHub Actions](https://github.com/Darkelf-Labs/Darkelf-Shadow-CE/actions)
- [Issue Tracker](https://github.com/Darkelf-Labs/Darkelf-Shadow-CE/issues)
- [Official Website](https://darkelfbrowser.com/)

---

**Developed by Darkelf Labs.**

Native Apple Silicon. Rust-accelerated filtering. Privacy-focused browsing.
