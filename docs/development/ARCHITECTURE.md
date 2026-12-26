# Software Architecture

Darkelf Shadow CE is a desktop privacy-focused browser
using Python, Rust, Qt and Chromium technologies.

## Principal components

### Shadow application

The shadow/ package implements application-level browser
behavior, interface coordination and privacy policies.

### Native Rust engine

The darkelf-native/ component supplies native filtering
and supporting network-rule processing functionality.

Python communicates with the Rust extension through
its native Python integration interface.

### Native Qt bridge

The darkelf-qt/ component supplies native Qt integration
and browser interface functionality.

### Web rendering

Qt WebEngine provides Chromium-based web rendering.

Website content must be regarded as untrusted.

### Build infrastructure

The native-build/ directory and GitHub Actions
workflows support native compilation, validation
and cross-platform packaging.

## Principal trust boundaries

- External websites and browser processes.
- Python application and native extensions.
- Online filter-list sources and local processing.
- Development infrastructure and release publication.

## Security considerations

Native interfaces and externally supplied data require
appropriate validation.

Upstream Qt, Chromium and Rust dependencies remain
part of the project's security maintenance scope.

See [Security requirements](../security/SECURITY-REQUIREMENTS.md) and [Security assurance](../security/SECURITY-ASSURANCE.md).

## Native architecture in 7.5.11

Darkelf Native 6.0.4 consolidates interception eligibility,
filtering configuration, PQ lifecycle coordination,
MiniAI processing, browser platform policies and storage
diagnostics in Rust.

Python retains Qt integration, application orchestration
and operating-system interactions. C++ and Objective-C++
provide native Qt and macOS interface integration.

The native filtering extension is separate from the
custom Chromium engine.

## Native architecture in 7.5.12

Darkelf Native 6.0.5 adds a native keyboard shortcut registry
and shortcut recognition engine.

Python retains Qt event integration, focus restoration, event dispatch,
duplicate suppression and browser action execution.

The native Qt bridge and custom Chromium runtime remain separate
from the Rust shortcut implementation.

## Shadow 8.0.0

Darkelf Native 6.0.6 shares tab, navigation, shortcut and browser-service logic with the standalone Rust static library. The C++ test links to that library through a C ABI. The browser still enters through Python.

The Qt 1.0.1 package distributes a compiled bridge built from the C++ and Objective-C++ sources in `darkelf-native/cpp`. Python connects the controls to browser sessions and Qt events. See the [migration record](NATIVE-MIGRATION.md).

See the [build and validation process](../builds/BUILD-8.0.0.md) and [release notes](../releases/RELEASE-NOTES-8.0.0.md). Earlier validation records apply to their named versions.
