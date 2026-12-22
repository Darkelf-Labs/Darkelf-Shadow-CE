// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

use pyo3::prelude::*;
use pyo3::types::PyAny;

/// Invoke a caller-supplied Qt event-loop operation synchronously.
/// The caller must supply the Qt application thread and a non-blocking operation.
#[pyfunction]
pub fn qt_dispatch_once(
    is_owner_thread: &Bound<'_, PyAny>,
    dispatch: &Bound<'_, PyAny>,
) -> PyResult<()> {
    if !is_owner_thread.call0()?.extract::<bool>()? {
        return Err(pyo3::exceptions::PyRuntimeError::new_err(
            "Qt dispatch requires the application thread",
        ));
    }
    dispatch.call0()?;
    Ok(())
}
