// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

use pyo3::prelude::*;

#[pyfunction]
pub fn download_progress_percent(received: i64, total: i64) -> Option<i64> {
    if total <= 0 {
        None
    } else {
        Some(((received as f64 / total as f64) * 100.0) as i64)
    }
}

#[pyfunction]
pub fn bookmark_display_path(path: &str) -> String {
    if path.chars().count() < 100 {
        path.to_owned()
    } else {
        path.chars().take(97).chain(std::iter::once('…')).collect()
    }
}

#[pyfunction]
pub fn bookmark_display_fallback(url: &str) -> String {
    let mut result: String = url.chars().take(120).collect();
    if url.chars().count() > 120 {
        result.push('…');
    }
    result
}

#[pyfunction]
pub fn bookmark_can_add(url: &str, existing: Vec<String>) -> bool {
    !url.is_empty() && url != "about:blank" && !existing.iter().any(|item| item == url)
}

#[pyfunction]
pub fn bookmark_keep_indices(entries: Vec<(String, String)>, title: &str, url: &str) -> Vec<usize> {
    entries
        .iter()
        .enumerate()
        .filter_map(|(index, (t, u))| (t != title || u != url).then_some(index))
        .collect()
}

#[pyfunction]
pub fn download_compose_filename(base: &str, ext: &str, token: &str) -> String {
    format!("{base}_{token}{ext}")
}
