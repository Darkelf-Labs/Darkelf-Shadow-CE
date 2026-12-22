// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

use pyo3::prelude::*;

#[pyfunction]
pub fn download_filename_parts(suggested: &str) -> (String, String) {
    // Python str.strip also recognizes U+001C through U+001F.
    let input =
        suggested.trim_matches(|c: char| c.is_whitespace() || ('\u{1c}'..='\u{1f}').contains(&c));
    let mut clean = String::new();
    let mut invalid = false;
    for c in input.chars() {
        if c.is_ascii_alphanumeric() || matches!(c, '.' | '_' | '-') {
            clean.push(c);
            invalid = false;
        } else if !invalid {
            clean.push('_');
            invalid = true;
        }
        if clean.len() == 120 {
            break;
        }
    }
    if clean.is_empty() {
        clean.push_str("download");
    }
    // Match posixpath.splitext: leading dots alone do not start an extension.
    let split = clean
        .rfind('.')
        .filter(|&i| clean[..i].bytes().any(|b| b != b'.'));
    let (base, ext) = split.map_or((clean.as_str(), ""), |i| clean.split_at(i));
    let base = if base.is_empty() { "download" } else { base };
    (
        base[..base.len().min(60)].to_owned(),
        ext[..ext.len().min(12)].to_owned(),
    )
}
