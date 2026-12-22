# Copyright Darkelf Shadow CE contributors.
# SPDX-License-Identifier: LGPL-3.0-only

from .native_qt import apply_native_sheet as _native_sheet
from shadow import native_qt as native_settings
# shadow/settings_dialog.py

from PySide6.QtCore import (
    Qt,
    QEasingCurve,
    QPropertyAnimation,
)

from PySide6.QtGui import QColor

from PySide6.QtWidgets import (
    QDialog,
    QPushButton,
    QLabel,  # noqa: F401
    QHBoxLayout,  # noqa: F401
    QVBoxLayout,  # noqa: F401
    QFrame,  # noqa: F401
    QStackedWidget,
)

from shadow.settings_pages import (
    AppearancePage,
    PrivacyPage,
    QuantumPage,
    AboutPage,
    SettingsCard,
    ToggleSwitch,
)


class DarkelfSettingsDialog(QDialog):
    WIDTH = 1280
    HEIGHT = 820

    def __init__(self, browser):
        super().__init__(browser)

        self.browser = browser

        self.setWindowTitle("Settings")
        self.resize(self.WIDTH, self.HEIGHT)

        self.setModal(True)

        self.setWindowFlag(Qt.WindowContextHelpButtonHint, False)

        native_settings.static_style(self, 0)

        self._build_ui()

        self._animate_open()

        self.applyAccent()

    def applyAccent(self):

        c = self.browser.accent_color

        if isinstance(c, QColor):
            color = c
            c = c.name()
        else:
            color = QColor(c)

        # ----------------
        # Sidebar buttons
        # ----------------

        for btn in self.buttons:
            _native_sheet(btn, 38, format(color.red()), format(color.green()), format(color.blue()), format(c), format(color.red()), format(color.green()), format(color.blue()), format(c), format(color.red()), format(color.green()), format(color.blue()))  # noqa: E501

        # ---------------
        # Refresh pages
        # ---------------

        from .browser_icons import branded_pixmap
        from PySide6.QtGui import QIcon
        self.about_btn.setIcon(QIcon(branded_pixmap("darkelf-mark-128.png", c, 24)))
        _native_sheet(self.close_btn, 37, format(c))
        for page in self.pages:
            if hasattr(page, "applyAccent"):
                page.applyAccent()
            for card in page.findChildren(SettingsCard):
                card.setAccent(c)
            for toggle in page.findChildren(ToggleSwitch):
                toggle.update()
        self.update()

    ######################################################################
    # UI
    ######################################################################

    def _build_ui(self):

        self.appearance_btn = QPushButton("Appearance", self)
        self.privacy_btn = QPushButton("Privacy && Security", self)
        self.quantum_btn = QPushButton("Darkelf Quantum", self)
        self.about_btn = QPushButton("About Darkelf", self)
        self.close_btn = QPushButton("Close", self)
        self.stack = QStackedWidget(self)
        native_settings.shell(self, self.stack, self.appearance_btn, self.privacy_btn,
                              self.quantum_btn, self.about_btn, self.close_btn)

        self.appearance_page = AppearancePage(self.browser)
        self.privacy_page = PrivacyPage(self.browser)
        self.quantum_page = QuantumPage(self.browser)
        self.about_page = AboutPage(self.browser)

        self.stack.addWidget(self.appearance_page)
        self.stack.addWidget(self.privacy_page)
        self.stack.addWidget(self.quantum_page)
        self.stack.addWidget(self.about_page)


        # ------------
        # Navigation
        # ------------

        self.buttons = [
            self.appearance_btn,
            self.privacy_btn,
            self.quantum_btn,
            self.about_btn,
        ]

        self.pages = [
            self.appearance_page,
            self.privacy_page,
            self.quantum_page,
            self.about_page,
        ]

        for i, button in enumerate(self.buttons):
            button.clicked.connect(lambda checked=False, index=i: self.set_page(index))

        self.close_btn.clicked.connect(self.accept)

        self.set_page(0)

    ######################################################################
    # Navigation
    ######################################################################

    def set_page(self, index):

        self.stack.setCurrentIndex(index)

        for i, button in enumerate(self.buttons):
            button.setChecked(i == index)

    ######################################################################
    # Public helpers
    ######################################################################

    def refresh(self):
        """
        Synchronize pages without allowing one failed page
        to prevent the Settings dialog from opening.
        """

        for page in self.pages:
            if not hasattr(page, "refresh"):
                continue

            try:
                page.refresh()
            except Exception as e:
                print(f"[Settings] Failed to refresh {type(page).__name__}: {e}")

    ######################################################################
    # Animation
    ######################################################################

    def _animate_open(self):

        self.anim = QPropertyAnimation(self, b"windowOpacity")

        self.anim.setDuration(220)
        self.anim.setStartValue(0.0)
        self.anim.setEndValue(1.0)
        self.anim.setEasingCurve(QEasingCurve.OutCubic)

        self.anim.start()
