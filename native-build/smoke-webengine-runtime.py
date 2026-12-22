# Copyright Darkelf Shadow CE contributors.
# SPDX-License-Identifier: LGPL-3.0-only

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread

from PySide6.QtCore import QEventLoop, QTimer, QUrl
from PySide6.QtWidgets import QApplication
from PySide6.QtWebEngineCore import QWebEnginePage
from PySide6.QtWebEngineWidgets import QWebEngineView

from shadow.cli import create_browser_profile
from shadow.native_qt import _bridge


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        body = b"""<!DOCTYPE html>
        <html>
        <head><title>Darkelf Runtime Test</title></head>
        <body><h1 id="result">Darkelf 7.5.8</h1></body>
        </html>"""

        self.send_response(200)
        self.send_header("Content-Type", "text/html")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
Thread(target=server.serve_forever, daemon=True).start()

url = QUrl(f"http://127.0.0.1:{server.server_port}/")

app = QApplication([])
app.setQuitOnLastWindowClosed(False)

if not (_bridge()):
    raise AssertionError("Native bridge unavailable")

profile = create_browser_profile(app)

if not (profile.isOffTheRecord()):
    raise AssertionError()
if not (not profile.storageName()):
    raise AssertionError()

print("PASS: Strict unnamed off-the-record profile")


def wait_for(register, trigger, timeout=30000):
    loop = QEventLoop()
    timer = QTimer()
    timer.setSingleShot(True)
    result = []

    def completed(value):
        result.append(value)
        loop.quit()

    timer.timeout.connect(loop.quit)

    register(completed)
    timer.start(timeout)
    trigger()

    if not result:
        loop.exec()

    timer.stop()

    if not (result):
        raise AssertionError("WebEngine operation timed out")

    return result[0]


def load(page):
    callbacks = []

    def register(callback):
        callbacks.append(callback)
        page.loadFinished.connect(callback)

    try:
        return wait_for(register, lambda: page.load(url))
    finally:
        for callback in callbacks:
            page.loadFinished.disconnect(callback)


def js(page, source):
    callbacks = []

    return wait_for(callbacks.append, lambda: page.runJavaScript(source, callbacks[0]))


view = QWebEngineView()
page = QWebEnginePage(profile, view)
view.setPage(page)
view.resize(800, 600)
view.show()

if not (load(page)):
    raise AssertionError("Local webpage failed to load")

if not (page.title() == "Darkelf Runtime Test"):
    raise AssertionError()

print("PASS: Chromium navigation and page loading")

if not (js(page, "document.getElementById('result').textContent") == "Darkelf 7.5.8"):
    raise AssertionError()

if not (js(page, "21 * 2") == 42):
    raise AssertionError()

print("PASS: DOM rendering and JavaScript execution")

if not (js(page, "document.cookie='darkelf_test=1; path=/'; document.cookie") == "darkelf_test=1"):
    raise AssertionError()

print("PASS: Session cookie functionality")

second_profile = create_browser_profile(app)

if not (second_profile.isOffTheRecord()):
    raise AssertionError()

second_page = QWebEnginePage(second_profile)

if not (load(second_page)):
    raise AssertionError()
if not (js(second_page, "document.cookie") == ""):
    raise AssertionError()

print("PASS: Independent private profile cookie isolation")

view.close()

second_page.deleteLater()
view.deleteLater()

app.processEvents()

server.shutdown()
server.server_close()

print("PASS: Runtime test completed")
