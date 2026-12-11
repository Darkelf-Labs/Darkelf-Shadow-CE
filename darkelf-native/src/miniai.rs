use pyo3::prelude::*;
use regex::Regex;
use std::sync::LazyLock;

#[pyfunction]
pub fn sentinel_domain_matches(domain: &str, candidate: &str) -> bool {
    if domain.is_empty() || candidate.is_empty() {
        return false;
    }
    let domain = domain.trim_matches('.');
    let candidate = candidate.trim_matches('.');
    domain == candidate
        || domain
            .strip_suffix(candidate)
            .is_some_and(|p| p.ends_with('.'))
}

#[pyfunction]
pub fn sentinel_high_risk_tld(domain: &str, tlds: Vec<String>) -> bool {
    let host = domain.split(':').next().unwrap_or("").trim_matches('.');
    host.rfind('.')
        .is_some_and(|i| tlds.iter().any(|t| t == &host[i..]))
}

#[pyfunction]
pub fn sentinel_token_present(haystack: &str, token: &str) -> bool {
    if haystack.is_empty() || token.is_empty() {
        return false;
    }
    let sep = |c: char| "/?&=#:.-_+".contains(c);
    haystack.char_indices().any(|(i, _)| {
        haystack[i..].starts_with(token)
            && (i == 0 || haystack[..i].chars().next_back().is_some_and(sep))
            && (i + token.len() == haystack.len()
                || haystack[i + token.len()..].chars().next().is_some_and(sep))
    })
}

static PATTERNS: LazyLock<Vec<(Regex, &'static str)>> = LazyLock::new(|| {
    [
        (r"(?:\bunion\b\s+\bselect\b|\bor\b\s+1\s*=\s*1\b|\bdrop\b\s+\btable\b|\binsert\b\s+\binto\b)", "critical"),
        (r"(?:<script\b|javascript:|\bonerror\s*=)", "high"),
        (r"(?:\.\./|\.\.\\|%2e%2e)", "critical"),
        (r"(?:;|\|\||&&)\s*(?:whoami|ls|cat|bash|cmd(?:\.exe)?)\b", "critical"),
    ].into_iter().filter_map(|(pattern, risk)| Regex::new(&format!("(?i){pattern}")).ok().map(|r| (r, risk))).collect()
});

#[pyfunction]
pub fn sentinel_regex_hits(focus: &str) -> Vec<&'static str> {
    PATTERNS
        .iter()
        .filter(|(r, _)| r.is_match(focus))
        .map(|(_, risk)| *risk)
        .collect()
}
