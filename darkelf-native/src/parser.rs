// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

use crate::rules::{Pattern, Rule, type_bit};
use pyo3::prelude::*;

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
    "badfilter",
    "cookie",
];
const MARKERS: &[&str] = &[
    "##", "#@#", "#%#", "#@%#", "#$#", "#@$#", "#?#", "#@?#", "#$?#", "#@$?#", "#^#", "#@^#",
];

// Regex rules can contain dollar anchors and escaped slash delimiters.
// Only a closing, unescaped slash followed by options or end of input
// terminates a regex rule. Ordinary ABP rules retain their old splitting.
pub(crate) fn split_rule_options(body: &str) -> (&str, &str) {
    if body.starts_with('/') {
        let mut escaped = false;
        for (i, ch) in body.char_indices().skip(1) {
            if escaped {
                escaped = false;
                continue;
            }
            if ch == '\\' {
                escaped = true;
            } else if ch == '/' {
                let tail = &body[i + 1..];
                if tail.is_empty() {
                    return (body, "");
                }
                if let Some(options) = tail.strip_prefix('$') {
                    return (&body[..i + 1], options);
                }
            }
        }
    }
    body.split_once('$').unwrap_or((body, ""))
}

pub fn parse(line: &str) -> PyResult<Option<Rule>> {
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
    let (source, options) = split_rule_options(body);
    let source = source.trim();
    if source.is_empty()
        || (!exception
            && options.is_empty()
            && source.len() <= 2
            && source.bytes().all(|b| b.is_ascii_alphanumeric()))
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
            "third-party" | "3p" | "~1p" => third = true,
            "~third-party" | "1p" | "~3p" => first = true,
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
        let compiled = compile_pattern(source).map_err(pyo3::exceptions::PyValueError::new_err)?;
        Pattern::Regex(compiled)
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
        important: !exception && options.split(',').any(|o| o.trim() == "important"),
        pattern,
        token,
        allow,
        deny,
        party,
        types,
        excluded,
    }))
}

pub fn compile_pattern(source: &str) -> Result<fancy_regex::Regex, String> {
    let expression = if source.len() >= 2 && source.starts_with('/') && source.ends_with('/') {
        source[1..source.len() - 1].to_owned()
    } else {
        let domain = source.starts_with("||");
        let start = !domain && source.starts_with('|');
        let body = if domain {
            &source[2..]
        } else if start {
            &source[1..]
        } else {
            source
        };
        let end = body.ends_with('|');
        let body = body.strip_suffix('|').unwrap_or(body);
        let mut result = if domain {
            r"^(?:[^:/?#]+:)?//(?:[^/?#]*\.)?".to_owned()
        } else if start {
            "^".to_owned()
        } else {
            String::new()
        };
        for ch in body.chars() {
            match ch {
                '*' => result.push_str(".*"),
                '^' => result.push_str(r"(?:[^A-Za-z0-9_\-.%]|$)"),
                _ => result.push_str(&regex::escape(&ch.to_string())),
            }
        }
        if end {
            result.push('$');
        }
        result
    };
    fancy_regex::Regex::new(&format!("(?i){expression}"))
        .map_err(|e| format!("Unsupported pattern {source}: {e}"))
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn regex_anchor_and_escaped_slash() {
        let source = r"/^https:\/\/(www\.)?[a-z0-9-]+\.[a-z]+(\.[a-z]+)?\/[A-Z0-9]{6}\/$/";
        assert_eq!(split_rule_options(source), (source, ""));
        let re = compile_pattern(source).unwrap();
        assert!(re.is_match("https://example.com/ABC123/").unwrap());
        assert!(!re.is_match("https://example.com/ABC123/extra").unwrap());
    }

    #[test]
    fn regex_options_and_ordinary_rules() {
        assert_eq!(
            split_rule_options(r"/foo\/$/$script,third-party"),
            (r"/foo\/$/", "script,third-party")
        );
        assert_eq!(split_rule_options(r"/foo\$bar/"), (r"/foo\$bar/", ""));
        assert_eq!(split_rule_options(r"/foo\\/$image"), (r"/foo\\/", "image"));
        assert_eq!(
            split_rule_options("||ads.test^$image"),
            ("||ads.test^", "image")
        );
    }
}
