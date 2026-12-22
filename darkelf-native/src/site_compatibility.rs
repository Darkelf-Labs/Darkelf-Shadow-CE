// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

use pyo3::prelude::*;
#[pyfunction]
pub fn compatibility_site_policy(host: &str) -> &'static str {
    if crate::youtube_compat::is_youtube(host)
        || crate::url_policy::is_domain(host, "googlevideo.com")
        || crate::url_policy::is_domain(host, "youtubei.googleapis.com")
        || crate::url_policy::is_domain(host, "ytimg.com")
        || crate::url_policy::is_domain(host, "youtube.googleapis.com")
    {
        "existing-policy-only"
    } else {
        "trusted-scriptlets-only"
    }
}
