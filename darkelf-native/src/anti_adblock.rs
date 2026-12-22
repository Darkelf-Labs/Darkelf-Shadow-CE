// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

use pyo3::prelude::*;

type Registration = (String, &'static str, &'static str, String);

#[pyfunction]
pub fn flag_enabled(value: &str) -> bool {
    matches!(
        value.trim().to_ascii_lowercase().as_str(),
        "1" | "true" | "yes" | "on"
    )
}

#[pyfunction]
pub fn injection_plan(enabled: bool, main: bool, diagnostics: bool) -> PyResult<Vec<Registration>> {
    let mut plan = Vec::new();
    if !enabled {
        return Ok(plan);
    }
    let worlds = if main {
        &["application", "main"][..]
    } else {
        &["application"][..]
    };
    for &world in worlds {
        let source = crate::scriptlets::build_scriptlet(world, diagnostics)?;
        for phase in ["creation", "ready"] {
            plan.push((
                format!("DarkelfAntiAdblockV5-{world}-{phase}"),
                world,
                phase,
                source.clone(),
            ));
        }
    }
    Ok(plan)
}
