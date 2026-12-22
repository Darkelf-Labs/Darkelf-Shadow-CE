// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

use fancy_regex::Regex;

pub enum Pattern {
    Literal(String),
    Domain(String),
    Regex(Regex),
}

pub struct Rule {
    pub raw: String,
    pub exception: bool,
    pub important: bool,
    pub pattern: Pattern,
    pub token: Option<String>,
    pub allow: Vec<String>,
    pub deny: Vec<String>,
    pub party: i8,
    pub types: u16,
    pub excluded: u16,
}

pub fn type_bit(name: &str) -> u16 {
    match name {
        "script" => 1 << 0,
        "xmlhttprequest" | "xhr" => 1 << 1,
        "subdocument" => 1 << 2,
        "image" => 1 << 3,
        "stylesheet" | "css" => 1 << 4,
        "font" => 1 << 5,
        "media" => 1 << 6,
        "ping" => 1 << 7,
        "websocket" => 1 << 8,
        "worker" => 1 << 9,
        "serviceworker" => 1 << 10,
        "object" => 1 << 11,
        "other" => 1 << 12,
        _ => 0,
    }
}

pub fn domain_matches(host: &str, domain: &str) -> bool {
    host == domain
        || host
            .strip_suffix(domain)
            .is_some_and(|prefix| prefix.ends_with('.'))
}

impl Rule {
    pub fn eligible(&self, host: &str, third: bool, bit: u16) -> bool {
        (self.party == 0 || (self.party == 1) == third)
            && self.excluded & bit == 0
            && (self.types == 0 || self.types & bit != 0)
            && (self.allow.is_empty() || self.allow.iter().any(|d| domain_matches(host, d)))
            && !self.deny.iter().any(|d| domain_matches(host, d))
    }
}

pub fn domain_pattern(url: &str, literal: &str) -> bool {
    let tail = if let Some(tail) = url.strip_prefix("//") {
        tail
    } else {
        let Some(colon) = url.find(':') else {
            return false;
        };
        if colon == 0 || url[..colon].contains(['/', '?', '#']) {
            return false;
        }
        let Some(tail) = url[colon..].strip_prefix("://") else {
            return false;
        };
        tail
    };
    let limit = tail.find(['/', '?', '#']).unwrap_or(tail.len());
    // Advance by one byte to preserve overlapping ASCII matches.
    let mut start = 0;
    while let Some(relative) = tail[start..].find(literal) {
        let at = start + relative;
        if at > limit {
            break;
        }
        let end = at + literal.len();
        if (at == 0 || tail.as_bytes()[at - 1] == b'.')
            && (end == tail.len()
                || !matches!(tail.as_bytes()[end], b'A'..=b'Z' | b'a'..=b'z' | b'0'..=b'9' | b'_' | b'-' | b'.' | b'%'))
        {
            return true;
        }
        start = at + 1;
    }
    false
}
