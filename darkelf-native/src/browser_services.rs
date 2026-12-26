// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

use pyo3::prelude::*;
#[path = "browser_services_core.rs"]
mod core;

#[pyfunction]
pub fn download_progress_percent(received: i64, total: i64) -> Option<i64> {
    core::download_progress_percent(received, total)
}

#[pyfunction]
pub fn bookmark_display_path(path: &str) -> String {
    core::bookmark_display_path(path)
}

#[pyfunction]
pub fn bookmark_display_fallback(url: &str) -> String {
    core::bookmark_display_fallback(url)
}

#[pyfunction]
pub fn bookmark_can_add(url: &str, existing: Vec<String>) -> bool {
    core::bookmark_can_add(url, existing)
}

#[pyfunction]
pub fn bookmark_keep_indices(entries: Vec<(String, String)>, title: &str, url: &str) -> Vec<usize> {
    core::bookmark_keep_indices(entries, title, url)
}

#[pyfunction]
pub fn download_compose_filename(base: &str, ext: &str, token: &str) -> String {
    core::download_compose_filename(base, ext, token)
}
