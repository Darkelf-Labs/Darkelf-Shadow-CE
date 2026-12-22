# Copyright Darkelf Shadow CE contributors.
# SPDX-License-Identifier: LGPL-3.0-only

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from PySide6.QtWidgets import QApplication, QMainWindow, QFrame, QWidget, QPushButton, QLabel
from shadow import native_qt as n

app = QApplication([])
w = QMainWindow()
if not (n.configure_window(w) and w.minimumWidth() == 650):
    raise AssertionError()
h = QWidget()
n.section_header(h, "Title", "Subtitle")
if not (h.layout().count() == 2):
    raise AssertionError()
r = QFrame()
button = QPushButton()
desc = n.settings_row(r, "Title", "Description", button)
if not (desc.text() == "Description" and desc.wordWrap() and (button.parentWidget() == r)):
    raise AssertionError()
b = QPushButton()
n.accent_button(b, "#123456")
if not (b.width() == 36 and "#123456" in b.styleSheet()):
    raise AssertionError()
f = QFrame()
dot = QLabel(f)
n.badge_color(f, dot, "#123456")
if "#123456" not in dot.styleSheet():
    raise AssertionError()

f = QFrame()
label = n.chip(f, "Version", "#123456")
if not (label.text() == "Version"):
    raise AssertionError()
n.chip_color(f, label, "#abcdef")
if "#abcdef" not in label.styleSheet():
    raise AssertionError()
