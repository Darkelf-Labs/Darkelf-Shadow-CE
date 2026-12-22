# Copyright Darkelf Shadow CE contributors.
# SPDX-License-Identifier: LGPL-3.0-only

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from PySide6.QtWidgets import QApplication, QDialog, QStackedWidget, QPushButton, QWidget, QFrame
from shadow import native_qt as n

app = QApplication([])
d = QDialog()
stack = QStackedWidget()
buttons = [QPushButton(str(i)) for i in range(5)]
n.shell(d, stack, *buttons)
if not (d.layout().count() == 2 and d.findChild(QFrame, "Sidebar").width() == 260):
    raise AssertionError()
if not (all(b.isCheckable() and b.width() == 200 for b in buttons[:4])):
    raise AssertionError()
if not (buttons[4].height() == 48 and stack.parentWidget().objectName() == "Content"):
    raise AssertionError()
widget = QWidget()
n.static_style(widget, 0)
if not (
    widget.styleSheet()
    == (
        "\n"
        "        QDialog{\n"
        "            background:#090b12;\n"
        "            border:1px solid #22283a;\n"
        "            border-radius:28px;\n"
        "        }\n"
        "\n"
        "        QLabel{\n"
        "            color:white;\n"
        "            background:transparent;\n"
        "        }\n"
        "\n"
        "        QFrame#Sidebar{\n"
        "            background:#070910;\n"
        "            border-right:1px solid #1b2130;\n"
        "            border-top-left-radius:28px;\n"
        "            border-bottom-left-radius:28px;\n"
        "        }\n"
        "\n"
        "        QFrame#Content{\n"
        "            background:#090b12;\n"
        "            border-top-right-radius:28px;\n"
        "            border-bottom-right-radius:28px;\n"
        "        }\n"
        "        "
    )
):
    raise AssertionError()
n.static_style(widget, 1)
if not (
    widget.styleSheet()
    == (
        "\n"
        "        QLabel{\n"
        "            color:white;\n"
        "            font-size:16px;\n"
        "            font-weight:600;\n"
        "            background:transparent;\n"
        "        }\n"
        "        "
    )
):
    raise AssertionError()
n.static_style(widget, 2)
if not (
    widget.styleSheet()
    == (
        "\n"
        "        QLabel{\n"
        "            color:#98A2B3;\n"
        "            font-size:13px;\n"
        "            background:transparent;\n"
        "        }\n"
        "        "
    )
):
    raise AssertionError()
n.static_style(widget, 3)
if not (
    widget.styleSheet()
    == "\n        color:#252C37;\n        background:#252C37;\n        min-height:1px;\n        max-height:1px;\n        "
):
    raise AssertionError()
n.static_style(widget, 4)
if not (widget.styleSheet() == "\n        color:white;\n        font-size:34px;\n        font-weight:800;\n        "):
    raise AssertionError()
n.static_style(widget, 5)
if not (
    widget.styleSheet()
    == "\n        QScrollArea{\n            border:none;\n            background:transparent;\n        }\n        "
):
    raise AssertionError()
n.static_style(widget, 6)
if not (
    widget.styleSheet()
    == "\n        QScrollArea{\n            border:none;\n            background:transparent;\n        }\n        "
):
    raise AssertionError()
n.static_style(widget, 7)
if not (
    widget.styleSheet()
    == "\n        QScrollArea{\n            border:none;\n            background:transparent;\n        }\n        "
):
    raise AssertionError()
n.static_style(widget, 8)
if not (widget.styleSheet() == "\n        color:white;\n        font-size:30px;\n        font-weight:800;\n        "):
    raise AssertionError()
n.static_style(widget, 9)
if not (widget.styleSheet() == "\n        color:#98A2B3;\n        font-size:15px;\n        line-height:24px;\n        "):
    raise AssertionError()
n.static_style(widget, 10)
if not (
    widget.styleSheet()
    == (
        "\n"
        "        QLabel{\n"
        "            color:#697586;\n"
        "            font-size:12px;\n"
        "            padding:20px;\n"
        "        }\n"
        "        "
    )
):
    raise AssertionError()
n.static_style(widget, 11)
if not (
    widget.styleSheet()
    == (
        "\n"
        "        QFrame{\n"
        "            background:#10131a;\n"
        "            border:1px solid #2a3140;\n"
        "            border-radius:18px;\n"
        "        }\n"
        "\n"
        "        QFrame:hover{\n"
        "            border:2px solid #A855F7;\n"
        "        }\n"
        "        "
    )
):
    raise AssertionError()
n.static_style(widget, 12)
if not (widget.styleSheet() == "\n        color:white;\n        font-size:16px;\n        font-weight:600;\n        "):
    raise AssertionError()
n.static_style(widget, 13)
if not (widget.styleSheet() == "QScrollArea { background: transparent; border: none; }"):
    raise AssertionError()
n.static_style(widget, 14)
if not (widget.styleSheet() == "\n        font-size:34px;\n        color:white;\n        font-weight:800;\n        "):
    raise AssertionError()
n.static_style(widget, 15)
if not (widget.styleSheet() == "\n        color:#9aa5b2;\n        font-size:15px;\n        "):
    raise AssertionError()
n.static_style(widget, 16)
if not (widget.styleSheet() == "\n            color:#97A3B5;\n            font-size:15px;\n            "):
    raise AssertionError()
n.static_style(widget, 17)
if not (
    widget.styleSheet()
    == "\n                color:white;\n                font-size:22px;\n                font-weight:700;\n            "
):
    raise AssertionError()
n.static_style(widget, 18)
if not (
    widget.styleSheet()
    == "\n                color:white;\n                font-size:30px;\n                font-weight:700;\n            "
):
    raise AssertionError()


class Toggle(QWidget):
    def paintEvent(self, event):
        n.paint_toggle(self, 29, True)


w = Toggle()
w.resize(58, 32)
w.show()
app.processEvents()
if not (not w.grab().isNull()):
    raise AssertionError()
print("Phase 7 settings smoke passed")

from shadow.window_arrangement import _LayoutPreview  # noqa: E402

for key in (
    "left",
    "right",
    "third_left",
    "third_center",
    "third_right",
    "quarter_tl",
    "quarter_tr",
    "quarter_bl",
    "quarter_br",
    "maximize",
    "center",
):
    preview = _LayoutPreview(key, "#a855f7")
    preview.show()
    app.processEvents()
    if not (not preview.grab().isNull()):
        raise AssertionError()
    preview.close()
print("Phase 7 layout previews smoke passed")
