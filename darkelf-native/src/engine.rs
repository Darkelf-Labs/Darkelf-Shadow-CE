// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

use crate::{
    index::Index,
    parser,
    rules::{Pattern, Rule, domain_pattern, type_bit},
};
use pyo3::prelude::*;

fn precedence(rule: &Rule, advanced: bool) -> u8 {
    if advanced && rule.important {
        0
    } else if rule.exception {
        1
    } else {
        2
    }
}

#[pyclass]
pub struct NativeFilterEngine {
    rules: Vec<Rule>,
    index: Index,
}

#[pymethods]
impl NativeFilterEngine {
    #[new]
    fn new(text: &str) -> PyResult<Self> {
        let mut rules = Vec::new();
        for line in text.lines() {
            if let Some(rule) = parser::parse(line)? {
                rules.push(rule);
            }
        }
        // Preserve stable 4.6 ordering unless explicitly testing precedence.
        let advanced = std::env::var("DARKELF_ADVANCED_PRECEDENCE").as_deref() == Ok("1");
        rules.sort_by_key(|r| precedence(r, advanced));
        let index = Index::build(&rules).map_err(pyo3::exceptions::PyValueError::new_err)?;
        Ok(Self { rules, index })
    }
    fn __len__(&self) -> usize {
        self.rules.len()
    }
    /// Evaluate the complete RC3 native policy chain in its original order.
    /// Site keys are supplied by the Python adapter to preserve IDNA semantics.
    fn evaluate_request(
        &self,
        url: &str,
        req_host: &str,
        fp_host: &str,
        req_type: &str,
        path: &str,
        site_keys: (&str, &str),
    ) -> PyResult<(bool, Option<String>)> {
        let (req_site, fp_site) = site_keys;
        if req_host.is_empty() || req_type.is_empty() || req_type == "document" {
            return Ok((false, None));
        }
        if let Some(reason) =
            crate::supplemental::supplemental_match(req_host, fp_host, req_type, path)
        {
            return Ok((true, Some(reason)));
        }
        if crate::compatibility::compatibility_bypass(url, req_host, fp_host) {
            return Ok((false, None));
        }
        let mut same = !req_site.is_empty() && !fp_site.is_empty() && req_site == fp_site;
        let mut third = !same && (fp_host.is_empty() || req_host.is_empty() || fp_site != req_site);
        if !same
            && crate::policy::policy_family_mask(fp_host)
                & crate::policy::policy_family_mask(req_host)
                != 0
        {
            same = true;
            third = false;
        }
        let filename = path.rsplit('/').next().unwrap_or("");
        match crate::request_policy::request_policy(
            req_host, fp_host, req_type, filename, same, third,
        ) {
            (1, _) => Ok((false, None)),
            (2, reason) => Ok((true, reason)),
            _ => self.evaluate(url, fp_host, req_type, third),
        }
    }

    fn evaluate(
        &self,
        url: &str,
        host: &str,
        req_type: &str,
        third: bool,
    ) -> PyResult<(bool, Option<String>)> {
        let bit = type_bit(req_type);
        // Classify once per request, not once per eligible candidate.
        let ascii_url = url.is_ascii();
        for id in self.index.candidates(url) {
            let rule = &self.rules[id];
            if !rule.eligible(host, third, bit) {
                continue;
            }
            let matched = match &rule.pattern {
                Pattern::Literal(s) if ascii_url => url.contains(s),
                Pattern::Domain(s) if ascii_url => domain_pattern(url, s),
                Pattern::Regex(p) => p
                    .is_match(url)
                    .map_err(|e| pyo3::exceptions::PyValueError::new_err(e.to_string()))?,
                _ => {
                    let body = rule.raw.strip_prefix("@@").unwrap_or(&rule.raw).trim();
                    let source = parser::split_rule_options(body).0.trim();
                    parser::compile_pattern(source)
                        .and_then(|p| p.is_match(url).map_err(|e| e.to_string()))
                        .map_err(pyo3::exceptions::PyValueError::new_err)?
                }
            };
            if matched {
                return Ok((
                    !rule.exception,
                    Some(if rule.exception {
                        format!("ALLOW: {}", rule.raw)
                    } else {
                        rule.raw.clone()
                    }),
                ));
            }
        }
        Ok((false, None))
    }
}
