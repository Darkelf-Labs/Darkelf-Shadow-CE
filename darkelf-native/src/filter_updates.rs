// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

//! Independent refresh entry point; caller schedules off the GUI thread.
use pyo3::{exceptions::PyValueError, prelude::*};
#[pyfunction]
pub fn compatibility_update(
    py: Python<'_>,
    source: &str,
    path: String,
    refresh: bool,
) -> PyResult<(String, Option<String>)> {
    let url = match source {
        "ublock-filters" => {
            "https://raw.githubusercontent.com/uBlockOrigin/uAssets/master/filters/filters.txt"
        }
        "ublock-quick-fixes" => {
            "https://raw.githubusercontent.com/uBlockOrigin/uAssets/master/filters/quick-fixes.txt"
        }
        _ => return Err(PyValueError::new_err("Unknown compatibility source")),
    };
    crate::download::subscription_fetch_cached(
        py,
        url.into(),
        path,
        refresh,
        true,
        16 * 1024 * 1024,
    )
}
