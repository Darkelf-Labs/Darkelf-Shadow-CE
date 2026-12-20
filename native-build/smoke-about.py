import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from PySide6.QtWidgets import QApplication, QWidget, QMainWindow, QMenuBar, QPushButton, QToolButton, QMenu  # noqa: E402
from shadow.native_qt import _fn  # noqa: E402
from shadow.app_menu import ApplicationMenu  # noqa: E402


class Browser(QMainWindow):
    accent_color = "#2998ff"

    def show_settings_dialog(self):
        self.settings_opened = True

    def navigate_to(self, url):
        self.last_url = url


app = QApplication([])
browser = Browser()
browser.menu_btn = QToolButton(browser)
browser.menu_btn.setMenu(QMenu(browser.menu_btn))
# Establish a native Qt menu bar before replacing its application submenu.
bar = QMenuBar()
bar.setNativeMenuBar(True)
bar.addMenu("Test")
browser.show()
app.processEvents()
menu = ApplicationMenu(browser)
assert menu.install(), "AppKit application menu unavailable"
if sys.platform == "darwin":
    assert _fn("darkelf_appmenu_count", [])() == 11
menu.show_about()
app.processEvents()
dialog = browser.findChild(QWidget, "shadowAbout")
assert dialog is not None and dialog.isVisible()
browser.accent_color = "#22c55e"
menu.refresh()
assert dialog.property("darkelfPanelAccent") == "#22c55e"
assert "#22c55e" in dialog.findChild(QWidget, "shadowAboutBody").styleSheet()
from PySide6.QtCore import Qt  # noqa: E402
assert dialog.windowFlags() & Qt.WindowType.FramelessWindowHint
settings = next(b for b in dialog.findChildren(QPushButton) if b.text() == "Settings")
settings.click()
app.processEvents()
assert browser.settings_opened
menu.dispatch(5)
assert browser.last_url.endswith("Darkelf-Shadow-CE")
menu.close()
if sys.platform == "darwin":
    assert _fn("darkelf_appmenu_count", [])() == 0
print("Native application menu, About panel, accent and Settings smoke passed")
