# Darkelf Shadow CE — Third-Party Notices

**Release:** 7.1.7

Darkelf Shadow CE incorporates, uses, and distributes open-source software developed by third parties.

Darkelf Shadow CE itself is licensed under the **GNU Lesser General Public License version 3.0 (LGPL-3.0)**. Third-party components retain their respective copyrights and licenses.

## Qt / Qt WebEngine

Darkelf Shadow CE is built using the Qt framework, including a customized Qt WebEngine browser engine.

- Qt: 6.12.1
- Qt WebEngine: 6.140.0
- Chromium: 140.0.7339.264

Qt is developed by The Qt Company Ltd. and contributors and is available under multiple licensing options.

Darkelf Shadow CE uses Qt under the applicable open-source licensing terms, including the GNU Lesser General Public License version 3 (LGPL-3.0), where applicable.

Qt WebEngine incorporates technology from the Chromium project and numerous additional third-party open-source projects.

Project information:

- Qt: https://www.qt.io/
- Qt licensing: https://doc.qt.io/qt-6/licensing.html
- Qt third-party licenses: https://doc.qt.io/qt-6/licenses-used-in-qt.html
- Qt WebEngine: https://doc.qt.io/qt-6/qtwebengine-index.html
- Qt WebEngine source: https://code.qt.io/cgit/qt/qtwebengine.git/

Copyright © The Qt Company Ltd. and other contributors.

## PySide6 / Shiboken6

Darkelf Shadow CE uses PySide6 and Shiboken6 to provide Python bindings for the Qt framework.

- PySide6: 6.12.1
- Shiboken6: 6.12.1

These components are distributed under their applicable Qt for Python licensing terms, including LGPL-3.0 where applicable.

Project information:

- Qt for Python: https://doc.qt.io/qtforpython-6/
- Source: https://code.qt.io/cgit/pyside/pyside-setup.git/

Copyright © The Qt Company Ltd. and contributors.

## Chromium

Qt WebEngine incorporates source code from the Chromium project.

Chromium is an open-source browser project and includes components distributed under the BSD 3-Clause license and numerous other open-source licenses.

Darkelf Shadow CE uses Chromium through its customized Qt WebEngine implementation.

Project information:

- Chromium: https://www.chromium.org/
- Chromium source: https://chromium.googlesource.com/chromium/src/

Copyright © The Chromium Authors and other contributors.

Individual Chromium third-party components retain their respective copyrights and license terms.

## Python

Darkelf Shadow CE uses Python as its application runtime.

- Python: 3.14.8

Python is distributed under the Python Software Foundation License and other applicable historical licensing terms.

Project information:

- Python: https://www.python.org/
- Python licensing: https://docs.python.org/3/license.html
- CPython source: https://github.com/python/cpython

Copyright © Python Software Foundation and other contributors.

## Native Rust Filtering Engine

Darkelf Shadow CE includes a native network filtering and token-matching extension developed by Darkelf Labs.

- Module: darkelf_native
- Module version: 0.1.0
- Rust edition: 2024

The native extension provides accelerated network-rule processing, candidate selection, token matching, and network-filter evaluation.

The original Darkelf native extension source is distributed under the Darkelf Shadow CE project license.

Third-party Rust dependencies retain their respective licenses.

### PyO3

- Version: 0.29.0
- License: MIT OR Apache-2.0

PyO3 provides interoperability between Rust and Python, enabling Darkelf Shadow CE to integrate its native filtering extension with the Python application.

Project information:

- https://pyo3.rs/
- https://github.com/PyO3/pyo3

Copyright © PyO3 contributors.

### Aho-Corasick

- Version: 1.1.5
- License: MIT OR Unlicense

Aho-Corasick provides efficient multi-pattern string matching used by the Darkelf native filtering engine.

Project information:

- https://github.com/BurntSushi/aho-corasick
- https://crates.io/crates/aho-corasick

Copyright and attribution notices are retained as specified by the upstream project.

### Rust Dependency Inventory

The following dependency versions are recorded in the Darkelf native extension's Cargo.lock file.

| Component | Version |
|-----------|---------|
| aho-corasick | 1.1.5 |
| heck | 0.5.0 |
| libc | 0.2.191 |
| memchr | 2.8.4 |
| once_cell | 1.21.4 |
| portable-atomic | 1.15.0 |
| proc-macro2 | 1.0.107 |
| pyo3 | 0.29.0 |
| pyo3-build-config | 0.29.0 |
| pyo3-ffi | 0.29.0 |
| pyo3-macros | 0.29.0 |
| pyo3-macros-backend | 0.29.0 |
| quote | 1.0.47 |
| syn | 2.0.119 |
| target-lexicon | 0.13.6 |
| unicode-ident | 1.0.27 |

This inventory includes runtime, transitive, procedural macro, and build-time dependencies. Not every listed dependency is necessarily incorporated into the distributed native binary.

The applicable copyright notices and license texts for each dependency are provided by its upstream source distribution.

The authoritative dependency versions are maintained in:

    darkelf_native/Cargo.lock

The dependency configuration is maintained in:

    darkelf_native/Cargo.toml

Rust project information:

- https://www.rust-lang.org/
- https://crates.io/

## FFmpeg

Darkelf Shadow CE includes FFmpeg components through the Qt WebEngine / Chromium browser engine.

Most FFmpeg components are licensed under the GNU Lesser General Public License version 2.1 or later (LGPL-2.1-or-later). FFmpeg also contains components under other applicable licenses.

Darkelf Shadow CE's custom Qt WebEngine build enables Chromium proprietary codec support, including H.264 media support.

The applicable FFmpeg licensing terms depend on the components and configuration used in the distributed build.

Project information:

- FFmpeg: https://ffmpeg.org/
- FFmpeg licensing: https://ffmpeg.org/legal.html

Copyright © FFmpeg developers and contributors.

## H.264 / AVC

Darkelf Shadow CE's Qt WebEngine configuration includes support for H.264/AVC media playback.

H.264/AVC is a standardized media format that may be covered by patents or other intellectual-property rights in some jurisdictions.

Inclusion of H.264 functionality does not grant users or distributors any patent license beyond rights that may otherwise apply.

H.264 patent licensing is separate from the open-source licenses governing Darkelf Shadow CE, Qt, Chromium, and FFmpeg.

## External Filter Subscriptions

Darkelf Shadow CE supports externally maintained advertising, privacy, tracking-protection, and website-compatibility filter subscriptions.

These include:

- EasyList
- EasyPrivacy
- Fanboy Annoyance List
- Fanboy Social List
- Adblock Plus Anti-Adblock Filters
- AdGuard Tracking Protection
- uBlock Origin Privacy Filters
- uBlock Origin Unbreak Filters
- uBlock Origin Badware Filters

Project information:

- EasyList: https://easylist.to/
- EasyList source: https://github.com/easylist/easylist
- Adblock Plus: https://adblockplus.org/
- AdGuard Filters: https://github.com/AdguardTeam/AdguardFilters
- uBlock Origin filter assets: https://github.com/uBlockOrigin/uAssets

Darkelf Shadow CE retrieves and processes configured filter subscriptions to generate its local filtering ruleset.

The Darkelf filtering implementation is separate from the externally maintained subscription content.

All external filter subscriptions retain their respective copyrights, attribution requirements, and licensing terms.

Compilation, caching, or processing of external filter subscriptions does not transfer ownership of their original content to Darkelf Labs.

## Development and Build Tools

Darkelf Shadow CE uses third-party development and build tools, including:

- Rust and Cargo
- Maturin
- Nuitka
- Ruff
- Bandit
- Python packaging tools

These tools are used for compilation, packaging, source validation, security scanning, and release preparation.

Project information:

- Rust: https://www.rust-lang.org/
- Cargo: https://doc.rust-lang.org/cargo/
- Maturin: https://github.com/PyO3/maturin
- Nuitka: https://nuitka.net/
- Ruff: https://github.com/astral-sh/ruff
- Bandit: https://github.com/PyCQA/bandit

Build tools retain their respective copyrights and licenses.

Where runtime components or generated support code are incorporated into a distributed application, their applicable licensing terms and notice requirements remain in effect.

## Other Third-Party Components

Qt WebEngine, Chromium, Python, and the native Rust extension incorporate or depend upon additional third-party software under various open-source licenses, including:

- MIT
- BSD
- Apache-2.0
- ISC
- Unlicense
- Python Software Foundation License
- Unicode licenses
- GNU Lesser General Public License

The copyright notices and license texts accompanying those components remain applicable.

Authoritative Qt third-party licensing information:

https://doc.qt.io/qt-6/licenses-used-in-qt.html

Additional licensing information associated with Chromium and its bundled third-party components is included with the corresponding Chromium and Qt WebEngine source distributions.

## Source Code and Relinking

Darkelf Labs provides the original Darkelf Shadow CE source code through its public source repository.

Source repository:

https://github.com/Darkelf-Labs/Darkelf-Shadow-CE

Applicable source-code availability, modification, redistribution, and relinking rights for third-party LGPL components are governed by their respective license terms.

Corresponding source code, build modifications, license texts, and relinking information must be made available as required by the applicable licenses for each distributed build.

## Third-Party License Preservation

The Darkelf Shadow CE project license does not replace, modify, or supersede the licenses applicable to third-party software.

Where required by the applicable licenses, distributed releases must include or accompany the relevant:

- Copyright notices
- License texts
- Attribution notices
- Required NOTICE files
- Corresponding source-code information
- Modification notices
- Relinking information

This document provides a third-party component overview and does not replace the complete license texts required by individual components.

## Darkelf Shadow CE License

Darkelf Shadow CE's original source code is distributed under the:

**GNU Lesser General Public License version 3.0 (LGPL-3.0)**

Copyright © Darkelf Labs / Darkelf Shadow CE contributors.

All third-party copyrights, trademarks, and licensing rights remain with their respective owners.

## Official Project

- Website: https://darkelfbrowser.com/
- GitHub: https://github.com/Darkelf-Labs/Darkelf-Shadow-CE
