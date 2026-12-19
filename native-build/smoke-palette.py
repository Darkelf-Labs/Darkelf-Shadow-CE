import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from PySide6.QtWidgets import QApplication, QMenu
from shadow.native_qt import populate_color_palette, draw_local_icon, apply_accent_palette, position_shield_menu

app = QApplication([])
menu = QMenu()
buttons = populate_color_palette(menu)
assert len(buttons) == 24 and buttons[0][1] == "#34C759"
assert not draw_local_icon("#ffffff", 24, 0).isNull()
assert not draw_local_icon("#ffffff", 24, 1).isNull()
apply_accent_palette("#A855F7")
position_shield_menu(menu)
print("Native palette and local icon smoke passed")
