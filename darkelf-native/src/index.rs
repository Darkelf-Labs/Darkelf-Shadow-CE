// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

use crate::rules::Rule;
use aho_corasick::{AhoCorasick, AhoCorasickKind, MatchKind};
use std::collections::HashMap;

pub struct Index {
    automaton: Option<AhoCorasick>,
    buckets: Vec<Vec<usize>>,
    fallback: Vec<usize>,
}
impl Index {
    pub fn build(rules: &[Rule]) -> Result<Self, String> {
        let mut ids = HashMap::new();
        let mut tokens = Vec::new();
        let mut buckets: Vec<Vec<usize>> = Vec::new();
        let mut fallback = Vec::new();
        for (i, rule) in rules.iter().enumerate() {
            if let Some(token) = &rule.token {
                let id = *ids.entry(token.as_str()).or_insert_with(|| {
                    let id = tokens.len();
                    tokens.push(token.as_str());
                    buckets.push(Vec::new());
                    id
                });
                buckets[id].push(i);
            } else {
                fallback.push(i);
            }
        }
        let automaton = if tokens.is_empty() {
            None
        } else {
            Some(
                AhoCorasick::builder()
                    .kind(Some(AhoCorasickKind::ContiguousNFA))
                    .match_kind(MatchKind::Standard)
                    .build(&tokens)
                    .map_err(|e| e.to_string())?,
            )
        };
        Ok(Self {
            automaton,
            buckets,
            fallback,
        })
    }
    pub fn candidates(&self, url: &str) -> Vec<usize> {
        let mut result = self.fallback.clone();
        if let Some(ac) = &self.automaton {
            for m in ac.find_overlapping_iter(url) {
                result.extend_from_slice(&self.buckets[m.pattern().as_usize()]);
            }
        }
        result.sort_unstable();
        result.dedup();
        result
    }
}
