# Darkelf Native 6.0.6

Darkelf Native is the Rust extension used by [Darkelf Shadow CE 8.0.0](https://github.com/Darkelf-Labs/Darkelf-Shadow-CE/releases/tag/v8.0.0). It handles content filtering, request policy, URL classification, keyboard shortcut matching and browser operations such as tab selection and bookmark checks.

## What changed in 6.0.6

The Python extension and a separate Rust static library now share code for four groups of operations.

| Area | Shared behavior |
| --- | --- |
| Navigation | Resolve address bar input into a URL or search query |
| Tabs | Choose the next tab when cycling through or closing tabs |
| Browser services | Calculate download progress and check for duplicate bookmarks |
| Keyboard shortcuts | Match keys, modifiers and address bar focus to browser actions |

The static library exposes these functions through a C ABI so C++ callers can use them without starting Python. The [C++ smoke test](https://github.com/Darkelf-Labs/Darkelf-Shadow-CE/blob/v8.0.0/native-build/smoke-rust-abi.cpp) exercises that interface. The full Shadow 8.0.0 application still uses Python.

## How the browser uses Rust

Rust downloads and compiles filter subscriptions, matches network and cosmetic rules, evaluates requests and manages the merged filter cache. It also provides Script Shield policy, MiniAI URL matching, Sentinel counters and SVG icon geometry.

Python accesses the Rust extension through `darkelf_native`. The shortcut API exposes `NativeShortcutEngine` and `shortcut_registry`. Rust identifies the action, and Python dispatches it through Qt.

The C++ Qt bridge builds and styles browser controls, including the toolbar, Settings and Inspector. Python coordinates sessions, settings persistence and Qt callbacks. QtWebEngine runs Chromium and executes page JavaScript.

## Install

The 6.0.6 release provides CPython 3.14 wheels for macOS ARM64, Windows x64, Linux x86-64 and Linux ARM64. For the complete browser, install Shadow in a Python 3.14 virtual environment.

```bash
python -m pip install darkelf-shadow==8.0.0
python -m pip check
```

Shadow pins `darkelf-native==6.0.6` and `darkelf-qt==1.0.1`. To install and verify just the Rust extension, run the following commands in a separate Python 3.14 environment.

```bash
python -m pip install darkelf-native==6.0.6
python -c 'from darkelf_native import NativeShortcutEngine, shortcut_registry; from importlib.metadata import version; print(version("darkelf-native"))'
```

## Build and test on macOS ARM64

From the repository's `darkelf-native` directory, activate a CPython 3.14 virtual environment with Maturin installed. The checks also use Rust, rustfmt, Clippy and cargo-audit. Keep the checked-in Cargo.lock.

```bash
cargo fmt --all -- --check
cargo check --locked
cargo clippy --locked --all-targets -- -D warnings
cargo test --locked
cargo audit
maturin develop --release --locked
python smoke_test.py
python -O smoke_test.py
maturin build --release --locked --target aarch64-apple-darwin --interpreter python --out target/wheels
```

To exercise the standalone C ABI from the same directory, use the Xcode Command Line Tools and the default Cargo target directory.

```bash
cargo test --locked --manifest-path abi/Cargo.toml
cargo build --release --locked --manifest-path abi/Cargo.toml
clang++ -std=c++17 ../native-build/smoke-rust-abi.cpp abi/target/release/libdarkelf_abi.a -framework Security -framework CoreFoundation -o abi/target/release/smoke-rust-abi
./abi/target/release/smoke-rust-abi
```

## Release and license

The [8.0.0 release](https://github.com/Darkelf-Labs/Darkelf-Shadow-CE/releases/tag/v8.0.0) includes the four Rust wheels and signed build provenance. The [publication workflow](https://github.com/Darkelf-Labs/Darkelf-Shadow-CE/actions/runs/51965227303) published all three Python packages.

Darkelf Native is licensed under [LGPL-3.0-only](https://github.com/Darkelf-Labs/Darkelf-Shadow-CE/blob/v8.0.0/LICENSE). Dependencies retain their own licenses. See the [third-party notices](https://github.com/Darkelf-Labs/Darkelf-Shadow-CE/blob/v8.0.0/THIRD_PARTY_NOTICES.md).
