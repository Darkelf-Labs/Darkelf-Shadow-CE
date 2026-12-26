# Copyright Darkelf Shadow CE contributors.
# SPDX-License-Identifier: LGPL-3.0-only

from .native_qt import apply_native_sheet as _native_sheet
# darkelf_console.py

import math
import sys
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
    QFont,
    QKeyEvent,
    QKeySequence,
    QTextCursor,
)
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QSplitter,
    QScrollArea,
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


class PillLabel(QLabel):
    def __init__(self, text="", color=DARKELF_ACCENT, parent=None):
        super().__init__(text, parent)
        self.setFixedHeight(24)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setColor(color)

    def setColor(self, color):
        self.color = QColor(color).name()
        color = self.color
        rgb = QColor(color)
        _native_sheet(self, 19, format(color), format(rgb.red()), format(rgb.green()), format(rgb.blue()), format(color), format(FONT_UI))  # noqa: E501


class SectionTitle(QLabel):
    def __init__(self, title: str, subtitle: str = "", parent=None):
        super().__init__(parent)
        if subtitle:
            self.setText(f"{title}\n{subtitle}")
        else:
            self.setText(title)

        _native_sheet(self, 20, format(DARKELF_TEXT), format(FONT_UI))


class DarkelfCard(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("DarkelfCard")
        self.setFrameShape(QFrame.Shape.NoFrame)
        _native_sheet(self, 21, format(DARKELF_PANEL), format(DARKELF_BORDER))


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
        self.setReadOnly(True)
        self.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)
        self.setMaximumBlockCount(5000)

        self.setFont(QFont("Menlo", 11))
        _native_sheet(self, 22, format(DARKELF_BG), format(DARKELF_TEXT), format(DARKELF_BORDER), format(DARKELF_ACCENT_2), format(FONT_MONO))  # noqa: E501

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

        self.setFont(QFont("Menlo", 11))
        self.setPlaceholderText("Enter a Darkelf command...")
        self.setMinimumHeight(34)

        _native_sheet(self, 23, format(DARKELF_PANEL_2), format(DARKELF_TEXT), format(DARKELF_BORDER), format(FONT_MONO), format(DARKELF_ACCENT))  # noqa: E501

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

        self.setReadOnly(True)
        self.setMinimumHeight(44)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setPlaceholderText("Click here and press a shortcut")

        _native_sheet(
            self, 23,
            format(DARKELF_PANEL_2),
            format(DARKELF_TEXT),
            format(DARKELF_BORDER),
            format(FONT_UI),
            format(DARKELF_ACCENT)
        )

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

        action = self._engine.match_key(
            key,
            modifiers,
            event.text(),
            False
        )

        sequence = QKeySequence(key | modifiers)
        display = sequence.toString(
            QKeySequence.SequenceFormat.NativeText
        )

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
                self.quantum_pill.setStyleSheet(self._pill_style(DARKELF_WARN))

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
        root = QVBoxLayout(self)
        root.setContentsMargins(10, 10, 10, 10)
        root.setSpacing(8)

        # -------------------------
        # Header
        # -------------------------
        header = QFrame()
        header.setObjectName("DevToolsHeader")
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(14, 10, 14, 10)
        header_layout.setSpacing(10)

        title_box = QVBoxLayout()
        title_box.setSpacing(0)

        self.title_label = QLabel("Darkelf Inspector")
        self.title_label.setObjectName("DevToolsTitle")

        self.subtitle_label = QLabel("Console • Quantum • MiniAI")
        self.subtitle_label.setObjectName("DevToolsSubtitle")

        title_box.addWidget(self.title_label)
        title_box.addWidget(self.subtitle_label)

        header_layout.addLayout(title_box)
        header_layout.addStretch(1)

        self.status_pill = PillLabel("READY", self.accent_color)
        self.quantum_pill = PillLabel("QUANTUM: STANDBY", DARKELF_INFO)
        self.miniai_pill = PillLabel("MINIAI: MONITORING", DARKELF_SUCCESS)

        header_layout.addWidget(self.status_pill)
        header_layout.addWidget(self.quantum_pill)
        header_layout.addWidget(self.miniai_pill)

        root.addWidget(header)

        # -------------------------
        # Main Tabs
        # -------------------------

        self.tabs = QTabWidget()
        self.tabs.setObjectName("DevToolsTabs")

        root.addWidget(self.tabs, 1)

        self.console_tab = QWidget()
        self.network_tab = QWidget()
        self.quantum_tab = QWidget()
        self.miniai_tab = QWidget()
        self.shortcuts_tab = QWidget()
        self.help_tab = QWidget()

        self.tabs.addTab(self.console_tab, "Console")
        # Network tab removed from the Inspector UI. The hidden network widget
        # remains initialized so existing logging hooks/counters stay compatible.
        self.tabs.addTab(self.quantum_tab, "Quantum")
        self.tabs.addTab(self.miniai_tab, "MiniAI")
        self.tabs.addTab(self.shortcuts_tab, "Shortcuts")
        self.tabs.addTab(self.help_tab, "Help")

        self._build_console_tab()
        self._build_placeholder_tabs()

        for editor in self.findChildren(QPlainTextEdit):
            editor.setContextMenuPolicy(Qt.NoContextMenu)
        # -------------------------
        # Status Strip
        # -------------------------
        self.status_strip = QFrame()
        self.status_strip.setObjectName("StatusStrip")
        status_layout = QHBoxLayout(self.status_strip)
        status_layout.setContentsMargins(10, 4, 10, 4)
        status_layout.setSpacing(16)

        self.status_label = QLabel("Status: Idle")
        self.status_label.setObjectName("StatusText")

        self.renderer_label = QLabel("Renderer: Attached" if self.webview else "Renderer: Detached")

        for label in (
            self.status_label,
            self.renderer_label,
        ):
            label.setObjectName("StatusText")
            status_layout.addWidget(label)

        status_layout.addStretch(1)

        root.addWidget(self.status_strip)

    def _build_console_tab(self):
        layout = QVBoxLayout(self.console_tab)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(8)

        splitter = QSplitter(Qt.Orientation.Vertical)
        splitter.setObjectName("ConsoleSplitter")

        self.console = ConsoleWidget()
        self.console.setContextMenuPolicy(Qt.NoContextMenu)
        splitter.addWidget(self.console)

        input_card = DarkelfCard()
        input_layout = QHBoxLayout(input_card)
        input_layout.setContentsMargins(10, 10, 10, 10)
        input_layout.setSpacing(8)

        self.input_line = InputLine()

        self.run_button = QPushButton("Run")
        self.clear_button = QPushButton("Clear")

        for btn in (
            self.run_button,
            self.clear_button,
        ):
            btn.setMinimumHeight(34)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)

        self.run_button.setObjectName("AccentButton")
        input_layout.addWidget(self.input_line, 1)
        input_layout.addWidget(self.run_button)
        input_layout.addWidget(self.clear_button)

        splitter.addWidget(input_card)
        splitter.setStretchFactor(0, 8)
        splitter.setStretchFactor(1, 1)

        layout.addWidget(splitter)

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
        layout = QVBoxLayout(self.network_tab)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(10)

        layout.addWidget(SectionTitle("Network Monitor", "Live Security / Network Events"))

        toolbar = QHBoxLayout()

        self.net_total = QLabel("Requests: 0")
        self.net_blocked = QLabel("Blocked: 0")
        self.net_active = QLabel("Events: 0")

        toolbar.addWidget(self.net_total)
        toolbar.addSpacing(20)
        toolbar.addWidget(self.net_blocked)
        toolbar.addSpacing(20)
        toolbar.addWidget(self.net_active)
        toolbar.addStretch()

        self.net_clear = QPushButton("Clear")
        toolbar.addWidget(self.net_clear)

        layout.addLayout(toolbar)

        self.network_log = QPlainTextEdit()
        self.network_log.setReadOnly(True)
        self.network_log.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)

        layout.addWidget(self.network_log, 1)

        self.net_clear.clicked.connect(self._clear_network_log)

    # --------------------------------------------------------
    # Quantum
    # --------------------------------------------------------

    def _build_quantum_tab(self):
        layout = QVBoxLayout(self.quantum_tab)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(10)

        layout.addWidget(SectionTitle("Darkelf Quantum", "Runtime Telemetry Dashboard"))

        dashboard = DarkelfCard()

        grid = QGridLayout(dashboard)
        grid.setContentsMargins(14, 14, 14, 14)
        grid.setHorizontalSpacing(14)
        grid.setVerticalSpacing(14)

        def create_stat_card(title):

            card = QFrame()
            _native_sheet(card, 28, format(DARKELF_CARD), format(DARKELF_BORDER))

            v = QVBoxLayout(card)
            v.setContentsMargins(10, 8, 10, 8)
            v.setSpacing(4)

            title_lbl = QLabel(title)
            _native_sheet(title_lbl, 29, format(DARKELF_MUTED))

            value_lbl = QLabel("--")
            _native_sheet(value_lbl, 30, format(DARKELF_TEXT))

            v.addWidget(title_lbl)
            v.addWidget(value_lbl)
            v.addStretch()

            return card, value_lbl

        labels = [
            ("Status", "q_status"),
            ("Generation", "q_generation"),
            ("Requests", "q_requests"),
            ("Observed", "q_observed"),
            ("Rekeys", "q_rekeys"),
            ("Seed Age", "q_seed_age"),
            ("Runtime", "q_runtime"),
            ("Health", "q_health"),
            ("Chain", "q_chain_short"),
        ]

        index = 0

        for row in range(3):
            for col in range(3):
                title, attr = labels[index]

                card, value = create_stat_card(title)

                setattr(self, attr, value)

                grid.addWidget(card, row, col)

                index += 1

        layout.addWidget(dashboard)

        chain_card = DarkelfCard()

        chain_layout = QVBoxLayout(chain_card)
        chain_layout.setContentsMargins(12, 12, 12, 12)
        chain_layout.setSpacing(8)

        chain_layout.addWidget(SectionTitle("Quantum Chain", "Current post-quantum chain"))

        self.quantum_chain = QPlainTextEdit()
        self.quantum_chain.setReadOnly(True)
        self.quantum_chain.setMaximumHeight(90)
        self.quantum_chain.setPlainText("Unavailable")

        _native_sheet(self.quantum_chain, 24, format(DARKELF_PANEL), format(DARKELF_BORDER), format(DARKELF_TEXT))

        chain_layout.addWidget(self.quantum_chain)

        layout.addWidget(chain_card)

        layout.addStretch()

    # --------------------------------------------------------
    # MiniAI
    # --------------------------------------------------------

    def _build_miniai_tab(self):
        layout = QVBoxLayout(self.miniai_tab)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(10)

        layout.addWidget(SectionTitle("MiniAI", "Threat Intelligence Dashboard"))

        dashboard = DarkelfCard()
        grid = QGridLayout(dashboard)
        grid.setContentsMargins(14, 14, 14, 14)
        grid.setHorizontalSpacing(14)
        grid.setVerticalSpacing(14)

        def create_stat_card(title):

            card = QFrame()
            _native_sheet(card, 31, format(DARKELF_CARD), format(DARKELF_BORDER))

            v = QVBoxLayout(card)
            v.setContentsMargins(10, 8, 10, 8)
            v.setSpacing(4)

            title_lbl = QLabel(title)
            _native_sheet(title_lbl, 32, format(DARKELF_MUTED))

            value_lbl = QLabel("0")
            _native_sheet(value_lbl, 33, format(DARKELF_TEXT))

            v.addWidget(title_lbl)
            v.addWidget(value_lbl)
            v.addStretch()

            return card, value_lbl

        labels = [
            ("State", "ai_state"),
            ("Threat Score", "ai_threat"),
            ("Trackers", "ai_trackers"),
            ("Intrusions", "ai_intrusions"),
            ("Fingerprinting", "ai_fingerprint"),
            ("Malware", "ai_malware"),
            ("Exploits", "ai_exploits"),
            ("Unique Domains", "ai_domains"),
            ("Lockdown", "ai_lockdown"),
            ("Panic Mode", "ai_panic"),
            ("Uptime", "ai_uptime"),
        ]

        for index, (title, attr) in enumerate(labels):
            row, col = divmod(index, 3)
            card, value = create_stat_card(title)
            setattr(self, attr, value)

            if row == 3:
                grid.addWidget(card, row, 1 + col * 2, 1, 2)
            else:
                grid.addWidget(card, row, col * 2, 1, 2)

        for col in range(6):
            grid.setColumnStretch(col, 1)

        layout.addWidget(dashboard)
        layout.addStretch()


    def _card_scroll_layout(
        self, tab, title, subtitle, columns=2
    ):
        outer = QVBoxLayout(tab)
        outer.setContentsMargins(12, 10, 12, 10)
        outer.setSpacing(6)

        outer.addWidget(SectionTitle(title, subtitle))

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)

        scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )
        scroll.setVerticalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAsNeeded
        )

        content = QWidget()
        grid = QGridLayout(content)
        grid.setContentsMargins(2, 2, 2, 2)
        grid.setHorizontalSpacing(8)
        grid.setVerticalSpacing(8)

        for col in range(columns):
            grid.setColumnStretch(col, 1)

        scroll.setWidget(content)
        outer.addWidget(scroll, 1)

        return grid


    def _information_card(self, title):
        card = DarkelfCard()
        layout = QVBoxLayout(card)
        layout.setContentsMargins(10, 8, 10, 8)
        layout.setSpacing(4)

        heading = QLabel(title)
        heading.setWordWrap(True)
        heading.setStyleSheet(
            f"color: {DARKELF_TEXT};"
            "font-size: 14px;"
            "font-weight: 600;"
            "background: transparent;"
            "border: none;"
        )

        layout.addWidget(heading)

        return card, layout

    @staticmethod
    def _shortcut_display_label(value):
        primary = "⌘" if sys.platform == "darwin" else "Ctrl"

        return (
            value.replace("Primary", primary)
            .replace(
                "Qt Ctrl",
                "⌘" if sys.platform == "darwin" else "Ctrl"
            )
            .replace("Shift", "⇧" if sys.platform == "darwin" else "Shift")
            .replace("Alt", "⌥" if sys.platform == "darwin" else "Alt")
        )


    def _build_shortcuts_tab(self):
        grid = self._card_scroll_layout(
            self.shortcuts_tab,
            "Keyboard Shortcuts",
            "Native Rust Shortcut Registry",
            columns=3
        )

        self._shortcut_key_labels = []
        categories = {}

        for category, keys, description in shortcut_registry():
            if category in ("Snapshots", "Window"):
                category = "Window & Snapshots"

            categories.setdefault(category, []).append(
                (keys, description)
            )

        if sys.platform == "darwin":
            categories["Application"] = [
                ("⌘ Q", "Quit"),
                ("⌘ ,", "Settings"),
                ("⌘ H", "Hide"),
                ("⌘ ⌥ H", "Hide others"),
            ]

        for index, (category, entries) in enumerate(
            categories.items()
        ):
            card, layout = self._information_card(category)

            for keys, description in entries:
                entry = QHBoxLayout()
                entry.setSpacing(5)

                name = QLabel(description)
                name.setWordWrap(True)
                name.setStyleSheet(
                    f"color: {DARKELF_TEXT};"
                    "font-size: 11px;"
                    "font-weight: 400;"
                    "background: transparent;"
                    "border: none;"
                )

                key = QLabel(
                    self._shortcut_display_label(keys)
                )
                key.setWordWrap(True)
                key.setAlignment(
                    Qt.AlignmentFlag.AlignRight |
                    Qt.AlignmentFlag.AlignVCenter
                )

                self._shortcut_key_labels.append(key)

                entry.addWidget(name, 3)
                entry.addWidget(key, 2)

                layout.addLayout(entry)

            layout.addStretch()

            row, col = divmod(index, 3)
            grid.addWidget(card, row, col)

        tester_row = (len(categories) + 2) // 3

        tester_card, tester_layout = self._information_card(
            "Native Shortcut Tester"
        )

        instructions = QLabel(
            "Focus the input and press a browser shortcut."
        )
        instructions.setStyleSheet(
            f"color: {DARKELF_MUTED};"
            "font-size: 11px;"
            "font-weight: 400;"
            "background: transparent;"
            "border: none;"
        )
        instructions.setWordWrap(True)
        tester_layout.addWidget(instructions)

        controls = QHBoxLayout()
        controls.setSpacing(8)

        self.shortcut_test_field = ShortcutTestField()
        self.shortcut_test_field.setMinimumHeight(30)
        self.shortcut_test_field.setFixedHeight(32)
        self.shortcut_test_field.setPlaceholderText(
            "Press a shortcut..."
        )

        controls.addWidget(self.shortcut_test_field, 1)

        self.shortcut_test_status = PillLabel(
            "READY", self.accent_color
        )
        self.shortcut_test_status.setFixedWidth(112)

        controls.addWidget(self.shortcut_test_status)

        self.shortcut_clear_button = QPushButton("Clear")
        self.shortcut_clear_button.setFixedSize(76, 32)
        self.shortcut_clear_button.clicked.connect(
            self._clear_shortcut_test
        )

        controls.addWidget(self.shortcut_clear_button)

        tester_layout.addLayout(controls)

        self.shortcut_test_action = QLabel(
            "Matched action: Waiting for input"
        )
        self.shortcut_test_action.setWordWrap(True)
        self.shortcut_test_action.setStyleSheet(
            f"color: {DARKELF_MUTED};"
            "font-size: 11px;"
            "font-weight: 400;"
            "background: transparent;"
            "border: none;"
        )

        tester_layout.addWidget(self.shortcut_test_action)

        self.shortcut_test_field.tested.connect(
            self._update_shortcut_test
        )

        grid.addWidget(tester_card, tester_row, 0, 1, 3)
        grid.setRowStretch(tester_row + 1, 1)

    def _update_shortcut_test(self, combination, action):
        if action:
            self.shortcut_test_action.setText(
                f"Matched action: {action}"
            )
            self.shortcut_test_status.setText("RECOGNIZED")
            self.shortcut_test_status.setColor(DARKELF_SUCCESS)
        else:
            self.shortcut_test_action.setText(
                "No browser shortcut matched"
            )
            self.shortcut_test_status.setText("NOT MATCHED")
            self.shortcut_test_status.setColor(DARKELF_WARN)


    def _clear_shortcut_test(self):
        self.shortcut_test_field.clear()
        self.shortcut_test_action.setText(
            "Matched action: Waiting for input"
        )
        self.shortcut_test_status.setText("READY")
        self.shortcut_test_status.setColor(self.accent_color)



    def _build_help_tab(self):
        grid = self._card_scroll_layout(
            self.help_tab,
            "Darkelf Inspector",
            "Integrated Runtime Diagnostics"
        )

        sections = [
            (
                "Overview",
                "Monitor browser activity, runtime diagnostics, "
                "Quantum telemetry and MiniAI statistics."
            ),
            (
                "Console",
                "JavaScript execution in the active tab. "
                "Commands: help / ?, clear, history and info."
            ),
            (
                "Darkelf Quantum",
                "Runtime health, generation, request counts, "
                "rekey operations, seed age and chain identifier."
            ),
            (
                "MiniAI",
                "Threat score, trackers, intrusions, "
                "fingerprinting, malware, exploits, "
                "unique domains and uptime."
            ),
            (
                "Defensive States",
                "MONITORING: normal operation. "
                "STANDBY: defensive mode inactive. "
                "ACTIVE: defensive response triggered."
            ),
            (
                "Network",
                "Browser network activity and available "
                "request diagnostics."
            ),
            (
                "Keyboard Shortcuts",
                "Native Rust shortcut matching, keyboard "
                "registry and application commands."
            ),
            (
                "Normal Shutdown",
                "Quit normally or close the last browser "
                "window for orderly session cleanup."
            ),
        ]

        for index, (title, description) in enumerate(sections):
            card, layout = self._information_card(title)

            body = QLabel(description)
            body.setWordWrap(True)
            body.setTextInteractionFlags(
                Qt.TextInteractionFlag.TextSelectableByMouse
            )
            body.setStyleSheet(
                f"color: {DARKELF_MUTED};"
                "font-size: 12px;"
                "font-weight: 400;"
                "background: transparent;"
                "border: none;"
            )

            layout.addWidget(body)
            layout.addStretch()

            row, col = divmod(index, 2)
            grid.addWidget(card, row, col)

        grid.setRowStretch(4, 1)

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
                self.quantum_pill.setStyleSheet(self._pill_style(DARKELF_SUCCESS))
            else:
                self.quantum_pill.setText(f"QUANTUM: {status}")
                self.quantum_pill.setStyleSheet(self._pill_style(DARKELF_INFO))

        except RuntimeError as e:
            if "destroyed" in str(e).lower():
                self._set_quantum_unavailable("DESTROYED")
                return
            raise

    def _set_quantum_unavailable(self, state="UNAVAILABLE"):
        self.quantum_pill.setText(f"QUANTUM: {state}")
        self.quantum_pill.setStyleSheet(self._pill_style(DARKELF_WARN))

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
            self.miniai_pill.setStyleSheet(self._pill_style(DARKELF_WARN))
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
            self.miniai_pill.setStyleSheet(self._pill_style(color))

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

    def _pill_style(self, color):
        rgb = QColor(color)
        return f"""
            QLabel {{
                color: {color};
                background: rgba({rgb.red()}, {rgb.green()}, {rgb.blue()}, 0.10);
                border: 1px solid {color};
                border-radius: 12px;
                padding: 2px 10px;
                font-family: {FONT_UI};
                font-size: 11px;
                font-weight: 700;
            }}
        """

    # --------------------------------------------------------
    # Theme / Styling
    # --------------------------------------------------------


    def applyAccent(self, color):
        self.accent_color = QColor(color).name()
        self.init_theme()
        self.status_pill.setColor(self.accent_color)

        for widget in self.findChildren(QWidget):
            sheet = widget.styleSheet()

            if isinstance(widget, (ConsoleWidget, InputLine)):
                if not hasattr(widget, "_accent_template"):
                    widget._accent_template = sheet

                widget.setStyleSheet(
                    widget._accent_template
                    .replace(DARKELF_ACCENT_2, self.accent_color)
                    .replace(DARKELF_ACCENT, self.accent_color)
                )

        if hasattr(self, "shortcut_test_field"):
            _native_sheet(
                self.shortcut_test_field,
                23,
                format(DARKELF_PANEL_2),
                format(DARKELF_TEXT),
                format(DARKELF_BORDER),
                format(FONT_UI),
                format(self.accent_color)
            )

        if hasattr(self, "shortcut_test_status"):
            if self.shortcut_test_status.text() == "READY":
                self.shortcut_test_status.setColor(
                    self.accent_color
                )

        for label in getattr(
            self, "_shortcut_key_labels", []
        ):
            label.setStyleSheet(
                f"color: {self.accent_color};"
                "font-size: 11px;"
                "font-weight: 600;"
                "background: transparent;"
                "border: none;"
            )

        if hasattr(self, "shortcut_clear_button"):
            self.shortcut_clear_button.setStyleSheet(
                "QPushButton {"
                f"color: {self.accent_color};"
                f"background: {DARKELF_PANEL_2};"
                f"border: 1px solid {self.accent_color};"
                "border-radius: 6px;"
                "font-size: 11px;"
                "font-weight: 500;"
                "padding: 4px 8px;"
                "}"
                "QPushButton:hover {"
                f"background: {DARKELF_CARD};"
                "}"
                "QPushButton:pressed {"
                f"background: {DARKELF_PANEL};"
                "}"
            )

    def init_theme(self):
        rgb = QColor(self.accent_color)
        surface = "transparent" if getattr(self, "_floating_surface", False) else DARKELF_BG
        _native_sheet(self, 27, format(surface), format(DARKELF_TEXT), format(FONT_UI), format(DARKELF_BORDER), format(DARKELF_MUTED), format(DARKELF_BORDER), format(DARKELF_PANEL), format(DARKELF_MUTED), format(rgb.red()), format(rgb.green()), format(rgb.blue()), format(self.accent_color), format(DARKELF_TEXT), format(DARKELF_BORDER), format(self.accent_color), format(FONT_MONO), format(DARKELF_BORDER), format(rgb.red()), format(rgb.green()), format(rgb.blue()), format(DARKELF_BORDER), format(rgb.red()), format(rgb.green()), format(rgb.blue()), format(DARKELF_BORDER), format(DARKELF_BORDER), format(rgb.red()), format(rgb.green()), format(rgb.blue()), format(DARKELF_BORDER), format(self.accent_color), format(FONT_MONO), format(self.accent_color), format(DARKELF_BORDER), format(self.accent_color), format(self.accent_color), format(DARKELF_BORDER), format(DARKELF_MUTED), format(self.accent_color), format(self.accent_color))  # noqa: E501
