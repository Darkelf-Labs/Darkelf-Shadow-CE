# Copyright Darkelf Shadow CE contributors.
# SPDX-License-Identifier: LGPL-3.0-only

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
    if not (
        widget.styleSheet()
        == (
            f"\n"
            f"        QLineEdit {{\n"
            f"            background: #10131a;\n"
            f"            color: #eafaf0;\n"
            f"\n"
            f"            border: 1px solid #252b36;\n"
            f"            border-radius: 12px;\n"
            f"\n"
            f"            padding: 8px 12px;\n"
            f"\n"
            f"            selection-background-color: {c};\n"
            f"            selection-color: #0a0b10;\n"
            f"        }}\n"
            f"\n"
            f"        QLineEdit:focus {{\n"
            f"            border: 1px solid {c};\n"
            f"        }}\n"
            f"        "
        )
    ):
        raise AssertionError()
widget = QToolButton()
for c in ("#a855f7", "#123456"):
    color = QColor(c)
    self = SimpleNamespace(accent_color=c)
    native_style.style_1(widget, self.accent_color)
    if not (
        widget.styleSheet()
        == (
            f"\n"
            f"        QToolButton {{\n"
            f"            background: transparent;\n"
            f"            color: white;\n"
            f"            border: none;\n"
            f"\n"
            f"            font-size: 28px;\n"
            f"            font-weight: 900;\n"
            f"\n"
            f"            padding: 0px;\n"
            f"            margin: 0px;\n"
            f"        }}\n"
            f"\n"
            f"        QToolButton:hover {{\n"
            f"            color: {self.accent_color};\n"
            f"        }}\n"
            f"        "
        )
    ):
        raise AssertionError()
widget = QToolButton()
for c in ("#a855f7", "#123456"):
    color = QColor(c)
    self = SimpleNamespace(accent_color=c)
    native_style.style_2(widget, c)
    if not (
        widget.styleSheet()
        == (
            f"\n"
            f"        QToolButton {{\n"
            f"            background: transparent;\n"
            f"            color: {c};\n"
            f"            border: none;\n"
            f"            font-size: 16px;\n"
            f"        }}\n"
            f"\n"
            f"        QToolButton:hover {{\n"
            f"            color: white;\n"
            f"        }}\n"
            f"        "
        )
    ):
        raise AssertionError()
widget = app
for c in ("#a855f7", "#123456"):
    color = QColor(c)
    self = SimpleNamespace(accent_color=c)
    native_style.style_3(widget)
    if not (
        widget.styleSheet()
        == (
            "\n"
            "            QMainWindow {\n"
            "                background-color: #0b0f14;\n"
            "            }\n"
            "\n"
            "            QWidget {\n"
            "                background-color: #0b0f14;\n"
            "                color: white;\n"
            "            }\n"
            "\n"
            "            QLineEdit {\n"
            "                background-color: #111;\n"
            "                color: white;\n"
            "                border: 1px solid #444;\n"
            "                border-radius: 6px;\n"
            "                padding: 4px;\n"
            "            }\n"
            "\n"
            "            QToolBar {\n"
            "                background-color: #0b0f14;\n"
            "                border-bottom: 1px solid #222;\n"
            "            }\n"
            "\n"
            "            QPushButton {\n"
            "                background-color: #111;\n"
            "                color: white;\n"
            "                border: 1px solid #444;\n"
            "                border-radius: 4px;\n"
            "            }\n"
            "\n"
            "            QMenu {\n"
            "                background-color: #0b0f14;\n"
            "                border: 1px solid #222;\n"
            "                padding: 4px;\n"
            "            }\n"
            "\n"
            "            QMenu::item {\n"
            "                color: #eafaf0;\n"
            "                padding: 6px 18px;\n"
            "            }\n"
            "\n"
            "            QMenu::separator {\n"
            "                height: 1px;\n"
            "                background: #222;\n"
            "                margin: 4px 6px;\n"
            "            }\n"
            "        "
        )
    ):
        raise AssertionError()
widget = QToolButton()
for c in ("#a855f7", "#123456"):
    color = QColor(c)
    self = SimpleNamespace(accent_color=c)
    native_style.style_4(widget, c)
    if not (
        widget.styleSheet()
        == (
            f"\n"
            f"            QToolButton {{\n"
            f"                background: transparent;\n"
            f"                color: white;\n"
            f"                border: none;\n"
            f"\n"
            f"                font-size: 28px;\n"
            f"                font-weight: 900;\n"
            f"            }}\n"
            f"\n"
            f"            QToolButton:hover {{\n"
            f"                color: {c};\n"
            f"            }}\n"
            f"            "
        )
    ):
        raise AssertionError()
widget = QMenu()
for c in ("#a855f7", "#123456"):
    color = QColor(c)
    self = SimpleNamespace(accent_color=c)
    native_style.style_5(widget, c, color.red(), color.green(), color.blue(), c)
    if not (
        widget.styleSheet()
        == (
            f"\n"
            f"            QMenu {{\n"
            f"                background: rgba(11,15,20,248);\n"
            f"                border: 1px solid {c};\n"
            f"                border-radius: 14px;\n"
            f"                padding: 8px;\n"
            f"            }}\n"
            f"\n"
            f"            QMenu::item {{\n"
            f"                color: white;\n"
            f"                font-size: 14px;\n"
            f"                padding: 11px 30px 11px 15px;\n"
            f"                margin: 2px;\n"
            f"                border-radius: 10px;\n"
            f"            }}\n"
            f"\n"
            f"            QMenu::item:selected {{\n"
            f"                background: rgba({color.red()},{color.green()},{color.blue()},0.20);\n"
            f"                border: 1px solid {c};\n"
            f"                color: white;\n"
            f"            }}\n"
            f"\n"
            f"            QMenu#darkelfToolbarMenu::right-arrow {{\n"
            f"                image: none;\n"
            f"                width: 1px;\n"
            f"                height: 1px;\n"
            f"                background: transparent;\n"
            f"                border: none;\n"
            f"            }}\n"
            f"\n"
            f"            QMenu::separator {{\n"
            f"                height:1px;\n"
            f"                background:#222;\n"
            f"                margin:6px 8px;\n"
            f"            }}\n"
            f"            "
        )
    ):
        raise AssertionError()
print("Native stylesheet equivalence passed")
