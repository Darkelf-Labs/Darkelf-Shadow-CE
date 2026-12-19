import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from PySide6.QtWidgets import QApplication, QLineEdit, QToolButton, QMenu
from PySide6.QtGui import QColor
from types import SimpleNamespace
from shadow import native_qt as native_style

app = QApplication([])
widget = QLineEdit()
for c in ("#a855f7", "#123456"):
    color = QColor(c)
    self = SimpleNamespace(accent_color=c)
    native_style.style_0(widget, c, c)
    assert (
        widget.styleSheet()
        == f"\n        QLineEdit {{\n            background: #10131a;\n            color: #eafaf0;\n\n            border: 1px solid #252b36;\n            border-radius: 12px;\n\n            padding: 8px 12px;\n\n            selection-background-color: {c};\n            selection-color: #0a0b10;\n        }}\n\n        QLineEdit:focus {{\n            border: 1px solid {c};\n        }}\n        "  # noqa: E501
    )
widget = QToolButton()
for c in ("#a855f7", "#123456"):
    color = QColor(c)
    self = SimpleNamespace(accent_color=c)
    native_style.style_1(widget, self.accent_color)
    assert (
        widget.styleSheet()
        == f"\n        QToolButton {{\n            background: transparent;\n            color: white;\n            border: none;\n\n            font-size: 28px;\n            font-weight: 900;\n\n            padding: 0px;\n            margin: 0px;\n        }}\n\n        QToolButton:hover {{\n            color: {self.accent_color};\n        }}\n        "  # noqa: E501
    )
widget = QToolButton()
for c in ("#a855f7", "#123456"):
    color = QColor(c)
    self = SimpleNamespace(accent_color=c)
    native_style.style_2(widget, c)
    assert (
        widget.styleSheet()
        == f"\n        QToolButton {{\n            background: transparent;\n            color: {c};\n            border: none;\n            font-size: 16px;\n        }}\n\n        QToolButton:hover {{\n            color: white;\n        }}\n        "  # noqa: E501
    )
widget = app
for c in ("#a855f7", "#123456"):
    color = QColor(c)
    self = SimpleNamespace(accent_color=c)
    native_style.style_3(widget)
    assert (
        widget.styleSheet()
        == "\n            QMainWindow {\n                background-color: #0b0f14;\n            }\n\n            QWidget {\n                background-color: #0b0f14;\n                color: white;\n            }\n\n            QLineEdit {\n                background-color: #111;\n                color: white;\n                border: 1px solid #444;\n                border-radius: 6px;\n                padding: 4px;\n            }\n\n            QToolBar {\n                background-color: #0b0f14;\n                border-bottom: 1px solid #222;\n            }\n\n            QPushButton {\n                background-color: #111;\n                color: white;\n                border: 1px solid #444;\n                border-radius: 4px;\n            }\n\n            QMenu {\n                background-color: #0b0f14;\n                border: 1px solid #222;\n                padding: 4px;\n            }\n\n            QMenu::item {\n                color: #eafaf0;\n                padding: 6px 18px;\n            }\n\n            QMenu::separator {\n                height: 1px;\n                background: #222;\n                margin: 4px 6px;\n            }\n        "  # noqa: E501
    )
widget = QToolButton()
for c in ("#a855f7", "#123456"):
    color = QColor(c)
    self = SimpleNamespace(accent_color=c)
    native_style.style_4(widget, c)
    assert (
        widget.styleSheet()
        == f"\n            QToolButton {{\n                background: transparent;\n                color: white;\n                border: none;\n\n                font-size: 28px;\n                font-weight: 900;\n            }}\n\n            QToolButton:hover {{\n                color: {c};\n            }}\n            "  # noqa: E501
    )
widget = QMenu()
for c in ("#a855f7", "#123456"):
    color = QColor(c)
    self = SimpleNamespace(accent_color=c)
    native_style.style_5(widget, c, color.red(), color.green(), color.blue(), c)
    assert (
        widget.styleSheet()
        == f"\n            QMenu {{\n                background: rgba(11,15,20,248);\n                border: 1px solid {c};\n                border-radius: 14px;\n                padding: 8px;\n            }}\n\n            QMenu::item {{\n                color: white;\n                font-size: 14px;\n                padding: 11px 30px 11px 15px;\n                margin: 2px;\n                border-radius: 10px;\n            }}\n\n            QMenu::item:selected {{\n                background: rgba({color.red()},{color.green()},{color.blue()},0.20);\n                border: 1px solid {c};\n                color: white;\n            }}\n\n            QMenu#darkelfToolbarMenu::right-arrow {{\n                image: none;\n                width: 1px;\n                height: 1px;\n                background: transparent;\n                border: none;\n            }}\n\n            QMenu::separator {{\n                height:1px;\n                background:#222;\n                margin:6px 8px;\n            }}\n            "  # noqa: E501
    )
print("Native stylesheet equivalence passed")
