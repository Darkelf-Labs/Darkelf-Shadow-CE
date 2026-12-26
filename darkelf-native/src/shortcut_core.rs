// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

pub const SHIFT: u32 = 0x02000000;
pub const CTRL: u32 = 0x04000000;
pub const ALT: u32 = 0x08000000;
pub const META: u32 = 0x10000000;

pub const ESCAPE: u32 = 0x01000000;
pub const TAB: u32 = 0x01000001;
pub const BACKTAB: u32 = 0x01000002;
pub const RETURN: u32 = 0x01000004;
pub const ENTER: u32 = 0x01000005;
pub const PAGE_UP: u32 = 0x01000016;
pub const PAGE_DOWN: u32 = 0x01000017;
pub const F11: u32 = 0x0100003a;

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Action {
    NewTab,
    CloseTab,
    Reload,
    Find,
    FindNext,
    FindPrevious,
    AddressBar,
    FocusPage,
    NextTab,
    PreviousTab,
    ZoomIn,
    ZoomOut,
    ResetZoom,
    Snapshot,
    Fullscreen,
}

impl Action {
    pub fn name(self) -> &'static str {
        match self {
            Self::NewTab => "new_tab",
            Self::CloseTab => "close_tab",
            Self::Reload => "reload_page",
            Self::Find => "show_find_bar",
            Self::FindNext => "find_next",
            Self::FindPrevious => "find_previous",
            Self::AddressBar => "focus_address",
            Self::FocusPage => "focus_page",
            Self::NextTab => "next_tab",
            Self::PreviousTab => "prev_tab",
            Self::ZoomIn => "zoom_in",
            Self::ZoomOut => "zoom_out",
            Self::ResetZoom => "reset_zoom",
            Self::Snapshot => "take_snapshot",
            Self::Fullscreen => "toggle_fullscreen",
        }
    }
}

pub fn resolve(key: u32, modifiers: u32, text: &str, address_focused: bool) -> Option<Action> {
    let ctrl = modifiers & CTRL != 0;
    let meta = modifiers & META != 0;
    let shift = modifiers & SHIFT != 0;
    let alt = modifiers & ALT != 0;
    let primary = ctrl || meta;

    if primary && !alt {
        match key {
            84 if !shift => return Some(Action::NewTab),
            87 if !shift => return Some(Action::CloseTab),
            82 if !shift => return Some(Action::Reload),
            70 if !shift => return Some(Action::Find),
            71 if shift => return Some(Action::FindPrevious),
            71 => return Some(Action::FindNext),
            76 if !shift => return Some(Action::AddressBar),
            83 if shift => return Some(Action::Snapshot),
            43 | 61 => return Some(Action::ZoomIn),
            45 => return Some(Action::ZoomOut),
            48 => return Some(Action::ResetZoom),
            _ => {}
        }

        match text {
            "+" | "=" => return Some(Action::ZoomIn),
            "-" => return Some(Action::ZoomOut),
            "0" => return Some(Action::ResetZoom),
            _ => {}
        }
    }

    if ctrl && !alt {
        match key {
            BACKTAB => return Some(Action::PreviousTab),
            TAB if shift => return Some(Action::PreviousTab),
            TAB | PAGE_DOWN => return Some(Action::NextTab),
            PAGE_UP => return Some(Action::PreviousTab),
            _ => {}
        }
    }

    if key == ESCAPE && address_focused {
        return Some(Action::FocusPage);
    }

    if key == F11 || (alt && matches!(key, RETURN | ENTER)) {
        return Some(Action::Fullscreen);
    }

    None
}
