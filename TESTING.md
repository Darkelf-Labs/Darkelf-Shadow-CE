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

See CONTRIBUTING.md for contribution requirements.
