# Copyright Darkelf Shadow CE contributors.
# SPDX-License-Identifier: LGPL-3.0-only

"""Single persistent native Qt library; borrowed Qt pointers stay on GUI thread."""
import ctypes as C
import sys
from pathlib import Path
from PySide6.QtCore import QThread, qVersion, Qt
from PySide6.QtGui import QAction, QIcon
from PySide6.QtWidgets import (QApplication,QWidget,QDialog,QStackedWidget,QPushButton,QMenu,QToolButton,QTabWidget,QLineEdit,QToolBar,QMainWindow,QFrame,QLabel,QVBoxLayout)  # noqa: E501
from shiboken6 import getCppPointer,isValid,wrapInstance
_lib = None

def _bridge():
    global _lib
    app=QApplication.instance()
    if app is None or QThread.currentThread()!=app.thread():
        raise RuntimeError("Native Qt requires GUI thread")
    if _lib is None:
        filename = {"darwin": "libdarkelf_qt_bridge.dylib", "win32": "darkelf_qt_bridge.dll"}.get(
        sys.platform, "libdarkelf_qt_bridge.so"
    )
        local = Path(__file__).resolve().parent / "_native" / filename
        if not local.is_file():
            from darkelf_qt import library_path
            local = library_path()
        lib=C.CDLL(str(local))
        lib.darkelf_qt_build_version.argtypes=[]
        lib.darkelf_qt_build_version.restype=C.c_char_p
        if lib.darkelf_qt_build_version().decode()!=qVersion():
            raise RuntimeError("Native Qt version mismatch")
        _lib=lib
    return _lib

def _fn(name,args,result=C.c_int):
    fn=getattr(_bridge(),name)
    fn.argtypes,fn.restype=args,result
    return fn

def _menu_bridge():
    _fn('darkelf_qt_menu_action',[C.c_void_p,C.c_char_p],C.c_void_p)
    _fn('darkelf_qt_menu_align',[C.c_void_p]*2)
    return _bridge()

def _tabs_bridge():
    for name,args in [('configure',[C.c_void_p,C.c_void_p,C.c_char_p]),('style',[C.c_void_p,C.c_char_p]),('plus_style',[C.c_void_p,C.c_char_p])]:  # noqa: E501
        _fn('darkelf_qt_tabs_'+name,args)
    return _bridge()

def _arrangement_bridge():
    for name,args in [('light',[C.c_void_p,C.c_uint,C.c_int,C.c_int]),('panel',[C.c_void_p,C.c_uint]),('preview',[C.c_void_p,C.c_uint,C.c_int]),('rect',[C.c_int]*9+[C.POINTER(C.c_int)])]:  # noqa: E501
        _fn('darkelf_qt_arrangement_'+name,args)
    return _bridge()

def _settings_call(name,widgets,types,values=(),args=()):
    if len(widgets)!=len(types) or not all(isinstance(w,t) and isValid(w) for w,t in zip(widgets,types)):
        raise RuntimeError('Invalid native widget')
    if _fn('darkelf_settings_'+name,[C.c_void_p]*len(widgets)+list(args))(*(getCppPointer(w)[0] for w in widgets),*values)!=1:
        raise RuntimeError('Native settings failed: '+name)

def _style_call(name,cls,widget,*values):
    data=[str(v).encode('utf-8') for v in values]
    if any(b'\0' in v for v in data) or not isinstance(widget,cls) or not isValid(widget):
        raise RuntimeError('Invalid native style target')
    if _fn('darkelf_'+name,[C.c_void_p]+[C.c_char_p]*len(data))(getCppPointer(widget)[0],*data)!=1:
        raise RuntimeError('Native style failed: '+name)

def configure_toolbar(toolbar):
    if _fn('darkelf_qt_toolbar_configure',[C.c_void_p])(_ptr(toolbar,QToolBar))!=1:
        raise RuntimeError('Native toolbar failed')
    return True

def configure_window(window):
    if _fn('darkelf_qt_window_configure',[C.c_void_p])(_ptr(window,QMainWindow))!=1:
        raise RuntimeError('Native window failed')
    return True

class NativeMenu(QMenu):
    def addAction(self, *args, **kwargs):
        # Only migrate unambiguous overloads; preserve all others in Qt/PySide.
        icon = None
        if not kwargs and len(args) == 1 and isinstance(args[0], str):
            text = args[0]
        elif not kwargs and len(args) == 2 and isinstance(args[0], QIcon) and isinstance(args[1], str):
            icon, text = args
        else:
            return super().addAction(*args, **kwargs)
        lib = _menu_bridge()
        if not isValid(self) or '\0' in text:
            raise ValueError('Invalid native menu or action text')
        pointer = lib.darkelf_qt_menu_action(getCppPointer(self)[0], text.encode('utf-8'))
        if not pointer:
            raise RuntimeError("Native menu action failed")
        action = wrapInstance(pointer, QAction)
        if icon is not None:
            action.setIcon(icon)
        return action

def align_toolbar_menu(menu, button):
    lib = _menu_bridge()
    if not (isinstance(menu, QMenu) and isinstance(button, QToolButton) and isValid(menu) and isValid(button) and lib.darkelf_qt_menu_align(getCppPointer(menu)[0], getCppPointer(button)[0])):  # noqa: E501
        raise RuntimeError("Native menu alignment failed")
    return True


def _ptr(widget, cls):
    if not isinstance(widget, cls) or not isValid(widget):
        raise TypeError("Invalid native tab widget")
    return getCppPointer(widget)[0]

def _accent(value):
    if not isinstance(value, str) or "\0" in value:
        raise ValueError("Invalid accent")
    return value.encode("utf-8")

def configure_tabs(tabs, button, accent):
    if not _tabs_bridge().darkelf_qt_tabs_configure(_ptr(tabs, QTabWidget), _ptr(button, QToolButton), _accent(accent)):
        raise RuntimeError("Native tab configuration failed")

def style_tabs(tabs, accent):
    if not _tabs_bridge().darkelf_qt_tabs_style(_ptr(tabs, QTabWidget), _accent(accent)):
        raise RuntimeError("Native tab styling failed")

def style_plus(button, accent):
    if not _tabs_bridge().darkelf_qt_tabs_plus_style(_ptr(button, QToolButton), _accent(accent)):
        raise RuntimeError("Native plus styling failed")


def paint_light(widget, color, glyph, hovered):
    lib = _arrangement_bridge()
    if not (isinstance(widget,QWidget) and isValid(widget) and lib.darkelf_qt_arrangement_light(getCppPointer(widget)[0],color.rgba(),{'×':0,'−':1}.get(glyph,2),int(hovered))):  # noqa: E501
        raise RuntimeError("Native traffic-light painting failed")
    return True

def paint_panel(widget, color):
    lib = _arrangement_bridge()
    if not (isinstance(widget,QWidget) and isValid(widget) and lib.darkelf_qt_arrangement_panel(getCppPointer(widget)[0],color.rgba())):  # noqa: E501
        raise RuntimeError("Native panel painting failed")
    return True

def tile_rect(area, column, row, width_columns, columns, rows):
    lib = _arrangement_bridge()
    out = (C.c_int*4)()
    if lib and lib.darkelf_qt_arrangement_rect(area.x(),area.y(),area.width(),area.height(),column,row,width_columns,columns,rows,out):  # noqa: E501
        return tuple(out)
    raise RuntimeError("Native tile geometry failed")


def paint_preview(widget, color, key):
    keys = ("left", "right", "third_left", "third_center", "third_right", "quarter_tl", "quarter_tr", "quarter_bl", "quarter_br", "maximize")  # noqa: E501
    index = keys.index(key) if key in keys else 10
    if not (isinstance(widget, QWidget) and isValid(widget) and _arrangement_bridge().darkelf_qt_arrangement_preview(getCppPointer(widget)[0], color.rgba(), index)):  # noqa: E501
        raise RuntimeError("Native layout preview failed")


def style_0(widget, a0, a1):
    _style_call("style_0", QLineEdit, widget, a0, a1)
def style_1(widget, a0):
    _style_call("style_1", QToolButton, widget, a0)
def style_2(widget, a0):
    _style_call("style_2", QToolButton, widget, a0)
def style_3(widget):
    _style_call("style_3", QApplication, widget)
def style_4(widget, a0):
    _style_call("style_4", QToolButton, widget, a0)
def style_5(widget, a0, a1, a2, a3, a4):
    _style_call("style_5", QMenu, widget, a0, a1, a2, a3, a4)


def shell(dialog, stack, *buttons):
    if len(buttons) != 5 or dialog.layout() is not None:
        raise RuntimeError("Invalid settings shell")
    _settings_call("shell", (dialog, stack, *buttons), (QDialog, QStackedWidget, *([QPushButton]*5)))

def static_style(widget, index):
    _settings_call("static", (widget,), (QWidget,), (index,), (C.c_int,))

def paint_toggle(widget, offset, checked):
    _settings_call("toggle", (widget,), (QWidget,), (offset, int(checked)), (C.c_double, C.c_int))


def configure_toolbar_buttons(toolbar, bookmark, actions):
    """Style existing widgets natively, preserving their Python-owned callbacks."""
    from PySide6.QtWidgets import QToolButton

    buttons = [toolbar.widgetForAction(action) for action in actions]
    buttons = [button for button in buttons if isinstance(button, QToolButton)]
    bookmark.setProperty("darkelfPhase1Role", "bookmark")
    for button in buttons:
        button.setProperty("darkelfPhase1Role", "navigation")
    toolbar.setProperty("darkelfPhase1Applied", False)
    toolbar.setProperty("darkelfPhase1Requested", True)
    try:
        native = configure_toolbar(toolbar)
        if native and toolbar.property("darkelfPhase1Applied"):
            print("[Darkelf] Native C++ toolbar buttons styled")
            return True
    finally:
        toolbar.setProperty("darkelfPhase1Requested", False)
        for button in [bookmark, *buttons]:
            button.setProperty("darkelfPhase1Role", None)
    raise RuntimeError("Required native toolbar styling failed")

def section_header(widget,title,subtitle):
    _settings_call('header',(widget,),(QWidget,),(_accent(title),_accent(subtitle)),(C.c_char_p,C.c_char_p))
def settings_row(widget,title,description,right):
    out=C.c_void_p()
    _settings_call('row',(widget,),(QFrame,),(_accent(title),_accent(description),_ptr(right,QWidget) if right is not None else None,C.byref(out)),(C.c_char_p,C.c_char_p,C.c_void_p,C.POINTER(C.c_void_p)))  # noqa: E501
    return wrapInstance(out.value,QLabel) if out.value else None
def accent_button(widget,color):
    _settings_call('accent',(widget,),(QPushButton,),(_accent(color),),(C.c_char_p,))
def badge_color(widget,dot,color):
    _settings_call('badge',(widget,dot),(QFrame,QLabel),(_accent(color),),(C.c_char_p,))

def chip(widget,text,color):
    out=C.c_void_p()
    _settings_call('chip',(widget,),(QFrame,),(_accent(text),_accent(color),C.byref(out)),(C.c_char_p,C.c_char_p,C.POINTER(C.c_void_p)))
    return wrapInstance(out.value,QLabel)
def chip_color(widget,label,color):
    _settings_call('chip_color',(widget,label),(QFrame,QLabel),(_accent(color),),(C.c_char_p,))


def apply_native_sheet(widget, sheet_id, *values):
    data = [v.encode("utf-8") for v in values]
    if any(b"\0" in v for v in data):
        raise ValueError("Invalid native stylesheet argument")
    args = (C.c_char_p * len(data))(*data)
    if _fn("darkelf_ui_sheet", [C.c_void_p, C.c_int, C.POINTER(C.c_char_p), C.c_int])(_ptr(widget, QWidget), sheet_id, args, len(data)) != 1:  # noqa: E501
        raise RuntimeError("Native UI stylesheet failed")


def configure_download_row(parent, label, progress, button):
    from PySide6.QtWidgets import QProgressBar
    args = [_ptr(w, t) for w, t in zip((parent, label, progress, button), (QWidget, QLabel, QProgressBar, QPushButton))]
    if _fn('darkelf_download_row', [C.c_void_p]*4)(*args) != 1:
        raise RuntimeError('Native download row failed')


def quantum_badge(row, color):
    _settings_call('quantum_badge', (row,), (QFrame,), (_accent(color),), (C.c_char_p,))

def quantum_badge_color(row, color):
    _settings_call('quantum_badge_color', (row,), (QFrame,), (_accent(color),), (C.c_char_p,))


def window_resize_edges(window, pos):
    result = _fn('darkelf_qt_window_resize_edges', [C.c_void_p, C.c_int, C.c_int])(_ptr(window, QMainWindow), pos.x(), pos.y())
    if result < 0:
        raise RuntimeError('Native resize edge detection failed')
    return Qt.Edges(result)


def position_link_preview(label, view, target):
    # Preserve embedded NUL behavior by rejecting it at the ABI boundary.
    if '\0' in target:
        raise ValueError('Invalid preview text')
    if not _fn('darkelf_qt_link_preview', [C.c_void_p, C.c_void_p, C.c_char_p])(_ptr(label, QLabel), _ptr(view, QWidget), target.encode('utf-8')):  # noqa: E501
        raise RuntimeError('Native link preview failed')


def select_tab(tabs, index):
    if not _fn('darkelf_qt_tabs_select', [C.c_void_p, C.c_int])(_ptr(tabs, QTabWidget), index):
        raise RuntimeError('Native tab selection failed')


def position_arrangement_popup(button, panel):
    _arrangement_action('popup', button, panel)


def arrangement_hovered(button, panel):
    return bool(_arrangement_action('hover', button, panel))


def _arrangement_action(name, button, panel):
    result = _fn('darkelf_qt_arrangement_'+name, [C.c_void_p]*2)(_ptr(button, QWidget), _ptr(panel, QWidget))
    if result < 0:
        raise RuntimeError('Native arrangement action failed: '+name)
    return result


def tile_window(window, *indices):
    if len(indices) != 5 or _fn('darkelf_qt_arrangement_tile', [C.c_void_p]+[C.c_int]*5)(_ptr(window, QWidget), *indices) < 0:
        raise RuntimeError('Native window tiling failed')


def apply_macos_window_corners(widget, radius, border_color=None):
    from PySide6.QtGui import QColor
    border = None if border_color is None else QColor(border_color).name(QColor.NameFormat.HexArgb).encode()
    return _fn('darkelf_qt_macos_corners', [C.c_void_p, C.c_double, C.c_char_p])(_ptr(widget, QWidget), radius, border) == 1


def apply_rounded_window_mask(widget, radius):
    if _fn('darkelf_qt_corner_mask', [C.c_void_p, C.c_int])(_ptr(widget, QWidget), int(radius)) != 1:
        raise RuntimeError('Native rounded mask failed')


class ShadowFloatingPanel(QWidget):
    def __init__(self, browser, title, width, height):
        super().__init__(browser, Qt.WindowType.Tool | Qt.WindowType.FramelessWindowHint)
        self.browser = browser
        self._accent_outline = True
        out = (C.c_void_p * 3)()
        if not _fn('darkelf_panel_init', [C.c_void_p,C.c_char_p,C.c_int,C.c_int,C.POINTER(C.c_void_p)])(_ptr(self,QWidget),title.encode(),width,height,out):  # noqa: E501
            raise RuntimeError('Native panel construction failed')
        self.surface, self.header, self.body = (wrapInstance(p,t) for p,t in zip(out,(QFrame,QFrame,QVBoxLayout)))
        self.refresh_outline()

    def refresh_outline(self):
        color = self.browser.accent_color if self._accent_outline else '#292B35'
        _style_call('panel_refresh', QWidget, self, color)

    def show_panel(self):
        self.refresh_outline()
        if not _fn('darkelf_panel_show',[C.c_void_p]*2)(_ptr(self,QWidget),_ptr(self.browser,QWidget)):
            raise RuntimeError('Native panel show failed')


def render_native_icon(name, color, size):
    from PySide6.QtGui import QColor
    from PySide6.QtSvg import QSvgRenderer  # Ensure QtSvg is included by Nuitka.  # noqa: F401
    from darkelf_native import native_icon_svg
    rgb = QColor(color)
    icon = QIcon()
    svg = native_icon_svg(name, rgb.name(), size)
    if not _fn('darkelf_icon_render',[C.c_void_p,C.c_char_p,C.c_char_p,C.c_int,C.c_char_p])(getCppPointer(icon)[0],name.encode(),rgb.name(QColor.NameFormat.HexArgb).encode(),size,svg.encode()):  # noqa: E501
        raise RuntimeError('Native icon rendering failed')
    return icon


def position_shield_menu(menu):
    if not _fn('darkelf_shield_position',[C.c_void_p])(_ptr(menu,QMenu)):
        raise RuntimeError('Native shield positioning failed')


def draw_local_icon(color,size,kind):
    icon=QIcon()
    if not _fn('darkelf_local_icon',[C.c_void_p,C.c_char_p,C.c_int,C.c_int])(getCppPointer(icon)[0],str(color).encode(),size,kind):  # noqa: E501
        raise RuntimeError('Native local icon failed')
    return icon


def apply_accent_palette(color):
    if not _fn('darkelf_accent_palette',[C.c_char_p])(color.encode()):
        raise RuntimeError('Native palette failed')


def populate_color_palette(menu):
    out=(C.c_void_p*24)()
    if not _fn('darkelf_color_palette',[C.c_void_p,C.POINTER(C.c_void_p)])(_ptr(menu,QMenu),out):
        raise RuntimeError('Native color palette failed')
    return [(button,button.property('darkelfColor')) for button in (wrapInstance(p,QPushButton) for p in out)]


def _create_widgets(symbol, parent, text, types):
    out = (C.c_void_p * len(types))()
    if not _fn(symbol, [C.c_void_p, C.c_char_p, C.POINTER(C.c_void_p)])(_ptr(parent, QWidget), text.encode(), out):
        raise RuntimeError(symbol + ' failed')
    return tuple(wrapInstance(p, t) for p, t in zip(out, types))


def create_download_row(parent, name):
    from PySide6.QtWidgets import QProgressBar
    return _create_widgets('darkelf_download_create', parent, name, (QLabel, QProgressBar, QPushButton))


def update_download_progress(progress, percent):
    from PySide6.QtWidgets import QProgressBar
    if not _fn('darkelf_download_progress', [C.c_void_p, C.c_int])(_ptr(progress, QProgressBar), -1 if percent is None else percent):  # noqa: E501
        raise RuntimeError('Native download progress failed')


def create_status_badge(parent, text):
    return _create_widgets('darkelf_badge_create', parent, text, (QLabel, QLabel))
