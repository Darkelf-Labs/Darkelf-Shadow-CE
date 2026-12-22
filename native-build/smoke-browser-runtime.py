# Copyright Darkelf Shadow CE contributors.
# SPDX-License-Identifier: LGPL-3.0-only

import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread

from shadow.cli import main, initialize_chromium_flags

initialize_chromium_flags()

from PySide6.QtCore import QTimer  # noqa: E402
from PySide6.QtWidgets import QApplication, QTabWidget  # noqa: E402
from PySide6.QtWebEngineCore import QWebEngineProfile  # noqa: E402
from PySide6.QtWebEngineWidgets import QWebEngineView  # noqa: E402


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        body = b"""<!DOCTYPE html>
        <html>
        <head><title>Darkelf Full Runtime</title></head>
        <body><h1 id="result">Darkelf 7.5.8</h1></body>
        </html>"""

        self.send_response(200)
        self.send_header("Content-Type", "text/html")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
Thread(target=server.serve_forever, daemon=True).start()

url = f"http://127.0.0.1:{server.server_port}/"

original_exec = QApplication.exec

state = {
    "passed": False,
    "error": None,
    "checking": False,
}


def tested_exec(*args):
    app = QApplication.instance()

    def fail(message):
        if state["error"] is not None:
            return
        timer.stop()
        state["checking"] = True
        state["error"] = message
        print("FAIL:", message, flush=True)
        app.exit(1)

    def inspect():
        if state["checking"]:
            return

        try:
            browser = app._browser
            profile = app._profile

            if not (browser.isVisible()):
                raise AssertionError()
            if not (profile.isOffTheRecord()):
                raise AssertionError()
            if not (not profile.storageName()):
                raise AssertionError()

            if not (profile.httpCacheType() == QWebEngineProfile.MemoryHttpCache):
                raise AssertionError()

            if not (profile.persistentCookiesPolicy() == QWebEngineProfile.NoPersistentCookies):
                raise AssertionError()

            if not (app._interceptor is not None):
                raise AssertionError()

            views = browser.findChildren(QWebEngineView)

            if not (views):
                raise AssertionError("No browser WebEngine view found")

            matching = [
                view
                for view in views
                if (
                    view.url().scheme() == "http"
                    and view.url().host() == "127.0.0.1"
                    and view.url().port() == server.server_port
                    and view.url().path() == "/"
                )
                and view.title() == "Darkelf Full Runtime"
            ]

            if not matching:
                observed = [(view.url().toString(), view.title()) for view in views]

                if state.get("observed") != observed:
                    state["observed"] = observed
                    print("Observed browser pages:", observed, flush=True)

                return

            state["checking"] = True

            print("PASS: Actual Darkelf browser window")
            print("PASS: Production private profile")
            print("PASS: Production request interceptor")
            print("PASS: Browser navigation")

            tabs = browser.findChildren(QTabWidget)

            print("Tab widgets detected:", len(tabs))

            def verify_js(value):
                try:
                    if not (value == "Darkelf 7.5.8"):
                        raise AssertionError()

                    print("PASS: Actual browser DOM and JavaScript")

                    state["passed"] = True
                    timer.stop()

                    browser.close()

                    QTimer.singleShot(500, app.quit)

                except Exception as exc:
                    fail(str(exc))

            matching[0].page().runJavaScript(
                "document.getElementById('result').textContent",
                verify_js,
            )

        except Exception as exc:
            fail(repr(exc))

    timer = QTimer()
    timer.timeout.connect(inspect)
    timer.start(250)

    QTimer.singleShot(
        60000,
        lambda: fail("Browser runtime test timed out") if not state["passed"] else None,
    )

    app.aboutToQuit.connect(timer.stop)

    try:
        return original_exec()
    finally:
        timer.stop()


QApplication.exec = staticmethod(tested_exec)

sys.argv = [sys.argv[0], url]

try:
    result = main()

    if not (result == 0):
        raise AssertionError(f"Browser exit code: {result}")
    if not (state["passed"]):
        raise AssertionError(state["error"])

    print("PASS: Complete application startup and shutdown")

finally:
    QApplication.exec = original_exec
    server.shutdown()
    server.server_close()
