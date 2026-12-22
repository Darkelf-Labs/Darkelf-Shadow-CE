# Copyright Darkelf Shadow CE contributors.
# SPDX-License-Identifier: LGPL-3.0-only

import os
import sys
from pathlib import Path
import PySide6
_dll_dirs = []
def library_path():
    names = {"darwin": "libdarkelf_qt_bridge.dylib", "win32": "darkelf_qt_bridge.dll", "linux": "libdarkelf_qt_bridge.so"}
    if sys.platform not in names:
        raise RuntimeError("Unsupported platform")
    if sys.platform == "win32" and not _dll_dirs:
        root = Path(PySide6.__file__).parent
        for folder in (root, root / "Qt" / "bin"):
            if folder.is_dir():
                _dll_dirs.append(os.add_dll_directory(str(folder)))
    path = Path(__file__).parent / names[sys.platform]
    if not path.is_file():
        raise RuntimeError(f"Missing native Qt bridge: {path}")
    return path
