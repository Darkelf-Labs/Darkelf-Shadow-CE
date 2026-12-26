// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only
#[path = "../../src/tab_core.rs"]
mod tab_core;

#[unsafe(no_mangle)]
pub extern "C" fn darkelf_abi_version() -> u32 {
    1
}

// -1 means no valid index; forward must be 0 or 1.
#[unsafe(no_mangle)]
pub extern "C" fn darkelf_tab_cycle(count: i32, current: i32, forward: u8) -> i32 {
    if forward > 1 {
        return -1;
    }
    tab_core::tab_cycle_index(count, current, forward == 1).unwrap_or(-1)
}

// requested == -1 means use current index.
#[unsafe(no_mangle)]
pub extern "C" fn darkelf_tab_close(count: i32, current: i32, requested: i32) -> i32 {
    tab_core::tab_close_index(count, current, (requested != -1).then_some(requested)).unwrap_or(-1)
}

#[path = "../../src/navigation_core.rs"]
mod navigation_core;

/// Returns UTF-8 byte length, -1 for empty input, -2 for invalid input,
/// -3 for panic. A null output with zero capacity queries the size.
/// If capacity is insufficient, returns required length without writing.
/// # Safety
/// Nonempty input ranges must be readable; output must be writable for
/// capacity bytes when non-null. All ranges must be valid and nonoverlapping.
#[unsafe(no_mangle)]
pub unsafe extern "C" fn darkelf_navigation_target(
    text: *const u8,
    text_len: usize,
    base: *const u8,
    base_len: usize,
    output: *mut u8,
    capacity: usize,
) -> isize {
    std::panic::catch_unwind(|| {
        if text_len > isize::MAX as usize
            || base_len > isize::MAX as usize
            || (text.is_null() && text_len != 0)
            || (base.is_null() && base_len != 0)
            || (output.is_null() && capacity != 0)
        {
            return -2;
        }
        let text = if text_len == 0 {
            &[]
        } else {
            unsafe { std::slice::from_raw_parts(text, text_len) }
        };
        let base = if base_len == 0 {
            &[]
        } else {
            unsafe { std::slice::from_raw_parts(base, base_len) }
        };
        let (Ok(text), Ok(base)) = (std::str::from_utf8(text), std::str::from_utf8(base)) else {
            return -2;
        };
        let Some(target) = navigation_core::navigation_target(text, base) else {
            return -1;
        };
        let Ok(len) = isize::try_from(target.len()) else {
            return -2;
        };
        if !output.is_null() && capacity >= target.len() {
            unsafe {
                std::ptr::copy_nonoverlapping(target.as_ptr(), output, target.len());
            }
        }
        len
    })
    .unwrap_or(-3)
}

#[path = "../../src/browser_services_core.rs"]
#[allow(dead_code)]
mod browser_services_core;

/// Returns 0 for unknown total, 1 for a written percentage, -2 for null output.
/// # Safety
/// Output must be valid and aligned for one i64 when non-null.
#[unsafe(no_mangle)]
pub unsafe extern "C" fn darkelf_download_percent(
    received: i64,
    total: i64,
    output: *mut i64,
) -> i32 {
    if output.is_null() {
        return -2;
    }
    match browser_services_core::download_progress_percent(received, total) {
        Some(value) => {
            unsafe {
                output.write(value);
            }
            1
        }
        None => 0,
    }
}

/// Returns 1 for an eligible URL, 0 for a rejected URL, -2 for invalid UTF-8.
/// Existing URLs are supplied as a NUL-separated UTF-8 buffer.
/// # Safety
/// Nonempty input ranges must be readable for their specified lengths.
#[unsafe(no_mangle)]
pub unsafe extern "C" fn darkelf_bookmark_can_add(
    url: *const u8,
    url_len: usize,
    existing: *const u8,
    existing_len: usize,
) -> i32 {
    std::panic::catch_unwind(|| {
        if url_len > isize::MAX as usize
            || existing_len > isize::MAX as usize
            || (url.is_null() && url_len != 0)
            || (existing.is_null() && existing_len != 0)
        {
            return -2;
        }
        let url = if url_len == 0 {
            &[]
        } else {
            unsafe { std::slice::from_raw_parts(url, url_len) }
        };
        let existing = if existing_len == 0 {
            &[]
        } else {
            unsafe { std::slice::from_raw_parts(existing, existing_len) }
        };
        let (Ok(url), Ok(existing)) = (std::str::from_utf8(url), std::str::from_utf8(existing))
        else {
            return -2;
        };
        if url.contains('\0') {
            return -2;
        }
        i32::from(browser_services_core::bookmark_can_add(
            url,
            existing.split('\0').map(str::to_owned).collect(),
        ))
    })
    .unwrap_or(-3)
}

#[path = "../../src/shortcut_core.rs"]
mod shortcut_core;

/// Resolve a Qt key to a stable ASCII action name. Zero means no action.
/// Returns required byte length, or -2 for invalid input, -3 for panic.
/// # Safety
/// Input and output ranges must be valid and nonoverlapping.
#[unsafe(no_mangle)]
pub unsafe extern "C" fn darkelf_shortcut_match(
    key: u32,
    modifiers: u32,
    text: *const u8,
    text_len: usize,
    address_focused: u8,
    output: *mut u8,
    capacity: usize,
) -> isize {
    std::panic::catch_unwind(|| {
        if address_focused > 1
            || text_len > isize::MAX as usize
            || (text.is_null() && text_len != 0)
            || (output.is_null() && capacity != 0)
        {
            return -2;
        }
        let bytes = if text_len == 0 {
            &[]
        } else {
            unsafe { std::slice::from_raw_parts(text, text_len) }
        };
        let Ok(text) = std::str::from_utf8(bytes) else {
            return -2;
        };
        let Some(action) = shortcut_core::resolve(key, modifiers, text, address_focused == 1)
        else {
            return 0;
        };
        let name = action.name().as_bytes();
        if !output.is_null() && capacity >= name.len() {
            unsafe {
                std::ptr::copy_nonoverlapping(name.as_ptr(), output, name.len());
            }
        }
        name.len() as isize
    })
    .unwrap_or(-3)
}
