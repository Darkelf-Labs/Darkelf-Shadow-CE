// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

/// Return the next selected index, or None when cycling is unnecessary.
pub fn tab_cycle_index(count: i32, current: i32, forward: bool) -> Option<i32> {
    if count <= 1 || current < -1 || current >= count {
        return None;
    }
    let delta = if forward { 1 } else { -1 };
    Some((current + delta).rem_euclid(count))
}

/// Resolve a close request against the live Qt tab count.
pub fn tab_close_index(count: i32, current: i32, requested: Option<i32>) -> Option<i32> {
    let index = requested.unwrap_or(current);
    (index >= 0 && index < count).then_some(index)
}
