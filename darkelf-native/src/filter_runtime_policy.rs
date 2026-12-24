// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

//! Filter-runtime eligibility and optional engine configuration.

use pyo3::prelude::*;

/// Preserve the adapter's early request exclusion policy.
#[pyfunction]
pub fn filter_request_eligible(host: &str, resource: Option<&str>) -> bool {
    !host.is_empty() && resource.is_some_and(|kind| !kind.is_empty() && kind != "document")
}

/// Experimental engines require the exact environment value "1".
#[pyfunction]
pub fn filter_optional_engine_enabled(value: Option<&str>) -> bool {
    value == Some("1")
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn request_eligibility() {
        let hosts = [
            "",
            "example.com",
            "localhost",
            "127.0.0.1",
            "::1",
            "example.com.",
            "例子.example",
        ];

        let resources = [
            None,
            Some(""),
            Some("document"),
            Some("subdocument"),
            Some("script"),
            Some("stylesheet"),
            Some("image"),
            Some("xmlhttprequest"),
            Some("websocket"),
            Some("media"),
            Some("font"),
            Some("other"),
            Some("DOCUMENT"),
        ];

        for host in hosts {
            for resource in resources {
                let expected =
                    !host.is_empty() && !matches!(resource, None | Some("") | Some("document"));

                assert_eq!(
                    filter_request_eligible(host, resource),
                    expected,
                    "{host:?} {resource:?}"
                );
            }
        }
    }

    #[test]
    fn exact_optional_engine_flag() {
        for value in [
            None,
            Some(""),
            Some("0"),
            Some("1"),
            Some("true"),
            Some("TRUE"),
            Some("yes"),
            Some("01"),
            Some(" 1"),
            Some("1 "),
            Some("2"),
            Some("enabled"),
        ] {
            assert_eq!(filter_optional_engine_enabled(value), value == Some("1"));
        }
    }
}
