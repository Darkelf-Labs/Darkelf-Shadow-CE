# Copyright Darkelf Shadow CE contributors.
# SPDX-License-Identifier: LGPL-3.0-only

from . import native_qt as _native_style
# --------------------------------------------------
# Qt Core
# --------------------------------------------------

from PySide6.QtCore import (
    QPoint,  # noqa: F401
    QPointF,  # noqa: F401
)

# --------------------------------------------------
# Qt Gui
# --------------------------------------------------

from PySide6.QtGui import (
    QColor,
    QPalette,  # noqa: F401
    QPainter,  # noqa: F401
    QPen,  # noqa: F401
    QPixmap,  # noqa: F401
    QIcon,
)

# --------------------------------------------------
# Qt Widgets
# --------------------------------------------------

from PySide6.QtWidgets import (
    QApplication,
)

# --------------------------------------------------
# Qt WebEngine
# --------------------------------------------------


from PySide6.QtWebEngineCore import (
    QWebEnginePage,
)

from .browser_icons import branded_pixmap

# --------------------------------------------------
# Darkelf
# --------------------------------------------------

from shadow.browser_icons import (
    make_nav_arrow_icon,
    make_reload_icon,
    make_bookmark_icon,
    make_bookmark_filled_icon,
    make_find_icon,
    make_keyboard_icon,
    make_java_icon,
    make_inspector_icon,
    make_nuke_icon,
    make_settings_icon,
)

from shadow.browser_downloads import (
    create_color_palette_menu,
)

from shadow.darkelf_context_menu import (
    DarkelfContextMenu,
)


# -----------------------------
# Icon cache
# -----------------------------
_icon_cache = {}


def cached_icon(factory, color, size):
    key = (factory.__name__, color, size)

    if key not in _icon_cache:
        _icon_cache[key] = factory(color, size)

    return _icon_cache[key]


# --------------------------------------------------
# Browser UI Mixin
# --------------------------------------------------


class BrowserUIMixin:
    """
    UI components for DarkelfBrowser.
    Handles toolbar, menus, dialogs, styling, and other
    presentation-related functionality.
    """

    # Context Menu
    def create_darkelf_menu(self):
        return DarkelfContextMenu(self, self)

    def _update_urlbar_style(self):
        c = self.accent_color

        _native_style.style_0(self.addr, c, c)

    def show_page_context_menu(self, view, pos):
        menu = self.create_darkelf_menu()
        actions = _native_style.build_context_actions(
            menu,
            0,
            self.accent_color,
            (view.history().canGoBack(), view.history().canGoForward(), True, True, True, True, True, True),
        )
        callbacks = (
            view.back,
            view.forward,
            view.reload,
            self.show_find_bar,
            self.bookmark_current_page,
            lambda: QApplication.clipboard().setText(view.selectedText()),
            lambda: view.page().triggerAction(QWebEnginePage.Paste),
            lambda: self.open_source(view.url().toString()),
        )
        for action, callback in zip(actions, callbacks, strict=True):
            action.triggered.connect(callback)
        self.view_source_action = actions[-1]
        menu.exec(view.mapToGlobal(pos))

    def show_urlbar_context_menu(self, pos):
        menu = self.create_darkelf_menu()
        address = self.addr
        selected = address.hasSelectedText()
        actions = _native_style.build_context_actions(
            menu,
            1,
            self.accent_color,
            (address.isUndoAvailable(), address.isRedoAvailable(), selected, selected, True, True, True),
        )
        callbacks = (address.undo, address.redo, address.cut, address.copy, address.paste, address.del_, address.selectAll)
        for action, callback in zip(actions, callbacks, strict=True):
            action.triggered.connect(callback)
        menu.exec(address.mapToGlobal(pos))

    # Toolbar

    def make_outline_lock_icon(self, color="#ffffff", size=24):
        return _native_style.draw_local_icon(color, size, 0)

    def _make_clear_x_icon(self, color="#ffffff", size=24):
        return _native_style.draw_local_icon(color, size, 1)

    def _reload_script_shield_tabs(self):
        from PySide6.QtWebEngineWidgets import QWebEngineView

        for i in range(self.tabs.count()):
            view = self.tabs.widget(i)
            if isinstance(view, QWebEngineView):
                view.reload()

    def _populate_script_shield(self, menu):
        interceptor = getattr(self.shared_profile, "_darkelf_interceptor", None)
        shield = getattr(interceptor, "script_shield", None)
        if shield is None:
            _native_style.build_script_shield_actions(menu, False)
            return
        view = self.current_view()
        url = view.url() if view else None
        host = url.host().lower() if url and url.scheme() in ("http", "https") else ""
        mode = shield.mode
        permission = shield.permission(host) if host and mode != "standard" else ""
        actions = _native_style.build_script_shield_actions(
            menu,
            True,
            mode,
            host,
            permission or "",
            self.java_action.isChecked(),
        )
        for action, value in zip(actions[:3], ("standard", "enhanced", "strict"), strict=True):
            action.triggered.connect(lambda checked=False, m=value: (shield.set_mode(m), self._reload_script_shield_tabs()))
        if actions[3] is not None:
            actions[3].triggered.connect(lambda: self.java_action.trigger())
        for action, value in zip(actions[4:], ("default", "temporary", "trusted", "blocked"), strict=True):
            if action is not None:
                action.triggered.connect(
                    lambda checked=False, h=host, p=value: (
                        shield.set_permission(h, p),
                        self._reload_script_shield_tabs(),
                    )
                )

    def _make_toolbar(self):
        widgets = _native_style.build_browser_toolbar(
            self,
            self.accent_color,
            self.make_outline_lock_icon("#ffffff", 24),
            self._make_clear_x_icon(),
        )
        toolbar = widgets.pop("toolbar")
        for name, widget in widgets.items():
            setattr(self, name, widget)

        # The Qt bridge owns layout and native-only signals; Python retains
        # these browser callbacks and the existing color-palette persistence.
        for action, callback in (
            (self.bookmark_action, self.show_bookmark_manager),
            (self.find_action, self.show_find_bar),
            (self.developer_action, self.show_darkelf_inspector),
            (self.nuke_menu_action, self.nuke_all_data),
            (self.nuke_action, self.nuke_all_data),
            (self.settings_action, self.show_settings_dialog),
            (self.back_action, self.go_back),
            (self.fwd_action, self.go_fwd),
            (self.reload_action, self.reload),
        ):
            action.triggered.connect(callback)
        self.js_menu_action.triggered.connect(lambda: self.java_action.trigger())
        shield_menu = self._script_shield_menu
        shield_menu.aboutToShow.connect(lambda: self._populate_script_shield(shield_menu))
        self.color_btn.setMenu(create_color_palette_menu(self, self.set_accent_color))
        self.addr.customContextMenuRequested.connect(self.show_urlbar_context_menu)
        self.addr.returnPressed.connect(self.on_url_entered)
        self.bookmark_btn.clicked.connect(self.bookmark_current_page)

        def update_js_icon():
            enabled = self.java_action.isChecked()
            color = "#f89820" if enabled else "#bbbbbb"
            self.java_action.setIcon(make_java_icon(color, 18))
            self.java_action.setText("JavaScript" if enabled else "JS Off")
            self.toggle_javascript()

        self.java_action.triggered.connect(update_js_icon)
        return toolbar

    # Toolbar UI Helpers

    def show_darkelf_inspector(self):
        from shadow.panel_controller import open_inspector_panel

        open_inspector_panel(self)

    def _sync_inspector_webview(self, *_):

        inspector = getattr(self, "darkelf_inspector", None)

        if inspector is None:
            return

        view = self.current_view()

        if view is None:
            return

        inspector.webview = view

    def show_settings_dialog(self):
        from shadow.panel_controller import open_settings_panel

        open_settings_panel(self)

    # Toolbar Styling

    def set_accent_color(self, color):

        color = QColor(color)
        if not color.isValid():
            return
        self.accent_color = color.name()
        c = self.accent_color
        application_menu = getattr(self, "_application_menu", None)
        if application_menu is not None:
            application_menu.refresh()
        titlebar = self.menuWidget()
        if hasattr(titlebar, "refresh_outline"):
            titlebar.refresh_outline()
        if getattr(self, "_bookmark_panel", None) is not None:
            self.refresh_bookmark_theme()
        for panel_name in ("_bookmark_panel", "_shadow_settings_floating", "_shadow_inspector_floating"):
            panel = getattr(self, panel_name, None)
            if panel is not None:
                panel.refresh_outline()

        # update Qt highlight palette (text selection, menus, etc.)
        app = QApplication.instance()  # noqa: F841
        _native_style.apply_accent_palette(c)

        # update toolbar icons
        self.back_action.setIcon(make_nav_arrow_icon("left", c, 22))
        self.fwd_action.setIcon(make_nav_arrow_icon("right", c, 22))
        self.reload_action.setIcon(make_reload_icon(c, 22))

        if hasattr(self, "menu_btn"):
            _native_style.style_4(self.menu_btn, c)

        self._update_urlbar_style()

        # update diamond palette button
        _native_style.style_2(self.color_btn, c)

        shield_menu = getattr(self, "_script_shield_menu", None)
        if hasattr(self, "menu_btn") and self.menu_btn.menu() and shield_menu is not None:
            _native_style.style_toolbar_menu(self.menu_btn.menu(), shield_menu, c)
        if shield_menu is not None:
            shield_menu.setIcon(make_nav_arrow_icon("left", c, 20))
            shield_menu.menuAction().setIcon(shield_menu.icon())

        settings = getattr(self, "_shadow_settings_widget", None)
        if settings is not None:
            settings.applyAccent()
        inspector = getattr(self, "darkelf_inspector", None)
        if inspector is not None and hasattr(inspector, "applyAccent"):
            inspector.applyAccent(c)
        for name, factory in (
            ("java_action", make_java_icon),
            ("nuke_action", make_nuke_icon),
            ("hotkey_action", make_keyboard_icon),
        ):
            action = getattr(self, name, None)
            if action is not None:
                action.setIcon(factory(c, 22 if name != "hotkey_action" else 18))

        if hasattr(self, "bookmark_action"):
            self.bookmark_action.setIcon(make_bookmark_icon(c, 20))

        if hasattr(self, "find_action"):
            self.find_action.setIcon(make_find_icon(c, 20))

        if hasattr(self, "find_bar"):
            self._update_find_bar_style()

        if hasattr(self, "js_menu_action"):
            self.js_menu_action.setIcon(make_java_icon(c, 16))

        if hasattr(self, "developer_action"):
            self.developer_action.setIcon(make_inspector_icon(c, 20))

        if hasattr(self, "nuke_menu_action"):
            self.nuke_menu_action.setIcon(make_nuke_icon(c, 22))

        if hasattr(self, "settings_action"):
            self.settings_action.setIcon(make_settings_icon(c, 18))
        # Update bookmark toolbar icon
        if hasattr(self, "bookmark_btn"):
            browser = self.current_view()
            bookmarked = browser is not None and self._bookmarks.contains(browser.url().toString())

            self.bookmark_btn.setIcon(make_bookmark_filled_icon(c, 20) if bookmarked else make_bookmark_icon(c, 20))

        if hasattr(self, "plus_btn"):
            from .native_qt import style_plus

            style_plus(self.plus_btn, c)

        for i in range(self.tabs.count()):
            view = self.tabs.widget(i)

            if not getattr(view, "_is_homepage", False):
                continue
            self.update_tab_icon(view)
            js = f"""
            document.documentElement.style.setProperty('--accent', '{self.accent_color}');
            """

            try:
                view.page().runJavaScript(js)
            except Exception as e:
                print("Error:", e)

        self._set_tab_style()

    def _apply_global_stylesheet(self):
        _native_style.style_3(QApplication.instance())

    def update_tab_icon(self, view):
        index = self.tabs.indexOf(view)

        if index == -1:
            return

        # A tab that started as the Darkelf homepage becomes a normal
        # website tab as soon as it navigates to HTTP/HTTPS.
        url = view.url()
        if getattr(view, "_is_homepage", False):
            if url.scheme().lower() in ("http", "https"):
                view._is_homepage = False
            else:
                self.tabs.setTabIcon(index, QIcon(branded_pixmap("darkelf-mark-128.png", self.accent_color, 32)))
                return

        # Website favicon
        icon = view.icon()
        if not icon.isNull():
            self.tabs.setTabIcon(index, icon)

    def _set_tab_style(self):
        if hasattr(self, "tabs"):
            from .native_qt import style_tabs

            style_tabs(self.tabs, self.accent_color)

    # ------------------------------------------------
    # BOOKMARK CURRENT PAGE
    # ------------------------------------------------

    def bookmark_current_page(self):

        browser = self.current_view()

        if browser is None:
            return

        title = browser.title().strip() or "Untitled"
        url = browser.url().toString().strip()

        if not url:
            return

        if not self._bookmarks.add(title, url):
            self.bookmark_btn.setIcon(make_bookmark_filled_icon(self.accent_color, 20))
            self.bookmark_btn.setToolTip("Already bookmarked")
            return

        self._bookmark_icons[url] = browser.icon()

        self.update_bookmark_icon()

        if hasattr(self, "bookmark_manager"):
            self.refresh_bookmark_manager()

        if hasattr(self, "bookmark_bar"):
            self.refresh_bookmark_bar()

        if hasattr(self, "refresh_bookmark_manager"):
            self.refresh_bookmark_manager()

        # Update toolbar icon
        self.bookmark_btn.setIcon(make_bookmark_filled_icon(self.accent_color, 20))

        self.bookmark_btn.setToolTip("Bookmarked")

        if hasattr(self, "refresh_bookmark_manager"):
            self.refresh_bookmark_manager()

    # --------------------------------
    # UPDATE BOOKMARK BUTTON
    # --------------------------------

    def update_bookmark_icon(self):

        browser = self.current_view()

        if browser is None:
            return

        url = browser.url().toString()

        bookmarked = self._bookmarks.contains(url)

        if bookmarked:
            self.bookmark_btn.setIcon(make_bookmark_filled_icon(self.accent_color, 20))

            self.bookmark_btn.setToolTip("Bookmarked")

        else:
            self.bookmark_btn.setIcon(make_bookmark_icon(self.accent_color, 20))

            self.bookmark_btn.setToolTip("Bookmark this page")
