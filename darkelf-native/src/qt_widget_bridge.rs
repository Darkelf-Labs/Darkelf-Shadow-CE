// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

use pyo3::prelude::*;

/// Invoke a typed C ABI shim supplied by the local Qt SDK build.
#[pyfunction]
pub fn qt_widget_bridge_probe(library: &str) -> PyResult<bool> {
    #[cfg(target_os = "macos")]
    {
        use std::ffi::c_int;
        crate::qt_shim::with_shim(
            library,
            c"darkelf_qt_widget_probe",
            |symbol| {
                let probe: unsafe extern "C" fn() -> c_int = unsafe { std::mem::transmute(symbol) };
                unsafe { probe() }
            },
            "widget probe",
        )
    }
    #[cfg(not(target_os = "macos"))]
    {
        let _ = library;
        Err(pyo3::exceptions::PyRuntimeError::new_err("macOS required"))
    }
}
