use crate::rules::{Pattern, Rule, type_bit};
use pyo3::prelude::*;

const UNSUPPORTED: &[&str] = &[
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
    "badfilter",
    "cookie",
];
const MARKERS: &[&str] = &[
    "##", "#@#", "#%#", "#@%#", "#$#", "#@$#", "#?#", "#@?#", "#$?#", "#@$?#", "#^#", "#@^#",
];

pub fn parse(line: &str, compile: &Bound<'_, PyAny>) -> PyResult<Option<Rule>> {
    let raw = line.trim();
    if raw.is_empty()
        || raw.starts_with('!')
        || (raw.starts_with('[') && raw.ends_with(']'))
        || MARKERS.iter().any(|m| raw.contains(m))
    {
        return Ok(None);
    }
    let exception = raw.starts_with("@@");
    let body = raw.strip_prefix("@@").unwrap_or(raw).trim();
    let (source, options) = body.split_once('$').unwrap_or((body, ""));
    let source = source.trim();
    if source.is_empty() {
        return Ok(None);
    }
    // Reject globally scoped one- or two-character ASCII word blockers.
    // Keep exceptions, scoped rules, anchors and regexes unchanged.
    if !exception
        && options.split(',').all(|opt| opt.trim().is_empty())
        && source.len() <= 2
        && source.bytes().all(|c| c.is_ascii_alphanumeric())
    {
        return Ok(None);
    }

    let mut domain = None;
    let mut types = 0;
    let mut excluded = 0;
    let mut third = false;
    let mut first = false;
    for opt in options.split(',').map(str::trim).filter(|s| !s.is_empty()) {
        let (key, value) = opt
            .split_once('=')
            .map_or((opt, None), |(k, v)| (k.trim(), Some(v.trim())));
        if UNSUPPORTED.contains(&key) {
            return Ok(None);
        }
        match key {
            "domain" => domain = Some(value),
            "third-party" => third = true,
            "~third-party" => first = true,
            _ => {
                if let Some(t) = key.strip_prefix('~') {
                    excluded |= type_bit(t);
                } else {
                    types |= type_bit(key);
                }
            }
        }
    }
    let pattern = if source.is_ascii()
        && source.starts_with("||")
        && source.ends_with('^')
        && source.len() > 3
        && source[2..source.len() - 1]
            .bytes()
            .all(|c| c.is_ascii_alphanumeric() || b"._%-".contains(&c))
    {
        Pattern::Domain(source[2..source.len() - 1].to_ascii_lowercase())
    } else if source.is_ascii()
        && !source.contains(['*', '^', '|'])
        && !(source.len() >= 2 && source.starts_with('/') && source.ends_with('/'))
    {
        Pattern::Literal(source.to_ascii_lowercase())
    } else {
        let compiled = compile.call1((source,))?;
        if compiled.is_none() {
            return Ok(None);
        }
        Pattern::Python(compiled.unbind())
    };
    let mut allow = Vec::new();
    let mut deny = Vec::new();
    if let Some(Some(domains)) = domain {
        for d in domains.split('|').map(str::trim).filter(|d| !d.is_empty()) {
            if let Some(d) = d.strip_prefix('~') {
                deny.push(d.to_lowercase());
            } else {
                allow.push(d.to_lowercase());
            }
        }
    } else if domain.is_some() {
        return Err(pyo3::exceptions::PyValueError::new_err(
            "domain option requires value",
        ));
    }
    let party = if third {
        1
    } else if first {
        -1
    } else {
        0
    };
    let token = if source.len() >= 2 && source.starts_with('/') && source.ends_with('/') {
        None
    } else {
        let core = source
            .strip_prefix("||")
            .or_else(|| source.strip_prefix('|'))
            .unwrap_or(source);
        let core = core.strip_suffix('|').unwrap_or(core);
        let mut best = String::new();
        let mut best_len = 0;
        for part in core.split(['*', '^', '|']) {
            let part = part.trim().to_lowercase();
            let len = part.chars().count();
            if len > best_len {
                best_len = len;
                best = part;
            }
        }
        (best_len >= 5).then_some(best)
    };
    Ok(Some(Rule {
        raw: raw.into(),
        exception,
        pattern,
        token,
        allow,
        deny,
        party,
        types,
        excluded,
    }))
}
