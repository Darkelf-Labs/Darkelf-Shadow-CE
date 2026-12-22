// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

use pyo3::prelude::*;

/// Return the existing fingerprint hook source without changing browser-side behavior.
#[pyfunction]
pub fn fingerprint_script(kind: &str) -> PyResult<&'static str> {
    match kind {
        "hardware" => Ok(crate::strip_source_notice(include_str!(
            "fingerprint/hardware.js"
        ))),
        "webgl" => Ok(crate::strip_source_notice(include_str!(
            "fingerprint/webgl.js"
        ))),
        "audio" => Ok(crate::strip_source_notice(include_str!(
            "fingerprint/audio.js"
        ))),
        "battery" => Ok(crate::strip_source_notice(include_str!(
            "fingerprint/battery.js"
        ))),
        "font" => Ok(crate::strip_source_notice(include_str!(
            "fingerprint/font.js"
        ))),
        "concurrency" => Ok(crate::strip_source_notice(include_str!(
            "fingerprint/concurrency.js"
        ))),
        "environment" => Ok(crate::strip_source_notice(include_str!(
            "fingerprint/environment.js"
        ))),
        _ => Err(pyo3::exceptions::PyValueError::new_err(
            "Unknown fingerprint script",
        )),
    }
}
