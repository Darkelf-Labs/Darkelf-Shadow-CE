// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

use pyo3::prelude::*;
use std::net::IpAddr;

#[pyfunction]
pub fn is_domain(host: &str, domain: &str) -> bool {
    let host = host.to_lowercase();
    let domain = domain.to_lowercase();
    let host = host.trim_matches('.');
    let domain = domain.trim_matches('.');
    host == domain || host.strip_suffix(domain).is_some_and(|p| p.ends_with('.'))
}

#[pyfunction]
pub fn local_host_allowed(host: &str) -> bool {
    let host = host.to_lowercase();
    let host = host.trim_end_matches('.');
    if host == "localhost" {
        return true;
    }
    match host.parse::<IpAddr>() {
        Ok(IpAddr::V4(ip)) => ip.is_loopback() || ip.is_private(),
        Ok(IpAddr::V6(ip)) => ip.is_loopback(),
        Err(_) => false,
    }
}

// Qt remains responsible for URL parsing and serialization.
#[pyfunction]
pub fn strip_tracking_query(query: &str, params: Vec<String>) -> String {
    query
        .split('&')
        .filter(|part| {
            !part
                .split_once('=')
                .is_some_and(|(key, _)| params.iter().any(|param| param == key))
        })
        .collect::<Vec<_>>()
        .join("&")
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn domain_boundaries() {
        assert!(is_domain("WWW.Example.com.", "example.com"));
        assert!(!is_domain("fakeexample.com", "example.com"));
    }

    #[test]
    fn local_addresses() {
        assert!(local_host_allowed("192.168.1.1"));
        assert!(local_host_allowed("::1"));
        assert!(!local_host_allowed("10.tracker.example"));
        assert!(!local_host_allowed("169.254.169.254"));
    }

    #[test]
    fn query_preservation() {
        assert_eq!(
            strip_tracking_query("a=%26&utm_source=x&a=2&flag", vec!["utm_source".into()]),
            "a=%26&a=2&flag"
        );
    }
}
