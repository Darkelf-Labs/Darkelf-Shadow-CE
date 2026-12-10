use pyo3::prelude::*;
mod cache;
mod compatibility;
mod cosmetic;
mod domains;
mod download;
mod engine;
mod filterlists;
mod index;
mod lifecycle;
mod matcher;
mod parser;
mod policy;
mod request_policy;
mod rules;
mod supplemental;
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
    Ok(())
}
