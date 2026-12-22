// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

use pyo3::prelude::*;
use std::collections::{HashMap, HashSet};
#[pyclass]
pub struct CosmeticEngine {
    rules: HashMap<String, Vec<String>>,
    exceptions: HashMap<String, HashSet<String>>,
}
#[pymethods]
impl CosmeticEngine {
    #[new]
    fn new(text: &str) -> Self {
        let mut this = Self {
            rules: HashMap::new(),
            exceptions: HashMap::new(),
        };
        for line in text.lines().map(str::trim) {
            if line.starts_with('!') || (line.starts_with('[') && line.ends_with(']')) {
                continue;
            }
            if [
                "#%#", "#@%#", "#$#", "#@$#", "#?#", "#@?#", "#$?#", "#@$?#", "#^#", "#@^#",
            ]
            .iter()
            .any(|m| line.contains(*m))
            {
                continue;
            }
            let (parts, exception) = if let Some(p) = line.split_once("#@#") {
                (p, true)
            } else if let Some(p) = line.split_once("##") {
                (p, false)
            } else {
                continue;
            };
            let selector = parts.1.trim();
            if selector.is_empty() {
                continue;
            }
            let domains = if parts.0.trim().is_empty() {
                "*"
            } else {
                parts.0
            };
            for domain in domains.split(',').map(str::trim).filter(|d| !d.is_empty()) {
                if exception {
                    this.exceptions
                        .entry(domain.to_lowercase())
                        .or_default()
                        .insert(selector.to_owned());
                } else {
                    this.rules
                        .entry(domain.to_lowercase())
                        .or_default()
                        .push(selector.to_owned());
                }
            }
        }
        for selectors in this.rules.values_mut() {
            let mut seen = HashSet::new();
            selectors.retain(|s| seen.insert(s.clone()));
        }
        this
    }
    fn __len__(&self) -> usize {
        self.rules.values().map(Vec::len).sum()
    }
    fn css_for_host(&self, host: &str) -> String {
        let host = host.to_lowercase();
        let parts: Vec<_> = host.split('.').collect();
        let mut domains = vec!["*".to_owned()];
        for i in 0..parts.len().saturating_sub(1) {
            domains.push(parts[i..].join("."));
        }
        let excluded: HashSet<&str> = domains
            .iter()
            .filter_map(|d| self.exceptions.get(d))
            .flatten()
            .map(String::as_str)
            .collect();
        domains
            .iter()
            .filter_map(|d| self.rules.get(d))
            .flatten()
            .filter(|s| !excluded.contains(s.as_str()))
            .map(|s| {
                format!(
                    "{} {{ display: none !important; visibility: hidden !important; }}",
                    s.replace('`', "")
                )
            })
            .collect::<Vec<_>>()
            .join("\n")
    }
}
