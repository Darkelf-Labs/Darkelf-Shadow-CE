// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

use pyo3::prelude::*;

const SAFARI_UA: &str = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.6 Safari/605.1.15";

#[pyfunction]
pub fn safari_user_agent() -> &'static str {
    SAFARI_UA
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn safari_identity() {
        assert!(safari_user_agent().contains("AppleWebKit/605.1.15"));
        assert!(!safari_user_agent().contains("Chrome/"));
    }
}
