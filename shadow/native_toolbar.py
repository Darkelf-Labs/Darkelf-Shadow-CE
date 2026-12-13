"""Load the application-local native toolbar bridge when available."""

import os
from pathlib import Path

from PySide6.QtCore import QSize


def configure_toolbar(toolbar):
    library = Path(__file__).resolve().parent / "_native" / "libdarkelf_qt_toolbar_bridge.dylib"
    if os.environ.get("DARKELF_DISABLE_QT_TOOLBAR_BRIDGE") != "1" and library.is_file():
        try:
            from PySide6.QtCore import QThread
            from PySide6.QtWidgets import QApplication, QToolBar
            from shiboken6 import getCppPointer, isValid
            from darkelf_native import qt_toolbar_configure

            app = QApplication.instance()
            if (
                app is None
                or QThread.currentThread() != app.thread()
                or not isinstance(toolbar, QToolBar)
                or not isValid(toolbar)
            ):
                raise RuntimeError("Invalid toolbar or application thread")
            if qt_toolbar_configure(str(library), getCppPointer(toolbar)[0]):
                print("[Darkelf] Native C++ toolbar configured")
                return
        except Exception as exc:
            print(f"[Darkelf] Native toolbar unavailable: {exc}")
    toolbar.setMovable(False)
    toolbar.setIconSize(QSize(24, 24))
