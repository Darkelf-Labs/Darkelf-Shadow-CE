// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

//! Playback-safe classification; does not alter player state or media traffic.
use pyo3::prelude::*;
pub(crate) fn is_youtube(host: &str) -> bool {
    ["youtube.com", "youtube-nocookie.com", "youtu.be"]
        .iter()
        .any(|d| crate::url_policy::is_domain(host, d))
}
#[pyfunction]
pub fn youtube_compatibility_class(host: &str, path: &str) -> &'static str {
    if crate::url_policy::is_domain(host, "googlevideo.com") {
        return "preserve-media";
    }
    if is_youtube(host) || crate::url_policy::is_domain(host, "youtubei.googleapis.com") {
        if path.starts_with("/youtubei/") || path.starts_with("/api/") {
            return "preserve-player-api";
        }
        return "preserve-youtube";
    }
    "ordinary"
}
