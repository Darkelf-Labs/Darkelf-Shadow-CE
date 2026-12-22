// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

use pyo3::prelude::*;

#[cfg(target_os = "macos")]
use std::ffi::{CStr, c_char, c_int, c_void};

#[cfg(target_os = "macos")]
unsafe extern "C" {
    fn _dyld_image_count() -> u32;
    fn _dyld_get_image_name(index: u32) -> *const c_char;

    fn dlopen(path: *const c_char, mode: c_int) -> *mut c_void;
    fn dlsym(handle: *mut c_void, symbol: *const c_char) -> *mut c_void;
    fn dlclose(handle: *mut c_void) -> c_int;
}

#[cfg(target_os = "macos")]
fn read_version(handle: *mut c_void) -> Option<String> {
    for name in [c"_Z8qVersionv", c"qVersion"] {
        let symbol = unsafe { dlsym(handle, name.as_ptr()) };

        if symbol.is_null() {
            continue;
        }

        let query: unsafe extern "C" fn() -> *const c_char = unsafe { std::mem::transmute(symbol) };

        let value = unsafe { query() };

        if !value.is_null() {
            return Some(
                unsafe { CStr::from_ptr(value) }
                    .to_string_lossy()
                    .into_owned(),
            );
        }
    }

    None
}

#[pyfunction]
pub fn qt_runtime_version() -> PyResult<String> {
    #[cfg(target_os = "macos")]
    {
        const RTLD_LAZY: c_int = 0x1;
        const RTLD_NOLOAD: c_int = 0x10;

        let count = unsafe { _dyld_image_count() };

        for index in 0..count {
            let path = unsafe { _dyld_get_image_name(index) };

            if path.is_null() {
                continue;
            }

            let image = unsafe { CStr::from_ptr(path) }.to_string_lossy();

            if !image.ends_with("/QtCore")
                && !image.ends_with("/libQt6Core.dylib")
                && !image.ends_with("/libQt6Core.6.dylib")
            {
                continue;
            }

            let handle = unsafe { dlopen(path, RTLD_LAZY | RTLD_NOLOAD) };

            if handle.is_null() {
                continue;
            }

            let version = read_version(handle);

            unsafe {
                dlclose(handle);
            }

            if let Some(version) = version {
                return Ok(version);
            }
        }

        Err(pyo3::exceptions::PyRuntimeError::new_err(
            "QtCore qVersion unavailable in loaded QtCore images",
        ))
    }

    #[cfg(not(target_os = "macos"))]
    Err(pyo3::exceptions::PyRuntimeError::new_err(
        "Qt runtime probe requires macOS",
    ))
}
