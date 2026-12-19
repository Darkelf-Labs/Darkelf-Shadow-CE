import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from PySide6.QtWidgets import QApplication, QWidget, QFrame
from shadow.native_qt import create_download_row, update_download_progress, create_status_badge

app = QApplication.instance() or QApplication([])
w = QWidget()
label, progress, button = create_download_row(w, "test.zip")
assert label.text() == "test.zip" and button.text() == "Cancel"
assert w.layout().count() == 3 and all(x.parent() == w for x in (label, progress, button))
update_download_progress(progress, None)
assert (progress.minimum(), progress.maximum()) == (0, 0)
update_download_progress(progress, 42)
assert (progress.minimum(), progress.maximum(), progress.value()) == (0, 100, 42)
badge = QFrame()
dot, text = create_status_badge(badge, "Enabled")
assert text.text() == "Enabled" and dot.width() == 8 and dot.height() == 8
assert badge.minimumWidth() == 120 and badge.maximumHeight() == 34
assert badge.layout().count() == 2
print("Native download and badge construction passed")
