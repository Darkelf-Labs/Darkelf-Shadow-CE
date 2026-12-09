use crate::{
    index::Index,
    parser,
    rules::{Pattern, Rule, domain_pattern, type_bit},
};
use pyo3::prelude::*;

#[pyclass]
pub struct NativeFilterEngine {
    rules: Vec<Rule>,
    index: Index,
}

#[pymethods]
impl NativeFilterEngine {
    #[new]
    fn new(text: &str, compile: &Bound<'_, PyAny>) -> PyResult<Self> {
        let mut rules = Vec::new();
        for line in text.lines() {
            if let Some(rule) = parser::parse(line, compile)? {
                rules.push(rule);
            }
        }
        rules.sort_by_key(|r| !r.exception);
        let index = Index::build(&rules).map_err(pyo3::exceptions::PyValueError::new_err)?;
        Ok(Self { rules, index })
    }
    fn __len__(&self) -> usize {
        self.rules.len()
    }
    fn evaluate(
        &self,
        py: Python<'_>,
        url: &str,
        host: &str,
        req_type: &str,
        third: bool,
        compile: &Bound<'_, PyAny>,
    ) -> PyResult<(bool, Option<String>)> {
        let bit = type_bit(req_type);
        // Classify once per request, not once per eligible candidate.
        let ascii_url = url.is_ascii();
        // Lazily convert the URL to Python only when a regex needs it.
        let mut python_url = None;
        for id in self.index.candidates(url) {
            let rule = &self.rules[id];
            if !rule.eligible(host, third, bit) {
                continue;
            }
            let matched = match &rule.pattern {
                Pattern::Literal(s) if ascii_url => url.contains(s),
                Pattern::Domain(s) if ascii_url => domain_pattern(url, s),
                Pattern::Python(p) => {
                    let value =
                        python_url.get_or_insert_with(|| pyo3::types::PyString::new(py, url));
                    p.bind(py).call_method1("search", (&*value,))?.is_truthy()?
                }
                _ => {
                    let body = rule.raw.strip_prefix("@@").unwrap_or(&rule.raw).trim();
                    let source = body.split_once('$').map_or(body, |(s, _)| s).trim();
                    let p = compile.call1((source,))?;
                    if p.is_none() {
                        false
                    } else {
                        let value =
                            python_url.get_or_insert_with(|| pyo3::types::PyString::new(py, url));
                        p.call_method1("search", (&*value,))?.is_truthy()?
                    }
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
