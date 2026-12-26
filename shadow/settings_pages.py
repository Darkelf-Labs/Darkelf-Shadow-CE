# Copyright Darkelf Shadow CE contributors.
# SPDX-License-Identifier: LGPL-3.0-only

"""Settings runtime bindings; native Qt owns page construction and styling."""

from shadow import native_qt as native_settings
from PySide6.QtCore import QUrl
from PySide6.QtGui import QAction, QColor, QDesktopServices
from PySide6.QtWidgets import QLabel, QPushButton, QWidget
from PySide6.QtWebEngineCore import QWebEngineProfile, QWebEngineSettings


class _NativeSettingsPage(QWidget):
    def __init__(self, browser, kind):
        super().__init__()
        self.browser = browser
        native_settings.build_settings_page(self, kind, self._accent())

    def _accent(self):
        return QColor(getattr(self.browser, "accent_color", "#A855F7")).name()

    def _required_label(self, name):
        label = self.findChild(QLabel, name)
        if label is None:
            raise RuntimeError(f"Native Settings field not found: {name}")
        return label

    def _bind_labels(self, names):
        for name in names:
            setattr(self, name, self._required_label(name))

    def applyAccent(self):
        native_settings.set_settings_page_accent(self, self._accent())


class PrivacyPage(_NativeSettingsPage):
    def __init__(self, browser):
        super().__init__(browser, 0)
        self._bind_labels(
            (
                "javascript_badge",
                "fp_badge",
                "https_badge",
                "webrtc_badge",
                "cookies_badge",
                "cache_badge",
                "history_badge",
                "profile_badge",
                "bookmarks_badge",
                "quantum_badge",
                "tracker_badge",
                "referrer_badge",
                "miniai_badge",
                "rules_badge",
                "rule_count_badge",
                "profile_description",
            )
        )

    def _refresh_profile_status(self):
        profile = getattr(self.browser, "shared_profile", None)
        if profile is None:
            for badge in (self.profile_badge, self.cookies_badge, self.cache_badge, self.javascript_badge):
                badge.setText("Unavailable")
            return
        try:
            private = profile.isOffTheRecord()
            name = profile.storageName() or "Unnamed"
            self.profile_badge.setText("Off-the-record" if private else f"Named: {name}")
            self.profile_description.setText(
                "Website storage stays off the record."
                if private
                else "Session website storage; authentication files retained."
            )
            cookies = profile.persistentCookiesPolicy()
            self.cookies_badge.setText(
                "Session"
                if private or cookies == QWebEngineProfile.PersistentCookiesPolicy.NoPersistentCookies
                else "Persistent"
            )
            cache = profile.httpCacheType()
            self.cache_badge.setText(
                "Disabled"
                if cache == QWebEngineProfile.HttpCacheType.NoCache
                else "Memory"
                if private or cache == QWebEngineProfile.HttpCacheType.MemoryHttpCache
                else "Disk"
            )
            self.javascript_badge.setText(
                "Enabled"
                if profile.settings().testAttribute(QWebEngineSettings.WebAttribute.JavascriptEnabled)
                else "Disabled"
            )
            interceptor = getattr(profile, "_darkelf_interceptor", None)
            pq = getattr(interceptor, "pq", None)
            try:
                self.quantum_badge.setText(pq.status().title() if pq is not None else "Unavailable")
            except RuntimeError:
                self.quantum_badge.setText("Unavailable")
            view = self.browser.current_view() if hasattr(self.browser, "current_view") else None
            page = view.page() if view is not None else None
            policy = getattr(page, "_darkelf_privacy_policy", {})
            self.webrtc_badge.setText("Compatibility" if policy.get("webrtc_js") == "bypassed" else "Configured")
        except RuntimeError:
            for badge in (self.profile_badge, self.cookies_badge, self.cache_badge, self.javascript_badge):
                badge.setText("Unavailable")

    def refresh(self):

        self._refresh_profile_status()

        engine = getattr(self.browser, "easy", None)

        if engine is None:
            profile = getattr(
                self.browser,
                "shared_profile",
                None,
            )

            interceptor = getattr(
                profile,
                "_darkelf_interceptor",
                None,
            )

            engine = getattr(
                interceptor,
                "engine",
                None,
            )

        network = 0
        cosmetic = 0

        if engine:
            if hasattr(engine, "network_rules"):
                network = len(engine.network_rules)

            if hasattr(engine, "cosmetic"):
                cosmetic = sum(len(v) for v in engine.cosmetic.values())

        total = network + cosmetic

        self.rules_badge.setText("Loaded" if total else "Unavailable")

        self.rule_count_badge.setText(f"{total:,}")

        self.applyAccent()


class QuantumPage(_NativeSettingsPage):
    def __init__(self, browser):
        super().__init__(browser, 1)
        self._bind_labels(
            (
                "status_badge",
                "watchdog_badge",
                "integrity_badge",
                "session_badge",
                "generation_badge",
                "rekeys_badge",
                "requests_badge",
                "tabs_badge",
                "seed_age_badge",
            )
        )

    def refresh(self):
        profile = getattr(
            self.browser,
            "shared_profile",
            None,
        )

        interceptor = getattr(
            profile,
            "_darkelf_interceptor",
            None,
        )

        if interceptor is None or not hasattr(interceptor, "pq"):
            self._set_unavailable()
            self.applyAccent()
            return

        pq = interceptor.pq

        try:
            health = pq.watchdog()
            info = pq.status_info()

        except RuntimeError as e:
            if "destroyed" in str(e).lower():
                self._set_unavailable("Destroyed")
            else:
                print(f"[Settings] Quantum runtime error: {e}")
                self._set_unavailable("Error")

            self.applyAccent()
            return

        except Exception as e:
            print(f"[Settings] Quantum refresh failed: {e}")
            self._set_unavailable("Unavailable")
            self.applyAccent()
            return

        healthy = bool(health.get("healthy", False))

        self.status_badge.setText(str(info.get("status", "Unknown")).title())

        self.watchdog_badge.setText("Healthy" if healthy else "Warning")

        self.integrity_badge.setText(
            "Healthy" if healthy else ("Reinitialized" if "auto_reinitialized" in health.get("issues", []) else "Check failed")
        )

        self.session_badge.setText(str(info.get("status", "Unknown")).title())

        self.generation_badge.setText(str(info.get("generation", 0)))

        self.rekeys_badge.setText(str(info.get("rekeys", 0)))

        self.requests_badge.setText(f"{int(info.get('requests', 0)):,}")

        self.tabs_badge.setText(str(info.get("tabs", 0)))

        self.seed_age_badge.setText(f"{info.get('seed_age', 0)}s")

        self.applyAccent()

    def _set_unavailable(self, status="Unavailable"):
        self.status_badge.setText(status)
        self.watchdog_badge.setText("Unavailable")
        self.integrity_badge.setText("Unavailable")
        self.session_badge.setText("Ended")
        self.generation_badge.setText("--")
        self.rekeys_badge.setText("--")
        self.requests_badge.setText("--")
        self.tabs_badge.setText("--")
        self.seed_age_badge.setText("--")

        self.applyAccent()


class AboutPage(_NativeSettingsPage):
    def __init__(self, browser):
        super().__init__(browser, 2)
        self.logo = self._required_label("DarkelfSettingsLogo")
        versions = [label for label in self.findChildren(QLabel) if label.property("darkelfVersionChip")]
        if len(versions) != 1:
            raise RuntimeError("Native About version chip missing or duplicated")
        versions[0].setText("Version 8.0.0")

        for button in self.findChildren(QPushButton, "DarkelfSettingsResource"):
            url = QUrl(button.property("darkelfResourceUrl"))
            button.clicked.connect(lambda checked=False, url=url: self.open_url(url))

        self.applyAccent()

    def applyAccent(self):
        super().applyAccent()
        from .browser_icons import branded_pixmap

        self.logo.setPixmap(branded_pixmap("darkelf-mark-256.png", self._accent(), 88))

    def open_url(self, url: QUrl):

        try:
            # Open in a new Darkelf tab
            if hasattr(self.browser, "navigate_to"):
                self.browser.navigate_to(url.toString())
                return

            # Alternative browser implementations
            if hasattr(self.browser, "add_new_tab"):
                self.browser.add_new_tab(url)
                return

            # Fallback: open blank tab then load URL
            if hasattr(self.browser, "new_tab"):
                self.browser.new_tab()

                view = self.browser.current_view()
                if view:
                    view.load(url)

                return

        except Exception as e:
            print("open_url:", e)

        # Final fallback
        QDesktopServices.openUrl(url)

    def refresh(self):
        self.applyAccent()


class AppearancePage(_NativeSettingsPage):
    def __init__(self, browser):
        super().__init__(browser, 3)
        for button in self.findChildren(QPushButton, "DarkelfNativeAccentButton"):
            color = button.property("darkelfColor")
            button.clicked.connect(lambda checked=False, color=color: self.changeAccent(color))

        for action in self.findChildren(QAction, "DarkelfNativeThemeAction"):
            name = action.property("darkelfTheme")
            action.triggered.connect(lambda checked=False, name=name: self.selectTheme(name))

    def changeAccent(self, color):

        self.browser.set_accent_color(QColor(color))

        # The browser centrally refreshes the embedded settings widget.
        # A standalone dialog may not be registered as a floating panel.
        dlg = self.parentWidget()
        while dlg is not None:
            if hasattr(dlg, "applyAccent") and hasattr(dlg, "pages"):
                if dlg is not getattr(self.browser, "_shadow_settings_widget", None):
                    dlg.applyAccent()
                break
            dlg = dlg.parentWidget()

    def selectTheme(self, name):

        # Save selected homepage theme
        self.browser.homepage_theme = name

        # Persist if using QSettings
        if hasattr(self.browser, "settings"):
            try:
                self.browser.settings.setValue("homepage_theme", name)
            except Exception as e:
                print(f"Unable to save homepage theme: {e}")

        # Rebuild homepage immediately
        if hasattr(self.browser, "refresh_homepage"):
            self.browser.refresh_homepage()

    def refresh(self):
        pass
