// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

use pyo3::prelude::*;
use std::net::IpAddr;
const ROOTS: &[&str] = &["com", "net", "org", "dev", "app"];
const SUFFIXES: &[&str] = &[
    "co.uk",
    "org.uk",
    "me.uk",
    "ltd.uk",
    "net.uk",
    "plc.uk",
    "com.au",
    "net.au",
    "org.au",
    "id.au",
    "asn.au",
    "ac.nz",
    "co.nz",
    "geek.nz",
    "gen.nz",
    "kiwi.nz",
    "maori.nz",
    "net.nz",
    "org.nz",
    "school.nz",
    "com.vn",
    "net.vn",
    "biz.vn",
    "ai.vn",
    "edu.vn",
    "gov.vn",
    "org.vn",
    "ac.vn",
    "health.vn",
    "int.vn",
    "github.io",
    "pages.dev",
    "vercel.app",
    "netlify.app",
];
#[pyfunction]
pub fn registrable_domain(host: &str) -> String {
    if let Ok(ip) = host.trim_matches(['[', ']']).parse::<IpAddr>() {
        return ip.to_string();
    }
    let host = host.to_lowercase();
    let host = host.trim_matches('.');
    let Ok(ascii) = idna::domain_to_ascii(host) else {
        return host.to_owned();
    };
    let labels: Vec<_> = ascii.split('.').collect();
    if labels.iter().any(|l| l.is_empty()) {
        return ascii;
    }
    if labels.len() >= 2 && SUFFIXES.contains(&labels[labels.len() - 2..].join(".").as_str()) {
        return labels[labels.len().saturating_sub(3)..].join(".");
    }
    if ROOTS.contains(&labels[labels.len() - 1]) {
        return labels[labels.len().saturating_sub(2)..].join(".");
    }
    ascii
}
#[pyfunction]
pub fn third_party_check(request: &str, first_party: &str) -> bool {
    request.is_empty()
        || first_party.is_empty()
        || registrable_domain(request) != registrable_domain(first_party)
}
#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn boundaries() {
        assert_eq!(registrable_domain("a.b.co.uk"), "b.co.uk");
        assert!(third_party_check("a.github.io", "b.github.io"));
        assert!(!third_party_check("a.example.com", "b.example.com"));
        assert!(third_party_check("a.example.xyz", "b.example.xyz"));
    }
}
