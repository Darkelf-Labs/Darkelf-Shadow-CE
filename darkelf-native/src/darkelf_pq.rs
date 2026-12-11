use hmac::{Hmac, Mac};
use pyo3::prelude::*;
use pyo3::types::PyBytes;
use sha3::{Digest, Sha3_512};

#[pyfunction]
pub fn pq_sha3_512<'py>(py: Python<'py>, data: &[u8]) -> Bound<'py, PyBytes> {
    PyBytes::new(py, &Sha3_512::digest(data))
}

#[pyfunction]
pub fn pq_derive<'py>(
    py: Python<'py>,
    key: &[u8],
    salt: &[u8],
    info: &[u8],
) -> PyResult<Bound<'py, PyBytes>> {
    type H = Hmac<Sha3_512>;
    let mut extract = H::new_from_slice(salt)
        .map_err(|_| pyo3::exceptions::PyValueError::new_err("invalid salt"))?;
    extract.update(key);
    let prk = extract.finalize().into_bytes();
    let mut expand = H::new_from_slice(&prk)
        .map_err(|_| pyo3::exceptions::PyValueError::new_err("invalid key"))?;
    expand.update(info);
    Ok(PyBytes::new(py, &expand.finalize().into_bytes()))
}
