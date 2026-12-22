# Copyright Darkelf Shadow CE contributors.
# SPDX-License-Identifier: LGPL-3.0-only

from PySide6.QtWidgets import QApplication
from PySide6.QtWebEngineCore import QWebEngineProfile
from shadow.native_qt import _bridge
from shadow.cli import _is_native_darkelf_app, create_browser_profile

app = QApplication([])
if not (not _is_native_darkelf_app()):
    raise AssertionError()
if not (_bridge()):
    raise AssertionError()

profile = create_browser_profile(app)

if not (profile.isOffTheRecord()):
    raise AssertionError()
if not (profile.httpCacheType() == QWebEngineProfile.MemoryHttpCache):
    raise AssertionError()
if not (profile.persistentCookiesPolicy() == QWebEngineProfile.NoPersistentCookies):
    raise AssertionError()

print("PASS: Installed bridge and browser profile configuration")
