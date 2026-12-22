# Copyright Darkelf Shadow CE contributors.
# SPDX-License-Identifier: LGPL-3.0-only

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from PySide6.QtWidgets import QApplication, QToolButton
from PySide6.QtGui import QIcon
from shadow.native_qt import NativeMenu, _bridge, align_toolbar_menu

app = QApplication([])


def run():
    if not (_bridge() is not None):
        raise AssertionError()
    menu = NativeMenu()
    action = menu.addAction(QIcon(), "Back")
    other = menu.addAction("Forward")
    calls = []
    action.triggered.connect(lambda: calls.append("Back"))
    action.trigger()
    if not (calls == ["Back"] and action.parent() == menu):
        raise AssertionError()
    if not (menu.actions() == [action, other]):
        raise AssertionError()
    button = QToolButton()
    if align_toolbar_menu(menu, button) is not True:
        raise AssertionError()
    result = [a.text() for a in menu.actions()]
    menu.clear()
    if not (not menu.actions()):
        raise AssertionError()
    return result


if not (run() == ["Back", "Forward"]):
    raise AssertionError()
print("Mandatory native menu actions passed")
