// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

//! Exact host and dot-boundary suffix candidates, preserving domain matching semantics.
pub(crate) fn suffixes(host: &str) -> impl Iterator<Item = &str> {
    std::iter::once(host).chain(host.match_indices('.').map(move |(i, _)| &host[i + 1..]))
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn boundaries() {
        assert_eq!(
            suffixes("a.example.com").collect::<Vec<_>>(),
            vec!["a.example.com", "example.com", "com"]
        );
        assert!(!suffixes("notexample.com").any(|h| h == "example.com"));
    }
}
