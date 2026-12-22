// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

//! Restricted host-anchor resource replacement; no remote or executable payloads.
use pyo3::prelude::*;
use std::collections::{HashMap, HashSet};
#[derive(Clone, Eq, PartialEq, Hash)]
struct Rule {
    host: String,
    kind: String,
    path_prefix: String,
    priority: i32,
    resource: String,
    conditional: bool,
    exception: bool,
}
fn parse(line: &str) -> Option<(Rule, bool)> {
    let line = line.trim();
    let exception = line.starts_with("@@");
    let (pattern, opts) = line.strip_prefix("@@").unwrap_or(line).split_once('$')?;
    let anchor = pattern.strip_prefix("||")?;
    let (host, path_prefix) = if let Some(host) = anchor.strip_suffix('^') {
        (host, "")
    } else {
        let (host, path) = anchor.split_once('/')?;
        let prefix = path.strip_suffix('*')?;
        if prefix.contains(['*', '^', '|', '?', '#', '%']) {
            return None;
        }
        (host, &anchor[host.len()..host.len() + 1 + prefix.len()])
    };
    let host = host.to_ascii_lowercase();
    if host.is_empty()
        || !host
            .bytes()
            .all(|b| b.is_ascii_alphanumeric() || b".-".contains(&b))
    {
        return None;
    }
    let mut kind = "";
    let mut resource = None;
    let mut conditional = false;
    let mut bad = false;
    for opt in opts.split(',') {
        match opt {
            "script" | "stylesheet" | "image" => {
                if !kind.is_empty() {
                    return None;
                }
                kind = opt;
            }
            "badfilter" => bad = true,
            "redirect" | "redirect-rule" if exception => {
                if resource.is_some() {
                    return None;
                }
                resource = Some("");
                conditional = opt == "redirect-rule";
            }
            _ => {
                let (key, val) = opt.split_once('=')?;
                if resource.is_some() || !matches!(key, "redirect" | "redirect-rule") {
                    return None;
                }
                resource = Some(val);
                conditional = key == "redirect-rule";
            }
        }
    }
    let resource = resource?;
    let (resource, priority) = if let Some((name, priority)) = resource.rsplit_once(':') {
        (name, priority.parse::<i32>().ok()?)
    } else {
        (resource, 0)
    };

    if !(matches!(
        (kind, resource),
        ("script", "noopjs" | "noop.js")
            | ("stylesheet", "noopcss" | "noop.css")
            | ("image", "1x1.gif" | "noop.gif" | "1x1.png" | "noop.png")
    ) || (exception && resource.is_empty()))
    {
        return None;
    }
    Some((
        Rule {
            host,
            path_prefix: path_prefix.into(),
            priority,
            kind: kind.into(),
            resource: resource.into(),
            conditional,
            exception,
        },
        bad,
    ))
}
#[pyclass]
pub struct RedirectEngine {
    rules: HashMap<String, Vec<Rule>>,
    count: usize,
}
#[pymethods]
impl RedirectEngine {
    #[new]
    fn new(texts: Vec<String>) -> Self {
        let mut rules = HashSet::new();
        let mut disabled = HashSet::new();
        for (r, bad) in texts.iter().flat_map(|t| t.lines()).filter_map(parse) {
            if bad {
                disabled.insert(r);
            } else {
                rules.insert(r);
            }
        }
        rules.retain(|r| !disabled.contains(r));
        let count = rules.len();
        let mut indexed: HashMap<String, Vec<Rule>> = HashMap::new();
        for rule in rules {
            indexed.entry(rule.host.clone()).or_default().push(rule);
        }
        Self {
            rules: indexed,
            count,
        }
    }
    fn __len__(&self) -> usize {
        self.count
    }
    #[pyo3(signature = (host, kind, blocked, path=None))]
    fn replacement(
        &self,
        host: &str,
        kind: &str,
        blocked: bool,
        path: Option<&str>,
    ) -> Option<String> {
        // Both variants require existing blocking verdict to preserve ordinary exceptions.
        if !blocked {
            return None;
        }
        let host = host.to_ascii_lowercase();
        let matches = |r: &Rule| {
            crate::rules::domain_matches(&host, &r.host)
                && (r.kind.is_empty() || r.kind == kind)
                && (r.path_prefix.is_empty() || path.is_some_and(|p| p.starts_with(&r.path_prefix)))
        };
        let candidates = || {
            crate::host_index::suffixes(&host)
                .filter_map(|h| self.rules.get(h))
                .flatten()
        };
        if candidates().any(|r| r.exception && matches(r)) {
            return None;
        }
        let selected = candidates()
            .filter(|r| !r.exception && matches(r))
            .min_by(|a, b| {
                b.priority
                    .cmp(&a.priority)
                    .then_with(|| b.host.len().cmp(&a.host.len()))
                    .then_with(|| b.path_prefix.len().cmp(&a.path_prefix.len()))
                    .then_with(|| a.resource.cmp(&b.resource))
            })?;
        match kind {
            "script" => Some("data:application/javascript,%2F*%20empty%20*%2F".into()),
            "stylesheet" => Some("data:text/css,%20".into()),
            "image" if matches!(selected.resource.as_str(), "1x1.png" | "noop.png") => Some(
                "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAACklEQVR4nGNgAAIAAAUAAeImBZsAAAAASUVORK5CYII=".into(),
            ),
            "image" => Some(
                "data:image/gif;base64,R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7"
                    .into(),
            ),
            _ => None,
        }
    }
}
