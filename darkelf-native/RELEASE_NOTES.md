# Darkelf Native 4.4.0

Companion backend release for Darkelf Shadow CE 7.1.11.

## Consolidated native migration

### Browser backend

- Native application configuration and browser services.
- Native browser state and tab state.
- Native navigation and address classification.
- Native bookmark and download state.
- Native homepage and icon generation.
- Native browser storage naming and utility functions.

### Qt integration

- Shared native Qt bridge loader.
- Qt runtime version diagnostics.
- Native C++ window configuration.
- Native C++ toolbar configuration.
- Python Qt integration and compatible UI fallback retained.

### Security and filtering

- Mandatory native Rust filtering.
- Native request policies and network gate.
- Native subscription cache operations.
- Native domain and site-boundary classification.
- Expanded MiniAI Sentinel state.
- Native anomaly and intrusion classification.
- Native domain risk aggregation.
- Native security event history.

### Cryptographic session state

- Native request fingerprint processing.
- Native chain hashing.
- Native per-tab session state.
- Native lifecycle and watchdog state.

These features do not implement post-quantum TLS.

### Inspector

- Native bounded Inspector history.
- Native command history.
- Native log formatting and chain processing.
- Native network and Sentinel statistics aggregation.

## Compatibility

- Browser: Darkelf Shadow CE 7.1.11.
- Native package: 4.4.0.
- Official release ABI: CPython 3.14.
- Official release architecture: macOS ARM64.
- Custom Qt runtime: 6.12.1.

## Validation

Release validation includes Rust formatting, Clippy, Cargo tests,
native wheel smoke tests, Python linting and security checks.

The final DMG and any distribution containing C++ bridge libraries
require independent runtime and packaging verification.

No new performance benchmark is claimed.
