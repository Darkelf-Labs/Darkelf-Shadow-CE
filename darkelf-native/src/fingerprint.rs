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
pub(crate) fn privacy_json_string(value: &str) -> String {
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

/// Generate the original canvas protection script in the native backend.
/// Qt remains responsible for registering the generated JavaScript.
#[pyfunction]
pub fn privacy_canvas_script(
    seed: u32,
    mut trusted_domains: Vec<String>,
    mut session_domains: Vec<String>,
) -> String {
    trusted_domains.sort();
    trusted_domains.dedup();

    session_domains.sort();
    session_domains.dedup();

    let trusted_json = privacy_json_domains(trusted_domains);
    let session_json = privacy_json_domains(session_domains);

    format!(
        "\n        (() => {{\n            // Install once per JS world/document to prevent repeated attempts\n            // to redefine non-configurable canvas methods.\n            if (window.__darkelf_canvas_protection_installed) return;\n            try {{\n                Object.defineProperty(window, \"__darkelf_canvas_protection_installed\", {{\n                    value: true, configurable: false, enumerable: false\n                }});\n            }} catch (e) {{\n                if (window.__darkelf_canvas_protection_installed) return;\n                window.__darkelf_canvas_protection_installed = true;\n            }}\n\n            // Trusted sites receive normal/native canvas behavior.\n            const trustedDomains = {trusted_json};\n            const currentHost = (location.hostname || \"\").toLowerCase().replace(/\\.$/, \"\");\n            const isTrusted = trustedDomains.some(\n                d => currentHost === d || currentHost.endsWith(\".\" + d)\n            );\n            const sessionTrustedHosts = {session_json};\n            if (isTrusted || sessionTrustedHosts.includes(currentHost)) {{\n                console.log(\"[DarkelfAI] Canvas JS protection bypassed for TRUSTED site: \" + currentHost);\n                return;\n            }}\n\n            // Per-tab random seed, provided by Python\n            const tabSeed = {seed};\n\n            // Per-domain hash\n            function hashString(str) {{\n                let h = 2166136261;\n                for (let i = 0; i < str.length; i++) {{\n                    h ^= str.charCodeAt(i);\n                    h = Math.imul(h, 16777619);\n                }}\n                return h >>> 0;\n            }}\n            const domainHash = hashString(location.hostname);\n\n            // FINAL seed is combination of tabSeed and domainHash\n            const seed = tabSeed ^ domainHash;\n\n            function pixelNoise(seed, index) {{\n                let x = seed ^ index;\n                x = Math.imul(x ^ (x >>> 15), 0x85ebca6b);\n                x = Math.imul(x ^ (x >>> 13), 0xc2b2ae35);\n                x = x ^ (x >>> 16);\n                return (x & 0xff);\n            }}\n\n            function applyNoise(imageData) {{\n                const data = imageData.data;\n                for (let i = 0; i < data.length; i++) {{\n                    const n = (pixelNoise(seed, i) % 12) - 4;\n                    data[i] = Math.min(255, Math.max(0, data[i] + n));\n                }}\n            }}\n\n            function cloneImageData(ctx, src) {{\n                const copy = ctx.createImageData(src.width, src.height);\n                copy.data.set(src.data);\n                return copy;\n            }}\n\n            function reportReadback(method) {{\n                try {{\n                    const key = \"__darkelf_canvas_reported_\" + method;\n                    if (!window[key]) {{\n                        window[key] = true;\n                        console.warn(\"[DarkelfAI] CANVAS_READBACK_ATTEMPT:\" + method + \":\" + currentHost);\n                    }}\n                }} catch (e) {{}}\n            }}\n\n            function safePatch(proto, method, wrapper) {{\n                try {{\n                    if (!proto || typeof proto[method] !== \"function\") return false;\n                    const marker = \"__darkelf_canvas_\" + method + \"_patched\";\n                    if (proto[marker]) return true;\n\n                    const desc = Object.getOwnPropertyDescriptor(proto, method);\n                    if (desc && desc.configurable === false) return false;\n\n                    const original = proto[method];\n                    Object.defineProperty(proto, method, {{\n                        value: wrapper(original),\n                        configurable: false,\n                        writable: false\n                    }});\n                    try {{\n                        Object.defineProperty(proto, marker, {{\n                            value: true, configurable: false, enumerable: false\n                        }});\n                    }} catch (e) {{}}\n                    return true;\n                }} catch (e) {{\n                    return false;\n                }}\n            }}\n\n            // ---- Patch toDataURL ----\n            safePatch(HTMLCanvasElement.prototype, 'toDataURL', function(original) {{\n                return function() {{\n                    reportReadback('toDataURL');\n                    try {{\n                        const ctx = this.getContext('2d');\n                        if (!ctx) return original.apply(this, arguments);\n\n                        const w = this.width;\n                        const h = this.height;\n                        if (!w || !h) return original.apply(this, arguments);\n\n                        const originalData = ctx.getImageData(0, 0, w, h);\n                        const modifiedData = cloneImageData(ctx, originalData);\n        \n                        applyNoise(modifiedData);\n                        ctx.putImageData(modifiedData, 0, 0);\n\n                        const result = original.apply(this, arguments);\n\n                        ctx.putImageData(originalData, 0, 0);\n\n                        return result;\n                    }} catch (e) {{\n                        return original.apply(this, arguments);\n                    }}\n                }};\n            }});\n\n            // ---- Patch toBlob ----\n            safePatch(HTMLCanvasElement.prototype, 'toBlob', function(original) {{\n                return function(callback, type, quality) {{\n                    reportReadback('toBlob');\n                    try {{\n                        const ctx = this.getContext('2d');\n                        if (!ctx) return original.apply(this, arguments);\n\n                        const w = this.width;\n                        const h = this.height;\n                        if (!w || !h) return original.apply(this, arguments);\n\n                        const originalData = ctx.getImageData(0, 0, w, h);\n                        const modifiedData = cloneImageData(ctx, originalData);\n    \n                        applyNoise(modifiedData);\n                        ctx.putImageData(modifiedData, 0, 0);\n\n                        original.call(this, function(blob) {{\n                            ctx.putImageData(originalData, 0, 0);\n                            callback(blob);\n                        }}, type, quality);\n\n                    }} catch (e) {{\n                        return original.apply(this, arguments);\n                    }}\n                }};\n            }});\n\n            // ---- Patch getImageData (non-mutating/read) ----\n            safePatch(CanvasRenderingContext2D.prototype, 'getImageData', function(original) {{\n                return function(x, y, w, h) {{\n                    reportReadback('getImageData');\n                    const imageData = original.call(this, x, y, w, h);\n                    applyNoise(imageData);\n                    return imageData;\n                }};\n            }});\n\n        }})();\n        "
    )
}

/// Generate the original iframe environment harmonizer.
#[pyfunction]
pub fn privacy_iframe_script(nav_platform: &str) -> String {
    let platform_json = privacy_json_string(nav_platform);

    let spoof_json = format!(
        concat!(
            "{{\"platform\": {}, ",
            "\"vendor\": \"Google Inc.\", ",
            "\"userAgent\": null, ",
            "\"deviceMemory\": null, ",
            "\"languages\": [\"en-US\", \"en\"], ",
            "\"language\": \"en-US\", ",
            "\"maxTouchPoints\": 0}}"
        ),
        platform_json
    );

    format!(
        concat!(
            "\n",
            "        (() => {{\n",
            "          if (window.__darkelf_iframe_harmonizer) return;\n",
            "          window.__darkelf_iframe_harmonizer = true;\n",
            "\n",
            "          const SPOOF = {spoof_json};\n",
            "          try {{ SPOOF.userAgent = navigator.userAgent; }} catch(e) {{}}\n",
            "\n",
            "          function def(obj, prop, getter) {{\n",
            "            try {{\n",
            "              Object.defineProperty(obj, prop, {{\n",
            "                get: getter,\n",
            "                configurable: true\n",
            "              }});\n",
            "            }} catch(e) {{}}\n",
            "          }}\n",
            "\n",
            "          function applyToWindow(w) {{\n",
            "            if (!w || w.__darkelf_spoofed) return;\n",
            "\n",
            "            try {{ w.__darkelf_spoofed = true; }} catch(e) {{}}\n",
            "\n",
            "            try {{\n",
            "              const nav = w.navigator;\n",
            "              if (!nav) return;\n",
            "\n",
            "              const proto = Object.getPrototypeOf(nav);\n",
            "\n",
            "              def(proto,\"platform\",() => SPOOF.platform);\n",
            "              def(proto,\"vendor\",() => SPOOF.vendor);\n",
            "              def(proto,\"userAgent\",() => SPOOF.userAgent);\n",
            "              def(proto,\"deviceMemory\",() => SPOOF.deviceMemory);\n",
            "              def(proto,\"languages\",() => SPOOF.languages.slice());\n",
            "              def(proto,\"language\",() => SPOOF.language);\n",
            "              def(proto,\"maxTouchPoints\",() => SPOOF.maxTouchPoints);\n",
            "\n",
            "            }} catch(e) {{}}\n",
            "          }}\n",
            "\n",
            "          applyToWindow(window);\n",
            "\n",
            "        }})();\n",
            "        "
        ),
        spoof_json = spoof_json
    )
}

/// Generate the original HTTP user-agent and navigator overrides.
#[pyfunction]
pub fn privacy_global_ua_script(system: &str) -> (String, String) {
    let platform_part = match system {
        "Darwin" => "Macintosh; Intel Mac OS X 10_15_7",
        "Windows" => "Windows NT 10.0; Win64; x64",
        _ => "X11; Linux x86_64",
    };

    let chrome_ua = format!(
        "Mozilla/5.0 ({platform_part}) AppleWebKit/537.36 \
         (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36"
    );

    let script = format!(
        concat!(
            "\n",
            "        (() => {{\n",
            "            try {{\n",
            "                const UA = \"{chrome_ua}\";\n",
            "\n",
            "                Object.defineProperty(navigator, \"userAgent\", {{\n",
            "                    get: () => UA,\n",
            "                    configurable: true\n",
            "                }});\n",
            "\n",
            "                Object.defineProperty(navigator, \"appVersion\", {{\n",
            "                    get: () => UA,\n",
            "                    configurable: true\n",
            "                }});\n",
            "\n",
            "                Object.defineProperty(navigator, \"vendor\", {{\n",
            "                    get: () => \"Google Inc.\",\n",
            "                    configurable: true\n",
            "                }});\n",
            "\n",
            "                Object.defineProperty(navigator, \"platform\", {{\n",
            "                    get: () => \"{platform_part}\",\n",
            "                    configurable: true\n",
            "                }});\n",
            "\n",
            "            }} catch(e) {{}}\n",
            "        }})();\n",
            "        "
        ),
        chrome_ua = chrome_ua,
        platform_part = platform_part
    );

    (chrome_ua, script)
}
