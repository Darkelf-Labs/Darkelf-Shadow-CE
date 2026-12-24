// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

use pyo3::prelude::*;
use sha3::{Digest, Sha3_512};
use std::collections::{HashSet, VecDeque};

/// Preserve the original observation resource policy.
#[pyfunction]
pub fn pq_observation_allowed(resource: Option<&str>) -> bool {
    matches!(resource, Some("xmlhttprequest" | "subdocument" | "media"))
}

/// Generate the initial session chain without changing entropy ownership.
#[pyfunction]
pub fn pq_initial_chain(seed: &[u8]) -> String {
    format!("{:x}", Sha3_512::digest(seed))
}

#[pyclass]
#[derive(Default)]
pub struct NativePQSession {
    seen: HashSet<String>,
    fifo: VecDeque<String>,
    #[pyo3(get)]
    total_requests: u64,
    #[pyo3(get, set)]
    generation: i64,
    #[pyo3(get, set)]
    rekeys: u64,
    #[pyo3(get, set)]
    seed_created: f64,
    #[pyo3(get, set)]
    last_update: f64,
    #[pyo3(get, set)]
    destroyed: bool,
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

    #[staticmethod]
    fn watchdog_issues(
        destroyed: bool,
        missing_chain: bool,
        generation: i64,
        seed_created: f64,
    ) -> Vec<&'static str> {
        let mut issues = Vec::new();
        if destroyed {
            issues.push("destroyed");
        }
        if missing_chain {
            issues.push("missing_chain");
        }
        if generation <= 0 {
            issues.push("invalid_generation");
        }
        if seed_created <= 0.0 {
            issues.push("missing_seed");
        }
        issues
    }

    fn lifecycle_initialize(&mut self, now: f64) {
        self.destroyed = false;
        self.seed_created = now;
        self.last_update = now;
        self.generation += 1;
    }

    fn lifecycle_touch(&mut self, now: f64) {
        self.last_update = now;
    }

    fn lifecycle_destroy(&mut self) {
        self.clear();
        self.last_update = 0.0;
        self.seed_created = 0.0;
        self.destroyed = true;
    }

    fn lifecycle_rekey(&mut self) {
        self.rekeys += 1;
    }

    fn lifecycle_watchdog(&mut self, missing_chain: bool) -> (Vec<&'static str>, bool) {
        let issues = Self::watchdog_issues(
            self.destroyed,
            missing_chain,
            self.generation,
            self.seed_created,
        );
        let recover = !issues.is_empty() && !self.destroyed;
        if recover {
            self.lifecycle_rekey();
        }
        (issues, recover)
    }

    fn lifecycle_ages(&self, now: f64) -> (i64, i64) {
        (
            (now - self.seed_created) as i64,
            (now - self.last_update) as i64,
        )
    }

    fn status_snapshot<'py>(
        &self,
        py: Python<'py>,
        now: f64,
        status: &str,
        tabs: usize,
    ) -> PyResult<Bound<'py, pyo3::types::PyDict>> {
        let (seed_age, last_update) = self.lifecycle_ages(now);
        let result = pyo3::types::PyDict::new(py);

        result.set_item("status", status)?;
        result.set_item("generation", self.generation)?;
        result.set_item("rekeys", self.rekeys)?;
        result.set_item("seed_age", seed_age)?;
        result.set_item("last_update", last_update)?;
        result.set_item("requests", self.total_requests)?;
        result.set_item("tabs", tabs)?;
        result.set_item("observed", self.observed())?;

        Ok(result)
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

#[pyclass]
#[derive(Default)]
pub struct NativePQTabs {
    tabs: std::collections::HashMap<String, (Vec<u8>, u64, u32)>,
}

#[pymethods]
impl NativePQTabs {
    #[new]
    fn new() -> Self {
        Self::default()
    }

    fn initialize(&mut self, seed: &[u8]) {
        self.tabs.insert(
            "boot".to_owned(),
            (
                seed.to_vec(),
                1,
                crate::darkelf_pq::pq_canvas_seed_native(seed),
            ),
        );
    }

    fn contains(&self, tab: &str) -> bool {
        self.tabs.contains_key(tab)
    }

    fn seed<'py>(
        &mut self,
        py: Python<'py>,
        tab: &str,
        seed: &[u8],
    ) -> Bound<'py, pyo3::types::PyBytes> {
        let entry = self.tabs.entry(tab.to_owned()).or_insert_with(|| {
            (
                seed.to_vec(),
                0,
                crate::darkelf_pq::pq_canvas_seed_native(seed),
            )
        });
        pyo3::types::PyBytes::new(py, &entry.0)
    }

    fn update(&mut self, tab: &str, url: &[u8]) -> PyResult<String> {
        let entry = self
            .tabs
            .get_mut(tab)
            .ok_or_else(|| pyo3::exceptions::PyKeyError::new_err(tab.to_owned()))?;
        let next = entry
            .1
            .checked_add(1)
            .ok_or_else(|| pyo3::exceptions::PyOverflowError::new_err("counter overflow"))?;
        let mut hash = Sha3_512::new();
        hash.update(&entry.0);
        hash.update(url);
        hash.update(entry.1.to_be_bytes());
        entry.1 = next;
        Ok(format!("{:x}", hash.finalize()))
    }

    fn canvas_seed(&self, tab: &str) -> u32 {
        self.tabs.get(tab).map_or(0, |entry| entry.2)
    }
    fn active(&self) -> bool {
        self.tabs
            .values()
            .fold(0u64, |sum, entry| sum.saturating_add(entry.1))
            > 1
    }
    fn status(&self) -> &'static str {
        if self.active() { "active" } else { "standby" }
    }

    fn count(&self) -> usize {
        self.tabs.len()
    }
    fn clear(&mut self) {
        self.tabs.clear();
    }
}

#[cfg(test)]
mod coordination_tests {
    use super::*;

    #[test]
    fn observation_resource_policy() {
        for resource in [
            None,
            Some(""),
            Some("document"),
            Some("subdocument"),
            Some("xmlhttprequest"),
            Some("media"),
            Some("script"),
            Some("image"),
            Some("stylesheet"),
            Some("websocket"),
            Some("MEDIA"),
            Some("other"),
        ] {
            assert_eq!(
                pq_observation_allowed(resource),
                matches!(
                    resource,
                    Some("xmlhttprequest") | Some("subdocument") | Some("media")
                )
            );
        }
    }

    #[test]
    fn initial_chain_vector() {
        assert_eq!(
            pq_initial_chain(b"abc"),
            concat!(
                "b751850b1a57168a5693cd924b6b096e",
                "08f621827444f70d884f5d0240d2712e",
                "10e116e9192af3c91a7ec57647e39340",
                "57340b4cf408d5a56592f8274eec53f0"
            )
        );
    }

    #[test]
    fn tab_status_transition() {
        let mut tabs = NativePQTabs::default();

        assert_eq!(tabs.status(), "standby");

        tabs.initialize(&[42u8; 32]);

        assert_eq!(tabs.status(), "standby");

        tabs.update("boot", b"https://example.com")
            .expect("boot tab must exist");

        assert_eq!(tabs.status(), "active");

        tabs.clear();

        assert_eq!(tabs.status(), "standby");
    }
}
