// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

use pyo3::prelude::*;

/// Invoke a typed C ABI shim supplied by the local Qt SDK build.
#[pyfunction]
pub fn qt_toolbar_configure(library: &str, pointer: usize) -> PyResult<bool> {
    #[cfg(target_os = "macos")]
    {
        use std::ffi::{c_int, c_void};
        if pointer == 0 {
            return Err(pyo3::exceptions::PyRuntimeError::new_err(
                "Null toolbar pointer",
            ));
        }
        crate::qt_shim::with_shim(
            library,
            c"darkelf_qt_toolbar_configure",
            |symbol| {
                let probe: unsafe extern "C" fn(*mut c_void) -> c_int =
                    unsafe { std::mem::transmute(symbol) };
                unsafe { probe(pointer as *mut c_void) }
            },
            "toolbar configuration",
        )
    }
    #[cfg(not(target_os = "macos"))]
    {
        let _ = (library, pointer);
        Err(pyo3::exceptions::PyRuntimeError::new_err("macOS required"))
    }
}
