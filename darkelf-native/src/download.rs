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
