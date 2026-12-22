// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

use pyo3::prelude::*;
use std::{fs, time::SystemTime};

/// Preserve the existing strict age threshold and future timestamp behavior.
#[pyfunction]
pub fn cache_needs_refresh(path: &str, max_age_seconds: f64) -> PyResult<bool> {
    let metadata = match fs::metadata(path) {
        Ok(value) => value,
        Err(error) if error.kind() == std::io::ErrorKind::NotFound => return Ok(true),
        Err(error) => return Err(error.into()),
    };
    let modified = metadata.modified()?;
    Ok(SystemTime::now()
        .duration_since(modified)
        .map(|age| age.as_secs_f64() > max_age_seconds)
        .unwrap_or(false))
}

#[pyfunction]
#[pyo3(signature = (path, url=None))]
pub fn subscription_cache_needs_refresh(path: &str, url: Option<&str>) -> PyResult<bool> {
    cache_needs_refresh(
        path,
        crate::subscription_catalog::effective_refresh_seconds(url),
    )
}

#[pyfunction]
pub fn subscription_refresh_count(directory: &str, urls: Vec<String>) -> PyResult<usize> {
    let mut count = 0;
    for url in crate::download::subscription_unique_urls(urls) {
        let path =
            std::path::Path::new(directory).join(crate::download::subscription_cache_name(&url));
        let path = path
            .to_str()
            .ok_or_else(|| pyo3::exceptions::PyValueError::new_err("Invalid cache path"))?;
        if subscription_cache_needs_refresh(path, Some(&url))? {
            count += 1;
        }
    }
    Ok(count)
}

/// Prepare cache metadata without changing Python's URL validation policy.
#[pyfunction]
pub fn subscription_plan_metadata(directory: &str, url: &str) -> PyResult<(String, bool, usize)> {
    let path = std::path::Path::new(directory).join(crate::download::subscription_cache_name(url));
    let path = path
        .to_str()
        .ok_or_else(|| pyo3::exceptions::PyValueError::new_err("Invalid cache path"))?;
    Ok((
        path.to_owned(),
        subscription_cache_needs_refresh(path, Some(url))?,
        crate::subscription_catalog::subscription_max_bytes(url),
    ))
}
