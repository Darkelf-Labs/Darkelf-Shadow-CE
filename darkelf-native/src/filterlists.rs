// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

use pyo3::prelude::*;
use std::collections::{BTreeMap, HashSet};
const UNSUPPORTED: &[&str] = &[
    "rewrite",
    "method",
    "to",
    "match-case",
    "popup",
    "permissions",
    "csp",
    "redirect",
    "redirect-rule",
    "removeparam",
    "urltransform",
    "replace",
    "header",
    "strict3p",
    "strict1p",
    "ipaddress",
];
fn options(line: &str) -> (&str, BTreeMap<&str, Option<&str>>) {
    let (rule, opts) = crate::parser::split_rule_options(line);
    (
        rule.trim(),
        opts.split(',')
            .map(str::trim)
            .filter(|s| !s.is_empty())
            .map(|s| {
                s.split_once('=')
                    .map_or((s, None), |(k, v)| (k.trim(), Some(v.trim())))
            })
            .collect(),
    )
}
fn lines(texts: &[String]) -> impl Iterator<Item = &str> {
    texts
        .iter()
        .flat_map(|s| s.lines())
        .map(str::trim)
        .filter(|s| {
            !(s.is_empty() || s.starts_with('!') || (s.starts_with('[') && s.ends_with(']')))
        })
}
fn cosmetic(s: &str) -> bool {
    s.contains("##") || s.contains("#@#")
}
fn key(line: &str, drop_bad: bool) -> (bool, &str, BTreeMap<&str, Option<&str>>) {
    let (rule, mut opts) = options(line.strip_prefix("@@").unwrap_or(line).trim());
    if drop_bad {
        opts.remove("badfilter");
    }
    (line.starts_with("@@"), rule, opts)
}
#[pyfunction]
pub fn compile_filterlists(texts: Vec<String>) -> String {
    let disabled: HashSet<_> = lines(&texts)
        .filter(|s| !cosmetic(s))
        .filter(|s| {
            let (_, r, o) = key(s, false);
            !r.is_empty() && o.contains_key("badfilter")
        })
        .map(|s| key(s, true))
        .collect();
    let mut seen = HashSet::new();
    let mut compiled = Vec::new();
    for line in lines(&texts) {
        if !cosmetic(line) {
            let k = key(line, false);
            let (exception, rule, opts) = &k;
            if rule.is_empty()
                || (!*exception
                    && opts.is_empty()
                    && rule.len() <= 2
                    && rule.bytes().all(|b| b.is_ascii_alphanumeric()))
                || opts.contains_key("badfilter")
                || disabled.contains(&k)
                || UNSUPPORTED.iter().any(|o| opts.contains_key(o))
            {
                continue;
            }
        }
        if seen.insert(line) {
            compiled.push(line);
        }
    }
    let mut result = format!(
        "! Title: Darkelf Standard Protection\n! Compiled automatically by darkelf_native\n! Rules: {}\n! badfilter cancellations: {}\n\n",
        compiled.len(),
        disabled.len()
    );
    if !compiled.is_empty() {
        result.push_str(&compiled.join("\n"));
        result.push('\n');
    }
    result
}
#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn cancellation_and_order() {
        let s = compile_filterlists(vec![
            "||ads.test^$script,third-party\n##.ad\nxx\n||ok.test^\n##.ad".into(),
            "||ads.test^$third-party,badfilter,script\n||bad.test^$redirect=no".into(),
        ]);
        assert!(s.ends_with("##.ad\n||ok.test^\n"));
        assert!(!s.contains("ads.test"));
        assert!(s.contains("cancellations: 1"));
    }
}
