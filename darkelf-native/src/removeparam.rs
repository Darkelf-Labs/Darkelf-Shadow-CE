// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

//! Conservative literal-key removeparam subset, separate from network blocking.
use pyo3::prelude::*;
use regex::Regex;
use std::collections::{HashMap, HashSet};

#[derive(Clone, Eq, PartialEq, Hash)]
struct Entry {
    host: String,
    key: String,
    exception: bool,
    party: i8,
}

fn entry(line: &str) -> Option<(Entry, bool)> {
    let line = line.trim();
    let exception = line.starts_with("@@");
    let body = line.strip_prefix("@@").unwrap_or(line);
    let (pattern, opts) = body.split_once('$')?;
    let host = if pattern.is_empty() || pattern == "*" {
        ""
    } else {
        pattern.strip_prefix("||")?.strip_suffix('^')?
    };
    if !host
        .bytes()
        .all(|b| b.is_ascii_alphanumeric() || b == b'.' || b == b'-')
    {
        return None;
    }
    let mut key = None;
    let mut disabled = false;
    let mut party = 0;
    for opt in opts.split(',') {
        if opt == "badfilter" {
            disabled = true;
        } else if matches!(
            opt,
            "third-party" | "3p" | "first-party" | "1p" | "~third-party" | "~3p"
        ) {
            if party != 0 {
                return None;
            }
            party = if matches!(opt, "third-party" | "3p") {
                1
            } else {
                -1
            };
        } else if opt == "removeparam" && key.is_none() {
            key = Some("");
        } else {
            let value = opt.strip_prefix("removeparam=")?;
            if key.is_some() || value.is_empty() || !valid_key(value) {
                return None;
            }
            key = Some(value);
        }
    }
    Some((
        Entry {
            host: host.to_ascii_lowercase(),
            key: key?.to_owned(),
            exception,
            party,
        },
        disabled,
    ))
}

fn valid_key(value: &str) -> bool {
    let value = value.strip_prefix('~').unwrap_or(value);
    if let Some(pattern) = value.strip_prefix('/').and_then(|v| v.strip_suffix('/')) {
        return pattern.len() <= 256 && Regex::new(pattern).is_ok();
    }
    !value.is_empty()
        && value
            .bytes()
            .all(|b| b.is_ascii_alphanumeric() || b"_.-".contains(&b))
}
fn key_matches(rule: &str, key: &str, part: &str, regexes: &HashMap<String, Regex>) -> bool {
    let (negated, rule) = rule.strip_prefix('~').map_or((false, rule), |r| (true, r));
    let matched = if let Some(pattern) = rule.strip_prefix('/').and_then(|v| v.strip_suffix('/')) {
        regexes.get(pattern).is_some_and(|r| r.is_match(part))
    } else {
        rule.is_empty() || rule == key
    };
    matched != negated
}

#[pyclass]
pub struct RemoveParamEngine {
    entries: HashMap<String, Vec<Entry>>,
    count: usize,
    regexes: HashMap<String, Regex>,
}

#[pymethods]
impl RemoveParamEngine {
    #[new]
    fn new(texts: Vec<String>) -> Self {
        let mut entries = HashSet::new();
        let mut disabled = HashSet::new();
        for (rule, bad) in texts.iter().flat_map(|t| t.lines()).filter_map(entry) {
            if bad {
                disabled.insert(rule);
            } else {
                entries.insert(rule);
            }
        }
        entries.retain(|r| !disabled.contains(r));
        let regexes = entries
            .iter()
            .filter_map(|r| {
                let key = r.key.strip_prefix('~').unwrap_or(&r.key);
                let pattern = key.strip_prefix('/')?.strip_suffix('/')?;
                Some((pattern.to_owned(), Regex::new(pattern).ok()?))
            })
            .collect();
        let count = entries.len();
        let mut indexed: HashMap<String, Vec<Entry>> = HashMap::new();
        for rule in entries {
            indexed.entry(rule.host.clone()).or_default().push(rule);
        }
        Self {
            entries: indexed,
            count,
            regexes,
        }
    }
    fn __len__(&self) -> usize {
        self.count
    }
    #[pyo3(signature = (host, query, third_party=None))]
    fn clean(&self, host: &str, query: &str, third_party: Option<bool>) -> String {
        // Preserve signed URLs and bound work on unusually large queries.
        if query.len() > 65536
            || query.split('&').any(|part| {
                let key = part
                    .split_once('=')
                    .map_or(part, |(k, _)| k)
                    .to_ascii_lowercase();
                matches!(
                    key.as_str(),
                    "signature"
                        | "sig"
                        | "x-amz-signature"
                        | "x-goog-signature"
                        | "oauth_signature"
                        | "policy"
                        | "key-pair-id"
                ) || key.contains('%')
            })
        {
            return query.to_owned();
        }
        let host = host.to_ascii_lowercase();
        let applicable: Vec<_> = self
            .entries
            .get("")
            .into_iter()
            .flatten()
            .chain(
                crate::host_index::suffixes(&host)
                    .filter(|h| !h.is_empty())
                    .filter_map(|h| self.entries.get(h))
                    .flatten(),
            )
            .filter(|r| {
                (r.host.is_empty() || crate::rules::domain_matches(&host, &r.host))
                    && (r.party == 0
                        || third_party == Some(r.party == 1)
                        || (r.exception && third_party.is_none()))
            })
            .collect();
        query
            .split('&')
            .filter(|part| {
                let key = part.split_once('=').map_or(*part, |(k, _)| k);
                let remove = applicable
                    .iter()
                    .any(|r| !r.exception && key_matches(&r.key, key, part, &self.regexes));
                let allow = applicable
                    .iter()
                    .any(|r| r.exception && key_matches(&r.key, key, part, &self.regexes));
                !remove || allow
            })
            .collect::<Vec<_>>()
            .join("&")
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn literal_rules_and_exceptions() {
        let e = RemoveParamEngine::new(vec!["$removeparam=utm_source\n||example.com^$removeparam=ref\n@@||safe.example.com^$removeparam=ref\n$removeparam=x\n$removeparam=x,badfilter\n$removeparam=/foo/".into()]);
        assert_eq!(
            e.clean("example.com", "a=%26&ref=1&utm_source=z&x=2&a=3", None),
            "a=%26&x=2&a=3"
        );
        assert_eq!(
            e.clean("safe.example.com", "ref=1&utm_source=z", None),
            "ref=1"
        );
        assert_eq!(e.clean("notexample.com", "ref=1", None), "ref=1");
    }
}
