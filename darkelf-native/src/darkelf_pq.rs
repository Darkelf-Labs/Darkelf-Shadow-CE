// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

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

#[pyfunction]
pub fn pq_fingerprint_native(
    url: &[u8],
    parts: Vec<Vec<u8>>,
    bucket: &[u8],
    seed: &[u8],
) -> String {
    let mut hash = Sha3_512::new();
    hash.update(url);
    for part in parts {
        hash.update(part);
    }
    hash.update(bucket);
    hash.update(seed);
    format!("{:x}", hash.finalize())
}

#[pyfunction]
pub fn pq_chain_native<'py>(
    py: Python<'py>,
    seed: &[u8],
    url: &[u8],
    counter: u64,
) -> Bound<'py, PyBytes> {
    let mut hash = Sha3_512::new();
    hash.update(seed);
    hash.update(url);
    hash.update(counter.to_be_bytes());
    PyBytes::new(py, &hash.finalize())
}

#[pyfunction]
pub fn pq_canvas_seed_native(seed: &[u8]) -> u32 {
    seed.iter()
        .take(4)
        .fold(0u32, |acc, &byte| (acc << 8) | u32::from(byte))
}
