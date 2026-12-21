#![no_main]

use libfuzzer_sys::fuzz_target;

#[path = "../../darkelf-native/src/host_index.rs"]
mod host_index;

fuzz_target!(|data: &[u8]| {
    if let Ok(host) = std::str::from_utf8(data) {
        let candidates: Vec<_> =
            host_index::suffixes(host).collect();

        assert_eq!(candidates.first(), Some(&host));

        for candidate in candidates {
            assert!(host.ends_with(candidate));
        }
    }
});
