// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

//! Fixed local resources; no arbitrary URL redirects or remote JavaScript.
use pyo3::prelude::*;
#[pyfunction]
pub fn compatibility_resource(name: &str) -> Option<(String, Vec<u8>)> {
    match name {
        "darkelf-hide-ad-labels-css" => Some((
            "text/css".into(),
            b"[data-darkelf-ad-label]{display:none!important}".to_vec(),
        )),
        "darkelf-empty-js" => Some((
            "application/javascript".into(),
            b"/* Darkelf empty resource */".to_vec(),
        )),
        "darkelf-empty-css" => Some(("text/css".into(), Vec::new())),
        _ => None,
    }
}
