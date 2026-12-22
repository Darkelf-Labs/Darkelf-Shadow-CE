// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

use pyo3::{exceptions::PyValueError, prelude::*};
use std::{
    io::Read,
    net::{IpAddr, ToSocketAddrs},
    time::Duration,
};

// Conservative IPv4-only resolution. Reject special-use and mixed private answers.
fn public_ip(ip: IpAddr) -> bool {
    match ip {
        IpAddr::V4(ip) => {
            let [a, b, c, _] = ip.octets();
            !(a == 0
                || a == 10
                || a == 127
                || a >= 224
                || (a == 100 && (64..=127).contains(&b))
                || (a == 169 && b == 254)
                || (a == 172 && (16..=31).contains(&b))
                || (a == 192
                    && (b == 168 || (b == 0 && (c == 0 || c == 2)) || (b == 88 && c == 99)))
                || (a == 198 && (b == 18 || b == 19 || (b == 51 && c == 100)))
                || (a == 203 && b == 0 && c == 113))
        }
        IpAddr::V6(_) => false,
    }
}

fn fetch(url: &str, cap: usize) -> Result<String, String> {
    let url = reqwest::Url::parse(url).map_err(|e| e.to_string())?;
    if !matches!(url.scheme(), "http" | "https")
        || !url.username().is_empty()
        || url.password().is_some()
    {
        return Err("Unsafe subscription URL".into());
    }
    let host = url.host_str().ok_or("Missing host")?;
    if host == "localhost"
        || host == "localhost.localdomain"
        || host.ends_with(".local")
        || host.ends_with(".internal")
    {
        return Err("Internal subscription host".into());
    }
    let port = url.port_or_known_default().ok_or("Missing port")?;
    if port != if url.scheme() == "https" { 443 } else { 80 } {
        return Err("Nonstandard port".into());
    }
    let addresses: Vec<_> = (host, port)
        .to_socket_addrs()
        .map_err(|e| e.to_string())?
        .filter(|a| a.is_ipv4())
        .collect();
    if addresses.is_empty() || addresses.iter().any(|a| !public_ip(a.ip())) {
        return Err("No safe IPv4 resolution".into());
    }
    let client = reqwest::blocking::Client::builder()
        .no_proxy()
        .redirect(reqwest::redirect::Policy::none())
        .timeout(Duration::from_secs(15))
        .resolve_to_addrs(host, &addresses)
        .build()
        .map_err(|e| e.to_string())?;
    let response = client
        .get(url)
        .header("User-Agent", "Darkelf/1.0 (EasyList Fetcher)")
        .header("Accept", "text/plain,*/*")
        .send()
        .map_err(|e| e.to_string())?;
    if response.status().as_u16() != 200 {
        return Err(format!("HTTP {}", response.status()));
    }
    let mut data = Vec::new();
    response
        .take(cap.saturating_add(1) as u64)
        .read_to_end(&mut data)
        .map_err(|e| e.to_string())?;
    if data.len() > cap {
        return Err("List exceeds size cap".into());
    }
    Ok(String::from_utf8_lossy(&data).into_owned())
}

#[pyfunction]
pub fn download_filter_list(py: Python<'_>, url: String, cap: usize) -> PyResult<String> {
    py.detach(move || fetch(&url, cap))
        .map_err(PyValueError::new_err)
}

#[pyfunction]
pub fn subscription_cache_name(url: &str) -> String {
    use sha2::{Digest, Sha256};
    let digest = crate::digest_hex::lower_hex(&Sha256::digest(url.as_bytes()));
    format!("{}.txt", &digest[..16])
}

#[pyfunction]
pub fn subscription_unique_urls(urls: Vec<String>) -> Vec<String> {
    let mut seen = std::collections::HashSet::new();
    urls.into_iter()
        .filter(|url| seen.insert(url.clone()))
        .collect()
}

// Match Python's UTF-8 errors="ignore" cache decoding and universal newlines.
fn decode_cache(mut bytes: &[u8]) -> String {
    let mut result = String::new();
    loop {
        match std::str::from_utf8(bytes) {
            Ok(text) => {
                result.push_str(text);
                break;
            }
            Err(error) => {
                let valid = error.valid_up_to();
                if let Ok(text) = std::str::from_utf8(&bytes[..valid]) {
                    result.push_str(text);
                }
                match error.error_len() {
                    Some(size) => bytes = &bytes[valid + size..],
                    None => break,
                }
            }
        }
    }
    result.replace("\r\n", "\n").replace('\r', "\n")
}

#[pyfunction]
pub fn subscription_fetch_cached(
    py: Python<'_>,
    url: String,
    path: String,
    refresh: bool,
    allowed: bool,
    cap: usize,
) -> PyResult<(String, Option<String>)> {
    py.detach(move || fetch_cached(&url, &path, refresh, allowed, cap))
}

fn fetch_cached(
    url: &str,
    path: &str,
    refresh: bool,
    allowed: bool,
    cap: usize,
) -> PyResult<(String, Option<String>)> {
    let mut warning = None;
    if refresh {
        if !allowed {
            return Ok((String::new(), None));
        }
        match fetch(url, cap) {
            Ok(text) => match crate::cache::write_compiled_filter(path, &text) {
                Ok(()) => return Ok((text, None)),
                Err(error) => warning = Some(error.to_string()),
            },
            Err(error) => warning = Some(error),
        }
    }
    if std::path::Path::new(path).exists() {
        let bytes = std::fs::read(path)?;
        Ok((decode_cache(&bytes), warning))
    } else {
        Ok((String::new(), warning))
    }
}

// Darkelf site-boundary policy v1 (independently researched 2026-10-01).
// This is a curated filter-classification policy, NOT a complete worldwide
// public suffix list. No PSL data is embedded, downloaded, or parsed here.
// Unknown namespaces retain the complete hostname; that can cause additional
// third-party blocking between related subdomains. Missing private hosting
// boundaries under a supported suffix can still group unrelated tenants.
// Do not use this policy for cookies, certificate validation, or access control.
// Extend only after checking registry/provider documentation, including any
// nested registration or tenant boundaries. Keep provenance beside each group.
// Registries that document ordinary registrations directly below these roots:
// https://www.verisign.com/domain-names/ (.com/.net)
// https://pir.org/our-domains/org-domain/
// https://www.registry.google/domains/dev/
// https://www.registry.google/domains/app/
// Registry namespaces and independently documented shared hosting boundaries.
// Longest matching boundary wins; tuples avoid parsing any external list.
#[pyfunction]
pub fn filter_site_key(host: &str) -> String {
    if host.is_empty() {
        return String::new();
    }
    let labels: Vec<&str> = host.split('.').collect();
    if labels.contains(&"") {
        return host.to_owned();
    }
    let count = labels.len();
    if count >= 2 {
        let suffix = labels[count - 2..].join(".");
        if matches!(
            suffix.as_str(),
            "co.uk"
                | "org.uk"
                | "me.uk"
                | "ltd.uk"
                | "net.uk"
                | "plc.uk"
                | "com.au"
                | "net.au"
                | "org.au"
                | "id.au"
                | "asn.au"
                | "ac.nz"
                | "co.nz"
                | "geek.nz"
                | "gen.nz"
                | "kiwi.nz"
                | "maori.nz"
                | "net.nz"
                | "org.nz"
                | "school.nz"
                | "com.vn"
                | "net.vn"
                | "biz.vn"
                | "ai.vn"
                | "edu.vn"
                | "gov.vn"
                | "org.vn"
                | "ac.vn"
                | "health.vn"
                | "int.vn"
                | "github.io"
                | "pages.dev"
                | "vercel.app"
                | "netlify.app"
        ) {
            return labels[count.saturating_sub(3)..].join(".");
        }
    }
    if matches!(labels[count - 1], "com" | "net" | "org" | "dev" | "app") {
        return labels[count.saturating_sub(2)..].join(".");
    }
    host.to_owned()
}

// Keep Python URL preflight intact; run only approved plans on native workers.
type SubscriptionPlan = (String, String, bool, bool, usize);
type SubscriptionResult = (String, Option<String>);

#[pyfunction]
pub fn subscription_fetch_batch(
    py: Python<'_>,
    plans: Vec<SubscriptionPlan>,
) -> PyResult<Vec<SubscriptionResult>> {
    py.detach(move || {
        let mut results = Vec::with_capacity(plans.len());
        for chunk in plans.chunks(4) {
            let batch = std::thread::scope(|scope| {
                let handles: Vec<_> = chunk
                    .iter()
                    .map(|(url, path, refresh, allowed, cap)| {
                        scope.spawn(move || fetch_cached(url, path, *refresh, *allowed, *cap))
                    })
                    .collect();
                handles
                    .into_iter()
                    .map(|handle| {
                        handle.join().map_err(|_| {
                            pyo3::exceptions::PyRuntimeError::new_err(
                                "Subscription worker panicked",
                            )
                        })?
                    })
                    .collect::<PyResult<Vec<_>>>()
            })?;
            results.extend(batch);
        }
        Ok(results)
    })
}

// Restore original URL order and duplicates; omit empty subscription texts.
type OrderedSubscriptions = (Vec<String>, Vec<(String, String)>);

fn order_subscription_results(
    urls: &[String],
    unique_urls: &[String],
    results: Vec<SubscriptionResult>,
) -> PyResult<OrderedSubscriptions> {
    if unique_urls.len() != results.len() {
        return Err(PyValueError::new_err("Subscription result count mismatch"));
    }
    let mut texts = std::collections::HashMap::new();
    let mut warnings = Vec::new();
    for (url, (text, warning)) in unique_urls.iter().zip(results) {
        if let Some(warning) = warning {
            warnings.push((url.clone(), warning));
        }
        texts.insert(url, text);
    }
    let mut ordered = Vec::new();
    for url in urls {
        let text = texts
            .get(url)
            .ok_or_else(|| PyValueError::new_err("Missing subscription result"))?;
        if !text.is_empty() {
            ordered.push(text.clone());
        }
    }
    Ok((ordered, warnings))
}

#[pyfunction]
pub fn subscription_fetch_ordered(
    py: Python<'_>,
    urls: Vec<String>,
    plans: Vec<SubscriptionPlan>,
) -> PyResult<OrderedSubscriptions> {
    let unique_urls: Vec<String> = plans.iter().map(|plan| plan.0.clone()).collect();
    let results = subscription_fetch_batch(py, plans)?;
    order_subscription_results(&urls, &unique_urls, results)
}

#[cfg(test)]
mod ordered_subscription_tests {
    use super::*;

    #[test]
    fn preserves_duplicates_and_warning_order() {
        let a = String::from("a");
        let b = String::from("b");
        let c = String::from("c");
        let (texts, warnings) = order_subscription_results(
            &[a.clone(), b.clone(), a.clone(), c.clone()],
            &[a.clone(), b.clone(), c.clone()],
            vec![
                (String::from("rules"), Some(String::from("cached"))),
                (String::new(), Some(String::from("missing"))),
                (String::from("other"), None),
            ],
        )
        .unwrap();
        assert_eq!(texts, vec!["rules", "rules", "other"]);
        assert_eq!(
            warnings,
            vec![(a, String::from("cached")), (b, String::from("missing"))]
        );
    }
}
