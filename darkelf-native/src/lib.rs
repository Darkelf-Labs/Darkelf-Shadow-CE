use pyo3::prelude::*;
mod anti_adblock;
mod cache;
mod canvas_policy;
mod compatibility;
mod cosmetic;
mod darkelf_pq;
mod domains;
mod download;
mod engine;
mod filterlists;
mod fingerprint;
mod index;
mod interceptor_policy;
mod lifecycle;
mod matcher;
mod merge_cache;
mod miniai;
mod parser;
mod policy;
mod pq_session;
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
    m.add_class::<matcher::TokenMatcher>()?;
    m.add_class::<engine::NativeFilterEngine>()?;
    m.add_class::<cosmetic::CosmeticEngine>()?;
    m.add_function(wrap_pyfunction!(domains::registrable_domain, m)?)?;
    m.add_function(wrap_pyfunction!(domains::third_party_check, m)?)?;
    m.add_function(wrap_pyfunction!(filterlists::compile_filterlists, m)?)?;
    m.add_function(wrap_pyfunction!(cache::write_compiled_filter, m)?)?;
    m.add_function(wrap_pyfunction!(policy::policy_family_mask, m)?)?;
    m.add_function(wrap_pyfunction!(policy::policy_matches_host_group, m)?)?;
    m.add_function(wrap_pyfunction!(lifecycle::cache_needs_refresh, m)?)?;
    m.add_function(wrap_pyfunction!(supplemental::supplemental_match, m)?)?;
    m.add_function(wrap_pyfunction!(compatibility::compatibility_bypass, m)?)?;
    m.add_function(wrap_pyfunction!(download::download_filter_list, m)?)?;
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
    m.add_function(wrap_pyfunction!(darkelf_pq::pq_derive, m)?)?;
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
    m.add_function(wrap_pyfunction!(merge_cache::load_merged_cache, m)?)?;
    m.add_function(wrap_pyfunction!(scriptlets::scriptlet_domains, m)?)?;
    m.add_function(wrap_pyfunction!(scriptlets::build_scriptlet, m)?)?;
    m.add_function(wrap_pyfunction!(anti_adblock::injection_plan, m)?)?;
    m.add_function(wrap_pyfunction!(anti_adblock::flag_enabled, m)?)?;
    m.add_function(wrap_pyfunction!(canvas_policy::canvas_mode, m)?)?;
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
    m.add_function(wrap_pyfunction!(video_adblock::video_adblock_script, m)?)?;
    m.add_function(wrap_pyfunction!(video_adblock::video_adblock_name, m)?)?;
    m.add_function(wrap_pyfunction!(script_runtime::native_script_plan, m)?)?;
    Ok(())
}
