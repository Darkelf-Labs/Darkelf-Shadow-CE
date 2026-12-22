// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

//! Native literal-token candidate selection for Darkelf.

use aho_corasick::{AhoCorasick, MatchKind};
use pyo3::exceptions::PyValueError;
use pyo3::prelude::*;

#[pyclass(frozen)]
pub struct TokenMatcher {
    tokens: Vec<String>,
    automaton: Option<AhoCorasick>,
}

impl TokenMatcher {
    fn build(tokens: Vec<String>) -> Result<Self, String> {
        // The Python-facing constructor rejects empty tokens for safe fallback.
        let automaton = if tokens.is_empty() {
            None
        } else {
            Some(
                AhoCorasick::builder()
                    .match_kind(MatchKind::Standard)
                    .build(&tokens)
                    .map_err(|err| err.to_string())?,
            )
        };
        Ok(Self { tokens, automaton })
    }

    fn matching(&self, url: &str) -> Vec<String> {
        let mut ids = Vec::new();
        if let Some(automaton) = &self.automaton {
            // Overlapping matches are essential: nested tokens must all survive.
            ids.extend(
                automaton
                    .find_overlapping_iter(url)
                    .map(|m| m.pattern().as_usize()),
            );
        }
        // Preserve Python dictionary iteration order and return each token once.
        ids.sort_unstable();
        ids.dedup();
        ids.into_iter().map(|id| self.tokens[id].clone()).collect()
    }
}

#[pymethods]
impl TokenMatcher {
    #[new]
    fn new(tokens: Vec<String>) -> PyResult<Self> {
        // Reject empty patterns so the Python caller falls back safely.
        if tokens.iter().any(String::is_empty) {
            return Err(PyValueError::new_err(
                "empty token requires Python fallback",
            ));
        }
        Self::build(tokens).map_err(PyValueError::new_err)
    }

    fn match_tokens(&self, url: &str) -> Vec<String> {
        self.matching(url)
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn overlapping_repeated_and_ordered() {
        let tokens = ["bc", "abc", "a", "missing", "ABC"];
        let matcher = TokenMatcher::build(tokens.iter().map(|s| s.to_string()).collect()).unwrap();
        assert_eq!(matcher.matching("abcabc"), vec!["bc", "abc", "a"]);
    }

    #[test]
    fn unicode_and_empty_index() {
        let matcher = TokenMatcher::build(vec!["é".into(), "猫".into()]).unwrap();
        assert_eq!(matcher.matching("猫/é"), vec!["é", "猫"]);
        assert!(
            TokenMatcher::build(vec![])
                .unwrap()
                .matching("abc")
                .is_empty()
        );
    }
}
