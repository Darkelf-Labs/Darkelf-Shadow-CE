# Copyright Darkelf Shadow CE contributors.
# SPDX-License-Identifier: LGPL-3.0-only

from PySide6.QtCore import Qt
from .native_qt import ShadowFloatingPanel
from shadow.settings_dialog import DarkelfSettingsDialog
from shadow.darkelf_inspector import DarkelfInspector

def open_settings_panel(browser):
    panel = getattr(browser, "_shadow_settings_floating", None)
    if panel is None:
        panel = ShadowFloatingPanel(browser, "Settings", 1120, 760)
        settings = DarkelfSettingsDialog(browser)
        # Reparent before embedding: QDialog is used as a child widget, not a dialog.
        settings.setParent(panel.surface)
        settings.setWindowFlags(Qt.WindowType.Widget)
        settings.setModal(False)
        settings.setMinimumSize(0, 0)
        settings.setMaximumSize(16777215, 16777215)
        settings.setStyleSheet(
            settings.styleSheet()
            + """
            QDialog { background: transparent; border: 0; border-radius: 12px; }
            QFrame#Sidebar { background: transparent; border-right: 1px solid #20232B; }
            QFrame#Content { background: transparent; }
        """
        )
        if hasattr(settings, "close_btn"):
            try:
                settings.close_btn.clicked.disconnect()
            except (RuntimeError, TypeError):
                pass
            settings.close_btn.clicked.connect(panel.hide)
        panel.body.addWidget(settings)
        browser._shadow_settings_floating = panel
        browser._shadow_settings_widget = settings
    browser._shadow_settings_widget.refresh()
    browser._shadow_settings_widget.applyAccent()
    panel.show_panel()


def open_inspector_panel(browser):
    panel = getattr(browser, "_shadow_inspector_floating", None)
    if panel is None:
        panel = ShadowFloatingPanel(browser, "Darkelf Inspector", 1120, 730)
        inspector = DarkelfInspector(
            browser=browser,
            webview=browser.current_view(),
            mini_ai=browser.mini_ai,
            parent=panel.surface,
        )
        inspector._floating_surface = True
        inspector.applyAccent(browser.accent_color)
        panel.body.addWidget(inspector)
        browser._shadow_inspector_floating = panel
        browser.darkelf_inspector = inspector
        browser.dev_console = inspector
        browser.tabs.currentChanged.connect(browser._sync_inspector_webview)
    browser._sync_inspector_webview()
    panel.show_panel()
