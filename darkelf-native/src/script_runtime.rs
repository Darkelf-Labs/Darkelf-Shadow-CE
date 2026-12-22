// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

use pyo3::prelude::*;

type Registration = (String, &'static str, &'static str, String, bool);

#[pyfunction]
pub fn native_script_plan(
    family: &str,
    enabled: bool,
    main: bool,
    diagnostics: bool,
) -> PyResult<Vec<Registration>> {
    match family {
        "anti_adblock" => Ok(
            crate::anti_adblock::injection_plan(enabled, main, diagnostics)?
                .into_iter()
                .map(|(name, world, phase, source)| (name, world, phase, source, false))
                .collect(),
        ),
        "video" => Ok(if enabled {
            vec![(
                crate::video_adblock::video_adblock_name().to_owned(),
                "main",
                "creation",
                crate::video_adblock::video_adblock_script().to_owned(),
                false,
            )]
        } else {
            Vec::new()
        }),
        _ => Err(pyo3::exceptions::PyValueError::new_err(
            "Unknown script family",
        )),
    }
}
