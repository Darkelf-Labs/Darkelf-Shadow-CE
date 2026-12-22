// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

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

/// Batch passive URL indicators, retaining the Python caller's ordering and state.
#[pyfunction]
pub fn sentinel_passive_hits(
    focus: &str,
    path: &str,
    query: &str,
    url: &str,
    fingerprint_keys: Vec<String>,
) -> (bool, bool, bool, bool, Vec<String>) {
    let malware = [
        "malware",
        "virus",
        "trojan",
        "ransomware",
        "backdoor",
        "cryptolocker",
        "wannacry",
    ]
    .iter()
    .any(|t| sentinel_token_present(focus, t))
        || (query.contains("c2") && (path.contains("panel") || path.contains("gate")));
    let exploit = ["shellcode", "metasploit", "exploit-db", "cve-", "0day"]
        .iter()
        .any(|t| focus.contains(*t));
    let phishing = [
        "verify-account",
        "suspended-account",
        "confirm-identity",
        "urgent-action",
    ]
    .iter()
    .any(|t| focus.contains(*t))
        || sentinel_token_present(focus, "phish");
    let tracker = [
        "tracker",
        "analytics",
        "beacon",
        "doubleclick",
        "facebook.net",
        "clearurls",
        "adguard",
    ]
    .iter()
    .any(|t| url.contains(*t));
    let fp_focus = if focus.is_empty() { url } else { focus };
    let hits = fingerprint_keys
        .into_iter()
        .filter(|k| {
            sentinel_token_present(fp_focus, k)
                || (matches!(k.as_str(), "webgl" | "webrtc" | "canvas")
                    && fp_focus.contains(k.as_str()))
        })
        .collect();
    (malware, exploit, phishing, tracker, hits)
}

#[cfg(test)]
mod passive_tests {
    use super::*;
    #[test]
    fn passive_indicators() {
        let keys = vec!["canvas".to_owned(), "audio".to_owned()];
        let result = sentinel_passive_hits(
            "/canvas?x=phish",
            "/canvas",
            "x=phish",
            "https://example.org/canvas?x=phish",
            keys,
        );
        assert_eq!(
            result,
            (false, false, true, false, vec!["canvas".to_owned()])
        );
    }
}

/// Ordered intrusion matches; preserve caller-configured patterns and tools.
type IntrusionHits = (Vec<(String, String)>, Vec<String>, Vec<&'static str>);

#[pyfunction]
pub fn sentinel_intrusion_hits(
    focus: &str,
    tool_focus: &str,
    patterns: Vec<(String, Vec<String>)>,
    tools: Vec<String>,
) -> IntrusionHits {
    let mut hits = Vec::new();
    for (category, entries) in patterns {
        for pattern in entries {
            if focus.contains(pattern.as_str()) {
                hits.push((category.clone(), pattern));
            }
        }
    }
    let tools = tools
        .into_iter()
        .filter(|tool| sentinel_token_present(tool_focus, tool))
        .collect();
    (hits, tools, sentinel_regex_hits(focus))
}

#[cfg(test)]
mod intrusion_tests {
    use super::*;
    #[test]
    fn preserves_order_and_token_boundaries() {
        let result = sentinel_intrusion_hits(
            "/example?alpha=beta",
            "/example&alpha=beta",
            vec![("first".into(), vec!["beta".into(), "alpha".into()])],
            vec!["alpha".into(), "alp".into()],
        );
        assert_eq!(
            result.0,
            vec![
                ("first".into(), "beta".into()),
                ("first".into(), "alpha".into())
            ]
        );
        assert_eq!(result.1, vec!["alpha".to_owned()]);
        assert!(result.2.is_empty());
    }
}
