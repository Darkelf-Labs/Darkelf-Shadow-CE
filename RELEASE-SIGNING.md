# Release Signing and Verification

## Existing integrity verification

Where SHA-256 checksum files are published, users
may compare the downloaded artifact against its
published checksum.

Checksums provide integrity information but do not,
by themselves, authenticate the release publisher.

## Proposed release authentication policy

Future public releases should provide cryptographic
signatures for individual artifacts or a signed
manifest covering all release assets.

Signing keys must be protected separately from
public software distribution infrastructure.

The public verification key, its fingerprint,
verification instructions and key rotation
procedures must be published.

Where supported, build provenance should associate
release artifacts with their source revision and
authorized build process.

## Implementation status

Cryptographic signing and provenance are planned
requirements and must be verified before being
represented as implemented.

This policy does not claim that historical
releases are already cryptographically signed.
