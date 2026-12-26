// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

use pyo3::prelude::*;
#[path = "navigation_core.rs"]
mod navigation_core;

#[pyfunction]
pub fn navigation_target(text: &str, search_base: &str) -> Option<String> {
    navigation_core::navigation_target(text, search_base)
}
