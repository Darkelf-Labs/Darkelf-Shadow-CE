// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

use pyo3::prelude::*;

const CANVAS_PROTECTED_DOMAINS: &[&str] = &[
    "bankofamerica.com",
    "capitalone.com",
    "chase.com",
    "citi.com",
    "duckduckgo.com",
    "espn.com",
    "gmail.com",
    "google.com",
    "googleusercontent.com",
    "gstatic.com",
    "office.net",
    "outlook.com",
    "rophimx.net",
    "sourceforge.net",
    "spotify.com",
    "target.com",
    "wellsfargo.com",
];

const CANVAS_TRUSTED_DOMAINS: &[&str] = &[
    "account.apple.com",
    "appleid.apple.com",
    "coveryourtracks.eff.org",
    "darkelfbrowser.com",
    "github.com",
    "login.microsoftonline.com",
    "microsoft.com",
    "outlook.live.com",
    "outlook.office.com",
    "outlook.office365.com",
];

const COMPATIBILITY_MODE_DOMAINS: &[&str] = &[
    "account.apple.com",
    "accounts.google.com",
    "appleid.apple.com",
    "darkelfbrowser.com",
    "degreeinfo.com",
    "discord.com",
    "discordapp.com",
    "ggpht.com",
    "github.com",
    "gmail.com",
    "google.com",
    "googleapis.com",
    "googlemail.com",
    "googleusercontent.com",
    "gstatic.com",
    "login.live.com",
    "login.microsoftonline.com",
    "outlook.live.com",
    "sourceforge.net",
    "spotify.com",
    "tiktok.com",
    "tiktokcdn-us.com",
    "tiktokcdn.com",
    "tiktokv.com",
    "ttwstatic.com",
    "whatsapp.com",
    "whatsapp.net",
    "workspace.google.com",
    "zadn.vn",
    "zalo.me",
    "zaloapp.com",
];

fn matches(host: &str, domain: &str) -> bool {
    !host.is_empty()
        && (host == domain || host.strip_suffix(domain).is_some_and(|p| p.ends_with('.')))
}

#[pyfunction]
pub fn canvas_trusted_domains() -> Vec<&'static str> {
    CANVAS_TRUSTED_DOMAINS.to_vec()
}

#[pyfunction]
pub fn canvas_compatibility_mode(host: &str) -> bool {
    let normalized = host.to_lowercase();
    let host = normalized.trim_end_matches('.');
    COMPATIBILITY_MODE_DOMAINS.iter().any(|d| matches(host, d))
}

#[pyfunction]
pub fn canvas_compatibility_domains() -> Vec<&'static str> {
    COMPATIBILITY_MODE_DOMAINS.to_vec()
}

#[pyfunction]
pub fn canvas_mode(host: &str, path: &str, session: Vec<String>) -> &'static str {
    let normalized = host.to_lowercase();
    let host = normalized.trim_end_matches('.');
    if host.is_empty() {
        return "blocked";
    }
    if session.iter().any(|d| d == host) || CANVAS_TRUSTED_DOMAINS.iter().any(|d| matches(host, d))
    {
        return "trusted";
    }
    if CANVAS_PROTECTED_DOMAINS.iter().any(|d| matches(host, d))
        || (matches(host, "browserleaks.com") && path.starts_with("/proxy"))
    {
        return if canvas_compatibility_mode(host) {
            "compatible"
        } else {
            "protected"
        };
    }
    "blocked"
}
