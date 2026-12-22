// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

use pyo3::prelude::*;

/// Transient per-view state; Qt owns the view and its lifecycle.
#[pyclass]
pub struct NativeTabState {
    #[pyo3(get, set)]
    link_url: String,
}

#[pymethods]
impl NativeTabState {
    #[new]
    fn new() -> Self {
        Self {
            link_url: String::new(),
        }
    }
}

/// Return the next selected index, or None when cycling is unnecessary.
#[pyfunction]
pub fn tab_cycle_index(count: i32, current: i32, forward: bool) -> Option<i32> {
    if count <= 1 || current < -1 || current >= count {
        return None;
    }
    let delta = if forward { 1 } else { -1 };
    Some((current + delta).rem_euclid(count))
}

/// Resolve a close request against the live Qt tab count.
#[pyfunction]
pub fn tab_close_index(count: i32, current: i32, requested: Option<i32>) -> Option<i32> {
    let index = requested.unwrap_or(current);
    (index >= 0 && index < count).then_some(index)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn cycling() {
        assert_eq!(tab_cycle_index(3, 2, true), Some(0));
        assert_eq!(tab_cycle_index(3, 0, false), Some(2));
        assert_eq!(tab_cycle_index(1, 0, true), None);
        assert_eq!(tab_cycle_index(3, -1, false), Some(1));
        assert_eq!(tab_cycle_index(3, 3, true), None);
    }

    #[test]
    fn closing() {
        assert_eq!(tab_close_index(3, 1, None), Some(1));
        assert_eq!(tab_close_index(3, 1, Some(2)), Some(2));
        assert_eq!(tab_close_index(3, 1, Some(3)), None);
        assert_eq!(tab_close_index(0, -1, None), None);
    }
}
