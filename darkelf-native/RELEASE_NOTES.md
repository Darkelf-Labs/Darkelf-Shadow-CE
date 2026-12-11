# Darkelf Native 1.2.0 Stable

Promoted from RC7. No changes to Rust algorithms, JavaScript templates, Python adapters or dependency versions.

## Changes since 1.1.0

- RC1: native scriptlet generation and embedded JavaScript templates.
- RC2: native injection registration planning and flag parsing.
- RC3: native Canvas mode and compatibility policy.
- RC4: seven embedded fingerprint templates with byte-for-byte parity tests.
- RC5: embedded video ad-blocking script and registration name.
- RC6: shared native anti-adblock and video registration planning and Qt adapter.
- RC7: consolidate Python script adapters into `shadow/script_runtime.py`; retire three redundant modules after checking callers and packaging references.

Qt registration and browser-side JavaScript execution remain unchanged. Video installation remains disabled by default. No new dependencies in 1.2.0.

## Validation

Maintainer reported all seven release candidates passed local validation. Stable wheel and production browser must be tested before publication.
