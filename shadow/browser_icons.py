# Copyright Darkelf Shadow CE contributors.
# SPDX-License-Identifier: LGPL-3.0-only

import sys
import platform as _platform
from PySide6.QtSvg import QSvgRenderer  # noqa: F401

from PySide6.QtGui import QIcon

from .native_qt import render_native_icon as _native_icon


def make_icon(color=None, size=24):
    return _native_icon("dot", "#A855F7" if color is None else color, size)


def make_nav_arrow_icon(direction: str, color: str, size: int = 22) -> QIcon:
    return _native_icon("left" if direction == "left" else "right", color, size)


def make_reload_icon(color: str, size: int = 22) -> QIcon:
    return _native_icon("reload", color, size)


def make_inspector_icon(color: str, size: int = 18) -> QIcon:
    return _native_icon("inspector", color, size)


def make_cut_icon(color: str, size: int = 18) -> QIcon:
    return _native_icon("cut", color, size)


def make_copy_icon(color: str, size: int = 18) -> QIcon:
    return _native_icon("copy", color, size)


def make_paste_icon(color: str, size: int = 18) -> QIcon:
    return _native_icon("paste", color, size)


def make_delete_icon(color: str, size: int = 18) -> QIcon:
    return _native_icon("delete", color, size)


def make_select_all_icon(color: str, size: int = 18) -> QIcon:
    return _native_icon("select_all", color, size)


def make_bookmark_icon(color: str, size: int = 18) -> QIcon:
    return _native_icon("bookmark", color, size)


def make_bookmark_filled_icon(color: str, size: int = 18) -> QIcon:
    return _native_icon("bookmark_filled", color, size)


def make_find_icon(color: str, size: int = 18) -> QIcon:
    return _native_icon("find", color, size)


def make_source_icon(color="#A855F7", size=18):
    return _native_icon("source", color, size)


def make_keyboard_icon(color: str, size: int = 18) -> QIcon:
    return _native_icon("keyboard", color, size)


def make_java_icon(color: str, size: int = 48) -> QIcon:
    return _native_icon("java", color, size)


def make_settings_icon(color: str, size: int = 18) -> QIcon:
    return _native_icon("settings", color, size)


def make_shield_icon(color, size=18):
    return _native_icon("shield", color, size)


def make_nuke_icon(hex_color: str, size: int) -> QIcon:
    return _native_icon("nuke", hex_color, size)


def detect_nav_platform():
    system = _platform.system()
    machine = _platform.machine().lower()

    if system == "Darwin":
        return "MacIntel"

    if system == "Windows":
        return "Win32"

    if system == "Linux":
        if "aarch64" in machine or "arm" in machine:
            return "Linux aarch64"
        if "x86_64" in machine or "amd64" in machine:
            return "Linux x86_64"
        return "Linux"

    return sys.platform


def branded_pixmap(filename, color, size):
    """Tint only the bundled brand artwork, preserving its alpha mask."""
    from pathlib import Path
    from PySide6.QtGui import QColor, QPainter, QPixmap
    from PySide6.QtCore import Qt
    pix = QPixmap(str(Path(__file__).parent / "assets" / filename))
    if pix.isNull():
        return pix
    pix = pix.scaled(size, size, Qt.KeepAspectRatio, Qt.SmoothTransformation)
    painter = QPainter(pix)
    painter.setCompositionMode(QPainter.CompositionMode_SourceIn)
    painter.fillRect(pix.rect(), QColor(color))
    painter.end()
    return pix
