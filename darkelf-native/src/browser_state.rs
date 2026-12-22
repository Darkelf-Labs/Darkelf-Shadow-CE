// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

use pyo3::prelude::*;

/// Per-window presentation state. Qt retains ownership of widgets and lifecycle.
#[pyclass]
pub struct NativeBrowserState {
    #[pyo3(get, set)]
    accent_color: String,
    #[pyo3(get, set)]
    homepage_theme: String,
}

#[pymethods]
impl NativeBrowserState {
    #[new]
    fn new() -> Self {
        Self {
            accent_color: "#A855F7".to_owned(),
            homepage_theme: String::new(),
        }
    }
}
