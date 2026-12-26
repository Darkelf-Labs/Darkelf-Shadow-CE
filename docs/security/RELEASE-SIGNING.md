# Release Signing and Verification

## Cryptographic release authentication

Darkelf Shadow CE v7.5.8 provides an Ed25519 OpenPGP
detached signature over a SHA-256 checksum manifest
covering all seven published GitHub release assets.

## Public signing key

The public verification key is available at:

https://github.com/Darkelf-Labs/Darkelf-Shadow-CE/blob/main/security/darkelf-release-signing.asc

Full fingerprint:

8DBB E299 1CFA 716A 7FE7 2CD7 DB31 C9DD CDB4 3D05

Algorithm: Ed25519 (OpenPGP)

Key expiration: 2028-12-21

## Verification instructions

Download the desired release artifacts, SHA256SUMS,
and SHA256SUMS.asc from:

https://github.com/Darkelf-Labs/Darkelf-Shadow-CE/releases/tag/v7.5.8

Download the public key:

    curl -fLO https://raw.githubusercontent.com/Darkelf-Labs/Darkelf-Shadow-CE/main/security/darkelf-release-signing.asc

Inspect the key fingerprint:

    gpg --show-keys --with-fingerprint darkelf-release-signing.asc

Compare the full fingerprint against an independently
trusted copy of the published fingerprint.

Import the public key:

    gpg --import darkelf-release-signing.asc

Verify the manifest signature:

    gpg --verify SHA256SUMS.asc SHA256SUMS

Verify downloaded release artifacts:

    shasum -a 256 -c SHA256SUMS

All seven original release assets must be present
for complete manifest verification.

Do not install artifacts if signature verification
or the corresponding checksum verification fails.

## Private key protection

The private signing key is maintained separately
from public software distribution infrastructure.

Private signing keys must never be committed to
source repositories or uploaded as release assets.

## Key rotation and revocation

Replacement keys and fingerprints must be publicly
announced before use. Compromised keys must be revoked
and affected releases identified.

## Future releases

Future releases intended for widespread use must
provide cryptographic signatures covering distributed
artifacts and documented verification procedures.

Artifacts distributed through additional channels
must also receive verifiable signature coverage.

Historical releases are not represented as signed
unless corresponding signatures are published.


## Release 7.5.9 and subsequent provenance-enabled releases

The release workflow is configured to generate cryptographically
signed SLSA provenance for CI-built native Rust wheels.

After successful release execution, download the native wheels,
native-provenance.sigstore.json and native-provenance.intoto.jsonl
from the corresponding GitHub release.

Verify each native wheel using:

    gh attestation verify PATH_TO_WHEEL \
      --repo Darkelf-Labs/Darkelf-Shadow-CE \
      --bundle native-provenance.sigstore.json

GPG checksum verification remains applicable to artifacts listed
in the release's SHA256SUMS manifest.

Previously built DMG and Qt artifacts are not covered by native
wheel build provenance unless separately attested.

A release must not be described as successfully attested until
its provenance workflow has completed and verification succeeds.

## Release 7.5.11

The release process retains OpenPGP-signed checksums,
verified native wheel provenance and Apple Developer ID
signing and notarization for the official macOS DMG.

Artifact provenance must correspond to the published
release source.

## Release 7.5.12

The official macOS ARM64 DMG requires Developer ID signing,
Apple notarization, stapling and SHA-256 verification.

CI-built Native 6.0.5 wheels require verified signed build provenance
corresponding to the release source.

The GitHub release provides the browser wheel, native wheels, DMG,
checksum and native provenance files after successful publication.

PyPI uploads use GitHub Trusted Publishing. The unchanged Darkelf Qt
1.0.0 package does not require republication.

## Shadow 8.0.0

The [release](https://github.com/Darkelf-Labs/Darkelf-Shadow-CE/releases/tag/v8.0.0) contains a DMG and checksum, four Rust wheels, four Qt wheels, one browser wheel and two native provenance files. The native provenance covers the Rust wheels. Check each other artifact separately.

[Publication run 488](https://github.com/Darkelf-Labs/Darkelf-Shadow-CE/actions/runs/51965227303) published all three packages.

See the [build and validation process](../builds/BUILD-8.0.0.md) and [release notes](../releases/RELEASE-NOTES-8.0.0.md). Earlier validation records apply to their named versions.
