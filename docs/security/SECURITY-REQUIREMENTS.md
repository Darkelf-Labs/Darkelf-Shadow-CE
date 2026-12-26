# Security Requirements

## Security objectives

Darkelf Shadow CE aims to:

- Reduce exposure to tracking and malicious content.
- Minimize persistent browsing information.
- Use native filtering as a required browser component.
- Protect browser process and native interface boundaries.
- Maintain secure dependency and release practices.
- Evaluate external inputs before security-sensitive use.

## Security limitations

The project does not guarantee complete anonymity,
absence of vulnerabilities or elimination of every
operating-system-level browsing artifact.

Browser protections do not secure an already
compromised operating system.

Downloaded files and deliberately exported information
may persist outside the browser.

Website compatibility may be affected by privacy
and filtering controls.

## Upstream dependencies

Security maintenance includes relevant Python, Rust,
Qt and Chromium dependencies.

Vulnerabilities should be reported according to
[SECURITY.md](../../SECURITY.md).

## Native policy integration

Native privacy and security policies must preserve expected
behavior, validate interface inputs and retain regression
coverage across Python and Rust integration boundaries.
