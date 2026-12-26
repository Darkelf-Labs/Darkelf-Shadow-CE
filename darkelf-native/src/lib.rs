// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

mod anomaly;
mod application_core;
mod browser_backend;
mod browser_services;
mod browser_state;
mod browser_storage;
mod browser_utils;
mod filter_updates;
mod homepage;
mod host_index;
mod inspector_state;
mod navigation;
mod network_gate;
mod qt_bridge;
mod qt_cpp_bridge;
mod qt_diagnostics;
mod qt_event_loop;
mod qt_probe;
#[cfg(target_os = "macos")]
mod qt_shim;
mod qt_toolbar_bridge;
mod qt_widget_bridge;
mod qt_window_bridge;
mod resource_registry;
mod scriptlet_parser;
mod scriptlet_registry;
mod service_state;
mod shortcuts;
mod site_compatibility;
mod subscription_catalog;
mod tab_core;
mod tab_state;
mod youtube_compat;
use pyo3::prelude::*;
mod anti_adblock;
mod cache;
mod canvas_policy;
mod compatibility;
mod cosmetic;
mod darkelf_pq;
mod digest_hex;
mod domains;
mod download;
mod engine;
mod filter_runtime_policy;
mod filterlists;
mod fingerprint;
mod icons;
mod index;
mod interceptor_policy;
mod lifecycle;
mod matcher;
mod merge_cache;
mod miniai;
mod parser;
mod policy;
mod pq_session;
mod procedural;
mod redirect;
mod removeparam;
mod request_policy;
mod rules;
mod script_runtime;
mod script_shield;
mod scriptlets;
mod sentinel_state;
mod supplemental;
mod url_policy;
mod video_adblock;
#[pymodule]
fn darkelf_native(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_function(wrap_pyfunction!(
        scriptlet_registry::compatibility_scriptlets,
        m
    )?)?;
    m.add_function(wrap_pyfunction!(
        resource_registry::compatibility_resource,
        m
    )?)?;
    m.add_function(wrap_pyfunction!(
        site_compatibility::compatibility_site_policy,
        m
    )?)?;
    m.add_function(wrap_pyfunction!(filter_updates::compatibility_update, m)?)?;
    m.add_function(wrap_pyfunction!(
        youtube_compat::youtube_compatibility_class,
        m
    )?)?;

    m.add_class::<service_state::NativeBookmarks>()?;
    m.add_class::<service_state::NativeDownloadState>()?;
    m.add_class::<matcher::TokenMatcher>()?;
    m.add_class::<engine::NativeFilterEngine>()?;
    m.add_class::<removeparam::RemoveParamEngine>()?;
    m.add_class::<redirect::RedirectEngine>()?;
    m.add_function(wrap_pyfunction!(procedural::procedural_rules, m)?)?;
    m.add_function(wrap_pyfunction!(
        scriptlet_registry::expanded_scriptlets,
        m
    )?)?;
    m.add_class::<cosmetic::CosmeticEngine>()?;
    m.add_function(wrap_pyfunction!(domains::registrable_domain, m)?)?;
    m.add_function(wrap_pyfunction!(domains::third_party_check, m)?)?;
    m.add_function(wrap_pyfunction!(filterlists::compile_filterlists, m)?)?;
    m.add_function(wrap_pyfunction!(
        filter_runtime_policy::filter_request_eligible,
        m
    )?)?;
    m.add_function(wrap_pyfunction!(
        filter_runtime_policy::filter_optional_engine_enabled,
        m
    )?)?;
    m.add_function(wrap_pyfunction!(cache::write_compiled_filter, m)?)?;
    m.add_function(wrap_pyfunction!(policy::policy_family_mask, m)?)?;
    m.add_function(wrap_pyfunction!(policy::policy_matches_host_group, m)?)?;
    m.add_function(wrap_pyfunction!(lifecycle::cache_needs_refresh, m)?)?;
    m.add_function(wrap_pyfunction!(
        lifecycle::subscription_cache_needs_refresh,
        m
    )?)?;
    m.add_function(wrap_pyfunction!(lifecycle::subscription_refresh_count, m)?)?;
    m.add_function(wrap_pyfunction!(lifecycle::subscription_plan_metadata, m)?)?;
    m.add_function(wrap_pyfunction!(supplemental::supplemental_match, m)?)?;
    m.add_function(wrap_pyfunction!(compatibility::compatibility_bypass, m)?)?;
    m.add_function(wrap_pyfunction!(
        compatibility::compatibility_document_policy,
        m
    )?)?;
    m.add_function(wrap_pyfunction!(
        compatibility::compatibility_expanded_plan,
        m
    )?)?;
    m.add_function(wrap_pyfunction!(
        compatibility::compatibility_legacy_plan,
        m
    )?)?;
    m.add_function(wrap_pyfunction!(
        compatibility::compatibility_guard_source,
        m
    )?)?;
    m.add_function(wrap_pyfunction!(
        compatibility::compatibility_procedural_source,
        m
    )?)?;
    m.add_function(wrap_pyfunction!(
        compatibility::compatibility_expanded_source,
        m
    )?)?;
    m.add_function(wrap_pyfunction!(
        compatibility::compatibility_procedural_allowed,
        m
    )?)?;
    m.add_function(wrap_pyfunction!(
        compatibility::compatibility_expanded_allowed,
        m
    )?)?;
    m.add_function(wrap_pyfunction!(
        compatibility::compatibility_filter_procedural,
        m
    )?)?;
    m.add_function(wrap_pyfunction!(download::download_filter_list, m)?)?;
    m.add_function(wrap_pyfunction!(download::filter_site_key, m)?)?;
    m.add_function(wrap_pyfunction!(
        subscription_catalog::core_subscription_urls,
        m
    )?)?;
    m.add_function(wrap_pyfunction!(
        subscription_catalog::subscription_refresh_hours,
        m
    )?)?;
    m.add_function(wrap_pyfunction!(
        subscription_catalog::subscription_max_bytes,
        m
    )?)?;
    m.add_function(wrap_pyfunction!(download::subscription_cache_name, m)?)?;
    m.add_function(wrap_pyfunction!(download::subscription_fetch_cached, m)?)?;
    m.add_function(wrap_pyfunction!(download::subscription_fetch_batch, m)?)?;
    m.add_function(wrap_pyfunction!(download::subscription_fetch_ordered, m)?)?;
    m.add_function(wrap_pyfunction!(download::subscription_unique_urls, m)?)?;
    m.add_function(wrap_pyfunction!(request_policy::request_policy, m)?)?;
    m.add_function(wrap_pyfunction!(url_policy::is_domain, m)?)?;
    m.add_function(wrap_pyfunction!(url_policy::local_host_allowed, m)?)?;
    m.add_function(wrap_pyfunction!(url_policy::strip_tracking_query, m)?)?;
    m.add_class::<script_shield::NativeScriptShield>()?;
    m.add_function(wrap_pyfunction!(miniai::sentinel_domain_matches, m)?)?;
    m.add_function(wrap_pyfunction!(miniai::sentinel_high_risk_tld, m)?)?;
    m.add_function(wrap_pyfunction!(miniai::sentinel_token_present, m)?)?;
    m.add_function(wrap_pyfunction!(miniai::sentinel_regex_hits, m)?)?;
    m.add_function(wrap_pyfunction!(darkelf_pq::pq_sha3_512, m)?)?;
    m.add_function(wrap_pyfunction!(darkelf_pq::pq_fingerprint_native, m)?)?;
    m.add_function(wrap_pyfunction!(darkelf_pq::pq_chain_native, m)?)?;
    m.add_function(wrap_pyfunction!(darkelf_pq::pq_canvas_seed_native, m)?)?;
    m.add_function(wrap_pyfunction!(darkelf_pq::pq_derive, m)?)?;
    m.add_function(wrap_pyfunction!(
        interceptor_policy::interceptor_shopify_captcha,
        m
    )?)?;
    m.add_function(wrap_pyfunction!(
        interceptor_policy::interceptor_monitor_request,
        m
    )?)?;
    m.add_function(wrap_pyfunction!(
        interceptor_policy::interceptor_observe_pq,
        m
    )?)?;
    m.add_function(wrap_pyfunction!(
        interceptor_policy::interceptor_media_allowed,
        m
    )?)?;
    m.add_function(wrap_pyfunction!(
        interceptor_policy::interceptor_replacement_allowed,
        m
    )?)?;
    m.add_function(wrap_pyfunction!(
        interceptor_policy::interceptor_special_ua,
        m
    )?)?;
    m.add_function(wrap_pyfunction!(interceptor_policy::interceptor_tab_id, m)?)?;
    m.add_function(wrap_pyfunction!(
        interceptor_policy::interceptor_removeparam_allowed,
        m
    )?)?;
    m.add_function(wrap_pyfunction!(
        interceptor_policy::interceptor_diagnostic_resource,
        m
    )?)?;
    m.add_function(wrap_pyfunction!(
        interceptor_policy::interceptor_captcha_allowed,
        m
    )?)?;
    m.add_function(wrap_pyfunction!(
        interceptor_policy::interceptor_compat_allowed,
        m
    )?)?;
    m.add_function(wrap_pyfunction!(
        interceptor_policy::interceptor_https_action,
        m
    )?)?;
    m.add_class::<sentinel_state::NativeSentinelState>()?;
    m.add_class::<pq_session::NativePQSession>()?;
    m.add_function(wrap_pyfunction!(pq_session::pq_observation_allowed, m)?)?;
    m.add_function(wrap_pyfunction!(pq_session::pq_initial_chain, m)?)?;
    m.add_class::<pq_session::NativePQTabs>()?;
    m.add_function(wrap_pyfunction!(merge_cache::load_merged_cache, m)?)?;
    m.add_function(wrap_pyfunction!(scriptlets::scriptlet_domains, m)?)?;
    m.add_function(wrap_pyfunction!(scriptlets::build_scriptlet, m)?)?;
    m.add_function(wrap_pyfunction!(anti_adblock::injection_plan, m)?)?;
    m.add_function(wrap_pyfunction!(anti_adblock::flag_enabled, m)?)?;
    m.add_function(wrap_pyfunction!(canvas_policy::canvas_mode, m)?)?;
    m.add_function(wrap_pyfunction!(canvas_policy::privacy_policy_status, m)?)?;
    m.add_function(wrap_pyfunction!(
        canvas_policy::privacy_host_matches_domain,
        m
    )?)?;
    m.add_function(wrap_pyfunction!(canvas_policy::canvas_trusted_domains, m)?)?;
    m.add_function(wrap_pyfunction!(
        canvas_policy::canvas_compatibility_mode,
        m
    )?)?;
    m.add_function(wrap_pyfunction!(
        canvas_policy::canvas_compatibility_domains,
        m
    )?)?;
    m.add_function(wrap_pyfunction!(fingerprint::fingerprint_script, m)?)?;
    m.add_function(wrap_pyfunction!(fingerprint::privacy_iframe_script, m)?)?;
    m.add_function(wrap_pyfunction!(fingerprint::privacy_global_ua_script, m)?)?;
    m.add_function(wrap_pyfunction!(fingerprint::privacy_canvas_script, m)?)?;
    m.add_function(wrap_pyfunction!(fingerprint::privacy_guard_script, m)?)?;
    m.add_function(wrap_pyfunction!(video_adblock::video_adblock_script, m)?)?;
    m.add_function(wrap_pyfunction!(video_adblock::video_adblock_name, m)?)?;
    m.add_function(wrap_pyfunction!(script_runtime::native_script_plan, m)?)?;
    m.add_function(wrap_pyfunction!(icons::native_icon_svg, m)?)?;
    m.add_function(wrap_pyfunction!(miniai::sentinel_passive_hits, m)?)?;
    m.add_function(wrap_pyfunction!(miniai::sentinel_intrusion_hits, m)?)?;
    m.add_class::<anomaly::NativeAnomalyWindows>()?;
    m.add_function(wrap_pyfunction!(
        network_gate::interceptor_scheme_action,
        m
    )?)?;
    m.add_function(wrap_pyfunction!(
        network_gate::interceptor_tracking_keys,
        m
    )?)?;
    m.add_function(wrap_pyfunction!(
        browser_services::download_progress_percent,
        m
    )?)?;
    m.add_function(wrap_pyfunction!(
        browser_services::bookmark_display_path,
        m
    )?)?;
    m.add_function(wrap_pyfunction!(
        browser_services::bookmark_display_fallback,
        m
    )?)?;
    m.add_function(wrap_pyfunction!(browser_services::bookmark_can_add, m)?)?;
    m.add_function(wrap_pyfunction!(
        browser_services::bookmark_keep_indices,
        m
    )?)?;
    m.add_function(wrap_pyfunction!(
        browser_services::download_compose_filename,
        m
    )?)?;
    m.add_function(wrap_pyfunction!(browser_utils::download_filename_parts, m)?)?;
    m.add_function(wrap_pyfunction!(
        browser_utils::navigator_platform_value,
        m
    )?)?;
    m.add_function(wrap_pyfunction!(
        browser_storage::profile_website_stores,
        m
    )?)?;
    m.add_function(wrap_pyfunction!(browser_storage::storage_lock_holders, m)?)?;
    m.add_function(wrap_pyfunction!(browser_storage::snapshot_filename, m)?)?;
    m.add_function(wrap_pyfunction!(browser_backend::browser_backend_info, m)?)?;
    m.add_function(wrap_pyfunction!(
        browser_backend::browser_backend_capabilities,
        m
    )?)?;
    m.add_class::<browser_state::NativeBrowserState>()?;
    m.add_class::<tab_state::NativeTabState>()?;
    m.add_function(wrap_pyfunction!(tab_state::tab_cycle_index, m)?)?;
    m.add_function(wrap_pyfunction!(tab_state::tab_close_index, m)?)?;
    m.add_function(wrap_pyfunction!(qt_bridge::dispatch_navigation, m)?)?;
    m.add_function(wrap_pyfunction!(qt_probe::qt_runtime_version, m)?)?;
    m.add_function(wrap_pyfunction!(
        qt_diagnostics::qt_runtime_compatibility,
        m
    )?)?;
    m.add_function(wrap_pyfunction!(qt_event_loop::qt_dispatch_once, m)?)?;
    m.add_function(wrap_pyfunction!(qt_cpp_bridge::qt_cpp_runtime_version, m)?)?;
    m.add_function(wrap_pyfunction!(
        qt_widget_bridge::qt_widget_bridge_probe,
        m
    )?)?;
    m.add_function(wrap_pyfunction!(
        qt_toolbar_bridge::qt_toolbar_configure,
        m
    )?)?;
    m.add_function(wrap_pyfunction!(application_core::startup_url, m)?)?;
    m.add_function(wrap_pyfunction!(
        application_core::chromium_startup_flags,
        m
    )?)?;
    m.add_function(wrap_pyfunction!(
        application_core::configure_chromium_flags,
        m
    )?)?;
    m.add_function(wrap_pyfunction!(
        application_core::initialize_chromium_flags,
        m
    )?)?;
    m.add_function(wrap_pyfunction!(application_core::startup_web_settings, m)?)?;
    m.add_function(wrap_pyfunction!(
        application_core::startup_accept_language,
        m
    )?)?;
    m.add_function(wrap_pyfunction!(qt_window_bridge::qt_window_configure, m)?)?;
    m.add_function(wrap_pyfunction!(
        network_gate::interceptor_resource_types,
        m
    )?)?;
    m.add_function(wrap_pyfunction!(
        network_gate::interceptor_locale_region,
        m
    )?)?;
    m.add_function(wrap_pyfunction!(homepage::homepage_template, m)?)?;
    m.add_function(wrap_pyfunction!(homepage::homepage_render, m)?)?;
    m.add_function(wrap_pyfunction!(navigation::navigation_target, m)?)?;
    m.add_class::<inspector_state::NativeInspectorHistory>()?;
    m.add_class::<inspector_state::NativeCommandHistory>()?;
    m.add_function(wrap_pyfunction!(inspector_state::inspector_log_line, m)?)?;
    m.add_function(wrap_pyfunction!(inspector_state::inspector_short_chain, m)?)?;
    m.add_class::<inspector_state::NativeNetworkCounts>()?;
    m.add_class::<shortcuts::NativeShortcutEngine>()?;
    m.add_function(wrap_pyfunction!(shortcuts::shortcut_registry, m)?)?;

    Ok(())
}

/// Remove only the project source notice from embedded runtime assets.
/// The original source files retain copyright and SPDX attribution.
pub(crate) const fn strip_source_notice(source: &str) -> &str {
    let prefixes = [
        "// Copyright Darkelf Shadow CE contributors.\n// SPDX-License-Identifier: LGPL-3.0-only\n\n",
        "// Copyright Darkelf Shadow CE contributors.\r\n// SPDX-License-Identifier: LGPL-3.0-only\r\n\r\n",
        "<!--\nCopyright Darkelf Shadow CE contributors.\nSPDX-License-Identifier: LGPL-3.0-only\n-->\n",
        "<!--\r\nCopyright Darkelf Shadow CE contributors.\r\nSPDX-License-Identifier: LGPL-3.0-only\r\n-->\r\n",
    ];

    let bytes = source.as_bytes();
    let mut i = 0;

    while i < prefixes.len() {
        let prefix = prefixes[i].as_bytes();

        if bytes.len() >= prefix.len() {
            let mut j = 0;

            while j < prefix.len() && bytes[j] == prefix[j] {
                j += 1;
            }

            if j == prefix.len() {
                return source.split_at(j).1;
            }
        }

        i += 1;
    }

    source
}

#[cfg(test)]
mod source_notice_tests {
    #[test]
    fn preserves_original_runtime_source() {
        let source = "// Copyright Darkelf Shadow CE contributors.\n// SPDX-License-Identifier: LGPL-3.0-only\n\n(() => {})();";
        assert_eq!(super::strip_source_notice(source), "(() => {})();");
        assert_eq!(
            super::strip_source_notice("// Other comment\n"),
            "// Other comment\n"
        );
    }
}
