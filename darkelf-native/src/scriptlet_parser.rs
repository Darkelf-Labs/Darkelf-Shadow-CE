// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

//! Conservative subset of upstream +js syntax; never executes list text.
#[derive(Debug, PartialEq, Eq)]
pub(crate) struct Rule {
    pub domains: Vec<String>,
    pub excluded: Vec<String>,
    pub exception: bool,
    pub name: String,
    pub args: Vec<String>,
}

pub(crate) fn parse(line: &str) -> Option<Rule> {
    let (scope, body, exception) = if let Some((a, b)) = line.split_once("#@#+js(") {
        (a, b, true)
    } else {
        let (a, b) = line.split_once("##+js(")?;
        (a, b, false)
    };
    let body = body.strip_suffix(')')?;
    if body.len() > 1024 || body.contains(&['\\', '\'', '"', '(', ')'][..]) {
        return None;
    }
    let mut parts = body.split(',').map(str::trim);
    let name = parts.next()?.trim_end_matches(".js").to_owned();
    let args = parts.map(str::to_owned).collect();
    let mut domains = Vec::new();
    let mut excluded = Vec::new();
    for item in scope.split(',') {
        let domain = item.trim_start_matches('~').to_ascii_lowercase();
        if !domain.contains('.')
            || domain
                .split('.')
                .any(|s| s.is_empty() || !s.bytes().all(|b| b.is_ascii_alphanumeric() || b == b'-'))
        {
            return None;
        }
        if item.starts_with('~') {
            excluded.push(domain);
        } else {
            domains.push(domain);
        }
    }
    if domains.is_empty() {
        return None;
    }
    Some(Rule {
        domains,
        excluded,
        exception,
        name,
        args,
    })
}

impl Rule {
    pub fn matches(&self, host: &str) -> bool {
        self.domains
            .iter()
            .any(|d| crate::url_policy::is_domain(host, d))
            && !self
                .excluded
                .iter()
                .any(|d| crate::url_policy::is_domain(host, d))
    }
}
