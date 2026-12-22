// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

use pyo3::prelude::*;

fn matches(host: &str, domain: &str) -> bool {
    host == domain || host.strip_suffix(domain).is_some_and(|p| p.ends_with('.'))
}

#[pyfunction]
pub fn compatibility_bypass(url: &str, req_host: &str, fp_host: &str) -> bool {
    const SCHEMES: &[&str] = &[
        "devtools://",
        "chrome://",
        "chrome-devtools://",
        "chrome-extension://",
        "blob:",
        "about:",
    ];
    const TESTS: &[&str] = &[
        "browseraudit.com",
        "browseraudit.org",
        "browserbench.org",
        "speedometer.dev",
        "motionmark.io",
        "jetstream2.net",
        "web-platform-tests.org",
    ];
    SCHEMES.iter().any(|s| url.starts_with(*s))
        || matches(fp_host, "browserleaks.com")
        || TESTS
            .iter()
            .any(|d| matches(fp_host, d) || matches(req_host, d))
}
