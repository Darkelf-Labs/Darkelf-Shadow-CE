// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

use pyo3::prelude::*;

/// Session-only records; Qt icons remain in the presentation layer.
#[pyclass]
#[derive(Default)]
pub struct NativeBookmarks {
    records: Vec<(String, String)>,
}

#[pymethods]
impl NativeBookmarks {
    #[new]
    fn new() -> Self {
        Self::default()
    }
    fn contains(&self, url: &str) -> bool {
        self.records.iter().any(|(_, u)| u == url)
    }
    fn add(&mut self, title: String, url: String) -> bool {
        if url.is_empty() || self.contains(&url) {
            return false;
        }
        self.records.insert(0, (title, url));
        true
    }
    fn remove(&mut self, title: &str, url: &str) {
        self.records.retain(|(t, u)| t != title || u != url);
    }
    fn snapshot(&self) -> Vec<(String, String)> {
        self.records.clone()
    }
    fn __len__(&self) -> usize {
        self.records.len()
    }
}

/// Qt reports actual transfer events; Rust owns the presentation state.
#[pyclass]
#[derive(Default)]
pub struct NativeDownloadState {
    received: i64,
    total: i64,
    state: i32,
}

#[pymethods]
impl NativeDownloadState {
    #[new]
    fn new() -> Self {
        Self::default()
    }
    fn update(&mut self, received: i64, total: i64) -> Option<i64> {
        self.received = received;
        self.total = total;
        crate::browser_services::download_progress_percent(self.received, self.total)
    }
    fn transition(&mut self, state: i32) -> Option<&'static str> {
        self.state = state;
        match self.state {
            2 => Some("Done"),
            3 => Some("Remove"),
            4 => Some("Failed"),
            _ => None,
        }
    }
    fn should_cancel(&self) -> bool {
        self.state == 1
    }
}
