// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

use pyo3::prelude::*;

const SHIFT: u32 = 0x02000000;
const CTRL: u32 = 0x04000000;
const ALT: u32 = 0x08000000;
const META: u32 = 0x10000000;

const ESCAPE: u32 = 0x01000000;
const TAB: u32 = 0x01000001;
const BACKTAB: u32 = 0x01000002;
const RETURN: u32 = 0x01000004;
const ENTER: u32 = 0x01000005;
const PAGE_UP: u32 = 0x01000016;
const PAGE_DOWN: u32 = 0x01000017;
const F11: u32 = 0x0100003a;

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
enum Action {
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
    fn name(self) -> &'static str {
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

fn resolve(key: u32, modifiers: u32, text: &str, address_focused: bool) -> Option<Action> {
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

#[pyclass]
#[derive(Default)]
pub struct NativeShortcutEngine {
    pending: Option<(u32, u32, Action)>,
}

#[pymethods]
impl NativeShortcutEngine {
    #[new]
    fn new() -> Self {
        Self::default()
    }

    fn reset(&mut self) {
        self.pending = None;
    }

    fn match_key(
        &self,
        key: u32,
        modifiers: u32,
        text: &str,
        address_focused: bool,
    ) -> Option<String> {
        resolve(key, modifiers, text, address_focused).map(|action| action.name().to_owned())
    }

    fn process(
        &mut self,
        phase: &str,
        key: u32,
        modifiers: u32,
        text: &str,
        address_focused: bool,
        auto_repeat: bool,
    ) -> (bool, Option<String>) {
        let action = resolve(key, modifiers, text, address_focused);

        match phase {
            "override" => {
                self.pending = action.map(|a| (key, modifiers, a));
                (action.is_some(), None)
            }
            "press" => {
                let pending = self.pending.take();

                let action = match pending {
                    Some((k, m, a)) if k == key && m == modifiers => Some(a),
                    _ => action,
                };

                match action {
                    Some(a) => {
                        if auto_repeat
                            && matches!(
                                a,
                                Action::NewTab
                                    | Action::CloseTab
                                    | Action::Snapshot
                                    | Action::Fullscreen
                            )
                        {
                            return (true, None);
                        }

                        (true, Some(a.name().to_owned()))
                    }
                    None => (false, None),
                }
            }
            "release" => {
                self.pending = None;
                (false, None)
            }
            _ => (false, None),
        }
    }
}

#[pyfunction]
pub fn shortcut_registry() -> Vec<(&'static str, &'static str, &'static str)> {
    vec![
        ("Tabs", "Primary+T", "Open new tab"),
        ("Tabs", "Primary+W", "Close current tab"),
        ("Tabs", "Qt Ctrl+Tab / Page Down", "Next tab"),
        ("Tabs", "Qt Ctrl+Shift+Tab / Page Up", "Previous tab"),
        ("Navigation", "Primary+L", "Focus address bar"),
        ("Navigation", "Primary+R", "Reload page"),
        ("Navigation", "Escape", "Return focus to webpage"),
        ("Find", "Primary+F", "Open find bar"),
        ("Find", "Primary+G", "Find next match"),
        ("Find", "Primary+Shift+G", "Find previous match"),
        ("Zoom", "Primary++ / =", "Zoom in"),
        ("Zoom", "Primary+-", "Zoom out"),
        ("Zoom", "Primary+0", "Reset zoom"),
        ("Snapshots", "Primary+Shift+S", "Take snapshot"),
        ("Window", "F11 / Alt+Return", "Toggle fullscreen"),
    ]
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn primary_shortcuts() {
        for modifier in [CTRL, META] {
            assert_eq!(resolve(84, modifier, "", false), Some(Action::NewTab));
            assert_eq!(resolve(87, modifier, "", false), Some(Action::CloseTab));
            assert_eq!(
                resolve(71, modifier | SHIFT, "", false),
                Some(Action::FindPrevious)
            );
        }
    }

    #[test]
    fn override_does_not_execute() {
        let mut engine = NativeShortcutEngine::default();

        assert_eq!(
            engine.process("override", 84, CTRL, "", false, false),
            (true, None)
        );

        assert_eq!(
            engine.process("press", 84, CTRL, "", false, false),
            (true, Some("new_tab".to_owned()))
        );
    }

    #[test]
    fn repeated_new_tab_is_suppressed() {
        let mut engine = NativeShortcutEngine::default();

        assert_eq!(
            engine.process("press", 84, CTRL, "", false, true),
            (true, None)
        );
    }

    #[test]
    fn reset_clears_pending_state() {
        let mut engine = NativeShortcutEngine::default();
        engine.process("override", 84, CTRL, "", false, false);
        engine.reset();
        assert!(engine.pending.is_none());
    }

    #[test]
    fn focus_and_tab_navigation() {
        assert_eq!(resolve(ESCAPE, 0, "", true), Some(Action::FocusPage));
        assert_eq!(resolve(ESCAPE, 0, "", false), None);
        assert_eq!(
            resolve(BACKTAB, CTRL | SHIFT, "", false),
            Some(Action::PreviousTab)
        );
    }

    #[test]
    fn unrelated_keys_are_not_consumed() {
        assert_eq!(resolve(65, 0, "a", false), None);
        assert_eq!(resolve(84, CTRL | ALT, "", false), None);
    }
}
