# Copyright Darkelf Shadow CE contributors.
# SPDX-License-Identifier: LGPL-3.0-only

import os
import sys
import platform
import plistlib
from pathlib import Path
from xml.parsers.expat import ExpatError

from darkelf_native import startup_accept_language, startup_url, startup_web_settings
from darkelf_native import initialize_chromium_flags


def _is_native_darkelf_app():
    """Select native authentication storage only for the Darkelf app bundle.

    A standard PyPI or main.py launch must stay off the record, including on
    Apple Silicon. Bundle identification selects a distribution mode; it is
    not a code-signature or engine-patch verification.
    """
    if sys.platform != "darwin" or platform.machine().lower() != "arm64":
        return False

    candidates = [sys.executable]
    if sys.argv:
        candidates.append(sys.argv[0])

    for candidate in candidates:
        if not candidate:
            continue
        try:
            executable = Path(candidate).resolve()
            macos_dir = executable.parent
            contents_dir = macos_dir.parent
            bundle_dir = contents_dir.parent
            if (
                macos_dir.name != "MacOS"
                or contents_dir.name != "Contents"
                or bundle_dir.suffix.lower() != ".app"
                or not executable.is_file()
            ):
                continue
            with (contents_dir / "Info.plist").open("rb") as stream:
                info = plistlib.load(stream)
            if (
                isinstance(info, dict)
                and info.get("CFBundleIdentifier") == "com.darkelfbrowser.shadow"
                and info.get("CFBundleExecutable") == executable.name
            ):
                return True
        except (OSError, ValueError, plistlib.InvalidFileException, ExpatError):
            # Missing/unreadable bundle metadata defaults to ephemeral storage.
            continue

    return False


def create_browser_profile(app):
    from PySide6.QtWebEngineCore import QWebEngineProfile
    if _is_native_darkelf_app():
        # Native DMG app: named profile for custom-engine authentication.
        profile = QWebEngineProfile("Darkelf", app)
    else:
        # PyPI, source launches and other standard builds: off the record.
        profile = QWebEngineProfile(app)

    profile.setHttpCacheType(QWebEngineProfile.MemoryHttpCache)
    profile.setPersistentCookiesPolicy(QWebEngineProfile.NoPersistentCookies)
    return profile


def main():
    # Keep installed and source entry points consistent; preserve explicit overrides.
    os.environ.setdefault("DARKELF_COMPATIBILITY_PREVIEW", "1")
    os.environ.setdefault("DARKELF_ADVANCED_PRECEDENCE", "1")
    os.environ.setdefault("DARKELF_REMOVEPARAM", "1")
    os.environ.setdefault("DARKELF_REDIRECT", "1")
    os.environ.setdefault("DARKELF_PROCEDURAL", "1")
    os.environ.setdefault("DARKELF_DYNAMIC_PROCEDURAL", "0")
    os.environ.setdefault("DARKELF_EXPANDED_SCRIPTLETS", "0")
    initialize_chromium_flags()
    from PySide6.QtWidgets import QApplication
    from PySide6.QtGui import QPalette, QColor
    from PySide6.QtWebEngineCore import QWebEngineSettings, QWebEngineScript
    from shadow.filter_runtime import NativeFilterRuntime, EASYLIST_URLS
    from shadow.miniai import DarkelfMiniAISentinel
    from shadow.browser import DarkelfBrowser
    from shadow.interceptor import StealthInterceptor

    app = QApplication(sys.argv)

    # 🔥 CRITICAL: FORCE CONSISTENT STYLE ENGINE
    app.setStyle("Fusion")

    # 🔥 GLOBAL DARK THEME
    palette = QPalette()

    palette.setColor(QPalette.Window, QColor("#0d0f12"))
    palette.setColor(QPalette.Base, QColor("#0d0f12"))
    palette.setColor(QPalette.AlternateBase, QColor("#0d0f12"))

    palette.setColor(QPalette.Text, QColor("#A855F7"))
    palette.setColor(QPalette.ButtonText, QColor("#A855F7"))

    palette.setColor(QPalette.Button, QColor("#0d0f12"))

    palette.setColor(QPalette.Highlight, QColor("#A855F7"))
    palette.setColor(QPalette.HighlightedText, QColor("#000000"))

    app.setPalette(palette)

    # 🔥 OPTIONAL: Global stylesheet
    app.setStyleSheet("""
    QTabWidget::pane {
        border: none;
    }

    QTabBar::tab {
        background: #0d0f12;
        color: palette(highlight);
        padding: 6px 14px;
        border-radius: 8px;
        margin: 2px;
    }

    QTabBar::tab:selected {
        background: palette(highlight);
        color: #000000;
    }

    QToolBar {
        background: #0d0f12;
        border: none;
    }

    QToolButton {
        color: palette(highlight);
        padding: 6px;
    }

    QToolButton:hover {
        background: #003322;
    }
    """)

    engine = NativeFilterRuntime()
    engine.load_and_build(EASYLIST_URLS)
    ai = DarkelfMiniAISentinel()

    app.setQuitOnLastWindowClosed(True)

    # -----------------------------
    # DISTRIBUTION-AWARE PROFILE SETUP
    # -----------------------------

    profile = create_browser_profile(app)

    # Force English for server-side content negotiation
    profile.setHttpAcceptLanguage(startup_accept_language())
    # -----------------------------
    # SETTINGS
    # -----------------------------
    settings = profile.settings()
    for name, enabled in startup_web_settings():
        settings.setAttribute(getattr(QWebEngineSettings.WebAttribute, name), enabled)

    # -----------------------------
    # GLOBAL SCRIPT INJECTION
    # -----------------------------
    script = QWebEngineScript()

    script.setName("darkelf_global_patch")
    script.setInjectionPoint(QWebEngineScript.DocumentCreation)
    script.setWorldId(QWebEngineScript.MainWorld)
    script.setRunsOnSubFrames(True)

    #
    # Reserved for future browser-wide
    # privacy patches and JS hardening.
    #
    script.setSourceCode("")

    profile.scripts().insert(script)

    # -----------------------------
    # INTERCEPTOR
    # -----------------------------
    interceptor = StealthInterceptor(engine, ai)
    profile.setUrlRequestInterceptor(interceptor)

    profile._darkelf_interceptor = interceptor

    app._profile = profile
    app._interceptor = interceptor

    # -----------------------------
    # CREATE BROWSER
    # -----------------------------

    browser = DarkelfBrowser(profile, ai, engine)

    interceptor.browser = browser

    # Existing reference
    app._browser = browser

    # Reference used by BrowserApplication.event()
    app.browser_window = browser

    # Handle URLs passed on initial launch

    url = startup_url(sys.argv[1:])
    if url is not None:
        browser.addr.setText(url)
        browser.on_url_entered()

    # -----------------------------
    # SHOW WINDOW
    # -----------------------------

    browser.show()
    browser.raise_()
    browser.activateWindow()

    browser.repaint()
    browser.update()

    from shadow.app_menu import install_application_menu

    install_application_menu(browser)


    from PySide6.QtCore import QTimer

    def restore_startup_focus():
        if browser.isVisible() and not browser.isMinimized():
            browser.activateWindow()
            browser.addr.setFocus()
            browser.addr.selectAll()

    QTimer.singleShot(0, restore_startup_focus)

    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
