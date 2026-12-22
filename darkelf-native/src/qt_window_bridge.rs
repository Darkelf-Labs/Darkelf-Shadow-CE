// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

use pyo3::prelude::*;

#[pyfunction]
pub fn qt_window_configure(library: &str, pointer: usize) -> PyResult<bool> {
    #[cfg(target_os = "macos")]
    {
        use std::ffi::{c_int, c_void};
        if pointer == 0 {
            return Err(pyo3::exceptions::PyRuntimeError::new_err(
                "Null window pointer",
            ));
        }
        crate::qt_shim::with_shim(
            library,
            c"darkelf_qt_window_configure",
            |symbol| {
                let configure: unsafe extern "C" fn(*mut c_void) -> c_int =
                    unsafe { std::mem::transmute(symbol) };
                unsafe { configure(pointer as *mut c_void) }
            },
            "window configuration",
        )
    }
    #[cfg(not(target_os = "macos"))]
    {
        let _ = (library, pointer);
        Err(pyo3::exceptions::PyRuntimeError::new_err("macOS required"))
    }
}
