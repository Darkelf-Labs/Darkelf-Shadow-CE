// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

use pyo3::prelude::*;

const CORE_SUBSCRIPTIONS: &[&str] = &[
    "https://easylist.to/easylist/easylist.txt",
    "https://easylist.to/easylist/easyprivacy.txt",
    "https://secure.fanboy.co.nz/fanboy-annoyance.txt",
    "https://easylist.to/easylist/fanboy-social.txt",
    "https://easylist-downloads.adblockplus.org/antiadblockfilters.txt",
    "https://filters.adtidy.org/extension/chromium/filters/3.txt",
    "https://raw.githubusercontent.com/uBlockOrigin/uAssets/master/filters/privacy.txt",
    "https://raw.githubusercontent.com/uBlockOrigin/uAssets/master/filters/unbreak.txt",
    "https://raw.githubusercontent.com/uBlockOrigin/uAssets/master/filters/badware.txt",
];

#[pyfunction]
pub fn core_subscription_urls() -> Vec<String> {
    CORE_SUBSCRIPTIONS
        .iter()
        .map(|url| (*url).to_owned())
        .collect()
}

/// Preserve the Python catalog's case-sensitive substring precedence.
#[pyfunction]
pub fn subscription_refresh_hours(url: &str) -> u32 {
    if url.contains("uBlockOrigin/uAssets/") {
        6
    } else if url.contains("fanboy") {
        24
    } else {
        12
    }
}

/// Preserve the exact URL exception and default download cap.
#[pyfunction]
pub fn subscription_max_bytes(url: &str) -> usize {
    if url == CORE_SUBSCRIPTIONS[5] {
        32 * 1024 * 1024
    } else {
        16 * 1024 * 1024
    }
}

/// Custom subscriptions retain the 24-hour default, regardless of substrings.
pub(crate) fn effective_refresh_seconds(url: Option<&str>) -> f64 {
    match url {
        Some(url) if CORE_SUBSCRIPTIONS.contains(&url) => {
            f64::from(subscription_refresh_hours(url)) * 3600.0
        }
        _ => 86400.0,
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn download_caps() {
        assert_eq!(
            subscription_max_bytes(CORE_SUBSCRIPTIONS[5]),
            32 * 1024 * 1024
        );
        for url in CORE_SUBSCRIPTIONS
            .iter()
            .filter(|url| **url != CORE_SUBSCRIPTIONS[5])
        {
            assert_eq!(subscription_max_bytes(url), 16 * 1024 * 1024);
        }
        assert_eq!(subscription_max_bytes(""), 16 * 1024 * 1024);
        assert_eq!(
            subscription_max_bytes(
                "https://filters.adtidy.org/extension/chromium/filters/3.txt?x=1"
            ),
            16 * 1024 * 1024
        );
    }

    #[test]
    fn refresh_precedence() {
        assert_eq!(subscription_refresh_hours("uBlockOrigin/uAssets/fanboy"), 6);
        assert_eq!(subscription_refresh_hours("fanboy"), 24);
        assert_eq!(subscription_refresh_hours("Fanboy"), 12);
        assert_eq!(subscription_refresh_hours(""), 12);
    }
}
