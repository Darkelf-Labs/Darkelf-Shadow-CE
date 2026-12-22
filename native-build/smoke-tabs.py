# Copyright Darkelf Shadow CE contributors.
# SPDX-License-Identifier: LGPL-3.0-only

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from PySide6.QtWidgets import QApplication, QTabWidget, QToolButton, QWidget
from PySide6.QtCore import Qt, QSize
from shadow.native_qt import configure_tabs, style_tabs, style_plus

app = QApplication([])
tabs = QTabWidget()
plus = QToolButton()
configure_tabs(tabs, plus, "#a855f7")
if not (tabs.tabsClosable() and tabs.isMovable() and (not tabs.documentMode())):
    raise AssertionError()
if not (tabs.iconSize() == QSize(18, 18) and plus.size() == QSize(32, 32)):
    raise AssertionError()
if not (plus.text() == "+" and plus.cursor().shape() == Qt.PointingHandCursor):
    raise AssertionError()
for accent, rgb in [("#a855f7", "168, 85, 247"), ("#123456", "18, 52, 86")]:
    style_tabs(tabs, accent)
    style_plus(plus, accent)
    if not (accent in tabs.styleSheet() and accent in plus.styleSheet()):
        raise AssertionError()
    for alpha in ("0.20", "0.25", "0.35"):
        if f"rgba({rgb}, {alpha})" not in tabs.styleSheet():
            raise AssertionError()
    if "QTabBar::close-button" not in tabs.styleSheet():
        raise AssertionError()
    if not ("%1" not in tabs.styleSheet()):
        raise AssertionError()
tabs.setCornerWidget(plus, Qt.TopRightCorner)
calls = []
plus.clicked.connect(lambda: calls.append(True))
plus.click()
if not (calls == [True]):
    raise AssertionError()
tabs.addTab(QWidget(), "One")
tabs.addTab(QWidget(), "Two")
tabs.tabBar().moveTab(0, 1)
if not (tabs.tabText(1) == "One"):
    raise AssertionError()
print("Mandatory native tabs passed")
