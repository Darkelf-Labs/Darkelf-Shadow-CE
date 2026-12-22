// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

use pyo3::prelude::*;

const DOMAINS: &[&str] = &[
    "foxnews.com",
    "nypost.com",
    "mediaite.com",
    "factinate.com",
    "wral.com",
    "teamblind.com",
    "worldpopulationreview.com",
    "screenrant.com",
    "gamerant.com",
    "collider.com",
    "cbr.com",
    "cnbc.com",
    "cbssports.com",
    "rottentomatoes.com",
    "britannica.com",
    "usatoday.com",
    "invenglobal.com",
];
const TEMPLATE: &str = crate::strip_source_notice(include_str!("cosmetic_template.js"));
const CAPTURE: &str = crate::strip_source_notice(include_str!("capture.js"));

#[pyfunction]
pub fn scriptlet_domains() -> Vec<&'static str> {
    DOMAINS.to_vec()
}

#[pyfunction]
#[pyo3(signature = (world, diagnostics=false))]
pub fn build_scriptlet(world: &str, diagnostics: bool) -> PyResult<String> {
    let (quoted_world, capture) = match world {
        "main" => ("'main'", CAPTURE),
        "application" => ("'application'", ""),
        _ => {
            return Err(pyo3::exceptions::PyValueError::new_err(
                "Unsupported scriptlet world",
            ));
        }
    };
    let domains = format!(
        "[{}]",
        DOMAINS
            .iter()
            .map(|d| format!("\"{d}\""))
            .collect::<Vec<_>>()
            .join(", ")
    );
    Ok(TEMPLATE
        .replace("__DEBUG__", if diagnostics { "true" } else { "false" })
        .replace("__DOMAINS__", &domains)
        .replace("__CAPTURE__", capture)
        .replace("__WORLD__", quoted_world))
}
