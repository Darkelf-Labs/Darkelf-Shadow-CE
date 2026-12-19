import os, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from PySide6.QtWidgets import QApplication, QToolButton
from PySide6.QtGui import QIcon
from shiboken6 import isValid
from shadow.native_qt import NativeMenu, _bridge, align_toolbar_menu
app = QApplication([])
def run():
    assert _bridge() is not None
    menu = NativeMenu()
    action = menu.addAction(QIcon(), 'Back')
    other = menu.addAction('Forward')
    calls = []
    action.triggered.connect(lambda: calls.append('Back'))
    action.trigger()
    assert calls == ['Back'] and action.parent() == menu
    assert menu.actions() == [action, other]
    button = QToolButton()
    assert align_toolbar_menu(menu, button) is True
    result = [a.text() for a in menu.actions()]
    menu.clear()
    assert not menu.actions()
    return result
assert run() == ['Back', 'Forward']
print('Mandatory native menu actions passed')
