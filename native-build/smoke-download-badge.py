# Copyright Darkelf Shadow CE contributors.
# SPDX-License-Identifier: LGPL-3.0-only

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from PySide6.QtWidgets import QApplication, QWidget, QFrame
from shadow.native_qt import create_download_row, update_download_progress, create_status_badge

app = QApplication.instance() or QApplication([])
w = QWidget()
label, progress, button = create_download_row(w, "test.zip")
if not (label.text() == "test.zip" and button.text() == "Cancel"):
    raise AssertionError()
if not (w.layout().count() == 3 and all((x.parent() == w for x in (label, progress, button)))):
    raise AssertionError()
update_download_progress(progress, None)
if not ((progress.minimum(), progress.maximum()) == (0, 0)):
    raise AssertionError()
update_download_progress(progress, 42)
if not ((progress.minimum(), progress.maximum(), progress.value()) == (0, 100, 42)):
    raise AssertionError()
badge = QFrame()
dot, text = create_status_badge(badge, "Enabled")
if not (text.text() == "Enabled" and dot.width() == 8 and (dot.height() == 8)):
    raise AssertionError()
if not (badge.minimumWidth() == 120 and badge.maximumHeight() == 34):
    raise AssertionError()
if not (badge.layout().count() == 2):
    raise AssertionError()
print("Native download and badge construction passed")
