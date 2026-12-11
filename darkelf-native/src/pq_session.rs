use pyo3::prelude::*;
use sha3::{Digest, Sha3_512};
use std::collections::{HashSet, VecDeque};

#[pyclass]
#[derive(Default)]
pub struct NativePQSession {
    seen: HashSet<String>,
    fifo: VecDeque<String>,
    #[pyo3(get)]
    total_requests: u64,
}

#[pymethods]
impl NativePQSession {
    #[new]
    fn new() -> Self {
        Self::default()
    }

    fn observe(&mut self, chain: &str, fingerprint: &str) -> String {
        if self.seen.insert(fingerprint.to_owned()) {
            self.fifo.push_back(fingerprint.to_owned());
        }
        self.total_requests += 1;
        if self.seen.len() > 5000 {
            while self.seen.len() > 2500 {
                if let Some(old) = self.fifo.pop_front() {
                    self.seen.remove(&old);
                } else {
                    break;
                }
            }
        }
        let mut hash = Sha3_512::new();
        hash.update(chain.as_bytes());
        hash.update(fingerprint.as_bytes());
        format!("{:x}", hash.finalize())
    }

    fn observed(&self) -> usize {
        self.seen.len()
    }

    fn fingerprints(&self) -> Vec<String> {
        self.fifo.iter().cloned().collect()
    }

    fn contains(&self, fingerprint: &str) -> bool {
        self.seen.contains(fingerprint)
    }

    fn clear(&mut self) {
        self.seen.clear();
        self.fifo.clear();
        self.total_requests = 0;
    }
}
