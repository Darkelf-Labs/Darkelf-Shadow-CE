// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

//! Domain-scoped, bounded procedural cosmetic subset. No arbitrary JavaScript.
use pyo3::prelude::*;
use std::collections::BTreeSet;

fn selector(s: &str) -> bool {
    !s.is_empty()
        && s.len() <= 160
        && s.bytes()
            .all(|b| b.is_ascii_alphanumeric() || b" .#_- >+~[]=".contains(&b))
}
fn literal(s: &str) -> bool {
    !s.is_empty()
        && s.len() <= 160
        && s.bytes()
            .all(|b| b.is_ascii_alphanumeric() || b" .#_-:,%!".contains(&b))
}
// Deliberately restricted regex grammar: no repetition, groups or escapes.
fn safe_text_regex(arg: &str) -> bool {
    let Some(pattern) = arg.strip_prefix('/').and_then(|s| s.strip_suffix('/')) else {
        return false;
    };
    !pattern.is_empty()
        && pattern.len() <= 80
        && pattern
            .bytes()
            .all(|b| b.is_ascii_alphanumeric() || b" .^$|-_".contains(&b))
        && regex::Regex::new(pattern).is_ok()
}
fn valid_step(op: &str, arg: &str) -> bool {
    match op {
        "has" | "not" => selector(arg),
        "min-text-length" => arg.parse::<u16>().is_ok_and(|n| (1..=8192).contains(&n)),
        "has-text" => literal(arg) || safe_text_regex(arg),
        "upward" => {
            arg.parse::<u8>().is_ok_and(|n| (1..=5).contains(&n))
                || (selector(arg) && arg.bytes().any(|b| !b.is_ascii_digit()))
        }
        "matches-attr" => arg.split_once('=').is_some_and(|(k, v)| {
            !k.is_empty()
                && k.bytes()
                    .all(|b| b.is_ascii_alphanumeric() || b"_-".contains(&b))
                && literal(v)
        }),
        "matches-css" | "matches-css-before" | "matches-css-after" => {
            arg.split_once(':').is_some_and(|(p, v)| {
                ["display", "visibility", "position", "opacity"].contains(&p.trim())
                    && literal(v.trim())
            })
        }
        _ => false,
    }
}
fn parse(body: &str) -> Option<(String, String, String)> {
    if body.len() > 1024 {
        return None;
    }
    let (base, rest) = body.split_once(':')?;
    let base = base.trim();
    if !selector(base) {
        return None;
    }
    let mut rest = rest;
    let mut steps = Vec::new();
    loop {
        let (op, tail) = rest.split_once('(')?;
        let (arg, next) = tail.split_once(')')?;
        let arg = arg.trim();
        if !valid_step(op, arg) {
            return None;
        }
        steps.push((op, arg));
        if next.is_empty() {
            break;
        }
        if steps.len() >= 4 {
            return None;
        }
        rest = next.strip_prefix(':')?;
    }
    if steps.len() == 1 {
        let (op, arg) = steps[0];
        return Some((base.into(), op.into(), arg.into()));
    }
    // Newlines cannot occur in validated arguments. Preserve the existing tuple API.
    let encoded = steps
        .iter()
        .map(|(op, arg)| format!("{op}\n{arg}"))
        .collect::<Vec<_>>()
        .join("\n");
    Some((base.into(), "chain".into(), encoded))
}
#[pyfunction]
pub fn procedural_rules(host: &str, rules: &str) -> Vec<(String, String, String)> {
    if rules.len() > 16 * 1024 * 1024
        || crate::site_compatibility::compatibility_site_policy(host) != "trusted-scriptlets-only"
    {
        return vec![];
    }
    let mut enabled = BTreeSet::new();
    let mut excepted = BTreeSet::new();
    for line in rules.lines() {
        let (scope, body, exception) = if let Some((a, b)) = line.split_once("#@#") {
            (a, b, true)
        } else if let Some((a, b)) = line.split_once("##") {
            (a, b, false)
        } else {
            continue;
        };
        // Reuse the existing strict domain parser, including exclusions.
        let synthetic = format!("{scope}##+js(darkelf-hide-ad-labels)");
        if !crate::scriptlet_parser::parse(&synthetic).is_some_and(|r| r.matches(host)) {
            continue;
        }
        if let Some(rule) = parse(body.trim()) {
            if exception {
                excepted.insert(rule);
            } else {
                enabled.insert(rule);
            }
            if enabled.len() + excepted.len() > 4096 {
                return vec![];
            }
        }
    }
    enabled.difference(&excepted).take(64).cloned().collect()
}
