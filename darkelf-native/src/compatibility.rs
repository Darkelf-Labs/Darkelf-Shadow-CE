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

/// Preserve existing procedural exclusions and site policy.
#[pyfunction]
pub fn compatibility_procedural_allowed(host: &str) -> bool {
    const PROTECTED: &[&str] = &[
        "youtube.com",
        "youtube-nocookie.com",
        "youtu.be",
        "googlevideo.com",
        "youtubei.googleapis.com",
        "ytimg.com",
        "youtube.googleapis.com",
    ];

    let normalized = host.to_lowercase();
    let host = normalized.trim_end_matches('.');

    !host.is_empty()
        && !PROTECTED.iter().any(|domain| matches(host, domain))
        && crate::site_compatibility::compatibility_site_policy(host) == "trusted-scriptlets-only"
}

/// Require explicit opt-in and exact host membership.
#[pyfunction]
pub fn compatibility_expanded_allowed(host: &str, enabled: &str, allowed_hosts: &str) -> bool {
    enabled == "1"
        && allowed_hosts
            .split(',')
            .filter(|entry| !entry.trim().is_empty())
            .any(|entry| entry.trim().to_lowercase().trim_end_matches('.') == host)
        && crate::site_compatibility::compatibility_site_policy(host) == "trusted-scriptlets-only"
}

/// Retain only operators supported by the existing executor.
#[pyfunction]
pub fn compatibility_filter_procedural(
    rules: Vec<(String, String, String)>,
) -> Vec<(String, String, String)> {
    rules
        .into_iter()
        .filter(|(_, op, arg)| op != "chain" && !(op == "has-text" && arg.starts_with('/')))
        .collect()
}
