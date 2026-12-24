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

/// Map Python-provided platform information to navigator.platform.
#[pyo3::pyfunction]
pub fn navigator_platform_value(system: &str, machine: &str, fallback: &str) -> String {
    match system {
        "Darwin" => "MacIntel".to_owned(),
        "Windows" => "Win32".to_owned(),
        "Linux" => {
            if machine.contains("aarch64") || machine.contains("arm") {
                "Linux aarch64".to_owned()
            } else if machine.contains("x86_64") || machine.contains("amd64") {
                "Linux x86_64".to_owned()
            } else {
                "Linux".to_owned()
            }
        }
        _ => fallback.to_owned(),
    }
}

#[cfg(test)]
mod navigator_platform_tests {
    use super::navigator_platform_value;

    #[test]
    fn desktop_platform_mapping() {
        assert_eq!(
            navigator_platform_value("Darwin", "arm64", "darwin"),
            "MacIntel"
        );
        assert_eq!(
            navigator_platform_value("Windows", "amd64", "win32"),
            "Win32"
        );
    }

    #[test]
    fn linux_architecture_mapping() {
        for machine in ["aarch64", "arm64", "armv7l"] {
            assert_eq!(
                navigator_platform_value("Linux", machine, "linux"),
                "Linux aarch64"
            );
        }

        for machine in ["x86_64", "amd64"] {
            assert_eq!(
                navigator_platform_value("Linux", machine, "linux"),
                "Linux x86_64"
            );
        }

        assert_eq!(
            navigator_platform_value("Linux", "riscv64", "linux"),
            "Linux"
        );
    }

    #[test]
    fn preserves_original_matching_priority() {
        assert_eq!(
            navigator_platform_value("Linux", "arm-amd64", "linux"),
            "Linux aarch64"
        );

        assert_eq!(navigator_platform_value("Linux", "AMD64", "linux"), "Linux");
    }

    #[test]
    fn preserves_unknown_platform_fallback() {
        for fallback in ["freebsd", "openbsd", "", "custom-platform"] {
            assert_eq!(navigator_platform_value("Unknown", "", fallback), fallback);
        }
    }
}
