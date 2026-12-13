"""Configure a borrowed main window through the local native Qt shim."""

import os
from pathlib import Path

from PySide6.QtCore import Qt, QThread
from PySide6.QtWidgets import QApplication, QMainWindow
from shiboken6 import getCppPointer, isValid


def configure_window(window):
    app = QApplication.instance()
    if app is None or QThread.currentThread() != app.thread():
        raise RuntimeError("Window configuration requires the application thread")
    if not isinstance(window, QMainWindow) or not isValid(window):
        raise TypeError("Expected a live QMainWindow")
    library = Path(__file__).resolve().parent / "_native" / "libdarkelf_qt_window_bridge.dylib"
    if os.environ.get("DARKELF_DISABLE_QT_WINDOW_BRIDGE") != "1" and library.is_file():
        try:
            from darkelf_native import qt_window_configure

            if qt_window_configure(str(library), getCppPointer(window)[0]):
                print("[Darkelf] Native C++ window configured")
                return True
        except Exception as exc:
            print(f"[Darkelf] Native window unavailable: {exc}")
    window.setWindowTitle("")
    window.setWindowFlag(Qt.FramelessWindowHint, True)
    window.unsetCursor()
    window.resize(1200, 800)
    window.setMinimumSize(650, 440)
    return False
