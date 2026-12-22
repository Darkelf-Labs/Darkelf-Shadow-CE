// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

use pyo3::exceptions::PyValueError;
use pyo3::prelude::*;
use std::collections::BTreeSet;

#[pyclass]
pub struct NativeScriptShield {
    mode: String,
    trusted: BTreeSet<String>,
    blocked: BTreeSet<String>,
    temporary: BTreeSet<String>,
}

#[pymethods]
impl NativeScriptShield {
    #[new]
    fn new(mode: String, trusted: Vec<String>, blocked: Vec<String>) -> Self {
        Self {
            mode: if matches!(mode.as_str(), "standard" | "enhanced" | "strict") {
                mode
            } else {
                "standard".into()
            },
            trusted: trusted.into_iter().collect(),
            blocked: blocked.into_iter().collect(),
            temporary: BTreeSet::new(),
        }
    }

    #[getter]
    fn mode(&self) -> &str {
        &self.mode
    }

    fn set_mode(&mut self, mode: &str) -> PyResult<()> {
        if !matches!(mode, "standard" | "enhanced" | "strict") {
            return Err(PyValueError::new_err(mode.to_owned()));
        }
        self.mode = mode.into();
        Ok(())
    }

    fn permission(&self, host: &str) -> &'static str {
        if self.blocked.contains(host) {
            "blocked"
        } else if self.trusted.contains(host) {
            "trusted"
        } else if self.temporary.contains(host) {
            "temporary"
        } else {
            "default"
        }
    }

    fn set_permission(&mut self, host: &str, permission: &str) -> bool {
        if host.is_empty() || !matches!(permission, "default" | "trusted" | "temporary" | "blocked")
        {
            return false;
        }
        self.trusted.remove(host);
        self.blocked.remove(host);
        self.temporary.remove(host);
        match permission {
            "trusted" => self.trusted.insert(host.into()),
            "blocked" => self.blocked.insert(host.into()),
            "temporary" => self.temporary.insert(host.into()),
            _ => false,
        };
        true
    }

    fn persistent_permissions(&self) -> (Vec<String>, Vec<String>) {
        (
            self.trusted.iter().cloned().collect(),
            self.blocked.iter().cloned().collect(),
        )
    }

    fn settings_snapshot(&self) -> (String, Vec<String>, Vec<String>) {
        let (trusted, blocked) = self.persistent_permissions();
        (self.mode.clone(), trusted, blocked)
    }

    fn update_mode(&mut self, mode: &str) -> PyResult<String> {
        self.set_mode(mode)?;
        Ok(self.mode.clone())
    }

    fn update_permission(
        &mut self,
        host: &str,
        permission: &str,
    ) -> Option<(Vec<String>, Vec<String>)> {
        if self.set_permission(host, permission) {
            Some(self.persistent_permissions())
        } else {
            None
        }
    }

    fn allows_javascript(&self, host: &str) -> bool {
        let permission = self.permission(host);
        self.mode == "standard"
            || (permission != "blocked"
                && (self.mode != "strict" || matches!(permission, "trusted" | "temporary")))
    }

    fn allows_request(&self, first: &str, target: &str, kind: Option<&str>) -> bool {
        if !matches!(
            kind,
            Some("script" | "worker" | "serviceworker" | "subdocument" | "object")
        ) || self.mode == "standard"
        {
            return true;
        }
        let first_permission = self.permission(first);
        let target_permission = self.permission(target);
        if first_permission == "blocked" || target_permission == "blocked" {
            return false;
        }
        if matches!(first_permission, "trusted" | "temporary") {
            return true;
        }
        self.allows_javascript(first)
            && !target.is_empty()
            && (target == first || matches!(target_permission, "trusted" | "temporary"))
    }
}
