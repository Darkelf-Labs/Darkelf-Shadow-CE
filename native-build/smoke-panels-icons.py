import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from PySide6.QtWidgets import QApplication, QWidget, QLabel, QPushButton
from shadow.native_qt import ShadowFloatingPanel, render_native_icon

app = QApplication([])
browser = QWidget()
browser.accent_color = "#A855F7"
browser.resize(900, 700)
panel = ShadowFloatingPanel(browser, "Smoke", 820, 700)
panel.body.addWidget(QLabel("Panel body"))
assert panel.header.objectName() == "DarkelfFloatingHeader"
assert panel.body.count() == 1
assert not render_native_icon("source", "#80A855F7", 18).isNull()
assert not render_native_icon("dot", "#A855F7", 24).isNull()
panel.show_panel()
app.processEvents()
assert panel.isVisible()
panel.header.findChild(QPushButton).click()
assert not panel.isVisible()
print("Native panel and icon smoke passed")
