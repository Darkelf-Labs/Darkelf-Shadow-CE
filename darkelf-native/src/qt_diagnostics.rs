// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

use pyo3::prelude::*;

pub(crate) fn parse_version(value: &str) -> Option<(u32, u32, u32)> {
    let mut parts = value.split('.');
    let result = (
        parts.next()?.parse().ok()?,
        parts.next()?.parse().ok()?,
        parts.next()?.parse().ok()?,
    );
    if parts.next().is_some() {
        return None;
    }
    Some(result)
}

/// Compare the loaded QtCore runtime with the caller's expected version.
/// Exact version agreement is not a guarantee of ABI compatibility.
#[pyfunction]
pub fn qt_runtime_compatibility(expected: &str) -> PyResult<(String, bool, bool)> {
    let actual = crate::qt_probe::qt_runtime_version()?;
    let invalid = || pyo3::exceptions::PyValueError::new_err("Expected numeric Qt version x.y.z");
    let wanted = parse_version(expected).ok_or_else(invalid)?;
    let loaded = parse_version(&actual).ok_or_else(invalid)?;
    Ok((
        actual,
        loaded == wanted,
        loaded.0 == wanted.0 && loaded.1 == wanted.1,
    ))
}

#[cfg(test)]
mod tests {
    use super::parse_version;

    #[test]
    fn version_parsing() {
        assert_eq!(parse_version("6.12.1"), Some((6, 12, 1)));
        assert_eq!(parse_version("6.12"), None);
        assert_eq!(parse_version("6.12.1.0"), None);
        assert_eq!(parse_version("6.x.1"), None);
    }
}
