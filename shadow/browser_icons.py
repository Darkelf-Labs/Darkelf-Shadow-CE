import sys
import platform as _platform
from PySide6.QtCore import Qt, QRectF, QByteArray
from PySide6.QtSvg import QSvgRenderer
from darkelf_native import native_icon_svg

from PySide6.QtGui import QIcon, QPixmap, QPainter, QColor

_ICON_CACHE = {}


def _native_icon(name, color, size):
    rgb = QColor(color)
    key = ("native", name, rgb.name(), rgb.alpha(), size)
    if key in _ICON_CACHE:
        return _ICON_CACHE[key]
    renderer = QSvgRenderer(QByteArray(native_icon_svg(name, rgb.name(), size).encode("utf-8")))
    if not renderer.isValid():
        raise RuntimeError("Invalid native icon SVG")
    dpr = 1 if name == "source" else 2
    pix = QPixmap(size * dpr, size * dpr)
    pix.setDevicePixelRatio(dpr)
    pix.fill(Qt.transparent)
    painter = QPainter(pix)
    try:
        painter.setOpacity(rgb.alphaF())
        renderer.render(painter, QRectF(0, 0, size, size))
    finally:
        painter.end()
    icon = QIcon(pix)
    _ICON_CACHE[key] = icon
    return icon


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
