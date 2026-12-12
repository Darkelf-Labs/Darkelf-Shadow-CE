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
        "--enforce-webrtc-ip-permission-check "
    )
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
