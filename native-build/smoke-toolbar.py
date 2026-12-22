# Copyright Darkelf Shadow CE contributors.
# SPDX-License-Identifier: LGPL-3.0-only

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from PySide6.QtWidgets import QApplication, QToolBar, QToolButton
from PySide6.QtGui import QAction
from shadow.native_qt import configure_toolbar_buttons

app = QApplication([])


def run():
    tb = QToolBar()
    actions = [QAction(name, tb) for name in ("Back", "Forward", "Reload")]
    for action in actions:
        tb.addAction(action)
    bookmark = QToolButton()
    tb.addWidget(bookmark)
    if configure_toolbar_buttons(tb, bookmark, actions) is not True:
        raise AssertionError()
    if not (not tb.isMovable() and tb.iconSize().width() == 24):
        raise AssertionError()
    buttons = [tb.widgetForAction(a) for a in actions]
    if not (all((b.autoRaise() for b in buttons))):
        raise AssertionError()
    return ["".join(b.styleSheet().split()) for b in [bookmark, *buttons]]


styles = run()
if not (len(set(styles)) == 1):
    raise AssertionError()
if not (all(("border-radius:10px" in style and "rgba(255,255,255,.08)" in style for style in styles))):
    raise AssertionError()
print("Mandatory native toolbar styling passed")
