// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

use pyo3::prelude::*;

#[pyfunction]
pub fn profile_website_stores() -> Vec<&'static str> {
    vec![
        "Local Storage",
        "IndexedDB",
        "Session Storage",
        "Service Worker",
        "File System",
        "WebStorage",
        "Storage",
        "databases",
        "blob_storage",
        "Cookies",
        "Cookies-journal",
        "Visited Links",
        "Network",
        "QuotaManager",
        "QuotaManager-journal",
        "SharedStorage",
        "SharedStorage-wal",
        "SharedStorage-shm",
        "Shared Dictionary",
        "Cache",
        "Code Cache",
        "GPUCache",
        "DawnCache",
        "DawnWebGPUCache",
        "DawnGraphiteCache",
        "GrShaderCache",
        "ShaderCache",
        "VideoDecodeStats",
        "Network Persistent State",
        "TransportSecurity",
        "Trust Tokens",
        "Trust Tokens-journal",
        "Reporting and NEL",
        "DIPS",
        "DIPS-wal",
        "DIPS-shm",
        "BrowsingTopicsSiteData",
        "BrowsingTopicsState",
        "History",
        "History-journal",
        "History-wal",
        "History-shm",
        "Favicons",
        "Favicons-journal",
        "Favicons-wal",
        "Favicons-shm",
        "Top Sites",
        "Top Sites-journal",
        "Top Sites-wal",
        "Top Sites-shm",
        "Shortcuts",
        "Shortcuts-journal",
        "Shortcuts-wal",
        "Shortcuts-shm",
        "Platform Notifications",
        "shared_proto_db",
        "Sessions",
        "Current Session",
        "Current Tabs",
        "Last Session",
        "Last Tabs",
        "Session Tabs",
        "Session History",
    ]
}

/// Match Python str.split() whitespace classification.
fn python_storage_whitespace(ch: char) -> bool {
    matches!(
        ch,
        '\u{0009}'..='\u{000D}'
            | '\u{001C}'..='\u{0020}'
            | '\u{0085}'
            | '\u{00A0}'
            | '\u{1680}'
            | '\u{2000}'..='\u{200A}'
            | '\u{2028}'
            | '\u{2029}'
            | '\u{202F}'
            | '\u{205F}'
            | '\u{3000}'
    )
}

/// Format storage lock diagnostics using Python-compatible splitting.
#[pyfunction]
pub fn storage_lock_holders(lines: Vec<String>) -> String {
    let mut holders = std::collections::BTreeSet::new();

    for line in lines {
        let mut fields = line
            .split(python_storage_whitespace)
            .filter(|field| !field.is_empty());

        if let (Some(name), Some(pid)) = (fields.next(), fields.next()) {
            holders.insert(format!("{name} (PID {pid})"));
        }
    }

    if holders.is_empty() {
        "unknown process".to_owned()
    } else {
        holders.into_iter().collect::<Vec<_>>().join(", ")
    }
}

/// Preserve the existing snapshot filename format.
#[pyfunction]
pub fn snapshot_filename(timestamp: &str) -> String {
    format!("darkelf_snapshot_{timestamp}.png")
}

#[cfg(test)]
mod storage_policy_tests {
    use super::*;

    #[test]
    fn empty_lock_diagnostics() {
        assert_eq!(storage_lock_holders(vec![]), "unknown process");

        assert_eq!(
            storage_lock_holders(vec!["".into(), " ".into(), "invalid".into(),]),
            "unknown process"
        );
    }

    #[test]
    fn lock_diagnostics_are_sorted_and_unique() {
        assert_eq!(
            storage_lock_holders(vec![
                "WebEngine 123 user /private/path".into(),
                "Darkelf 456 user /private/path".into(),
                "WebEngine 123 user /another/path".into(),
                "invalid".into(),
            ]),
            "Darkelf (PID 456), WebEngine (PID 123)"
        );
    }

    #[test]
    fn python_compatible_whitespace() {
        for separator in [
            '\t', '\n', '\r', '\u{001C}', '\u{001D}', '\u{001E}', '\u{001F}', '\u{0085}',
            '\u{00A0}', '\u{1680}', '\u{2003}', '\u{202F}', '\u{3000}',
        ] {
            assert_eq!(
                storage_lock_holders(vec![format!("Darkelf{separator}123")]),
                "Darkelf (PID 123)"
            );
        }

        assert!(!python_storage_whitespace('\u{200B}'));
        assert!(!python_storage_whitespace('\u{FEFF}'));
    }

    #[test]
    fn snapshot_filename_format() {
        for timestamp in ["1798070400", "-1", "0", "999999999999999999999"] {
            assert_eq!(
                snapshot_filename(timestamp),
                format!("darkelf_snapshot_{timestamp}.png")
            );
        }
    }
}
