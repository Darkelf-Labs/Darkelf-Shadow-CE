// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

use pyo3::prelude::*;
use std::collections::VecDeque;

#[pyclass]
pub struct NativeInspectorHistory {
    lines: VecDeque<String>,
}

#[pymethods]
impl NativeInspectorHistory {
    #[new]
    fn new() -> Self {
        Self {
            lines: VecDeque::new(),
        }
    }
    fn append(&mut self, line: String) -> bool {
        self.lines.push_back(line);
        if self.lines.len() > 2000 {
            self.lines.pop_front();
            true
        } else {
            false
        }
    }
    fn clear(&mut self) {
        self.lines.clear();
    }
    fn snapshot(&self) -> Vec<String> {
        self.lines.iter().cloned().collect()
    }
}

#[pyclass]
pub struct NativeCommandHistory {
    commands: Vec<String>,
    index: usize,
}

#[pymethods]
impl NativeCommandHistory {
    #[new]
    fn new() -> Self {
        Self {
            commands: Vec::new(),
            index: 0,
        }
    }
    fn remember(&mut self, command: String) {
        if command.is_empty() {
            return;
        }
        if self.commands.last() != Some(&command) {
            self.commands.push(command);
        }
        self.index = self.commands.len();
    }
    fn navigate(&mut self, up: bool) -> Option<String> {
        if self.commands.is_empty() {
            return None;
        }
        self.index = if up {
            self.index.saturating_sub(1)
        } else {
            (self.index + 1).min(self.commands.len())
        };
        Some(self.commands.get(self.index).cloned().unwrap_or_default())
    }
}

#[pyfunction]
pub fn inspector_log_line(stamp: &str, level: &str, text: &str) -> String {
    let prefix = match level.to_lowercase().as_str() {
        "system" => "[SYSTEM]",
        "info" => "[INFO]",
        "warn" => "[WARN]",
        "error" => "[ERROR]",
        "security" => "[SECURITY]",
        "quantum" => "[QUANTUM]",
        "miniai" => "[MINIAI]",
        "network" => "[NETWORK]",
        "js" => "[JS]",
        "cmd" => ">",
        _ => "[LOG]",
    };
    format!("{stamp} {prefix} {text}")
}

#[pyfunction]
pub fn inspector_short_chain(chain: &str) -> String {
    if chain.is_empty() || chain.eq_ignore_ascii_case("none") {
        return "Unavailable".into();
    }
    if chain.chars().count() > 42 {
        let mut short: String = chain.chars().take(42).collect();
        short.push_str("...");
        short
    } else {
        chain.into()
    }
}

#[pyclass]
pub struct NativeNetworkCounts {
    requests: u64,
    blocked: u64,
}
#[pymethods]
impl NativeNetworkCounts {
    #[new]
    fn new() -> Self {
        Self {
            requests: 0,
            blocked: 0,
        }
    }
    fn request(&mut self) -> u64 {
        self.requests = self.requests.saturating_add(1);
        self.requests
    }
    fn block(&mut self) -> u64 {
        self.blocked = self.blocked.saturating_add(1);
        self.blocked
    }
    fn clear(&mut self) {
        self.requests = 0;
        self.blocked = 0;
    }
}
