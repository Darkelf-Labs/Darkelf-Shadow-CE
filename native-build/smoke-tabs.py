import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from PySide6.QtWidgets import QApplication, QTabWidget, QToolButton, QWidget
from PySide6.QtCore import Qt, QSize
from shadow.native_qt import configure_tabs, style_tabs, style_plus

app = QApplication([])
tabs = QTabWidget()
plus = QToolButton()
configure_tabs(tabs, plus, "#a855f7")
assert tabs.tabsClosable() and tabs.isMovable() and not tabs.documentMode()
assert tabs.iconSize() == QSize(18, 18) and plus.size() == QSize(32, 32)
assert plus.text() == "+" and plus.cursor().shape() == Qt.PointingHandCursor
for accent, rgb in [("#a855f7", "168, 85, 247"), ("#123456", "18, 52, 86")]:
    style_tabs(tabs, accent)
    style_plus(plus, accent)
    assert accent in tabs.styleSheet() and accent in plus.styleSheet()
    for alpha in ("0.20", "0.25", "0.35"):
        assert f"rgba({rgb}, {alpha})" in tabs.styleSheet()
    assert "QTabBar::close-button" in tabs.styleSheet()
    assert "%1" not in tabs.styleSheet()
tabs.setCornerWidget(plus, Qt.TopRightCorner)
calls = []
plus.clicked.connect(lambda: calls.append(True))
plus.click()
assert calls == [True]
tabs.addTab(QWidget(), "One")
tabs.addTab(QWidget(), "Two")
tabs.tabBar().moveTab(0, 1)
assert tabs.tabText(1) == "One"
print("Mandatory native tabs passed")
