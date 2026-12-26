# Copyright Darkelf Shadow CE contributors.
# SPDX-License-Identifier: LGPL-3.0-only

"""Native toolbar and menus: exercise real signals with harmless browser callbacks."""

from types import SimpleNamespace

from PySide6.QtCore import Qt, QUrl
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication, QMainWindow, QToolButton

from shadow.browser_ui import BrowserUIMixin
from shadow.native_qt import build_context_actions, build_browser_toolbar, style_toolbar_menu


def require(condition, message):
    if not condition:
        raise AssertionError(message)


class Shield:
    def __init__(self):
        self.mode = "enhanced"
        self.changes = []
        self.site_permission = "blocked"

    def permission(self, host):
        require(host == "example.invalid", "Unexpected Script Shield host")
        return self.site_permission

    def set_mode(self, mode):
        self.mode = mode
        self.changes.append(("mode", mode))

    def set_permission(self, host, permission):
        self.site_permission = permission
        self.changes.append((host, permission))


class Browser(BrowserUIMixin, QMainWindow):
    def __init__(self):
        super().__init__()
        self.accent_color = "#a855f7"
        self.calls = []
        self.shield = Shield()
        self.shared_profile = SimpleNamespace(
            _darkelf_interceptor=SimpleNamespace(script_shield=self.shield),
        )
        self.toolbar = self._make_toolbar()
        self.addToolBar(Qt.ToolBarArea.TopToolBarArea, self.toolbar)

    def show_bookmark_manager(self):
        self.calls.append("bookmarks")

    def show_find_bar(self):
        self.calls.append("find")

    def show_darkelf_inspector(self):
        self.calls.append("inspector")

    def show_settings_dialog(self):
        self.calls.append("settings")

    def nuke_all_data(self):
        self.calls.append("nuke")

    def go_back(self):
        self.calls.append("back")

    def go_fwd(self):
        self.calls.append("forward")

    def reload(self):
        self.calls.append("reload")

    def on_url_entered(self):
        self.calls.append(("address", self.addr.text()))

    def bookmark_current_page(self):
        self.calls.append("bookmark")

    def toggle_javascript(self):
        self.calls.append(("javascript", self.java_action.isChecked()))

    def _reload_script_shield_tabs(self):
        self.calls.append("shield-reload")

    def current_view(self):
        return SimpleNamespace(url=lambda: QUrl("https://example.invalid/"))

    def set_accent_color(self, color):
        self.accent_color = color.name()


app = QApplication([])
browser = Browser()
try:
    toolbar = browser.toolbar
    require(toolbar.objectName() == "DarkelfNativeToolbar", "Native toolbar was not created")
    require(not toolbar.isMovable(), "Toolbar became movable")
    require(toolbar.iconSize().width() == 24, "Toolbar icon size changed")
    require(toolbar.property("darkelfPhase1Applied"), "Native toolbar style missing")
    require(browser.addr.placeholderText() == "Search or enter URL", "Address placeholder changed")
    require(browser.addr.contextMenuPolicy() == Qt.ContextMenuPolicy.CustomContextMenu, "Address context menu changed")
    require(not browser.lock_action.isVisible(), "Lock action should start hidden")
    require(not browser.clear_action.isVisible(), "Clear action should start hidden")
    require(browser.menu_btn.menu().minimumWidth() == 240, "Toolbar menu width changed")
    require(browser.color_btn.isHidden(), "Legacy palette button became visible")

    nav = [browser.back_action, browser.fwd_action, browser.reload_action]
    for action in nav:
        button = toolbar.widgetForAction(action)
        require(isinstance(button, QToolButton) and button.autoRaise(), "Navigation button styling missing")
        require(not action.icon().isNull(), "Navigation icon missing")

    menu = browser.menu_btn.menu()
    expected = ["Bookmarks", "Find", "JavaScript", "Darkelf Inspector", "Script Shield", "Nuke Browser", "Settings"]
    require([action.text() for action in menu.actions() if not action.isSeparator()] == expected, "Toolbar menu order changed")
    require(browser.java_action.isCheckable() and browser.java_action.isChecked(), "Initial JavaScript state changed")

    browser.show()
    app.processEvents()
    require(not browser.color_btn.isVisible(), "Hidden palette button appeared")
    browser.addr.setText("https://example.invalid/")
    require(browser.clear_action.isVisible(), "Native clear action did not appear")
    QTest.keyClick(browser.addr, Qt.Key.Key_Return)
    browser.clear_action.trigger()
    require(browser.addr.text() == "" and not browser.clear_action.isVisible(), "Native clear action failed")
    for action in nav + [
        browser.bookmark_action,
        browser.find_action,
        browser.developer_action,
        browser.settings_action,
        browser.nuke_menu_action,
        browser.nuke_action,
    ]:
        action.trigger()
    browser.bookmark_btn.click()
    browser.js_menu_action.trigger()
    require(
        browser.calls
        == [
            ("address", "https://example.invalid/"),
            "back",
            "forward",
            "reload",
            "bookmarks",
            "find",
            "inspector",
            "settings",
            "nuke",
            "nuke",
            "bookmark",
            ("javascript", False),
        ],
        "Browser callbacks were lost, duplicated or reordered",
    )

    shield = browser._script_shield_menu
    browser._populate_script_shield(shield)
    entries = {a.text(): a for a in shield.actions() if not a.isSeparator()}
    require(entries["Enhanced"].isChecked(), "Shield mode check state changed")
    require(entries["Block external scripts (may break video)"].isChecked(), "Blocked site state changed")
    require(not entries["External scripts blocked — video may not play"].isEnabled(), "Warning is not read-only")
    entries["Trust for session (allow scripts)"].trigger()
    require(browser.shield.changes[-1] == ("example.invalid", "temporary"), "Site permission callback failed")
    entries["Enable global JavaScript"].trigger()
    require(browser.java_action.isChecked(), "Enable JavaScript callback failed")
    entries["Standard"].trigger()
    browser._populate_script_shield(shield)
    entries = {a.text(): a for a in shield.actions() if not a.isSeparator()}
    require(
        entries["Standard"].isChecked() and "Trust for session (allow scripts)" not in entries,
        "Standard mode did not suspend site entries",
    )
    require(browser.shield.changes[-1] == ("mode", "standard"), "Shield mode callback failed")
    require(browser.calls.count("shield-reload") == 2, "Shield reload callback changed")
    browser.shared_profile._darkelf_interceptor.script_shield = None
    browser._populate_script_shield(shield)
    require(
        len(shield.actions()) == 1 and not shield.actions()[0].isEnabled() and shield.actions()[0].text() == "Unavailable",
        "Unavailable shield UI changed",
    )

    style_toolbar_menu(menu, shield, "#22aa88")
    require("#22aa88" in menu.styleSheet() and menu.styleSheet() == shield.styleSheet(), "Menu accent did not sync")
    for kind, labels, enabled in (
        (
            0,
            ["Back", "Forward", "Reload", "Find in Page", "Bookmark Page", "Copy", "Paste", "View Source"],
            (False, True, True, True, True, True, True, True),
        ),
        (1, ["Undo", "Redo", "Cut", "Copy", "Paste", "Delete", "Select All"], (True, False, False, False, True, True, True)),
    ):
        context = browser.create_darkelf_menu()
        actions = build_context_actions(context, kind, browser.accent_color, enabled)
        require([a.text() for a in actions] == labels, "Context menu actions changed")
        require([a.isEnabled() for a in actions] == list(enabled), "Context menu state changed")
        require("#a855f7" in context.styleSheet(), "Context menu accent missing")

    try:
        build_browser_toolbar(browser, browser.accent_color, browser.lock_action.icon(), browser.clear_action.icon())
    except RuntimeError:
        pass
    else:
        raise AssertionError("Native toolbar allowed duplicate initialization")

    print("PASS: Native toolbar, address entry, clear action and navigation")
    print("PASS: Native main menu, context menus, accent and browser callbacks")
    print("PASS: Script Shield modes, site permissions and JavaScript dispatch")
finally:
    browser.close()
    app.processEvents()
