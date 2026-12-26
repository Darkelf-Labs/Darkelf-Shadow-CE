# Copyright Darkelf Shadow CE contributors.
# SPDX-License-Identifier: LGPL-3.0-only

from .native_qt import NativeMenu, style_context_menu


class DarkelfContextMenu(NativeMenu):
    def __init__(self, browser, parent=None):
        super().__init__(parent)

        self.browser = browser

        style_context_menu(self, browser.accent_color)

    def section(self):
        self.addSeparator()
