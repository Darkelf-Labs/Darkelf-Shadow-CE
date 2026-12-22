// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

use pyo3::prelude::*;
use sha2::{Digest, Sha256};

fn hash(text: &str) -> String {
    crate::digest_hex::lower_hex(&Sha256::digest(text.as_bytes()))
}

#[pyfunction]
pub fn load_merged_cache(
    path: &str,
    urls: Vec<String>,
    texts: Vec<String>,
) -> PyResult<(String, bool)> {
    let mut digest = Sha256::new();
    digest.update(b"darkelf-merge-v6-native\0");
    for value in urls.iter().chain(texts.iter()) {
        digest.update((value.len() as u64).to_be_bytes());
        digest.update(value.as_bytes());
    }
    let source = format!(
        "! Darkelf source SHA256: {}",
        crate::digest_hex::lower_hex(&digest.finalize())
    );
    if let Ok(raw) = std::fs::read_to_string(path) {
        let normalized = raw.replace("\r\n", "\n").replace('\r', "\n");
        let mut parts = normalized.splitn(3, '\n');
        if let (Some(header), Some(payload_header), Some(payload)) =
            (parts.next(), parts.next(), parts.next())
            && header == source
            && payload_header == format!("! Darkelf payload SHA256: {}", hash(payload))
        {
            return Ok((payload.to_owned(), true));
        }
    }
    let compiled = crate::filterlists::compile_filterlists(texts);
    let content = format!(
        "{}\n! Darkelf payload SHA256: {}\n{}",
        source,
        hash(&compiled),
        compiled
    );
    crate::cache::write_compiled_filter(path, &content)?;
    Ok((compiled, false))
}
