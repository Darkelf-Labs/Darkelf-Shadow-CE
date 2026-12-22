# Copyright Darkelf Shadow CE contributors.
# SPDX-License-Identifier: LGPL-3.0-only

from .native_qt import apply_native_sheet as _native_sheet
from PySide6.QtCore import Qt
from shadow.native_qt import NativeMenu
from PySide6.QtGui import QColor


class DarkelfContextMenu(NativeMenu):
    def __init__(self, browser, parent=None):
        super().__init__(parent)

        self.browser = browser

        self.setAttribute(Qt.WA_TranslucentBackground)

        accent = QColor(browser.accent_color)

        r = accent.red()
        g = accent.green()
        b = accent.blue()

        _native_sheet(self, 41, format(browser.accent_color), format(r), format(g), format(b), format(browser.accent_color))

    def section(self):
        self.addSeparator()
