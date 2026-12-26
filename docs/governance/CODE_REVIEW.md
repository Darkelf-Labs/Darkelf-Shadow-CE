# Darkelf Shadow CE — Code Review Policy

## 1. Purpose

Darkelf Shadow CE uses code review to improve software
security, privacy, reliability, maintainability and
cross-platform compatibility.

## 2. Review infrastructure

The project uses the following review and validation tools:

- Gerrit Code Review 3.15.0
- GitHub Pull Requests
- GitHub Actions
- OpenSSF Scorecard
- CodeQL
- Bandit
- Ruff
- Rust Clippy and Cargo Audit
- Clang static analysis
- AddressSanitizer (ASan)
- UndefinedBehaviorSanitizer (UBSan)
- Applicable Rust fuzz testing

Gerrit operates as a locally hosted pre-submission review
system. It supports patch-set tracking, review comments,
change identifiers and review recommendations.

GitHub remains the central public source repository.

## 3. Review procedure

1. Create a development branch.
2. Implement focused and documented changes.
3. Add relevant regression tests.
4. Run applicable local validation.
5. Submit changes to Gerrit or a GitHub pull request.
6. Examine and address review findings.
7. Submit changes for GitHub CI validation.
8. Obtain independent human review where required.
9. Resolve blocking findings before normal acceptance.
10. Merge according to repository protection rules.

External contributors are not required to install Gerrit.
GitHub pull requests remain an accepted contribution method.

## 4. Review requirements

Reviewers should examine applicable changes for:

- Functional correctness and regression risks.
- Authentication and authorization weaknesses.
- Browser privacy and security regressions.
- Memory safety and unsafe native code.
- Python, Rust, C++ and Objective-C++ interoperability.
- Dependency and software supply-chain security.
- Cross-platform compatibility.
- Error handling and resource management.
- Test coverage and maintainability.
- Build integrity and release provenance.
- Licensing and documentation compliance.

## 5. Acceptance criteria

Changes are considered suitable for normal acceptance when:

- Applicable required CI checks have passed.
- Blocking security findings have been resolved.
- Relevant regression tests are included.
- Compatibility implications have been considered.
- Required review approvals have been obtained.
- Repository protection requirements are satisfied.

Administrative exceptions must be documented and must not
be represented as successful independent reviews.

## 6. Gerrit review recommendations

| Score | Meaning |
| --- | --- |
| +2 | Approved by an authorized human reviewer |
| +1 | Favorable review or advisory recommendation |
| 0 | No decision or insufficient evidence |
| -1 | Corrections required |
| -2 | Blocking objection |

AI-assisted recommendations are advisory and must not
be represented as independent human approval.

## 7. AI-assisted security review

AI-assisted review may support identification of:

- Potential security vulnerabilities.
- Logical defects and regressions.
- Missing tests.
- Dependency risks.
- Maintainability problems.
- CI configuration weaknesses.

AI-generated findings must be examined before acceptance.

Automated testing, static analysis and AI-assisted review
do not replace independent human review.

## 8. Independent human review

The project encourages review by someone other than the
author, particularly for security-sensitive changes.

Independent review must reflect an actual human assessment.
Self-review, automated analysis and AI-generated recommendations
must not be counted as independent human approval.

Where independent reviewers are unavailable, this limitation
must be accurately disclosed.

## 9. Review evidence and traceability

Review evidence may include:

- Gerrit change identifiers and patch-set records.
- GitHub pull request discussions.
- Genuine human review approvals.
- Automated test results.
- CI security analysis reports.
- Regression test results.

Public review summaries must accurately distinguish human
approval from automated and AI-assisted analysis.

## 10. Release integrity

Local review and successful pre-submission testing do not
authorize automatic publication.

Release validation, artifact verification, provenance,
package publication controls and branch protection remain
applicable.

## References

- [Gerrit Code Review](https://www.gerritcodereview.com/)
- [OpenSSF Scorecard](https://github.com/ossf/scorecard)
- [OpenSSF Best Practices](https://www.bestpractices.dev/)
- [Security Policy](../../SECURITY.md)
- [Contribution Guidelines](../../CONTRIBUTING.md)
- [Testing Policy](../development/TESTING.md)
- [Security Assurance](../security/SECURITY-ASSURANCE.md)
- [GitHub Pull Requests](https://github.com/Darkelf-Labs/Darkelf-Shadow-CE/pulls)
- [AI-assisted review example — PR #56](https://github.com/Darkelf-Labs/Darkelf-Shadow-CE/pull/56)
