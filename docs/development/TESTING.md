# Testing Policy

All major new functionality must include appropriate
automated tests.

Bug fixes should include regression tests whenever
the affected behavior can reasonably be reproduced.

Contributions must not remove required tests solely
to obtain successful CI results.

## Existing validation

- Python linting and security analysis.
- Native Rust build and test validation.
- Cross-platform wheel validation.
- Native Clang analysis.
- ASan and UBSan instrumented smoke testing.
- Repository integrity validation.
- CodeQL static analysis.
- Rust fuzzing integration.

## Code coverage

The project aims to measure statement coverage
using suitable open-source coverage tools.

An 80 percent statement-coverage objective
requires measured evidence.

No specific achieved coverage percentage is
claimed without a corresponding report.

## Merge policy

Required automated checks should complete
successfully before ordinary pull request merges.

Failures must be investigated rather than hidden
or represented as successful tests.

See [CONTRIBUTING.md](../../CONTRIBUTING.md) for contribution requirements.

## Native 6.0.4 regression coverage

The regression suite includes interceptor evaluation-order
tests, PQ lifecycle parity tests and historical fixture
integrity verification.

Run native smoke tests under normal and optimized Python.
Required CI checks remain mandatory.

## Native 6.0.5 regression coverage

Validate native shortcut recognition, modifier matching,
duplicate dispatch prevention and Qt focus restoration.

Manually test shortcuts at startup, on ordinary webpages, on YouTube,
after tab switching and after minimizing and restoring the browser.

Verify Inspector layout, Help, shortcut testing and accent synchronization.
Retain all existing native filtering and security regression tests.

## Shadow 8.0.0

Run the [standalone ABI checks](../../darkelf-native/README.md) separately from the Python tests. From the repository root, use `PYTHONPATH="$PWD" python native-build/smoke-native.py` with a compatible bridge. On macOS, use a graphical session for the AppKit menu test.

Installed-wheel testing also requires the separate installed, WebEngine runtime and browser runtime smoke scripts. Run those outside the source tree to exercise the installed packages.

See the [build and validation process](../builds/BUILD-8.0.0.md) and [release notes](../releases/RELEASE-NOTES-8.0.0.md). Earlier validation records apply to their named versions.
