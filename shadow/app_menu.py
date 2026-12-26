# Copyright Darkelf Shadow CE contributors.
# SPDX-License-Identifier: LGPL-3.0-only

"""AppKit menu and native About panel; Python owns only browser dispatch."""

import ctypes as C
import sys
from pathlib import Path
from importlib.metadata import version

from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QApplication, QWidget
from shiboken6 import isValid

from shadow.native_qt import _fn, _ptr, _accent

APP_VERSION = "8.0.0"
_CALLBACK = C.CFUNCTYPE(None, C.c_int)
_LINKS = {
    3: "https://github.com/Darkelf-Labs/Darkelf-Shadow-CE/blob/main/THIRD_PARTY_NOTICES.md",
    4: "https://pypi.org/project/darkelf-shadow/",
    5: "https://github.com/Darkelf-Labs/Darkelf-Shadow-CE",
    7: "https://darkelfbrowser.com/",
}


class ApplicationMenu:
    def __init__(self, browser):
        self.browser = browser
        self.closed = False
        self.callback = _CALLBACK(self._queue_action)
        app = QApplication.instance()
        app.aboutToQuit.connect(self.close)
        app.focusWindowChanged.connect(self._focus_changed)

    def _focus_changed(self, _window):
        QTimer.singleShot(0, self.install)

    def install(self):
        if self.closed or not isValid(self.browser):
            return False
        if sys.platform != "darwin":
            if not hasattr(self, "qt_about_action"):
                self.qt_about_action = self.browser.menu_btn.menu().addAction("About Darkelf Shadow")
                self.qt_about_action.triggered.connect(self.show_about)
            self.refresh()
            return True
        installed = _fn("darkelf_appmenu_install", [_CALLBACK])(self.callback)
        self.refresh()
        if not installed:
            print("[Darkelf] Native application menu unavailable; retrying on window focus")
        return bool(installed)

    def refresh(self):
        if self.closed or not isValid(self.browser):
            return
        color = _accent(self.browser.accent_color)
        if sys.platform == "darwin" and not _fn("darkelf_appmenu_accent", [C.c_char_p])(color):
            raise RuntimeError("Native application menu accent failed")
        if not _fn("darkelf_about_refresh", [C.c_void_p, C.c_char_p])(_ptr(self.browser, QWidget), color):
            raise RuntimeError("Native About accent failed")

    def _queue_action(self, action):
        # Leave AppKit menu tracking before opening Qt windows or navigating.
        QTimer.singleShot(0, lambda: self.dispatch(action))

    def dispatch(self, action):
        if self.closed or not isValid(self.browser) or getattr(self.browser, "_shadow_close_pending", False):
            return
        if action == 1:
            self.show_about()
        elif action == 2:
            self.browser.show_settings_dialog()
        elif action == 6:
            self.browser.close()
        elif action in _LINKS:
            self.browser.navigate_to(_LINKS[action])

    def show_about(self):
        from PySide6 import QtWebEngineCore

        def runtime_version(name):
            fn = getattr(QtWebEngineCore, name, None)
            return str(fn()) if callable(fn) else "Unavailable"

        icon = Path(__file__).resolve().parent / "assets/darkelf-mark-256.png"
        values = (
            self.browser.accent_color,
            APP_VERSION,
            runtime_version("qWebEngineChromiumVersion"),
            runtime_version("qWebEngineVersion"),
            version("darkelf-native"),
            str(icon),
        )
        if not _fn("darkelf_about_show", [C.c_void_p] + [C.c_char_p] * 6 + [_CALLBACK])(
            _ptr(self.browser, QWidget), *map(_accent, values), self.callback
        ):
            raise RuntimeError("Native About panel failed")

    def close(self):
        if not self.closed:
            self.closed = True
            if sys.platform == "darwin":
                _fn("darkelf_appmenu_uninstall", [], None)()


def install_application_menu(browser):
    browser._application_menu = ApplicationMenu(browser)
    QTimer.singleShot(0, browser._application_menu.install)
