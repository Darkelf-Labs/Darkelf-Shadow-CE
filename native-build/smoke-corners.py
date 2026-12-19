import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from PySide6.QtCore import QPoint
from PySide6.QtWidgets import QApplication, QWidget
from shadow.native_qt import apply_rounded_window_mask, apply_macos_window_corners

app = QApplication([])
w = QWidget()
w.resize(100, 80)
apply_rounded_window_mask(w, 18)
assert not w.mask().contains(QPoint(0, 0))
assert w.mask().contains(QPoint(50, 40))
apply_rounded_window_mask(w, 0)
assert w.mask().contains(QPoint(0, 0))
w.clearMask()
# Native AppKit checks require a real Cocoa window, not an offscreen QPA view.
if sys.platform == "darwin" and app.platformName() == "cocoa":
    w.show()
    app.processEvents()
    assert apply_macos_window_corners(w, 18, "#A855F7")
    assert apply_macos_window_corners(w, 0)
    w.close()
print("Native corner mask checks passed")
