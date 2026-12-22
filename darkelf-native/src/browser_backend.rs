// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

use pyo3::prelude::*;

/// Stable, toolkit-neutral backend contract. No Qt objects cross this boundary.
#[pyfunction]
pub fn browser_backend_info() -> (&'static str, u32, bool) {
    (env!("CARGO_PKG_VERSION"), 1, false)
}

#[pyfunction]
pub fn browser_backend_capabilities() -> Vec<&'static str> {
    vec![
        "network",
        "sentinel",
        "pq",
        "icons",
        "browser_services",
        "browser_utils",
        "storage_policy",
        "homepage",
        "navigation",
        "bookmark_state",
        "download_state",
    ]
}
