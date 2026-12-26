# Copyright Darkelf Shadow CE contributors.
# SPDX-License-Identifier: LGPL-3.0-only

"""Verify all four native Settings layouts and their browser runtime bindings."""

from types import SimpleNamespace

from PySide6.QtCore import Qt
from PySide6.QtGui import QAction, QColor
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication, QFrame, QLabel, QPushButton, QWidget
from PySide6.QtWebEngineCore import QWebEngineProfile, QWebEngineSettings

from shadow.settings_dialog import DarkelfSettingsDialog
from shadow.native_qt import build_settings_page


def require(condition, message):
    if not condition:
        raise AssertionError(message)


class Quantum:
    def status(self):
        return "active"

    def watchdog(self):
        return {"healthy": True}

    def status_info(self):
        return {"status": "active", "generation": 3, "rekeys": 2, "requests": 1200, "tabs": 4, "seed_age": 8}


class Profile:
    private = True
    javascript = True
    _darkelf_interceptor = SimpleNamespace(pq=Quantum())

    def isOffTheRecord(self):
        return self.private

    def storageName(self):
        return "TestProfile"

    def persistentCookiesPolicy(self):
        if self.private:
            return QWebEngineProfile.PersistentCookiesPolicy.NoPersistentCookies
        return QWebEngineProfile.PersistentCookiesPolicy.AllowPersistentCookies

    def httpCacheType(self):
        if self.private:
            return QWebEngineProfile.HttpCacheType.MemoryHttpCache
        return QWebEngineProfile.HttpCacheType.DiskHttpCache

    def settings(self):
        return self

    def testAttribute(self, attr):
        require(attr == QWebEngineSettings.WebAttribute.JavascriptEnabled, "Unexpected settings attribute")
        return self.javascript


class Browser(QWidget):
    def __init__(self):
        super().__init__()
        self.accent_color = QColor("#A855F7")
        self.shared_profile = Profile()
        self.easy = SimpleNamespace(network_rules=[1, 2], cosmetic={"a": [3, 4], "b": [5]})
        self.urls = []
        self.homepage_refreshes = 0
        self.saved = {}
        self.settings = SimpleNamespace(setValue=lambda key, value: self.saved.update({key: value}))
        self.homepage_theme = "Aurora"
        self.policy = {}

    def current_view(self):
        return SimpleNamespace(page=lambda: SimpleNamespace(_darkelf_privacy_policy=self.policy))

    def navigate_to(self, url):
        self.urls.append(url)

    def set_accent_color(self, color):
        self.accent_color = color

    def refresh_homepage(self):
        self.homepage_refreshes += 1


app = QApplication([])
browser = Browser()
dialog = DarkelfSettingsDialog(browser)
dialog.anim.stop()
dialog.setWindowOpacity(1)
try:
    appearance, privacy, quantum, about = dialog.pages
    require([p.property("darkelfSettingsPageKind") for p in dialog.pages] == [3, 0, 1, 2], "Settings page kind/order mismatch")
    require(
        [len(page.findChildren(QFrame, "SettingsCard")) for page in dialog.pages] == [2, 4, 4, 3],
        "Native Settings cards missing",
    )

    dialog.refresh()
    require(privacy.profile_badge.text() == "Off-the-record", "Private profile was not reported")
    require(privacy.cookies_badge.text() == "Session", "Private cookies status mismatch")
    require(privacy.cache_badge.text() == "Memory", "Private cache status mismatch")
    require(privacy.javascript_badge.text() == "Enabled", "JavaScript status mismatch")
    require(privacy.quantum_badge.text() == "Active", "Privacy Quantum status mismatch")
    require(privacy.rule_count_badge.text() == "5", "Combined rule count mismatch")
    require(quantum.status_badge.text() == "Active", "Quantum status mismatch")
    require(quantum.watchdog_badge.text() == "Healthy", "Quantum watchdog status mismatch")
    require(quantum.requests_badge.text() == "1,200", "Quantum request count mismatch")
    require(quantum.seed_age_badge.text() == "8s", "Quantum seed age mismatch")

    browser.shared_profile.private = False
    browser.shared_profile.javascript = False
    browser.policy = {"webrtc_js": "bypassed"}
    privacy.refresh()
    require(privacy.profile_badge.text() == "Named: TestProfile", "Named profile status mismatch")
    require("authentication files retained" in privacy.profile_description.text(), "Profile description not refreshed")
    require(privacy.cookies_badge.text() == "Persistent", "Named cookies status mismatch")
    require(privacy.cache_badge.text() == "Disk", "Named cache status mismatch")
    require(privacy.javascript_badge.text() == "Disabled", "Disabled JavaScript status mismatch")
    require(privacy.webrtc_badge.text() == "Compatibility", "WebRTC compatibility status mismatch")

    browser.shared_profile = None
    dialog.refresh()
    require(privacy.profile_badge.text() == "Unavailable", "Missing profile status mismatch")
    require(quantum.status_badge.text() == "Unavailable", "Missing Quantum status mismatch")
    require(quantum.requests_badge.text() == "--", "Unavailable Quantum counters not cleared")

    try:
        build_settings_page(privacy, 0, "#A855F7")
    except RuntimeError:
        pass
    else:
        raise AssertionError("Duplicate Settings page initialization allowed")

    dialog.set_page(0)
    dialog.show()
    app.processEvents()
    buttons = appearance.findChildren(QPushButton, "DarkelfNativeAccentButton")
    require(len(buttons) == 10, "Accent colors missing")
    green = next(b for b in buttons if b.property("darkelfColor") == "#10B981")
    green.click()
    require(browser.accent_color.name() == "#10b981", "Accent button action did not reach browser")
    for page in dialog.pages:
        for card in page.findChildren(QFrame, "SettingsCard"):
            require("16,185,129" in card.styleSheet(), "Native Settings card accent not synchronized")
    for badge in privacy.findChildren(QFrame, "DarkelfNativeStatusBadge"):
        require("#10b981" in badge.styleSheet(), "Privacy badge accent not synchronized")
    for badge in quantum.findChildren(QFrame, "darkelfQuantumStaticBadge"):
        require("#10b981" in badge.styleSheet(), "Quantum monitoring accent not synchronized")
    frames = appearance.findChildren(QFrame, "DarkelfNativeThemeCard")
    actions = appearance.findChildren(QAction, "DarkelfNativeThemeAction")
    require(len(frames) == 6 and len(actions) == 6, "Homepage themes missing")
    require(all("#10b981" in frame.styleSheet() for frame in frames), "Theme hover accents not synchronized")
    nebula = next(action for action in actions if action.property("darkelfTheme") == "Nebula")
    QTest.mouseClick(nebula.parent(), Qt.MouseButton.LeftButton)
    require(browser.homepage_theme == "Nebula", "Native Theme card did not reach browser")
    require(browser.saved.get("homepage_theme") == "Nebula", "Theme persistence missing")
    require(browser.homepage_refreshes == 1, "Homepage should refresh exactly once")

    dialog.set_page(3)
    versions = [label.text() for label in about.findChildren(QLabel) if label.property("darkelfVersionChip")]
    require(versions == ["Version 8.0.0"], "About version not displayed")
    require(not about.logo.pixmap().isNull(), "About logo missing")
    resource_buttons = about.findChildren(QPushButton, "DarkelfSettingsResource")
    require(len(resource_buttons) == 4, "About links missing")
    github = next(button for button in resource_buttons if button.text() == "GitHub")
    github.click()
    require(browser.urls == ["https://github.com/Darkelf-Labs/Darkelf-Shadow-CE"], "About link navigation mismatch")
    require("#10b981" in github.styleSheet(), "About button accent not synchronized")
    print("PASS: Four native Settings layouts")
    print("PASS: Privacy and Quantum state updates")
    print("PASS: Accent synchronization, theme selection and persistence")
    print("PASS: About branding and link navigation")
finally:
    dialog.close()
    browser.close()
    app.processEvents()
