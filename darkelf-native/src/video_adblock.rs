// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

use pyo3::prelude::*;

#[pyfunction]
pub fn video_adblock_script() -> &'static str {
    crate::strip_source_notice(include_str!("video_adblock.js"))
}

#[pyfunction]
pub fn video_adblock_name() -> &'static str {
    "darkelf-original-video-adblock-v1"
}
