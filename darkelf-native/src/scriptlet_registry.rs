// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

//! Original, narrowly scoped Darkelf scriptlets. No remote executable code.
use crate::scriptlet_parser::parse;
use pyo3::prelude::*;

#[pyfunction]
pub fn compatibility_scriptlets(host: &str, rules: &str) -> Vec<String> {
    if rules.len() > 16 * 1024 * 1024 || crate::youtube_compat::is_youtube(host) {
        return Vec::new();
    }
    // Only this audited zero-argument resource is supported initially.
    let mut enabled = false;
    let mut excepted = false;
    for line in rules.lines() {
        if let Some(rule) = parse(line.trim())
            && rule.matches(host)
            && rule.name == "darkelf-hide-ad-labels"
            && rule.args.is_empty()
        {
            if rule.exception {
                excepted = true;
            } else {
                enabled = true;
            }
        }
    }
    if enabled && !excepted {
        let Some((mime, bytes)) =
            crate::resource_registry::compatibility_resource("darkelf-hide-ad-labels-css")
        else {
            return Vec::new();
        };
        if mime != "text/css" {
            return Vec::new();
        }
        let Ok(css) = String::from_utf8(bytes) else {
            return Vec::new();
        };
        // Fixed, audited registry content only; never interpolate rule arguments.
        vec![format!(
            "(()=>{{const s=document.createElement('style');s.textContent={css:?};(document.head||document.documentElement)?.append(s);}})();"
        )]
    } else {
        Vec::new()
    }
}

/// Additional fixed cosmetic scriptlets; exact names and zero arguments only.
#[pyfunction]
pub fn expanded_scriptlets(host: &str, rules: &str) -> Vec<String> {
    if rules.len() > 16 * 1024 * 1024
        || crate::site_compatibility::compatibility_site_policy(host) != "trusted-scriptlets-only"
    {
        return vec![];
    }
    let mut out = Vec::new();
    for (name, css) in [
        (
            "darkelf-hide-sponsored",
            "[data-sponsored=true]{display:none!important}",
        ),
        (
            "darkelf-hide-ad-slots",
            "[data-ad-slot]{display:none!important}",
        ),
    ] {
        let mut enabled = false;
        let mut excepted = false;
        for line in rules.lines() {
            if let Some(rule) = parse(line.trim())
                && rule.matches(host)
                && rule.name == name
                && rule.args.is_empty()
            {
                if rule.exception {
                    excepted = true;
                } else {
                    enabled = true;
                }
            }
        }
        if enabled && !excepted {
            out.push(format!("(()=>{{const s=document.createElement('style');s.textContent={css:?};(document.head||document.documentElement)?.append(s);}})();"));
        }
    }
    out
}
