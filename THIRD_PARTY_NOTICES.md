# Darkelf Shadow CE — Third-Party Notices

**Release:** 7.1.11

Darkelf Shadow CE is licensed under LGPL-3.0-only. Third-party components retain their own copyrights, licenses and attribution requirements.

## Qt, Qt WebEngine and Python bindings

- Qt, PySide6 and Shiboken6: 6.12.1
- Custom Qt WebEngine: 6.140.0
- Chromium: 140.0.7339.264

Copyright © The Qt Company Ltd. and contributors; Chromium Authors and contributors. Qt and Qt for Python are used under applicable open-source terms, including LGPL-3.0 where applicable. Chromium includes BSD-licensed and other third-party components.

- https://doc.qt.io/qt-6/licensing.html
- https://doc.qt.io/qt-6/licenses-used-in-qt.html
- https://code.qt.io/cgit/qt/qtwebengine.git/
- https://code.qt.io/cgit/pyside/pyside-setup.git/
- https://chromium.googlesource.com/chromium/src/

## Python

CPython 3.14 (release build environment reported 3.14.10). Copyright © Python Software Foundation and contributors. Python Software Foundation License and applicable historical terms: https://docs.python.org/3/license.html

## Native Rust filtering engine

Darkelf Native 4.4.0 (`darkelf_native` module), Rust edition 2024, provides mandatory native downloading, compilation, network and cosmetic filtering and unified request evaluation. The original extension is LGPL-3.0-only. Third-party crates retain their own licenses. PyO3 is MIT OR Apache-2.0; Aho-Corasick is MIT OR Unlicense. See https://pyo3.rs/ and https://github.com/BurntSushi/aho-corasick.

### Rust dependency inventory

The following inventory was generated from the earlier 1.2.0 Cargo.lock and requires verification against the current 4.4.0 release lockfile. It includes platform-specific, transitive and build dependencies; not all are linked into the distributed wheel. The authoritative repository files are `darkelf-native/Cargo.lock` and `darkelf-native/Cargo.toml`. Verify against the actual release lockfile and preserve upstream license and NOTICE texts for distributed components.

| Component | Version |
| --- | --- |
| aho-corasick | 1.1.5 |
| atomic-waker | 1.1.2 |
| base64 | 0.22.1 |
| base64 | 0.23.1 |
| bit-set | 0.8.0 |
| bit-vec | 0.8.0 |
| bitflags | 2.13.2 |
| block-buffer | 0.10.4 |
| bumpalo | 3.20.4 |
| bytes | 1.12.2 |
| cc | 1.13.0 |
| cfg-if | 1.0.5 |
| cfg_aliases | 0.2.2 |
| chacha20 | 0.10.2 |
| cpufeatures | 0.2.17 |
| cpufeatures | 0.3.2 |
| crypto-common | 0.1.7 |
| digest | 0.10.7 |
| displaydoc | 0.2.7 |
| fancy-regex | 0.16.2 |
| find-msvc-tools | 0.1.17 |
| form_urlencoded | 1.2.3 |
| futures-channel | 0.3.34 |
| futures-core | 0.3.34 |
| futures-io | 0.3.34 |
| futures-sink | 0.3.34 |
| futures-task | 0.3.34 |
| futures-util | 0.3.34 |
| generic-array | 0.14.7 |
| getrandom | 0.2.17 |
| getrandom | 0.4.4 |
| heck | 0.5.0 |
| hmac | 0.12.1 |
| http | 1.6.0 |
| http-body | 1.1.0 |
| http-body-util | 0.1.5 |
| httparse | 1.10.1 |
| hyper | 1.13.1 |
| hyper-rustls | 0.27.10 |
| hyper-util | 0.1.22 |
| icu_collections | 2.4.0 |
| icu_locale_core | 2.4.0 |
| icu_normalizer | 2.4.0 |
| icu_normalizer_data | 2.4.0 |
| icu_properties | 2.4.0 |
| icu_properties_data | 2.4.0 |
| icu_provider | 2.4.0 |
| idna | 1.1.0 |
| idna_adapter | 1.2.2 |
| ipnet | 2.12.3 |
| itoa | 1.0.19 |
| js-sys | 0.3.107 |
| keccak | 0.1.6 |
| libc | 0.2.191 |
| litemap | 0.8.3 |
| log | 0.4.35 |
| lru-slab | 0.1.3 |
| memchr | 2.8.4 |
| mio | 1.2.5 |
| once_cell | 1.21.4 |
| percent-encoding | 2.3.2 |
| pin-project-lite | 0.2.19 |
| portable-atomic | 1.15.0 |
| potential_utf | 0.1.6 |
| proc-macro2 | 1.0.107 |
| pyo3 | 0.29.3 |
| pyo3-build-config | 0.29.3 |
| pyo3-ffi | 0.29.3 |
| pyo3-macros | 0.29.3 |
| pyo3-macros-backend | 0.29.3 |
| quinn | 0.11.12 |
| quinn-proto | 0.11.19 |
| quinn-udp | 0.5.16 |
| quote | 1.0.47 |
| r-efi | 7.2.0 |
| rand | 0.10.5 |
| rand_core | 0.10.1 |
| rand_pcg | 0.10.3 |
| regex | 1.13.2 |
| regex-automata | 0.4.19 |
| regex-syntax | 0.8.12 |
| reqwest | 0.12.28 |
| ring | 0.17.14 |
| rustc-hash | 2.1.4 |
| rustls | 0.23.48 |
| rustls-pki-types | 1.16.0 |
| rustls-webpki | 0.103.17 |
| rustversion | 1.0.23 |
| ryu | 1.0.23 |
| serde | 1.0.230 |
| serde_core | 1.0.230 |
| serde_derive | 1.0.230 |
| serde_json | 1.0.157 |
| serde_urlencoded | 0.7.1 |
| sha2 | 0.10.9 |
| sha3 | 0.10.9 |
| shlex | 2.0.1 |
| slab | 0.4.12 |
| smallvec | 1.16.6 |
| socket2 | 0.6.5 |
| stable_deref_trait | 1.2.1 |
| subtle | 2.6.1 |
| syn | 2.0.119 |
| syn | 3.0.10 |
| sync_wrapper | 1.0.3 |
| synstructure | 0.14.0 |
| target-lexicon | 0.13.6 |
| thiserror | 2.0.21 |
| thiserror-impl | 2.0.21 |
| tinystr | 0.8.5 |
| tinyvec | 1.13.3 |
| tokio | 1.54.1 |
| tokio-rustls | 0.26.6 |
| tower | 0.5.3 |
| tower-http | 0.6.11 |
| tower-layer | 0.3.3 |
| tower-service | 0.3.3 |
| tracing | 0.1.44 |
| tracing-core | 0.1.36 |
| try-lock | 0.2.5 |
| typenum | 1.20.1 |
| unicode-ident | 1.0.27 |
| untrusted | 0.9.0 |
| url | 2.5.9 |
| utf8_iter | 1.1.0 |
| utf_types | 1.0.0 |
| version_check | 0.9.5 |
| want | 0.3.2 |
| wasi | 0.11.1+wasi-snapshot-preview1 |
| wasm-bindgen | 0.2.130 |
| wasm-bindgen-futures | 0.4.80 |
| wasm-bindgen-macro | 0.2.130 |
| wasm-bindgen-macro-support | 0.2.130 |
| wasm-bindgen-shared | 0.2.130 |
| web-sys | 0.3.107 |
| web-time | 1.1.0 |
| webpki-roots | 1.0.12 |
| windows-link | 0.2.1 |
| windows-sys | 0.52.0 |
| windows-sys | 0.61.2 |
| windows-targets | 0.52.6 |
| windows_aarch64_gnullvm | 0.52.6 |
| windows_aarch64_msvc | 0.52.6 |
| windows_i686_gnu | 0.52.6 |
| windows_i686_gnullvm | 0.52.6 |
| windows_i686_msvc | 0.52.6 |
| windows_x86_64_gnu | 0.52.6 |
| windows_x86_64_gnullvm | 0.52.6 |
| windows_x86_64_msvc | 0.52.6 |
| writeable | 0.6.4 |
| yoke | 0.8.4 |
| yoke-derive | 0.8.4 |
| zerofrom | 0.1.8 |
| zerofrom-derive | 0.1.8 |
| zeroize | 1.9.2 |
| zerotrie | 0.2.5 |
| zerovec | 0.11.9 |
| zerovec-derive | 0.11.7 |
| zmij | 1.0.23 |

## FFmpeg and H.264 / AVC

The custom Qt WebEngine includes FFmpeg components and proprietary codec support including H.264. FFmpeg is generally LGPL-2.1-or-later, with other terms depending on actual configuration. Copyright © FFmpeg developers and contributors. See https://ffmpeg.org/legal.html. H.264 may be subject to separate patent rights; open-source licenses do not grant additional patent rights beyond their terms.

## External filter subscriptions

EasyList, EasyPrivacy, Fanboy Annoyance and Social lists, Adblock Plus Anti-Adblock Filters, AdGuard Tracking Protection, and uBlock Origin Privacy, Unbreak and Badware filters retain their respective copyrights and licenses. Compilation and caching do not transfer ownership.

- https://github.com/easylist/easylist
- https://adblockplus.org/
- https://github.com/AdguardTeam/AdguardFilters
- https://github.com/uBlockOrigin/uAssets

## Development and build tools

Rust, Cargo, Maturin, Nuitka, Ruff, Bandit and Python packaging tools retain their respective licenses. Any distributed runtime or generated support code remains subject to applicable terms.

## Source, relinking and notices

See [QT_SOURCE.md](QT_SOURCE.md), the applicable relinking documentation and [LICENSE](LICENSE). Preserve all required copyright notices, license texts, NOTICE files, modification notices, corresponding source and relinking materials. This overview and dependency inventory do not replace the full license texts or establish compliance for the final DMG. Verify the actual shipped components and corresponding modified engine sources before distribution.

Copyright © Darkelf Labs / Darkelf Shadow CE contributors. Third-party rights remain with their respective owners.

- https://darkelfbrowser.com/
- https://github.com/Darkelf-Labs/Darkelf-Shadow-CE


## Native C++ Qt bridges

Darkelf Shadow CE 7.1.11 includes original C++ Qt integration
sources for window and toolbar configuration.

Qt libraries and other third-party components retain their
respective licenses.

The final distributed dependency inventory and applicable
license texts must be verified against the actual release
artifacts and current Cargo.lock.
