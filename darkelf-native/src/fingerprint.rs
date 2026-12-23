// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

use pyo3::prelude::*;

/// Return the existing fingerprint hook source without changing browser-side behavior.
#[pyfunction]
pub fn fingerprint_script(kind: &str) -> PyResult<&'static str> {
    match kind {
        "hardware" => Ok(crate::strip_source_notice(include_str!(
            "fingerprint/hardware.js"
        ))),
        "webgl" => Ok(crate::strip_source_notice(include_str!(
            "fingerprint/webgl.js"
        ))),
        "audio" => Ok(crate::strip_source_notice(include_str!(
            "fingerprint/audio.js"
        ))),
        "battery" => Ok(crate::strip_source_notice(include_str!(
            "fingerprint/battery.js"
        ))),
        "font" => Ok(crate::strip_source_notice(include_str!(
            "fingerprint/font.js"
        ))),
        "concurrency" => Ok(crate::strip_source_notice(include_str!(
            "fingerprint/concurrency.js"
        ))),
        "environment" => Ok(crate::strip_source_notice(include_str!(
            "fingerprint/environment.js"
        ))),
        "letterboxing" => Ok(crate::strip_source_notice(include_str!(
            "fingerprint/letterboxing.js"
        ))),
        "webrtc" => Ok(crate::strip_source_notice(include_str!(
            "fingerprint/webrtc.js"
        ))),
        "webrtc_sdp" => Ok(crate::strip_source_notice(include_str!(
            "fingerprint/webrtc_sdp.js"
        ))),
        "geolocation" => Ok(crate::strip_source_notice(include_str!(
            "fingerprint/geolocation.js"
        ))),
        "human_verification" => Ok(crate::strip_source_notice(include_str!(
            "fingerprint/human_verification.js"
        ))),
        "resize_observer" => Ok(crate::strip_source_notice(include_str!(
            "fingerprint/resize_observer.js"
        ))),
        "youtube_environment" => Ok(crate::strip_source_notice(include_str!(
            "fingerprint/youtube_environment.js"
        ))),
        _ => Err(pyo3::exceptions::PyValueError::new_err(
            "Unknown fingerprint script",
        )),
    }
}

/// Serialize a string using Python json.dumps-compatible escaping.
fn privacy_json_string(value: &str) -> String {
    use std::fmt::Write as _;

    let mut out = String::from("\"");

    for ch in value.chars() {
        match ch {
            '"' => out.push_str("\\\""),
            '\\' => out.push_str("\\\\"),
            '\n' => out.push_str("\\n"),
            '\r' => out.push_str("\\r"),
            '\t' => out.push_str("\\t"),
            '\u{0008}' => out.push_str("\\b"),
            '\u{000c}' => out.push_str("\\f"),
            '\u{0020}'..='\u{007e}' => out.push(ch),
            _ => {
                let mut buffer = [0u16; 2];
                for unit in ch.encode_utf16(&mut buffer) {
                    write!(&mut out, "\\u{unit:04x}").expect("writing to String cannot fail");
                }
            }
        }
    }

    out.push('"');
    out
}

/// Preserve sorted domain ordering and JSON separators.
fn privacy_json_domains(mut domains: Vec<String>) -> String {
    domains.sort();

    let values = domains
        .iter()
        .map(|domain| privacy_json_string(domain))
        .collect::<Vec<_>>()
        .join(", ");

    format!("[{values}]")
}

/// Wrap privacy scripts with the original compatibility guard.
#[pyfunction]
pub fn privacy_guard_script(script_source: &str, domains: Vec<String>) -> String {
    let compat_json = privacy_json_domains(domains);

    format!(
        r####"
        (() => {{
            const __darkelfCompatDomains = {compat_json};
            const __darkelfMatches = (host) => {{
                host = (host || '').toLowerCase().replace(/\.$/, '');
                return __darkelfCompatDomains.some(
                    d => host === d || host.endsWith('.' + d)
                );
            }};

            let __darkelfCompat = __darkelfMatches(location.hostname);

            // Challenge/auth frames are commonly cross-origin.  Their referrer
            // still identifies the compatibility-mode first party.
            if (!__darkelfCompat && window !== window.top && document.referrer) {{
                try {{
                    __darkelfCompat = __darkelfMatches(
                        new URL(document.referrer).hostname
                    );
                }} catch (e) {{}}
            }}

            if (__darkelfCompat) {{
                // Injected privacy modifications are bypassed in this document.
                // Native engine protections, if present, are independent.
                return;
            }}

            {script_source}
        }})();
        "####
    )
}
