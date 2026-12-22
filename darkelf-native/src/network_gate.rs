// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

use pyo3::prelude::*;

#[pyfunction]
pub fn interceptor_scheme_action(scheme: &str) -> u8 {
    match scheme {
        "data" | "about" | "chrome" | "qrc" | "blob" | "view-source" => 1,
        "file" => 2,
        _ => 0,
    }
}

#[pyfunction]
pub fn interceptor_tracking_keys() -> Vec<&'static str> {
    vec![
        "utm_source",
        "utm_medium",
        "utm_campaign",
        "utm_term",
        "utm_content",
        "fbclid",
        "gclid",
        "mc_eid",
    ]
}

#[pyfunction]
pub fn interceptor_resource_types() -> Vec<(&'static str, &'static str)> {
    vec![
        ("ResourceTypeMainFrame", "document"),
        ("ResourceTypeSubFrame", "subdocument"),
        ("ResourceTypeScript", "script"),
        ("ResourceTypeStylesheet", "stylesheet"),
        ("ResourceTypeImage", "image"),
        ("ResourceTypeXhr", "xmlhttprequest"),
        ("ResourceTypeFontResource", "font"),
        ("ResourceTypeMedia", "media"),
        ("ResourceTypePing", "ping"),
        ("ResourceTypeWebSocket", "websocket"),
        ("ResourceTypeWorker", "worker"),
        ("ResourceTypeSharedWorker", "worker"),
        ("ResourceTypeServiceWorker", "serviceworker"),
        ("ResourceTypeCspReport", "csp_report"),
        ("ResourceTypePrefetch", "prefetch"),
        ("ResourceTypeSubResource", "other"),
        ("ResourceTypeObject", "object"),
        ("ResourceTypeFavicon", "image"),
        ("ResourceTypeJson", "xmlhttprequest"),
    ]
}

#[pyfunction]
pub fn interceptor_locale_region(
    scheme: &str,
    host: &str,
    path: &str,
    main_frame: bool,
) -> Option<&'static str> {
    if !main_frame {
        return None;
    }
    if host == "youtube.com" || host.ends_with(".youtube.com") {
        return Some("US");
    }
    if matches!(scheme, "http" | "https")
        && matches!(host, "google.com" | "www.google.com")
        && matches!(path, "" | "/" | "/search" | "/webhp")
    {
        return Some("us");
    }
    None
}
