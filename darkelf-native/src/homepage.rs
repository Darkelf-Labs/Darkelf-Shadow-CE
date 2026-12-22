// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

use pyo3::prelude::*;

const TEMPLATE: &str = crate::strip_source_notice(include_str!("homepage.html"));

#[pyfunction]
pub fn homepage_template() -> &'static str {
    TEMPLATE
}

#[pyfunction]
pub fn homepage_render(theme: &str, accent: &str, refresh: bool) -> String {
    let (bg1, bg2, bg3) = match theme {
        "Aurora" => ("#6D28D9", "#A855F7", "#14B8A6"),
        "Nebula" => ("#0A2A66", "#0050B3", "#7C3AED"),
        "Void" => ("#050505", "#121212", "#2B2B2B"),
        "Matrix" => ("#003A1A", "#00AA44", "#00FF66"),
        "Circuit" => ("#032D4B", "#0E7490", "#22D3EE"),
        "Graded" => ("#1F2937", "#475569", "#9CA3AF"),
        _ if refresh => ("#6D28D9", "#A855F7", "#14B8A6"),
        _ => ("#0A2A66", "#0050B3", "#7C3AED"),
    };
    TEMPLATE
        .replace("ACCENT_COLOR", accent)
        .replace("BG1", bg1)
        .replace("BG2", bg2)
        .replace("BG3", bg3)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn fallback_matches_original() {
        assert_eq!(
            homepage_render("", "#fff", false),
            homepage_render("Nebula", "#fff", false)
        );
        assert_eq!(
            homepage_render("", "#fff", true),
            homepage_render("Aurora", "#fff", true)
        );
    }
}
