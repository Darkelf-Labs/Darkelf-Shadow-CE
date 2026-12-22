// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

use pyo3::prelude::*;
use regex::Regex;
use std::fmt::Write;
use std::sync::LazyLock;

static SCHEME: LazyLock<Regex> =
    LazyLock::new(|| Regex::new(r"^[a-zA-Z][a-zA-Z0-9+.-]*://").expect("scheme regex"));
static DOMAIN: LazyLock<Regex> =
    LazyLock::new(|| Regex::new(r"^[\p{L}\p{N}_.-]+\.[A-Za-z]{2,}(/|$)").expect("domain regex"));
static LOCAL: LazyLock<Regex> = LazyLock::new(|| {
    Regex::new(r"^(localhost|(?:\d{1,3}\.){3}\d{1,3})(:\d+)?(/|$)?$").expect("local regex")
});

fn quote_plus(text: &str) -> String {
    let mut result = String::new();
    for b in text.bytes() {
        match b {
            b' ' => result.push('+'),
            b'A'..=b'Z' | b'a'..=b'z' | b'0'..=b'9' | b'_' | b'-' | b'.' | b'~' => {
                result.push(char::from(b))
            }
            _ => write!(&mut result, "%{b:02X}").expect("writing to String"),
        }
    }
    result
}

#[pyfunction]
pub fn navigation_target(text: &str, search_base: &str) -> Option<String> {
    let text =
        text.trim_matches(|c: char| c.is_whitespace() || ('\u{001c}'..='\u{001f}').contains(&c));
    if text.is_empty() {
        None
    } else if SCHEME.is_match(text) {
        Some(text.to_owned())
    } else if DOMAIN.is_match(text) || LOCAL.is_match(text) {
        Some(format!("https://{text}"))
    } else {
        Some(format!("{search_base}?q={}", quote_plus(text)))
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn navigation_examples() {
        assert_eq!(navigation_target("  ", "search"), None);
        assert_eq!(
            navigation_target("example.com/a", "search").as_deref(),
            Some("https://example.com/a")
        );
        assert_eq!(
            navigation_target("a+b é", "search").as_deref(),
            Some("search?q=a%2Bb+%C3%A9")
        );
    }
}
