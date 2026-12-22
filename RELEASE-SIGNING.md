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
