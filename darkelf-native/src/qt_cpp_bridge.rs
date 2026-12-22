// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

use pyo3::prelude::*;

/// Read the Qt C++ runtime version through the existing native symbol probe.
/// This does not create or take ownership of Qt objects.
#[pyfunction]
pub fn qt_cpp_runtime_version() -> PyResult<(u32, u32, u32)> {
    let version = crate::qt_probe::qt_runtime_version()?;
    crate::qt_diagnostics::parse_version(&version)
        .ok_or_else(|| pyo3::exceptions::PyValueError::new_err("Invalid Qt runtime version"))
}
