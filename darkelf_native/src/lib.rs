use pyo3::prelude::*;
mod engine;
mod index;
mod matcher;
mod parser;
mod rules;
#[pymodule]
fn darkelf_native(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_class::<matcher::TokenMatcher>()?;
    m.add_class::<engine::NativeFilterEngine>()?;
    Ok(())
}
