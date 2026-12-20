from PySide6.QtWidgets import QApplication
from PySide6.QtWebEngineCore import QWebEngineProfile
from shadow.native_qt import _bridge
from shadow.cli import _is_native_darkelf_app, create_browser_profile

app = QApplication([])
assert not _is_native_darkelf_app()
assert _bridge()

profile = create_browser_profile(app)

assert profile.isOffTheRecord()
assert profile.httpCacheType() == QWebEngineProfile.MemoryHttpCache
assert profile.persistentCookiesPolicy() == QWebEngineProfile.NoPersistentCookies

print("PASS: Installed bridge and browser profile configuration")
