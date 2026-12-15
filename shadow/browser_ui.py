# --------------------------------------------------
# Qt Core
# --------------------------------------------------

from PySide6.QtCore import (
    Qt,
    QSize,
    QPoint,
    QPointF,
    QTimer,
)

# --------------------------------------------------
# Qt Gui
# --------------------------------------------------

from PySide6.QtGui import (
    QAction,
    QColor,
    QPalette,
    QPainter,
    QPen,
    QPixmap,
    QIcon,
)

# --------------------------------------------------
# Qt Widgets
# --------------------------------------------------

from PySide6.QtWidgets import (
    QApplication,
    QLineEdit,
    QMenu,
    QProxyStyle,
    QStyle,
    QToolBar,
    QToolButton,
)

# --------------------------------------------------
# Qt WebEngine
# --------------------------------------------------


from PySide6.QtWebEngineCore import (
    QWebEnginePage,
)

from importlib import resources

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
    make_source_icon,
    make_cut_icon,
    make_copy_icon,
    make_paste_icon,
    make_delete_icon,
    make_select_all_icon,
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


class _LeftSubmenuStyle(QProxyStyle):
    def drawPrimitive(self, element, option, painter, widget=None):
        if (
            element == QStyle.PrimitiveElement.PE_IndicatorArrowRight
            and isinstance(widget, QMenu)
            and widget.objectName() == "darkelfToolbarMenu"
        ):
            return
        super().drawPrimitive(element, option, painter, widget)


class _AlignedToolbarMenu(QMenu):
    """Anchor the toolbar popup to the browser's inside right edge."""

    def __init__(self, parent, button):
        super().__init__(parent)
        self._anchor_button = button
        self.setMinimumWidth(240)

    def showEvent(self, event):
        super().showEvent(event)
        self._align_to_toolbar()
        QTimer.singleShot(0, self._align_to_toolbar)

    def _align_to_toolbar(self):
        if not self.isVisible():
            return
        button = self._anchor_button
        window = button.window()
        origin = window.mapToGlobal(QPoint(0, 0))
        bounds = window.rect().translated(origin)
        screen = button.screen() or QApplication.primaryScreen()
        if screen is not None:
            bounds = bounds.intersected(screen.availableGeometry())
        if bounds.isEmpty():
            return
        anchor = button.mapToGlobal(QPoint(button.width(), button.height()))
        width, height = self.width(), self.height()
        x = max(bounds.left() + 4, min(anchor.x() - width, bounds.right() - width - 3))
        y = max(bounds.top() + 4, min(anchor.y() + 2, bounds.bottom() - height - 3))
        self.move(x, y)


class _SpacedScriptShieldMenu(QMenu):
    """Keep native submenu handling, but separate the two popup borders."""

    GAP = 8

    def showEvent(self, event):
        super().showEvent(event)
        self._position_next_to_parent()
        # Qt may finish native popup placement after showEvent returns.
        QTimer.singleShot(0, self._position_next_to_parent)

    def _position_next_to_parent(self):
        parent = self.parentWidget()
        if not self.isVisible() or not isinstance(parent, QMenu):
            return
        rect = parent.frameGeometry()
        anchor = parent.mapToGlobal(parent.actionGeometry(self.menuAction()).topLeft())
        screen = QApplication.screenAt(rect.center()) or parent.screen()
        bounds = screen.availableGeometry()
        width, height = self.width(), self.height()
        left = rect.left() - width - self.GAP
        right = rect.right() + 1 + self.GAP
        if left >= bounds.left():
            x = left
        elif right + width - 1 <= bounds.right():
            x = right
        else:
            # On narrow screens prefer visibility over an impossible gap.
            x = max(bounds.left(), min(left, bounds.right() - width + 1))
        y = max(bounds.top(), min(anchor.y(), bounds.bottom() - height + 1))
        self.move(x, y)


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

        self.addr.setStyleSheet(f"""
        QLineEdit {{
            background: #10131a;
            color: #eafaf0;

            border: 1px solid #252b36;
            border-radius: 12px;

            padding: 8px 12px;

            selection-background-color: {c};
            selection-color: #0a0b10;
        }}

        QLineEdit:focus {{
            border: 1px solid {c};
        }}
        """)

    def show_page_context_menu(self, view, pos):

        menu = self.create_darkelf_menu()

        #
        # Navigation
        #

        act = menu.addAction(
            make_nav_arrow_icon("left", self.accent_color, 18),
            "Back",
        )
        act.setEnabled(view.history().canGoBack())
        act.triggered.connect(view.back)

        act = menu.addAction(
            make_nav_arrow_icon("right", self.accent_color, 18),
            "Forward",
        )
        act.setEnabled(view.history().canGoForward())
        act.triggered.connect(view.forward)

        menu.addAction(
            make_reload_icon(self.accent_color, 18),
            "Reload",
            view.reload,
        )

        menu.section()

        menu.addAction(
            make_find_icon(self.accent_color, 18),
            "Find in Page",
            self.show_find_bar,
        )

        menu.addAction(
            make_bookmark_icon(self.accent_color, 18),
            "Bookmark Page",
            self.bookmark_current_page,
        )

        menu.section()

        menu.addSeparator()

        copy_action = menu.addAction(make_copy_icon(self.accent_color, 18), "Copy")

        copy_action.triggered.connect(lambda: QApplication.clipboard().setText(view.selectedText()))

        paste_action = menu.addAction(make_paste_icon(self.accent_color, 18), "Paste")

        paste_action.triggered.connect(lambda: view.page().triggerAction(QWebEnginePage.Paste))

        menu.addSeparator()

        self.view_source_action = menu.addAction(
            make_source_icon(self.accent_color, 18),
            "View Source",
            lambda: self.open_source(view.url().toString()),
        )

        menu.exec(view.mapToGlobal(pos))

    def show_urlbar_context_menu(self, pos):

        menu = self.create_darkelf_menu()

        menu.addAction(
            make_nav_arrow_icon("left", self.accent_color, 18),
            "Undo",
            self.addr.undo,
        ).setEnabled(self.addr.isUndoAvailable())

        menu.addAction(
            make_nav_arrow_icon("right", self.accent_color, 18),
            "Redo",
            self.addr.redo,
        ).setEnabled(self.addr.isRedoAvailable())

        menu.section()

        menu.addAction(make_cut_icon(self.accent_color, 18), "Cut", self.addr.cut).setEnabled(self.addr.hasSelectedText())

        menu.addAction(make_copy_icon(self.accent_color, 18), "Copy", self.addr.copy).setEnabled(self.addr.hasSelectedText())

        menu.addAction(make_paste_icon(self.accent_color, 18), "Paste", self.addr.paste)

        menu.addAction(make_delete_icon(self.accent_color, 18), "Delete", self.addr.del_)

        menu.section()

        menu.addAction(
            make_select_all_icon(self.accent_color, 18),
            "Select All",
            self.addr.selectAll,
        )

        menu.exec(self.addr.mapToGlobal(pos))

    # Toolbar

    def make_outline_lock_icon(self, color="#ffffff", size=24):
        pix = QPixmap(size, size)
        pix.fill(Qt.transparent)

        p = QPainter(pix)
        p.setRenderHint(QPainter.Antialiasing)

        pen = QPen(QColor(color))
        pen.setWidth(2)
        p.setPen(pen)

        body_w = size * 0.42
        body_h = size * 0.34

        x = (size - body_w) / 2
        y = size * 0.48

        p.drawRoundedRect(x, y, body_w, body_h, 2, 2)

        p.drawArc(int(x), int(size * 0.18), int(body_w), int(size * 0.50), 0, 180 * 16)

        p.end()
        return QIcon(pix)

    def _make_clear_x_icon(self, color="#ffffff", size=24):
        pix = QPixmap(size, size)
        pix.fill(Qt.transparent)

        p = QPainter(pix)
        p.setRenderHint(QPainter.Antialiasing)

        pen = QPen(QColor(color))
        pen.setWidth(2)
        pen.setCapStyle(Qt.RoundCap)
        p.setPen(pen)

        m = size * 0.25  # margin
        p.drawLine(QPointF(m, m), QPointF(size - m, size - m))
        p.drawLine(QPointF(size - m, m), QPointF(m, size - m))

        p.end()
        return QIcon(pix)

    def _reload_script_shield_tabs(self):
        from PySide6.QtWebEngineWidgets import QWebEngineView

        for i in range(self.tabs.count()):
            view = self.tabs.widget(i)
            if isinstance(view, QWebEngineView):
                view.reload()

    def _populate_script_shield(self, menu):
        menu.clear()
        interceptor = getattr(self.shared_profile, "_darkelf_interceptor", None)
        shield = getattr(interceptor, "script_shield", None)
        if shield is None:
            menu.addAction("Unavailable").setEnabled(False)
            return
        for mode, label in (("standard", "Standard"), ("enhanced", "Enhanced"), ("strict", "Strict (network only)")):
            action = menu.addAction(label)
            action.setCheckable(True)
            action.setChecked(shield.mode == mode)
            action.triggered.connect(lambda checked=False, m=mode: (shield.set_mode(m), self._reload_script_shield_tabs()))
        menu.addSeparator()
        view = self.current_view()
        url = view.url() if view else None
        host = url.host().lower() if url and url.scheme() in ("http", "https") else ""
        menu.addAction(host or "No website selected").setEnabled(False)
        if host and shield.mode != "standard" and shield.permission(host) == "blocked":
            menu.addAction("External scripts blocked — video may not play").setEnabled(False)
        if not self.java_action.isChecked():
            enable = menu.addAction("Enable global JavaScript")
            enable.triggered.connect(lambda: self.java_action.trigger())
        if shield.mode == "standard":
            menu.addAction("Site rules paused in Standard mode").setEnabled(False)
        if host and shield.mode != "standard":
            for permission, label in (
                ("default", "Use global mode / reset site"),
                ("temporary", "Trust for session (allow scripts)"),
                ("trusted", "Trust permanently (allow scripts)"),
                ("blocked", "Block external scripts (may break video)"),
            ):
                action = menu.addAction(label)
                action.setCheckable(True)
                action.setChecked(shield.permission(host) == permission)
                action.triggered.connect(
                    lambda checked=False, h=host, p=permission: (
                        shield.set_permission(h, p),
                        self._reload_script_shield_tabs(),
                    )
                )

    def _make_toolbar(self):

        tb = QToolBar()
        from .native_toolbar import configure_toolbar

        configure_toolbar(tb)

        self.menu_btn = QToolButton()

        self.menu_btn.setText("≡")
        self.menu_btn.setFixedSize(40, 40)

        self.menu_btn.setStyleSheet(f"""
        QToolButton {{
            background: transparent;
            color: white;
            border: none;

            font-size: 28px;
            font-weight: 900;

            padding: 0px;
            margin: 0px;
        }}

        QToolButton:hover {{
            color: {self.accent_color};
        }}
        """)

        self.menu_btn.setPopupMode(QToolButton.InstantPopup)

        menu = _AlignedToolbarMenu(self, self.menu_btn)
        menu.setObjectName("darkelfToolbarMenu")
        menu._left_submenu_style = _LeftSubmenuStyle()
        menu._left_submenu_style.setParent(menu)
        menu.setStyle(menu._left_submenu_style)

        menu.setAttribute(Qt.WA_TranslucentBackground)

        menu.setStyleSheet(
            """
        QMenu {
            background: rgba(11,15,20,248);
            border: 1px solid #A855F7;
            border-radius: 14px;
            padding: 8px;
        }

        QMenu::item {
            color: white;
            font-size: 14px;
            padding: 11px 30px 11px 15px;
            margin: 2px;
            border-radius: 10px;
        }

        QMenu::item:selected {
            background: rgba(168,85,247,0.20);
            border: 1px solid #A855F7;
            color: white;
        }

        QMenu#darkelfToolbarMenu::right-arrow {
            image: none;
            width: 1px;
            height: 1px;
            background: transparent;
            border: none;
        }

        QMenu::separator {
            height: 1px;
            background: #222;
            margin: 6px 8px;
        }
        """.replace(
                "rgba(168,85,247,0.20)",
                f"rgba({QColor(self.accent_color).red()},{QColor(self.accent_color).green()},"
                f"{QColor(self.accent_color).blue()},0.20)",
            ).replace("#A855F7", self.accent_color)
        )

        bookmark_action = menu.addAction(make_bookmark_icon(self.accent_color, 20), "Bookmarks")

        find_action = menu.addAction(make_find_icon(self.accent_color, 20), "Find")

        bookmark_action.triggered.connect(self.show_bookmark_manager)

        self.bookmark_action = bookmark_action
        self.find_action = find_action

        find_action.triggered.connect(self.show_find_bar)

        menu.addSeparator()

        js_action = menu.addAction(make_java_icon(self.accent_color, 16), "JavaScript")

        developer_action = menu.addAction(
            make_inspector_icon(self.accent_color, 20),
            "Darkelf Inspector",
        )

        self.developer_action = developer_action

        developer_action.triggered.connect(self.show_darkelf_inspector)

        js_action.triggered.connect(lambda: self.java_action.trigger())
        shield_menu = _SpacedScriptShieldMenu("Script Shield", menu)
        self._script_shield_menu = shield_menu
        shield_menu.setAttribute(Qt.WA_TranslucentBackground, True)
        shield_menu.setStyleSheet(menu.styleSheet())
        shield_menu.setIcon(make_nav_arrow_icon("left", self.accent_color, 20))
        menu.addMenu(shield_menu)
        shield_menu.aboutToShow.connect(lambda: self._populate_script_shield(shield_menu))

        menu.addSeparator()

        self.color_btn = QToolButton()
        self.color_btn.setMenu(create_color_palette_menu(self, self.set_accent_color))
        self.color_btn.setPopupMode(QToolButton.InstantPopup)

        def show_palette():
            pos = self.menu_btn.mapToGlobal(self.menu_btn.rect().bottomLeft())

            self.color_btn.menu().exec(pos)

        menu.addSeparator()

        nuke_action = menu.addAction(make_nuke_icon(self.accent_color, 22), "Nuke Browser")

        nuke_action.triggered.connect(self.nuke_all_data)

        self.js_menu_action = js_action
        self.nuke_menu_action = nuke_action

        self.menu_btn.setMenu(menu)

        c = self.accent_color

        self.back_action = QAction(make_nav_arrow_icon("left", c, 22), "Back", self)
        self.fwd_action = QAction(make_nav_arrow_icon("right", c, 22), "Forward", self)
        self.reload_action = QAction(make_reload_icon(c, 22), "Reload", self)

        # update toolbar icons
        self.back_action.setIcon(make_nav_arrow_icon("left", c, 22))
        self.fwd_action.setIcon(make_nav_arrow_icon("right", c, 22))
        self.reload_action.setIcon(make_reload_icon(c, 22))

        # update menu icons

        if hasattr(self, "bookmark_action"):
            self.bookmark_action.setIcon(make_bookmark_icon(c, 20))

        if hasattr(self, "find_action"):
            self.find_action.setIcon(make_find_icon(c, 20))

        if hasattr(self, "js_menu_action"):
            self.js_menu_action.setIcon(make_java_icon(c, 16))

        if hasattr(self, "developer_action"):
            self.developer_action.setIcon(make_inspector_icon(c, 20))

        if hasattr(self, "nuke_menu_action"):
            self.nuke_menu_action.setIcon(make_nuke_icon(c, 22))

        if hasattr(self, "view_source_action"):
            self.view_source_action.setIcon(make_source_icon(c, 18))

        if hasattr(self, "settings_action"):
            self.settings_action.setIcon(make_settings_icon(c, 18))

        self.java_action = QAction(make_java_icon(self.accent_color, 22), "JavaScript", self)

        self.nuke_action = QAction(make_nuke_icon(self.accent_color, 22), "Nuke", self)

        self.nuke_action.triggered.connect(self.nuke_all_data)

        menu.addSeparator()

        self.settings_action = menu.addAction(
            make_settings_icon(self.accent_color, 18),
            "Settings",
        )

        self.settings_action.triggered.connect(self.show_settings_dialog)

        self.back_action.triggered.connect(self.go_back)
        self.fwd_action.triggered.connect(self.go_fwd)
        self.reload_action.triggered.connect(self.reload)

        tb.addAction(self.back_action)
        tb.addAction(self.fwd_action)
        tb.addAction(self.reload_action)

        tb.addSeparator()
        self.addr = QLineEdit()
        self.addr.setContextMenuPolicy(Qt.CustomContextMenu)
        self.addr.customContextMenuRequested.connect(self.show_urlbar_context_menu)
        self.addr.setPlaceholderText("Search or enter URL")
        self.addr.returnPressed.connect(self.on_url_entered)

        # ADD LOCK ICON HERE
        self.lock_action = self.addr.addAction(self.make_outline_lock_icon("#ffffff", 24), QLineEdit.LeadingPosition)
        self.lock_action.setVisible(False)

        # Clear / X button — thin white X, no circle
        self.clear_action = self.addr.addAction(
            self._make_clear_x_icon(),
            QLineEdit.TrailingPosition,
        )

        self.clear_action.triggered.connect(self.addr.clear)

        # Hide until text exists
        self.clear_action.setVisible(False)

        # Auto show/hide
        self.addr.textChanged.connect(lambda text: self.clear_action.setVisible(bool(text)))

        self._update_urlbar_style()

        # ---- Hotkey button ----

        self.hotkey_action = QAction(make_keyboard_icon(self.accent_color, 18), "Hotkeys", self)

        self.java_action.setCheckable(True)
        self.java_action.setChecked(True)
        self.java_action.setToolTip("Enable/Disable JavaScript globally")

        tb.addWidget(self.addr)

        # --------------------------------
        # Bookmark Current Page
        # --------------------------------

        self.bookmark_btn = QToolButton()

        self.bookmark_btn.setIcon(make_bookmark_icon(self.accent_color, 20))

        self.bookmark_btn.setToolTip("Bookmark Current Page")

        self.bookmark_btn.setCursor(Qt.PointingHandCursor)

        self.bookmark_btn.setFixedSize(36, 36)

        toolbar_button_style = """
        QToolButton {
            background: transparent;
            border: none;
            border-radius: 10px;
        }

        QToolButton:hover {
            background: rgba(255,255,255,.08);
        }

        QToolButton:pressed {
            background: rgba(255,255,255,.15);
        }
        """

        self.bookmark_btn.setStyleSheet(toolbar_button_style)
        for action in (self.back_action, self.fwd_action, self.reload_action):
            button = tb.widgetForAction(action)
            if isinstance(button, QToolButton):
                button.setAutoRaise(True)
                button.setStyleSheet(toolbar_button_style)

        self.bookmark_btn.clicked.connect(self.bookmark_current_page)

        tb.addWidget(self.bookmark_btn)

        tb.addWidget(self.menu_btn)

        def update_js_icon():
            enabled = self.java_action.isChecked()
            color = "#f89820" if enabled else "#bbbbbb"
            self.java_action.setIcon(make_java_icon(color, 18))
            self.java_action.setText("JavaScript" if enabled else "JS Off")
            self.toggle_javascript()

        self.java_action.triggered.connect(update_js_icon)

        tb.addSeparator()
        return tb

    # Toolbar UI Helpers

    def show_darkelf_inspector(self):
        from shadow.shadow_panels import open_inspector_panel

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
        from shadow.shadow_panels import open_settings_panel

        open_settings_panel(self)

    # Toolbar Styling

    def set_accent_color(self, color):

        color = QColor(color)
        if not color.isValid():
            return
        self.accent_color = color.name()
        c = self.accent_color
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
        app = QApplication.instance()
        palette = app.palette()
        palette.setColor(QPalette.Text, QColor(c))
        palette.setColor(QPalette.ButtonText, QColor(c))
        palette.setColor(QPalette.Highlight, QColor(c))
        palette.setColor(QPalette.HighlightedText, QColor("#0a0b10"))
        palette.setColor(QPalette.Link, QColor(c))
        palette.setColor(QPalette.LinkVisited, QColor(c))
        app.setPalette(palette)

        # update toolbar icons
        self.back_action.setIcon(make_nav_arrow_icon("left", c, 22))
        self.fwd_action.setIcon(make_nav_arrow_icon("right", c, 22))
        self.reload_action.setIcon(make_reload_icon(c, 22))

        if hasattr(self, "menu_btn"):
            self.menu_btn.setStyleSheet(f"""
            QToolButton {{
                background: transparent;
                color: white;
                border: none;

                font-size: 28px;
                font-weight: 900;
            }}

            QToolButton:hover {{
                color: {c};
            }}
            """)

        self._update_urlbar_style()

        # update diamond palette button
        self.color_btn.setStyleSheet(f"""
        QToolButton {{
            background: transparent;
            color: {c};
            border: none;
            font-size: 16px;
        }}

        QToolButton:hover {{
            color: white;
        }}
        """)

        if hasattr(self, "menu_btn") and self.menu_btn.menu():
            self.menu_btn.menu().setStyleSheet(f"""
            QMenu {{
                background: rgba(11,15,20,248);
                border: 1px solid {c};
                border-radius: 14px;
                padding: 8px;
            }}

            QMenu::item {{
                color: white;
                font-size: 14px;
                padding: 11px 30px 11px 15px;
                margin: 2px;
                border-radius: 10px;
            }}

            QMenu::item:selected {{
                background: rgba({color.red()},{color.green()},{color.blue()},0.20);
                border: 1px solid {c};
                color: white;
            }}

            QMenu#darkelfToolbarMenu::right-arrow {{
                image: none;
                width: 1px;
                height: 1px;
                background: transparent;
                border: none;
            }}

            QMenu::separator {{
                height:1px;
                background:#222;
                margin:6px 8px;
            }}
            """)

        shield_menu = getattr(self, "_script_shield_menu", None)
        if shield_menu is not None:
            shield_menu.setStyleSheet(self.menu_btn.menu().styleSheet())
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
            self.plus_btn.setStyleSheet(f"""
            QToolButton {{
                background: transparent;
                color: {c};
                border: none;

                font-size: 22px;
                font-weight: 400;

                padding-bottom: 4px;
                padding-right: 6px;
            }}

            QToolButton:hover {{
                color: white;
            }}
            """)

        for i in range(self.tabs.count()):
            view = self.tabs.widget(i)

            if not getattr(view, "_is_homepage", False):
                continue
            js = f"""
            document.documentElement.style.setProperty('--accent', '{self.accent_color}');
            """

            try:
                view.page().runJavaScript(js)
            except Exception as e:
                print("Error:", e)

        self._set_tab_style()

    def _configure_tabbar_small(self):
        bar = self.tabs.tabBar()
        bar.setExpanding(False)
        bar.setMovable(True)
        bar.setElideMode(Qt.TextElideMode.ElideRight)
        bar.setIconSize(QSize(16, 16))
        bar.setUsesScrollButtons(True)
        bar.setStyleSheet("""
            QTabBar::tab { height: 22px; padding: 2px 8px; max-width: 140px; }
        """)

    def _apply_global_stylesheet(self):
        QApplication.instance().setStyleSheet("""
            QMainWindow {
                background-color: #0b0f14;
            }

            QWidget {
                background-color: #0b0f14;
                color: white;
            }

            QLineEdit {
                background-color: #111;
                color: white;
                border: 1px solid #444;
                border-radius: 6px;
                padding: 4px;
            }

            QToolBar {
                background-color: #0b0f14;
                border-bottom: 1px solid #222;
            }

            QPushButton {
                background-color: #111;
                color: white;
                border: 1px solid #444;
                border-radius: 4px;
            }

            QMenu {
                background-color: #0b0f14;
                border: 1px solid #222;
                padding: 4px;
            }

            QMenu::item {
                color: #eafaf0;
                padding: 6px 18px;
            }

            QMenu::separator {
                height: 1px;
                background: #222;
                margin: 4px 6px;
            }
        """)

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
                icon_path = resources.files("shadow.assets").joinpath("darkelf-mark-128.png")
                self.tabs.setTabIcon(index, QIcon(str(icon_path)))
                return

        # Website favicon
        icon = view.icon()
        if not icon.isNull():
            self.tabs.setTabIcon(index, icon)

    def _set_tab_style(self):

        if not hasattr(self, "tabs"):
            return

        c = QColor(self.accent_color)

        rgba20 = f"rgba({c.red()}, {c.green()}, {c.blue()}, 0.20)"
        rgba25 = f"rgba({c.red()}, {c.green()}, {c.blue()}, 0.25)"
        rgba35 = f"rgba({c.red()}, {c.green()}, {c.blue()}, 0.35)"

        self.tabs.setStyleSheet(f"""
        QTabWidget::pane {{
            border: 0;
        }}

        QTabBar {{
            background: #0b0f14;
        }}

        QTabBar::tab {{
            background: transparent;
            color: #d6d9df;

            padding: 6px 14px;

            border-radius: 14px;
            border: 1px solid transparent;

            margin: 3px;
        }}

        QTabBar::tab:hover {{
            background: {rgba20};
            border: 1px solid {self.accent_color};
            color: white;
        }}

        QTabBar::tab:selected {{
            background: {rgba25};
            border: 1px solid {self.accent_color};

            color: white;
            font-weight: 700;
        }}

        QTabBar::tab:selected:hover {{
            background: {rgba35};
        }}
        
        QTabBar::close-button {{
            image: url(:/qt-project.org/styles/commonstyle/images/standardbutton-close-16.png);
            width: 10px;
            height: 10px;
            padding: 2px;
            background: transparent;
            border: none;
        }}

        QTabBar::close-button:hover {{
            background: transparent;
        }}
        """)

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
