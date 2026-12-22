// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

pub(crate) fn lower_hex(bytes: &[u8]) -> String {
    const HEX: &[u8; 16] = b"0123456789abcdef";
    let mut result = String::with_capacity(bytes.len() * 2);

    for &byte in bytes {
        result.push(HEX[usize::from(byte >> 4)] as char);
        result.push(HEX[usize::from(byte & 0x0f)] as char);
    }

    result
}

#[cfg(test)]
mod tests {
    use super::lower_hex;
    use sha2::{Digest, Sha256};

    #[test]
    fn preserves_lowercase_hex() {
        assert_eq!(lower_hex(&[0, 1, 15, 16, 255]), "00010f10ff");
    }

    #[test]
    fn preserves_sha256_digest() {
        assert_eq!(
            lower_hex(&Sha256::digest(b"abc")),
            "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
        );
    }
}
