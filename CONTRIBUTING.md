# Contributing to Darkelf Shadow CE

Darkelf Shadow CE welcomes contributions to browser
security, privacy, performance, documentation and
cross-platform compatibility.

## Contribution process

1. Fork the repository or create a development branch.
2. Make focused changes with descriptive commit messages.
3. Add or update relevant regression tests.
4. Submit a pull request explaining the changes.
5. Resolve review comments and required CI failures.

## Coding standards

- Python: follow PEP 8 and existing Ruff configuration.
- Rust: follow rustfmt and Clippy recommendations.
- C++ and Objective-C++: follow existing source conventions.
- JavaScript: follow existing project conventions.
- Preserve compatibility with supported platforms.

## Security requirements

- Do not introduce hardcoded credentials or secrets.
- Preserve browser privacy and security protections.
- Pin GitHub Actions to full commit hashes.
- Use hash-pinned external Python CI dependencies.
- Maintain applicable Rust dependency lockfiles.
- Avoid unnecessary dependencies and unsafe code.
- Report security vulnerabilities privately according
  to SECURITY.md.

## Testing requirements

Contributions must pass applicable automated checks,
including:

- Python linting and security validation.
- Native Rust compilation and testing.
- CodeQL and Bandit static analysis.
- Clang, ASan and UBSan native security testing.
- Repository integrity validation.
- Cross-platform build validation.
- Applicable Rust fuzz testing.

## Code review

Darkelf Shadow CE uses Gerrit Code Review as a locally
hosted pre-submission review system alongside GitHub
Pull Requests and GitHub Actions.

Contributors may submit changes directly through GitHub
without installing Gerrit.

Review procedures, security requirements, acceptance
criteria and review recommendations are documented in
the [Code Review Policy](docs/governance/CODE_REVIEW.md).

AI-assisted reviews are advisory and do not constitute
independent human approval.

## Pull request acceptance

Pull requests must satisfy repository branch protection
rules and required status checks before merging.

Contributors should document security-sensitive changes,
compatibility implications and relevant test results.

## Licensing

Contributions must be compatible with the repository's
published license and respect third-party licenses.

## References

- [Security policy](SECURITY.md)
- [License](LICENSE)
- [GitHub Actions](https://github.com/Darkelf-Labs/Darkelf-Shadow-CE/actions)

## Testing and contribution sign-off

Major new functionality must include applicable
automated tests. Bug fixes should include regression
tests wherever practical.

See [Testing Policy](docs/development/TESTING.md).

Future non-trivial code contributions must include
a Developer Certificate of Origin sign-off:

    git commit -s

Review [DCO](docs/governance/DCO.md) before signing off.

Additional project policies:

- [Governance](docs/governance/GOVERNANCE.md)
- [Code of Conduct](CODE_OF_CONDUCT.md)
- [Maintainers](docs/governance/MAINTAINERS.md)
- [Development Setup](docs/development/DEVELOPMENT.md)
- [Roadmap](docs/governance/ROADMAP.md)
- [Architecture](docs/development/ARCHITECTURE.md)
- [Security Requirements](docs/security/SECURITY-REQUIREMENTS.md)
- [Security Assurance](docs/security/SECURITY-ASSURANCE.md)
- [Release Signing](docs/security/RELEASE-SIGNING.md)
- [Support](SUPPORT.md)
