# Copyright Darkelf Shadow CE contributors.
# SPDX-License-Identifier: LGPL-3.0-only

from .native_qt import (
    build_inspector_shell,
    build_inspector_console,
    build_inspector_network,
    style_inspector_editor,
    style_inspector_pill,
    style_inspector_theme,
    build_inspector_dashboard,
    build_inspector_help,
    build_inspector_shortcuts,
    set_inspector_shortcut_accent,
)
# darkelf_console.py

import math
from darkelf_native import (
    NativeCommandHistory,
    shortcut_registry,
    NativeShortcutEngine,
    NativeInspectorHistory,
    NativeNetworkCounts,
    inspector_log_line,
    inspector_short_chain,
)
import json
import time
import traceback
from datetime import datetime

from PySide6.QtCore import Qt, Signal, QTimer, QEvent
from PySide6.QtGui import (
    QColor,
    QKeyEvent,
    QKeySequence,
    QTextCursor,
)
from PySide6.QtWidgets import (
    QWidget,
    QTabWidget,
    QPlainTextEdit,
    QLineEdit,
    QPushButton,
    QLabel,
    QFrame,
)


# ------------------------------------------------------------
# Darkelf Console Theme
# ------------------------------------------------------------

DARKELF_BG = "#05070b"
DARKELF_PANEL = "#0b0f14"
DARKELF_PANEL_2 = "#0f1720"
DARKELF_CARD = "#111827"
DARKELF_BORDER = "#243244"

DARKELF_TEXT = "#e8f0ff"
DARKELF_MUTED = "#8f9bad"
DARKELF_DIM = "#5d6b7a"

DARKELF_ACCENT = "#A855F7"
DARKELF_ACCENT_2 = "#7C3AED"
DARKELF_SUCCESS = "#42d97d"
DARKELF_WARN = "#f6c453"
DARKELF_DANGER = "#ff365e"
DARKELF_INFO = "#38bdf8"

FONT_UI = "Arial"
FONT_MONO = '"Menlo", "Monaco", monospace'


def now_stamp() -> str:
    return datetime.now().strftime("%H:%M:%S")


def safe_text(value) -> str:
    try:
        return str(value)
    except Exception:
        return "<unprintable>"


# ------------------------------------------------------------
# Small UI Helpers
# ------------------------------------------------------------


def _require_widget(parent, cls, name):
    widget = parent.findChild(cls, name)
    if widget is None:
        raise RuntimeError(f"Native Inspector widget missing: {name}")
    return widget


class PillLabel(QLabel):
    def __init__(self, text="", color=DARKELF_ACCENT, parent=None):
        super().__init__(text, parent)
        self.setColor(color)

    def setColor(self, color):
        self.color = QColor(color).name()
        style_inspector_pill(self, self.color)


# ------------------------------------------------------------
# Console Output
# ------------------------------------------------------------


class ConsoleWidget(QPlainTextEdit):
    """
    Main console log area.

    This is safer than QTextEdit for log output and better suited for
    high-volume diagnostic messages.
    """

    def __init__(self, parent=None):
        super().__init__(parent)

        self._history = NativeInspectorHistory()
        style_inspector_editor(self, 0, DARKELF_ACCENT_2, configure=True)

        self.banner()

    def banner(self):
        self.log("Darkelf Inspector initialized.", level="system")

    def log(self, text: str, level: str = "log"):
        text = safe_text(str(text))
        stamp = now_stamp()

        line = inspector_log_line(stamp, level, text)

        self.appendPlainText(line)

        if self._history.append(line):
            self.setPlainText("\n".join(self.history))

        cursor = self.textCursor()
        cursor.movePosition(QTextCursor.MoveOperation.End)
        self.setTextCursor(cursor)

        self.ensureCursorVisible()

    @property
    def history(self):
        return self._history.snapshot()

    def clear_console(self):
        self.clear()
        self._history.clear()
        self.log("Console cleared.", level="system")


# ------------------------------------------------------------
# Command Input
# ------------------------------------------------------------


class InputLine(QLineEdit):
    """
    Command input with history navigation.

    Up/Down arrows cycle command history.
    Enter executes through the parent connection.
    """

    history_requested = Signal(int)

    def __init__(self, parent=None):
        super().__init__(parent)

        self._commands = NativeCommandHistory()

        style_inspector_editor(self, 1, DARKELF_ACCENT, configure=True)

    def remember(self, command: str):
        self._commands.remember(command.strip())

    def keyPressEvent(self, event: QKeyEvent):
        if event.key() in (Qt.Key.Key_Up, Qt.Key.Key_Down):
            command = self._commands.navigate(event.key() == Qt.Key.Key_Up)
            if command is not None:
                self.setText(command)
                self.setCursorPosition(len(self.text()))
            return

        super().keyPressEvent(event)


# ------------------------------------------------------------
# Main Darkelf Inspector
# ------------------------------------------------------------


class ShortcutTestField(QLineEdit):
    tested = Signal(str, str)

    def __init__(self, parent=None):
        super().__init__(parent)

        self._engine = NativeShortcutEngine()

        style_inspector_editor(self, 2, DARKELF_ACCENT, configure=True)

    def event(self, event):
        if event.type() == QEvent.Type.ShortcutOverride:
            event.accept()
            return True

        return super().event(event)

    def keyPressEvent(self, event):
        key = int(event.key())
        modifiers = event.modifiers().value

        if key in (
            int(Qt.Key.Key_Control),
            int(Qt.Key.Key_Meta),
            int(Qt.Key.Key_Shift),
            int(Qt.Key.Key_Alt),
        ):
            event.accept()
            return

        action = self._engine.match_key(key, modifiers, event.text(), False)

        sequence = QKeySequence(key | modifiers)
        display = sequence.toString(QKeySequence.SequenceFormat.NativeText)

        if not display:
            display = f"Key {key}"

        self.setText(display)
        self.tested.emit(display, action or "")
        event.accept()

    def keyReleaseEvent(self, event):
        event.accept()


class DarkelfInspector(QWidget):
    """
    Darkelf Inspector shell.

    This class owns the main UI:
    - Header
    - Tool tabs
    - Console input/output
    - Status strip

    Browser integration hooks will be added in later parts.
    """

    def __init__(
        self,
        browser=None,
        webview=None,
        mini_ai=None,
        quantum=None,
        accent_color=DARKELF_ACCENT,
        parent=None,
    ):
        super().__init__(parent)

        self.browser = browser
        self.webview = webview
        self.mini_ai = mini_ai
        self.quantum = quantum
        self.accent_color = QColor(getattr(browser, "accent_color", accent_color) or DARKELF_ACCENT).name()

        self.setWindowTitle("Darkelf Inspector")
        self.resize(1180, 720)
        self.setMinimumSize(920, 560)

        self.locals = {
            "pi": math.pi,
            "e": math.e,
            "sqrt": math.sqrt,
            "json": json,
            "time": time,
            "__builtins__": {
                "abs": abs,
                "min": min,
                "max": max,
                "round": round,
                "len": len,
                "sum": sum,
            },
        }

        self._network_counts = NativeNetworkCounts()

        self.init_ui()
        self.applyAccent(self.accent_color)
        self.seed_console()

        self.refresh_timer = QTimer(self)
        self.refresh_timer.timeout.connect(self._refresh_runtime)
        self.refresh_timer.start(1000)

    def _refresh_runtime(self):
        """
        Silent periodic refresh.

        Stops refreshing Quantum after its runtime has been destroyed,
        while allowing MiniAI and the rest of the Inspector to remain usable.
        """

        if not self.isVisible():
            return

        try:
            self.refresh_quantum()
        except RuntimeError as e:
            if "destroyed" in str(e).lower():
                self.quantum_pill.setText("QUANTUM: DESTROYED")
                self.quantum_pill.setColor(DARKELF_WARN)

                self.q_status.setText("DESTROYED")
                self.q_generation.setText("--")
                self.q_requests.setText("--")
                self.q_observed.setText("--")
                self.q_rekeys.setText("--")
                self.q_seed_age.setText("--")
                self.q_runtime.setText("STOPPED")
                self.q_health.setText("UNAVAILABLE")
                self.q_chain_short.setText("--")
                self.quantum_chain.setPlainText("Quantum runtime destroyed.")

            else:
                self.console.log(
                    f"Quantum refresh failed: {e}",
                    "error",
                )

        except Exception as e:
            self.console.log(
                f"Quantum refresh failed: {e}",
                "error",
            )

        try:
            self.refresh_miniai()
        except Exception as e:
            self.console.log(
                f"MiniAI refresh failed: {e}",
                "error",
            )

        self.status_label.setText("Status: Monitoring")

    # --------------------------------------------------------
    # UI
    # --------------------------------------------------------

    def init_ui(self):
        self.status_pill = PillLabel("READY", self.accent_color, self)
        self.quantum_pill = PillLabel("QUANTUM: STANDBY", DARKELF_INFO, self)
        self.miniai_pill = PillLabel("MINIAI: MONITORING", DARKELF_SUCCESS, self)
        self.status_label = QLabel("Status: Idle", self)
        self.renderer_label = QLabel("Renderer: Attached" if self.webview else "Renderer: Detached", self)
        build_inspector_shell(
            self,
            self.status_pill,
            self.quantum_pill,
            self.miniai_pill,
            self.status_label,
            self.renderer_label,
        )
        self.tabs = _require_widget(self, QTabWidget, "DevToolsTabs")
        self.title_label = _require_widget(self, QLabel, "DevToolsTitle")
        self.subtitle_label = _require_widget(self, QLabel, "DevToolsSubtitle")
        self.status_strip = _require_widget(self, QFrame, "StatusStrip")
        for name in ("console", "network", "quantum", "miniai", "shortcuts", "help"):
            tab_name = "MiniAI" if name == "miniai" else name.capitalize()
            tab = _require_widget(self, QWidget, f"DarkelfInspector{tab_name}Tab")
            setattr(self, f"{name}_tab", tab)

        self._build_console_tab()
        self._build_placeholder_tabs()

    def _build_console_tab(self):
        tab = self.console_tab
        self.console = ConsoleWidget(tab)
        self.input_line = InputLine(tab)
        build_inspector_console(tab, self.console, self.input_line)
        self.run_button = _require_widget(tab, QPushButton, "AccentButton")
        self.clear_button = _require_widget(tab, QPushButton, "DarkelfInspectorConsoleClear")
        self.run_button.clicked.connect(self.execute_command)
        self.clear_button.clicked.connect(self.console.clear_console)
        self.input_line.returnPressed.connect(self.execute_command)

    def _build_placeholder_tabs(self):
        self._build_network_tab()
        self._build_quantum_tab()
        self._build_miniai_tab()
        self._build_shortcuts_tab()
        self._build_help_tab()

    def _clear_network_log(self):
        self.network_log.clear()

        self._network_counts.clear()

        self.net_total.setText("Requests: 0")
        self.net_blocked.setText("Blocked: 0")
        self.net_active.setText("Events: 0")

    # --------------------------------------------------------
    # Network
    # --------------------------------------------------------

    def _build_network_tab(self):
        tab = self.network_tab
        build_inspector_network(tab)
        self.net_total = _require_widget(tab, QLabel, "DarkelfInspectorNetTotal")
        self.net_blocked = _require_widget(tab, QLabel, "DarkelfInspectorNetBlocked")
        self.net_active = _require_widget(tab, QLabel, "DarkelfInspectorNetActive")
        self.net_clear = _require_widget(tab, QPushButton, "DarkelfInspectorNetClear")
        self.network_log = _require_widget(tab, QPlainTextEdit, "DarkelfInspectorNetworkLog")
        self.net_clear.clicked.connect(self._clear_network_log)

    # --------------------------------------------------------
    # Quantum
    # --------------------------------------------------------

    def _build_quantum_tab(self):
        self._bind_dashboard(
            self.quantum_tab,
            0,
            (
                "q_status",
                "q_generation",
                "q_requests",
                "q_observed",
                "q_rekeys",
                "q_seed_age",
                "q_runtime",
                "q_health",
                "q_chain_short",
            ),
        )
        self.quantum_chain = self.quantum_tab.findChild(QPlainTextEdit, "quantum_chain")
        if self.quantum_chain is None:
            raise RuntimeError("Native Quantum chain view missing")

    def _bind_dashboard(self, tab, kind, names):
        build_inspector_dashboard(tab, kind)
        for name in names:
            widget = tab.findChild(QLabel, name)
            if widget is None:
                raise RuntimeError(f"Native Inspector field missing: {name}")
            setattr(self, name, widget)

    def _build_miniai_tab(self):
        self._bind_dashboard(
            self.miniai_tab,
            1,
            (
                "ai_state",
                "ai_threat",
                "ai_trackers",
                "ai_intrusions",
                "ai_fingerprint",
                "ai_malware",
                "ai_exploits",
                "ai_domains",
                "ai_lockdown",
                "ai_panic",
                "ai_uptime",
            ),
        )

    def _build_shortcuts_tab(self):
        tab = self.shortcuts_tab
        self.shortcut_test_field = ShortcutTestField(tab)
        self.shortcut_test_status = PillLabel("READY", self.accent_color, tab)
        self.shortcut_clear_button = QPushButton("Clear", tab)
        self.shortcut_test_action = QLabel("Matched action: Waiting for input", tab)

        build_inspector_shortcuts(
            tab,
            self.shortcut_test_field,
            self.shortcut_test_status,
            self.shortcut_clear_button,
            self.shortcut_test_action,
            shortcut_registry(),
        )
        self.shortcut_clear_button.clicked.connect(self._clear_shortcut_test)
        self.shortcut_test_field.tested.connect(self._update_shortcut_test)

    def _update_shortcut_test(self, combination, action):
        if action:
            self.shortcut_test_action.setText(f"Matched action: {action}")
            self.shortcut_test_status.setText("RECOGNIZED")
            self.shortcut_test_status.setColor(DARKELF_SUCCESS)
        else:
            self.shortcut_test_action.setText("No browser shortcut matched")
            self.shortcut_test_status.setText("NOT MATCHED")
            self.shortcut_test_status.setColor(DARKELF_WARN)

    def _clear_shortcut_test(self):
        self.shortcut_test_field.clear()
        self.shortcut_test_action.setText("Matched action: Waiting for input")
        self.shortcut_test_status.setText("READY")
        self.shortcut_test_status.setColor(self.accent_color)

    def _build_help_tab(self):
        build_inspector_help(self.help_tab)

    # --------------------------------------------------------
    # Command Engine
    # --------------------------------------------------------

    def seed_console(self):
        self.console.log("Darkelf Console online.", "system")

    def execute_command(self):
        cmd = self.input_line.text().strip()

        if not cmd:
            return

        self.input_line.remember(cmd)
        self.input_line.clear()

        self.console.log(cmd, "cmd")
        self.status_label.setText("Status: Running command")

        lower = cmd.lower()

        try:
            if lower in ("help", "?"):
                self.show_help()

            elif lower == "clear":
                self.console.clear_console()

            elif lower == "history":
                self.show_history()

            elif lower == "info":
                self.show_runtime_info()

            else:
                # Default behavior: treat unknown input as JavaScript first
                self.run_javascript(cmd)

        except Exception as e:
            self.console.log(f"{e}", "error")
            self.console.log(traceback.format_exc(), "error")

        self.status_label.setText("Status: Idle")

    def show_help(self):
        self.tabs.setCurrentWidget(self.help_tab)

    def show_history(self):
        if not self.console.history:
            self.console.log("No history yet.", "info")
            return

        for index, line in enumerate(self.console.history[-50:], 1):
            self.console.log(f"{index}: {line}", "log")

    def show_runtime_info(self):
        self.console.log("Runtime information:", "system")
        self.console.log(f"Browser attached: {bool(self.browser)}", "info")
        self.console.log(f"WebView attached: {bool(self.webview)}", "info")
        self.console.log(f"MiniAI attached: {bool(self.mini_ai)}", "info")
        self.console.log(f"Quantum attached: {bool(self.quantum)}", "info")

        if self.webview:
            try:
                url = self.webview.url().toString()
                self.console.log(f"Current URL: {url}", "info")
            except Exception as e:
                self.console.log(f"Unable to read page URL: {e}", "warn")

    def run_javascript(self, code: str):
        code = code.strip()

        if not code:
            return

        view = self._active_webview()

        if view is None:
            self.console.log("No active browser tab available.", "warn")
            return

        page = view.page()

        if page is None:
            self.console.log("Active browser tab has no page.", "error")
            return

        self.console.log(code, "cmd")

        def _finished(result):
            try:
                if result is None:
                    self.console.log("undefined", "js")
                elif isinstance(result, (dict, list)):
                    self.console.log(
                        json.dumps(result, indent=2, ensure_ascii=False),
                        "js",
                    )
                else:
                    self.console.log(str(result), "js")
            except Exception:
                self.console.log(safe_text(result), "js")

        try:
            page.runJavaScript(code, _finished)
        except Exception as e:
            self.console.log(
                f"JavaScript execution failed: {e}",
                "error",
            )

    def _active_webview(self):
        if self.webview:
            return self.webview

        if self.browser and hasattr(self.browser, "current_view"):
            try:
                return self.browser.current_view()
            except Exception:
                return None

        return None

    # --------------------------------------------------------
    # Darkelf Runtime Integration
    # --------------------------------------------------------

    def refresh_quantum(self):
        """
        Refresh the Darkelf Quantum dashboard safely.
        """

        pq = self._resolve_quantum()

        if pq is None:
            self._set_quantum_unavailable("UNAVAILABLE")
            return

        try:
            if hasattr(pq, "status_info"):
                stats = pq.status_info()
            elif hasattr(pq, "status"):
                stats = {"status": pq.status()}
            else:
                self._set_quantum_unavailable("UNAVAILABLE")
                return

            status = str(stats.get("status", "UNKNOWN")).upper()
            chain = stats.get("chain") or getattr(pq, "chain", "")

            self.q_status.setText(status)
            self.q_generation.setText(str(stats.get("generation", 0)))
            self.q_requests.setText(str(stats.get("requests", 0)))
            self.q_observed.setText(str(stats.get("observed", 0)))
            self.q_rekeys.setText(str(stats.get("rekeys", 0)))
            self.q_seed_age.setText(str(stats.get("seed_age", 0)))

            runtime = "HEALTHY" if status == "ACTIVE" else "STANDBY"

            self.q_runtime.setText(runtime)
            self.q_health.setText(runtime)
            self.q_chain_short.setText(inspector_short_chain(safe_text(chain)))
            self.quantum_chain.setPlainText(chain if chain else "Unavailable")

            if status == "ACTIVE":
                self.quantum_pill.setText("QUANTUM: ACTIVE")
                self.quantum_pill.setColor(DARKELF_SUCCESS)
            else:
                self.quantum_pill.setText(f"QUANTUM: {status}")
                self.quantum_pill.setColor(DARKELF_INFO)

        except RuntimeError as e:
            if "destroyed" in str(e).lower():
                self._set_quantum_unavailable("DESTROYED")
                return
            raise

    def _set_quantum_unavailable(self, state="UNAVAILABLE"):
        self.quantum_pill.setText(f"QUANTUM: {state}")
        self.quantum_pill.setColor(DARKELF_WARN)

        self.q_status.setText(state)
        self.q_generation.setText("--")
        self.q_requests.setText("--")
        self.q_observed.setText("--")
        self.q_rekeys.setText("--")
        self.q_seed_age.setText("--")
        self.q_runtime.setText("STOPPED")
        self.q_health.setText("UNAVAILABLE")
        self.q_chain_short.setText("--")
        self.quantum_chain.setPlainText("Quantum runtime is unavailable.")

    def refresh_miniai(self):

        ai = self._resolve_miniai()

        if not ai:
            self.miniai_pill.setText("MINIAI: UNAVAILABLE")
            self.miniai_pill.setColor(DARKELF_WARN)
            return

        try:
            stats = ai.get_statistics()
            panic = bool(getattr(ai, "panic_mode_active", False))
            lockdown = bool(getattr(ai, "lockdown_active", False))

            if panic:
                state = "PANIC"
                color = DARKELF_DANGER
            elif lockdown:
                state = "LOCKDOWN"
                color = DARKELF_DANGER
            else:
                state = "MONITORING"
                color = DARKELF_SUCCESS

            self.miniai_pill.setText(f"MINIAI: {state}")
            self.miniai_pill.setColor(color)

            # Update dashboard labels

            stats = ai.get_statistics()

            self.ai_state.setText(state)

            self.ai_threat.setText(str(stats["threat_score"]))

            self.ai_trackers.setText(str(stats["threats"]["trackers"]))

            self.ai_intrusions.setText(str(stats["threats"]["intrusions"]))

            self.ai_fingerprint.setText(str(stats["threats"]["fingerprinting"]))

            self.ai_malware.setText(str(stats["threats"]["malware"]))

            self.ai_exploits.setText(str(stats["threats"]["exploits"]))

            self.ai_domains.setText(str(stats["unique_domains"]))

            remaining = ai.security_countdown()
            minutes, seconds = divmod(remaining, 60)
            countdown = f"ACTIVE · {minutes:02d}:{seconds:02d}"
            self.ai_lockdown.setText(("ACTIVE · PANIC" if panic else countdown) if lockdown else "STANDBY")
            self.ai_panic.setText(countdown if panic else "STANDBY")

            self.ai_uptime.setText(f"{int(stats['uptime_seconds'])} s")

            # Log one summary line

            self.status_label.setText("Status: MiniAI refreshed")

        except Exception as e:
            self.console.log(f"MiniAI refresh failed: {e}", "error")

    def log_network_event(self, message):
        if not message:
            return

        self.network_log.appendPlainText(message)

        count = self._network_counts.request()

        self.net_total.setText(f"Requests: {count}")
        self.net_active.setText(f"Events: {count}")

    def log_security_event(self, message, level="security"):
        self.console.log(message, level)

    def log_blocked_event(self, url="", reason="Blocked by Darkelf"):
        count = self._network_counts.block()

        self.net_blocked.setText(f"Blocked: {count}")

        self.log_network_event(f"{reason}: {url}")

    def update_status(self, message="Idle"):
        self.status_label.setText(f"Status: {message}")
        self.status_pill.setText(message.upper()[:18])

    # --------------------------------------------------------
    # Runtime Resolution Helpers
    # --------------------------------------------------------

    def _resolve_quantum(self):
        if self.quantum:
            return self.quantum

        if self.browser:
            try:
                profile = getattr(self.browser, "shared_profile", None)
                interceptor = getattr(profile, "_darkelf_interceptor", None)

                if interceptor and hasattr(interceptor, "pq"):
                    return interceptor.pq
            except Exception as e:
                self.console.log(
                    f"Unable to resolve Quantum interceptor: {e}",
                    "warn",
                )

            try:
                easy = getattr(self.browser, "easy", None)
                if easy and hasattr(easy, "pq"):
                    return easy.pq
            except Exception as e:
                self.console.log(
                    f"Unable to resolve EasyList Quantum runtime: {e}",
                    "warn",
                )

        return None

    def _resolve_miniai(self):
        if self.mini_ai:
            return self.mini_ai

        if self.browser:
            try:
                ai = getattr(self.browser, "mini_ai", None)
                if ai:
                    return ai
            except Exception as e:
                self.console.log(
                    f"Unable to resolve MiniAI runtime: {e}",
                    "warn",
                )

        return None

    # --------------------------------------------------------
    # Theme / Styling
    # --------------------------------------------------------

    def applyAccent(self, color):
        self.accent_color = QColor(color).name()
        self.init_theme()
        self.status_pill.setColor(self.accent_color)

        style_inspector_editor(self.console, 0, self.accent_color)
        style_inspector_editor(self.input_line, 1, self.accent_color)
        if hasattr(self, "shortcut_test_field"):
            style_inspector_editor(self.shortcut_test_field, 2, self.accent_color)

        if hasattr(self, "shortcut_test_status"):
            if self.shortcut_test_status.text() == "READY":
                self.shortcut_test_status.setColor(self.accent_color)

        if hasattr(self, "shortcut_clear_button"):
            set_inspector_shortcut_accent(self.shortcuts_tab, self.shortcut_clear_button, self.accent_color)

    def init_theme(self):
        style_inspector_theme(self, self.accent_color, getattr(self, "_floating_surface", False))
