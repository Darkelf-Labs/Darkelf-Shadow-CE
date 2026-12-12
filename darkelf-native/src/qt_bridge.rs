use pyo3::prelude::*;

/// Synchronous navigation dispatch. Qt ownership and thread affinity stay
/// with the caller; no Python or Qt object is retained by Rust.
#[pyfunction]
pub fn dispatch_navigation(url: &str, load: &Bound<'_, PyAny>) -> PyResult<()> {
    load.call1((url,))?;
    Ok(())
}
