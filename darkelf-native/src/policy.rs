// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

use pyo3::prelude::*;
const FAMILIES: &[&[&str]] = &[
    &[
        "youtube.com",
        "googlevideo.com",
        "ytimg.com",
        "youtubei.googleapis.com",
        "gstatic.com",
    ],
    &["wikipedia.org", "wikimedia.org", "wmfusercontent.org"],
    &["github.com", "githubusercontent.com", "githubassets.com"],
    &[
        "amazon.com",
        "media-amazon.com",
        "ssl-images-amazon.com",
        "images-amazon.com",
        "images-na.ssl-images-amazon.com",
        "m.media-amazon.com",
        "a0.awsstatic.com",
        "a1.awsstatic.com",
        "a2.awsstatic.com",
        "a3.awsstatic.com",
        "a4.awsstatic.com",
        "a5.awsstatic.com",
        "a6.awsstatic.com",
        "a7.awsstatic.com",
    ],
    &["walmart.com"],
    &["ebay.com"],
    &["x.com", "twitter.com", "twimg.com", "t.co"],
    &[
        "reddit.com",
        "redd.it",
        "redditmedia.com",
        "redditstatic.com",
    ],
    &["instagram.com", "cdninstagram.com", "fbcdn.net"],
    &["facebook.com", "fbcdn.net", "fbsbx.com"],
];
fn matches(host: &str, domain: &str) -> bool {
    host == domain
        || host
            .strip_suffix(domain)
            .is_some_and(|prefix| prefix.ends_with('.'))
}
#[pyfunction]
pub fn policy_family_mask(host: &str) -> u64 {
    let host = host.to_lowercase();
    FAMILIES.iter().enumerate().fold(0, |mask, (i, family)| {
        if family.iter().any(|domain| matches(&host, domain)) {
            mask | (1u64 << i)
        } else {
            mask
        }
    })
}
#[pyfunction]
pub fn policy_matches_host_group(host: &str, domains: Vec<String>) -> bool {
    domains.iter().any(|domain| matches(host, domain))
}
