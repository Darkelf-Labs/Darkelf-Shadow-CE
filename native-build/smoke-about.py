# Copyright Darkelf Shadow CE contributors.
# SPDX-License-Identifier: LGPL-3.0-only

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from PySide6.QtWidgets import QApplication, QWidget, QMainWindow, QMenuBar, QPushButton, QToolButton, QMenu  # noqa: E402
from shadow.native_qt import _fn  # noqa: E402
from shadow.app_menu import ApplicationMenu  # noqa: E402


class Browser(QMainWindow):
    accent_color = "#2998ff"

    def show_settings_dialog(self):
        self.settings_opened = True

    def navigate_to(self, url):
        self.last_url = url


app = QApplication([])
browser = Browser()
browser.menu_btn = QToolButton(browser)
browser.menu_btn.setMenu(QMenu(browser.menu_btn))
# Establish a native Qt menu bar before replacing its application submenu.
bar = QMenuBar()
bar.setNativeMenuBar(True)
bar.addMenu("Test")
browser.show()
app.processEvents()
menu = ApplicationMenu(browser)
if not (menu.install()):
    raise AssertionError("AppKit application menu unavailable")
if sys.platform == "darwin":
    if not (_fn("darkelf_appmenu_count", [])() == 11):
        raise AssertionError()
menu.show_about()
app.processEvents()
dialog = browser.findChild(QWidget, "shadowAbout")
if not (dialog is not None and dialog.isVisible()):
    raise AssertionError()
browser.accent_color = "#22c55e"
menu.refresh()
if not (dialog.property("darkelfPanelAccent") == "#22c55e"):
    raise AssertionError()
if "#22c55e" not in dialog.findChild(QWidget, "shadowAboutBody").styleSheet():
    raise AssertionError()
from PySide6.QtCore import Qt  # noqa: E402

if not (dialog.windowFlags() & Qt.WindowType.FramelessWindowHint):
    raise AssertionError()
settings = next(b for b in dialog.findChildren(QPushButton) if b.text() == "Settings")
settings.click()
app.processEvents()
if not (browser.settings_opened):
    raise AssertionError()
menu.dispatch(5)
if not (browser.last_url.endswith("Darkelf-Shadow-CE")):
    raise AssertionError()
menu.close()
if sys.platform == "darwin":
    if not (_fn("darkelf_appmenu_count", [])() == 0):
        raise AssertionError()
print("Native application menu, About panel, accent and Settings smoke passed")
