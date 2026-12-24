// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

use pyo3::prelude::*;

fn matches(host: &str, domain: &str) -> bool {
    host == domain || host.strip_suffix(domain).is_some_and(|p| p.ends_with('.'))
}

#[pyfunction]
pub fn compatibility_bypass(url: &str, req_host: &str, fp_host: &str) -> bool {
    const SCHEMES: &[&str] = &[
        "devtools://",
        "chrome://",
        "chrome-devtools://",
        "chrome-extension://",
        "blob:",
        "about:",
    ];
    const TESTS: &[&str] = &[
        "browseraudit.com",
        "browseraudit.org",
        "browserbench.org",
        "speedometer.dev",
        "motionmark.io",
        "jetstream2.net",
        "web-platform-tests.org",
    ];
    SCHEMES.iter().any(|s| url.starts_with(*s))
        || matches(fp_host, "browserleaks.com")
        || TESTS
            .iter()
            .any(|d| matches(fp_host, d) || matches(req_host, d))
}

/// Preserve existing procedural exclusions and site policy.
#[pyfunction]
pub fn compatibility_procedural_allowed(host: &str) -> bool {
    const PROTECTED: &[&str] = &[
        "youtube.com",
        "youtube-nocookie.com",
        "youtu.be",
        "googlevideo.com",
        "youtubei.googleapis.com",
        "ytimg.com",
        "youtube.googleapis.com",
    ];

    let normalized = host.to_lowercase();
    let host = normalized.trim_end_matches('.');

    !host.is_empty()
        && !PROTECTED.iter().any(|domain| matches(host, domain))
        && crate::site_compatibility::compatibility_site_policy(host) == "trusted-scriptlets-only"
}

/// Require explicit opt-in and exact host membership.
#[pyfunction]
pub fn compatibility_expanded_allowed(host: &str, enabled: &str, allowed_hosts: &str) -> bool {
    enabled == "1"
        && allowed_hosts
            .split(',')
            .filter(|entry| !entry.trim().is_empty())
            .any(|entry| entry.trim().to_lowercase().trim_end_matches('.') == host)
        && crate::site_compatibility::compatibility_site_policy(host) == "trusted-scriptlets-only"
}

/// Retain only operators supported by the existing executor.
#[pyfunction]
pub fn compatibility_filter_procedural(
    rules: Vec<(String, String, String)>,
) -> Vec<(String, String, String)> {
    rules
        .into_iter()
        .filter(|(_, op, arg)| op != "chain" && !(op == "has-text" && arg.starts_with('/')))
        .collect()
}

use crate::fingerprint::privacy_json_string;

const COMPATIBILITY_GUARD: &str = concat!(
    "\n",
    "    const h = location.hostname.toLowerCase().replace(/\\.$/, '');\n",
    "    const protectedDomains = ['youtube.com', 'youtube-nocookie.com', 'youtu.be',\n",
    "      'googlevideo.com', 'youtubei.googleapis.com', 'ytimg.com', 'youtube.googleapis.com'];\n",
    "    if (window !== window.top || h !== expected ||\n",
    "        protectedDomains.some(d => h === d || h.endsWith('.' + d)) ||\n",
    "        document.querySelector('video, audio, iframe')) return;\n",
    "    ",
);

const COMPATIBILITY_PROCEDURAL: &str = concat!(
    "\n",
    "    const expected = new URL(expectedUrl);\n",
    "    if (window !== window.top || location.origin !== expected.origin ||\n",
    "        location.pathname !== expected.pathname || location.search !== expected.search ||\n",
    "        document.querySelector('video, audio, iframe')) return;\n",
    "    if (globalThis.__darkelfProcedural) return;\n",
    "    globalThis.__darkelfProcedural = true;\n",
    "    const apply = () => {\n",
    "      if (document.querySelector('video, audio, iframe')) return;\n",
    "      let budget = 2000;\n",
    "      for (const [base, op, arg] of rules) {\n",
    "        try {\n",
    "          for (const node of document.querySelectorAll(base)) {\n",
    "            if (--budget < 0) return;\n",
    "            let target = node, match = false;\n",
    "            if (op === 'has') match = !!node.querySelector(arg);\n",
    "            if (op === 'not') match = !node.matches(arg);\n",
    "            if (op === 'min-text-length') match = (node.textContent || '').length >= Number(arg);\n",
    "            if (op === 'has-text') match = (node.textContent || '').slice(0,8192).includes(arg);\n",
    "            if (op === 'matches-attr') {\n",
    "              const i = arg.indexOf('=');\n",
    "              match = node.getAttribute(arg.slice(0,i)) === arg.slice(i+1);\n",
    "            }\n",
    "            if (['matches-css','matches-css-before','matches-css-after'].includes(op)) {\n",
    "              const i = arg.indexOf(':');\n",
    "              const pseudo = op === 'matches-css-before' ? '::before' :\n",
    "                op === 'matches-css-after' ? '::after' : null;\n",
    "              match = getComputedStyle(node, pseudo).getPropertyValue(arg.slice(0,i).trim()).trim()\n",
    "                === arg.slice(i+1).trim();\n",
    "            }\n",
    "            if (op === 'upward') {\n",
    "              if (/^\\d+$/.test(arg)) {\n",
    "                for (let i=0; i<Number(arg) && target; i++) target=target.parentElement;\n",
    "              } else target = node.parentElement?.closest(arg);\n",
    "              match=!!target;\n",
    "            }\n",
    "            if (match && target && target !== document.body\n",
    "                && target !== document.documentElement && target instanceof HTMLElement\n",
    "                && !target.closest('video, audio, iframe')\n",
    "                && !target.querySelector('video, audio, iframe'))\n",
    "              target.style.setProperty('display','none','important');\n",
    "          }\n",
    "        } catch (_) {}\n",
    "      }\n",
    "    };\n",
    "    apply();\n",
    "    })();",
);

const COMPATIBILITY_EXPANDED: &str = concat!(
    "\n",
    "    if (document.readyState !== 'complete') return;\n",
    "    let count = 0;\n",
    "    for (const node of document.querySelectorAll(selector)) {\n",
    "      if (++count > 100) break;\n",
    "      if (!(node instanceof HTMLElement) || node === document.body ||\n",
    "          node === document.documentElement || node.closest('video,audio,iframe') ||\n",
    "          node.querySelector('video,audio,iframe')) continue;\n",
    "      node.style.setProperty('display', 'none', 'important');\n",
    "    }\n",
    "    ",
);

#[pyfunction]
pub fn compatibility_guard_source(host: &str, source: &str) -> String {
    let expected = privacy_json_string(host);

    [
        "(() => { const expected = ",
        expected.as_str(),
        ";",
        COMPATIBILITY_GUARD,
        source,
        "\n})();",
    ]
    .concat()
}

#[pyfunction]
pub fn compatibility_procedural_source(
    rules: Vec<(String, String, String)>,
    expected_url: &str,
) -> String {
    let serialized = rules
        .iter()
        .map(|(base, op, arg)| {
            format!(
                "[{}, {}, {}]",
                privacy_json_string(base),
                privacy_json_string(op),
                privacy_json_string(arg),
            )
        })
        .collect::<Vec<_>>()
        .join(", ");

    let rules_json = format!("[{serialized}]");
    let url_json = privacy_json_string(expected_url);

    [
        "(() => { const rules = ",
        rules_json.as_str(),
        "; const expectedUrl = ",
        url_json.as_str(),
        ";",
        COMPATIBILITY_PROCEDURAL,
    ]
    .concat()
}

#[pyfunction]
pub fn compatibility_expanded_source(host: &str, program: &str) -> Option<String> {
    const AUDITED_CSS: &[(&str, &str)] = &[
        (
            "[data-sponsored=true]{display:none!important}",
            "[data-sponsored=true]",
        ),
        ("[data-ad-slot]{display:none!important}", "[data-ad-slot]"),
    ];

    for (css, selector) in AUDITED_CSS {
        let css_json = privacy_json_string(css);

        let expected = [
            "(()=>{const s=document.createElement('style');s.textContent=",
            css_json.as_str(),
            ";(document.head||document.documentElement)?.append(s);})();",
        ]
        .concat();

        if program == expected {
            let selector_json = privacy_json_string(selector);

            let source = [
                "const selector = ",
                selector_json.as_str(),
                ";",
                COMPATIBILITY_EXPANDED,
            ]
            .concat();

            return Some(compatibility_guard_source(host, &source));
        }
    }

    None
}

/// Classify a document before selecting compatibility resources.
#[pyfunction]
pub fn compatibility_document_policy(
    scheme: &str,
    host: &str,
    url: &str,
    path: &str,
) -> Option<(String, &'static str, &'static str)> {
    if !matches!(scheme, "http" | "https") {
        return None;
    }

    let normalized = host.to_lowercase();
    let host = normalized.trim_end_matches('.');

    if host.is_empty() || compatibility_bypass(url, host, host) {
        return None;
    }

    let classification = crate::youtube_compat::youtube_compatibility_class(host, path);

    let policy = crate::site_compatibility::compatibility_site_policy(host);

    Some((host.to_owned(), policy, classification))
}

/// Select only audited expanded programs and guard their execution.
#[pyfunction]
pub fn compatibility_expanded_plan(host: &str, local_rules: &str) -> Vec<String> {
    crate::scriptlet_registry::expanded_scriptlets(host, local_rules)
        .iter()
        .filter_map(|program| compatibility_expanded_source(host, program))
        .collect()
}

/// Finish the legacy plan with supported procedural rules and guards.
#[pyfunction]
pub fn compatibility_legacy_plan(
    host: &str,
    url: &str,
    rules: &str,
    mut scripts: Vec<String>,
    procedural_flag: &str,
) -> Vec<String> {
    if procedural_flag == "1" && compatibility_procedural_allowed(host) {
        let selected =
            compatibility_filter_procedural(crate::procedural::procedural_rules(host, rules));

        if !selected.is_empty() {
            scripts.push(compatibility_procedural_source(selected, url));
        }
    }

    scripts
        .iter()
        .map(|source| compatibility_guard_source(host, source))
        .collect()
}
