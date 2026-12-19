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
assert d.layout().count() == 2 and d.findChild(QFrame, "Sidebar").width() == 260
assert all(b.isCheckable() and b.width() == 200 for b in buttons[:4])
assert buttons[4].height() == 48 and stack.parentWidget().objectName() == "Content"
widget = QWidget()
n.static_style(widget, 0)
assert (
    widget.styleSheet()
    == "\n        QDialog{\n            background:#090b12;\n            border:1px solid #22283a;\n            border-radius:28px;\n        }\n\n        QLabel{\n            color:white;\n            background:transparent;\n        }\n\n        QFrame#Sidebar{\n            background:#070910;\n            border-right:1px solid #1b2130;\n            border-top-left-radius:28px;\n            border-bottom-left-radius:28px;\n        }\n\n        QFrame#Content{\n            background:#090b12;\n            border-top-right-radius:28px;\n            border-bottom-right-radius:28px;\n        }\n        "  # noqa: E501
)
n.static_style(widget, 1)
assert (
    widget.styleSheet()
    == "\n        QLabel{\n            color:white;\n            font-size:16px;\n            font-weight:600;\n            background:transparent;\n        }\n        "  # noqa: E501
)
n.static_style(widget, 2)
assert (
    widget.styleSheet()
    == "\n        QLabel{\n            color:#98A2B3;\n            font-size:13px;\n            background:transparent;\n        }\n        "  # noqa: E501
)
n.static_style(widget, 3)
assert (
    widget.styleSheet()
    == "\n        color:#252C37;\n        background:#252C37;\n        min-height:1px;\n        max-height:1px;\n        "
)
n.static_style(widget, 4)
assert widget.styleSheet() == "\n        color:white;\n        font-size:34px;\n        font-weight:800;\n        "
n.static_style(widget, 5)
assert (
    widget.styleSheet()
    == "\n        QScrollArea{\n            border:none;\n            background:transparent;\n        }\n        "
)
n.static_style(widget, 6)
assert (
    widget.styleSheet()
    == "\n        QScrollArea{\n            border:none;\n            background:transparent;\n        }\n        "
)
n.static_style(widget, 7)
assert (
    widget.styleSheet()
    == "\n        QScrollArea{\n            border:none;\n            background:transparent;\n        }\n        "
)
n.static_style(widget, 8)
assert widget.styleSheet() == "\n        color:white;\n        font-size:30px;\n        font-weight:800;\n        "
n.static_style(widget, 9)
assert widget.styleSheet() == "\n        color:#98A2B3;\n        font-size:15px;\n        line-height:24px;\n        "
n.static_style(widget, 10)
assert (
    widget.styleSheet()
    == "\n        QLabel{\n            color:#697586;\n            font-size:12px;\n            padding:20px;\n        }\n        "  # noqa: E501
)
n.static_style(widget, 11)
assert (
    widget.styleSheet()
    == "\n        QFrame{\n            background:#10131a;\n            border:1px solid #2a3140;\n            border-radius:18px;\n        }\n\n        QFrame:hover{\n            border:2px solid #A855F7;\n        }\n        "  # noqa: E501
)
n.static_style(widget, 12)
assert widget.styleSheet() == "\n        color:white;\n        font-size:16px;\n        font-weight:600;\n        "
n.static_style(widget, 13)
assert widget.styleSheet() == "QScrollArea { background: transparent; border: none; }"
n.static_style(widget, 14)
assert widget.styleSheet() == "\n        font-size:34px;\n        color:white;\n        font-weight:800;\n        "
n.static_style(widget, 15)
assert widget.styleSheet() == "\n        color:#9aa5b2;\n        font-size:15px;\n        "
n.static_style(widget, 16)
assert widget.styleSheet() == "\n            color:#97A3B5;\n            font-size:15px;\n            "
n.static_style(widget, 17)
assert (
    widget.styleSheet()
    == "\n                color:white;\n                font-size:22px;\n                font-weight:700;\n            "
)
n.static_style(widget, 18)
assert (
    widget.styleSheet()
    == "\n                color:white;\n                font-size:30px;\n                font-weight:700;\n            "
)


class Toggle(QWidget):
    def paintEvent(self, event):
        n.paint_toggle(self, 29, True)


w = Toggle()
w.resize(58, 32)
w.show()
app.processEvents()
assert not w.grab().isNull()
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
    assert not preview.grab().isNull()
    preview.close()
print("Phase 7 layout previews smoke passed")
