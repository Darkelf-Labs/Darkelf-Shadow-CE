# Darkelf Native 6.0.1

## Release integration

Darkelf Native 6.0.1 is the mandatory Rust backend
for Darkelf Shadow CE 7.3.0.

## Current architecture

- Mandatory native filtering and request evaluation.
- Native subscription catalog and refresh planning.
- Native cache metadata and download-cap management.
- Native network and cosmetic filtering.
- Native resource redirection and parameter removal.
- Native scriptlet generation and compatibility policies.
- Native browser services and security state.
- Native MiniAI Sentinel processing.
- Native Qt and C++ bridge integration.

These describe the current architecture, not an assertion
that every feature was introduced specifically in 6.0.1.

## Cross-platform packaging

The release workflow targets CPython 3.14 wheels for:

- macOS ARM64.
- Windows x64.
- Linux x64.
- Linux ARM64.

Native compilation, wheel installation, Rust validation
and configured smoke tests are required before automated
publication.

Full browser compatibility must be validated separately.

## Release requirements

- Matching Cargo.toml and Cargo.lock versions.
- Matching Python package metadata.
- Matching browser native dependency.
- Successful native regression tests.
- Verified release assets and checksums.

## Previous release notes

### Native 6.0.0 Revised
Based on 5.9.0 Revised. Combines subscription cache path, refresh decision and download cap into one native call. Retains Python URL parsing and SSRF preflight, independent engine ownership, request dispatch, and existing helper methods for compatibility. No new dependencies. The internal plan no longer calls the two Python helper methods; subclasses overriding them would need review. Python syntax and ZIP integrity checked; Rust compilation and browser tests pending. Run plan_metadata_smoke.py and all existing tests.
