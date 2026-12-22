# Copyright Darkelf Shadow CE contributors.
# SPDX-License-Identifier: LGPL-3.0-only

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from PySide6.QtCore import QPoint, Qt
from PySide6.QtWidgets import QApplication, QMainWindow, QWidget, QLabel, QTabWidget
from shadow.native_qt import window_resize_edges, position_link_preview, select_tab

app = QApplication([])
w = QMainWindow()
w.resize(800, 600)
if not (window_resize_edges(w, QPoint(0, 0)) == Qt.LeftEdge | Qt.TopEdge):
    raise AssertionError()
if not (window_resize_edges(w, QPoint(799, 599)) == Qt.RightEdge | Qt.BottomEdge):
    raise AssertionError()
if not (not window_resize_edges(w, QPoint(400, 300))):
    raise AssertionError()
v = QWidget()
v.resize(400, 200)
preview_label = QLabel(v)
position_link_preview(preview_label, v, "https://example.org/" + "x" * 500)
if not (not preview_label.isHidden() and preview_label.width() <= 384 and (preview_label.geometry().bottom() == 199)):
    raise AssertionError()
position_link_preview(preview_label, v, "")
if not (preview_label.isHidden()):
    raise AssertionError()
t = QTabWidget()
t.addTab(QWidget(), "A")
t.addTab(QWidget(), "B")
select_tab(t, 1)
if not (t.currentIndex() == 1):
    raise AssertionError()
print("Native functional UI checks passed")
