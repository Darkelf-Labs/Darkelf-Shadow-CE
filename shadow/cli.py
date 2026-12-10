import sys
import platform
import plistlib
from pathlib import Path
from xml.parsers.expat import ExpatError

from shadow.utils import apply_chromium_flags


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


def main():
    apply_chromium_flags()
    from PySide6.QtWidgets import QApplication
    from PySide6.QtGui import QPalette, QColor
    from PySide6.QtCore import QUrl
    from PySide6.QtWebEngineCore import QWebEngineProfile, QWebEngineSettings, QWebEngineScript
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

    if _is_native_darkelf_app():
        # Native DMG app: named profile for custom-engine authentication.
        profile = QWebEngineProfile("Darkelf", app)
    else:
        # PyPI, source launches and other standard builds: off the record.
        profile = QWebEngineProfile(app)

    profile.setHttpCacheType(QWebEngineProfile.MemoryHttpCache)
    profile.setPersistentCookiesPolicy(QWebEngineProfile.NoPersistentCookies)

    # Force English for server-side content negotiation
    profile.setHttpAcceptLanguage("en-US,en;q=0.9")
    # -----------------------------
    # SETTINGS
    # -----------------------------
    settings = profile.settings()
    settings.setAttribute(QWebEngineSettings.LocalStorageEnabled, True)
    settings.setAttribute(QWebEngineSettings.PluginsEnabled, False)
    settings.setAttribute(QWebEngineSettings.HyperlinkAuditingEnabled, False)
    settings.setAttribute(QWebEngineSettings.JavascriptCanOpenWindows, False)
    settings.setAttribute(QWebEngineSettings.JavascriptCanAccessClipboard, False)
    settings.setAttribute(QWebEngineSettings.LocalContentCanAccessRemoteUrls, False)
    settings.setAttribute(QWebEngineSettings.LocalContentCanAccessFileUrls, False)
    settings.setAttribute(QWebEngineSettings.FullScreenSupportEnabled, True)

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

    for arg in sys.argv[1:]:
        if arg.startswith(("http://", "https://")):
            browser.open_url(QUrl(arg))
            break

    # -----------------------------
    # SHOW WINDOW
    # -----------------------------

    browser.show()
    browser.raise_()
    browser.activateWindow()

    browser.repaint()
    browser.update()

    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
