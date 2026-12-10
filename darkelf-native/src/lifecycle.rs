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
