// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

use pyo3::exceptions::PyValueError;
use pyo3::prelude::*;

#[pyfunction]
pub fn startup_url(args: Vec<String>) -> Option<String> {
    args.into_iter()
        .find(|arg| arg.starts_with("http://") || arg.starts_with("https://"))
}

#[pyfunction]
pub fn chromium_startup_flags() -> &'static str {
    concat!(
        "--disable-sync ",
        "--metrics-recording-only ",
        "--no-first-run ",
        "--disable-breakpad ",
        "--autoplay-policy=no-user-gesture-required ",
        "--force-webrtc-ip-handling-policy=disable_non_proxied_udp ",
        "--enforce-webrtc-ip-permission-check"
    )
}

// Keep configuration deterministic and reject unknown external switches.
#[pyfunction]
pub fn configure_chromium_flags(existing: &str, http2_enabled: bool) -> PyResult<String> {
    let mut flags: Vec<&str> = chromium_startup_flags().split_whitespace().collect();
    if !http2_enabled {
        flags.push("--disable-http2");
    }
    for flag in existing.split_whitespace() {
        let allowed = matches!(
            flag,
            "--disable-http2"
                | "--disable-quic"
                | "--disable-gpu"
                | "--disable-accelerated-video-decode"
                | "--enable-logging=stderr"
                | "--vmodule=*media*=2,*demuxer*=2,*decoder*=2"
        ) || flag
            .strip_prefix("--log-net-log=")
            .is_some_and(|path| !path.is_empty() && !path.contains(['\"', '\'', '\0']));
        if flags.contains(&flag) {
            continue;
        }
        if !allowed || (http2_enabled && flag == "--disable-http2") {
            return Err(PyValueError::new_err(
                "Unsupported or conflicting Chromium startup flag",
            ));
        }
        if flag.starts_with("--log-net-log=")
            && flags
                .iter()
                .any(|value| value.starts_with("--log-net-log="))
        {
            return Err(PyValueError::new_err("Conflicting network log paths"));
        }
        flags.push(flag);
    }
    Ok(flags.join(" "))
}

// Called once by the CLI before importing Qt. Use CPython's environment mapping
// rather than unsafe Rust std::env::set_var in an embedded interpreter.
#[pyfunction]
pub fn initialize_chromium_flags(py: Python<'_>) -> PyResult<String> {
    let environ = py.import("os")?.getattr("environ")?;
    let existing: String = environ
        .call_method1("get", ("QTWEBENGINE_CHROMIUM_FLAGS", ""))?
        .extract()?;
    let mode: String = environ
        .call_method1("get", ("DARKELF_HTTP2", "auto"))?
        .extract()?;
    let http2_enabled = match mode.as_str() {
        "auto" => !existing
            .split_whitespace()
            .any(|flag| flag == "--disable-http2"),
        "enabled" => true,
        "disabled" => false,
        _ => {
            return Err(PyValueError::new_err(
                "DARKELF_HTTP2 must be auto, enabled or disabled",
            ));
        }
    };
    let flags = configure_chromium_flags(&existing, http2_enabled)?;
    environ.set_item("QTWEBENGINE_CHROMIUM_FLAGS", &flags)?;
    Ok(flags)
}

#[pyfunction]
pub fn startup_web_settings() -> Vec<(&'static str, bool)> {
    vec![
        ("LocalStorageEnabled", true),
        ("PluginsEnabled", false),
        ("HyperlinkAuditingEnabled", false),
        ("JavascriptCanOpenWindows", false),
        ("JavascriptCanAccessClipboard", false),
        ("LocalContentCanAccessRemoteUrls", false),
        ("LocalContentCanAccessFileUrls", false),
        ("FullScreenSupportEnabled", true),
    ]
}

#[pyfunction]
pub fn startup_accept_language() -> &'static str {
    "en-US,en;q=0.9"
}
