# Copyright Darkelf Shadow CE contributors.
# SPDX-License-Identifier: LGPL-3.0-only

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from PySide6.QtWidgets import QApplication, QWidget, QLabel, QPushButton
from shadow.native_qt import ShadowFloatingPanel, render_native_icon

app = QApplication([])
browser = QWidget()
browser.accent_color = "#A855F7"
browser.resize(900, 700)
panel = ShadowFloatingPanel(browser, "Smoke", 820, 700)
panel.body.addWidget(QLabel("Panel body"))
if not (panel.header.objectName() == "DarkelfFloatingHeader"):
    raise AssertionError()
if not (panel.body.count() == 1):
    raise AssertionError()
if not (not render_native_icon("source", "#80A855F7", 18).isNull()):
    raise AssertionError()
if not (not render_native_icon("dot", "#A855F7", 24).isNull()):
    raise AssertionError()
panel.show_panel()
app.processEvents()
if not (panel.isVisible()):
    raise AssertionError()
panel.header.findChild(QPushButton).click()
if not (not panel.isVisible()):
    raise AssertionError()
print("Native panel and icon smoke passed")
