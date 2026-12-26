# Security Assurance Case

## Threat model

Potential threats include:

- Malicious websites and scripts.
- Tracking and fingerprinting techniques.
- Malformed filter lists and external data.
- Native interface errors and memory safety defects.
- Compromised dependencies and build tools.
- Unauthorized repository or release modifications.

## Trust boundaries

The main boundaries are external web content,
browser rendering processes, native extensions,
filter-list sources and release infrastructure.

## Existing security controls

Project security validation includes:

- GitHub CodeQL.
- Bandit Python security analysis.
- Clang static security analysis.
- AddressSanitizer and UndefinedBehaviorSanitizer.
- Native instrumented smoke tests.
- ClusterFuzzLite and Rust fuzzing integration.
- Dependabot and dependency auditing.
- Hash-pinned CI dependencies.
- Repository branch protection.
- OpenSSF Scorecard assessments.

## Evidence

Security and validation workflows are maintained at:

https://github.com/Darkelf-Labs/Darkelf-Shadow-CE/actions

https://github.com/Darkelf-Labs/Darkelf-Shadow-CE/tree/main/.github/workflows

## Remaining assurance work

Security requirements must be mapped to specific
tests and implementation evidence.

Coverage measurements, release authentication,
reproducibility and threat-specific validation
require additional verification.

This assurance case does not constitute an
independent security certification or guarantee
that the software contains no vulnerabilities.

## Release 7.5.11 validation

Native 6.0.4 expands security policy coordination in Rust.
Regression coverage includes behavioral parity, request
evaluation order and PQ lifecycle verification.

Local macOS DMG signing, notarization and integrity checks
passed. These checks do not constitute independent security
certification or establish absence of vulnerabilities.

## Release 7.5.12 validation

Darkelf Native 6.0.5 adds keyboard shortcut recognition in Rust.
The visible MiniAI HTTP Blocks statistic is removed without removing
the underlying request security policies.

Existing CodeQL, Bandit, Rust auditing, sanitizer and native regression
requirements remain applicable. Local build output reported 45 passing
Rust tests. Final release CI and distribution verification remain required.

No independent security certification is claimed.

## Shadow 8.0.0

See the [build and validation process](../builds/BUILD-8.0.0.md) and [release notes](../releases/RELEASE-NOTES-8.0.0.md). Earlier validation records apply to their named versions.
