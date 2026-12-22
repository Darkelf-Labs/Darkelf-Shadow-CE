// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

use pyo3::prelude::*;
use std::collections::VecDeque;

#[pyclass]
#[derive(Default)]
pub struct NativeAnomalyWindows {
    trackers: VecDeque<f64>,
    requests: VecDeque<f64>,
}

#[pymethods]
impl NativeAnomalyWindows {
    #[new]
    fn new() -> Self {
        Self::default()
    }

    fn tracker_count(&mut self, now: f64) -> usize {
        if self.trackers.len() == 50 {
            self.trackers.pop_front();
        }
        self.trackers.push_back(now);
        self.trackers.iter().filter(|&&t| now - t < 2.0).count()
    }

    fn request_count(&mut self, now: f64) -> usize {
        while self.requests.front().is_some_and(|&t| now - t >= 1.0) {
            self.requests.pop_front();
        }
        if self.requests.len() == 3502 {
            self.requests.pop_front();
        }
        self.requests.push_back(now);
        self.requests.len()
    }
}
