// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

//! Shared loader for the application-local Qt C ABI shims.
use pyo3::prelude::*;
use std::ffi::{CStr, CString, c_char, c_int, c_void};

unsafe extern "C" {
    fn dlopen(path: *const c_char, mode: c_int) -> *mut c_void;
    fn dlsym(handle: *mut c_void, symbol: *const c_char) -> *mut c_void;
    fn dlclose(handle: *mut c_void) -> c_int;
}

fn error(message: impl Into<String>) -> PyErr {
    pyo3::exceptions::PyRuntimeError::new_err(message.into())
}

struct Handle(*mut c_void);
impl Drop for Handle {
    fn drop(&mut self) {
        unsafe {
            dlclose(self.0);
        }
    }
}

pub(crate) fn with_shim(
    library: &str,
    symbol: &CStr,
    invoke: impl FnOnce(*mut c_void) -> c_int,
    operation: &str,
) -> PyResult<bool> {
    let path = std::fs::canonicalize(library).map_err(|e| error(e.to_string()))?;
    let path = CString::new(path.as_os_str().as_encoded_bytes())
        .map_err(|_| error("Invalid library path"))?;
    let runtime = crate::qt_probe::qt_runtime_version()?;
    let handle = unsafe { dlopen(path.as_ptr(), 0x2 | 0x4) };
    if handle.is_null() {
        return Err(error("Cannot load Qt widget shim"));
    }
    let handle = Handle(handle);
    let version = unsafe { dlsym(handle.0, c"darkelf_qt_build_version".as_ptr()) };
    let probe = unsafe { dlsym(handle.0, symbol.as_ptr()) };
    if version.is_null() || probe.is_null() {
        return Err(error("Missing shim exports"));
    }
    let version: unsafe extern "C" fn() -> *const c_char = unsafe { std::mem::transmute(version) };
    let value = unsafe { version() };
    if value.is_null() || unsafe { CStr::from_ptr(value) }.to_bytes() != runtime.as_bytes() {
        return Err(error("Qt SDK/runtime version mismatch"));
    }
    match invoke(probe) {
        1 => Ok(true),
        code => Err(error(format!("Qt {operation} failed: {code}"))),
    }
}
