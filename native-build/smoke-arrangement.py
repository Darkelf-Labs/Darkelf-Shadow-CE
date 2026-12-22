# Copyright Darkelf Shadow CE contributors.
# SPDX-License-Identifier: LGPL-3.0-only

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from PySide6.QtCore import QRect, Qt
from PySide6.QtWidgets import QApplication
from shadow.native_qt import _bridge, tile_rect
from shadow.window_arrangement import _TrafficLight, _ArrangementPanel

app = QApplication([])


def run():
    if not (_bridge() is not None):
        raise AssertionError()
    results = []
    for w in (1, 5, 101, 1440, 1921):
        for cols in (1, 2, 3):
            for col in range(cols):
                for span in range(1, cols - col + 1):
                    for row in (0, 1):
                        actual = tile_rect(QRect(-1920, -10, w, 901), col, row, span, cols, 2)
                        left, rr = round(w * col / cols), round(w * (col + span) / cols)
                        top, bottom = round(901 * row / 2), round(901 * (row + 1) / 2)
                        if not (actual == (-1920 + left, -10 + top, max(1, rr - left), max(1, bottom - top))):
                            raise AssertionError()
    for glyph in ("×", "−", "+"):
        button = _TrafficLight("#ff5f57", glyph, "Test")
        for hover in (False, True):
            button._hovered = hover
            results.append(button.grab().toImage())
    panel = _ArrangementPanel(None, Qt.Widget)
    panel.resize(220, 320)
    results.append(panel.grab().toImage())
    return results


images = run()
if not (len(images) == 7 and all((not img.isNull() for img in images))):
    raise AssertionError()
print("Mandatory native arrangement geometry and painting smoke passed")

from PySide6.QtCore import QPoint  # noqa: E402
from PySide6.QtGui import QCursor  # noqa: E402
from PySide6.QtWidgets import QWidget  # noqa: E402
from shadow.native_qt import position_arrangement_popup, arrangement_hovered, tile_window  # noqa: E402

window = QWidget(None, Qt.FramelessWindowHint)
window.resize(400, 300)
button = QWidget(window)
button.setGeometry(10, 10, 20, 20)
panel = QWidget(None, Qt.Tool | Qt.FramelessWindowHint)
panel.resize(100, 80)
window.show()
app.processEvents()
position_arrangement_popup(button, panel)
area = button.screen().availableGeometry()
pos = button.mapToGlobal(QPoint(0, button.height() + 2))
if not (
    panel.pos()
    == QPoint(
        max(area.left(), min(pos.x(), area.right() - panel.width() + 1)),
        max(area.top(), min(pos.y(), area.bottom() - panel.height() + 1)),
    )
):
    raise AssertionError()
expected = (
    QRect(button.mapToGlobal(QPoint(0, 0)), button.size())
    .united(panel.frameGeometry())
    .adjusted(-4, -4, 4, 4)
    .contains(QCursor.pos())
)
if not (arrangement_hovered(button, panel) == expected):
    raise AssertionError()
expected = tile_rect(window.screen().availableGeometry(), 0, 0, 1, 2, 1)
tile_window(window, 0, 0, 1, 2, 1)
if not (window.geometry() == QRect(*expected)):
    raise AssertionError()
window.close()
panel.close()
print("Native arrangement actions passed")
