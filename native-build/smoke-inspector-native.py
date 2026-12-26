# Copyright Darkelf Shadow CE contributors.
# SPDX-License-Identifier: LGPL-3.0-only

"""Exercise native Inspector layout against the installed bridge and Rust registry."""

from collections import Counter
import sys

from darkelf_native import shortcut_registry
from PySide6.QtCore import Qt
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication, QLabel, QPlainTextEdit

from shadow.darkelf_inspector import DarkelfInspector
from shadow.native_qt import build_inspector_help


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def display_keys(value):
    mac = sys.platform == "darwin"
    primary = "⌘" if mac else "Ctrl"
    return (
        value.replace("Primary", primary)
        .replace("Qt Ctrl", primary)
        .replace("Shift", "⇧" if mac else "Shift")
        .replace("Alt", "⌥" if mac else "Alt")
    )


app = QApplication([])
inspector = DarkelfInspector()
try:
    expected_tabs = ["Console", "Quantum", "MiniAI", "Shortcuts", "Help"]
    require(
        [inspector.tabs.tabText(i) for i in range(inspector.tabs.count())] == expected_tabs,
        "Inspector tabs changed",
    )
    require(inspector.title_label.text() == "Darkelf Inspector", "Native header missing")
    require(inspector.tabs.indexOf(inspector.network_tab) == -1, "Network tab became visible")
    require(inspector.network_tab.parentWidget() is inspector, "Hidden network widget has no owner")
    require(inspector.console.isReadOnly(), "Console must be read-only")
    require(inspector.console.maximumBlockCount() == 5000, "Console log limit changed")
    require(inspector.console.contextMenuPolicy() == Qt.ContextMenuPolicy.NoContextMenu, "Console context menu changed")
    require(inspector.network_log.isReadOnly(), "Network log must be read-only")

    inspector.log_network_event("Test network event")
    inspector.log_blocked_event("https://example.invalid", "Test block")
    require(inspector.net_total.text() == "Requests: 2", "Network request count changed")
    require(inspector.net_active.text() == "Events: 2", "Network event count changed")
    require(inspector.net_blocked.text() == "Blocked: 1", "Network block count changed")
    require("Test block: https://example.invalid" in inspector.network_log.toPlainText(), "Network log missing")
    inspector.net_clear.click()
    require(inspector.network_log.toPlainText() == "", "Network Clear did not reset log")
    require(
        [inspector.net_total.text(), inspector.net_blocked.text(), inspector.net_active.text()]
        == ["Requests: 0", "Blocked: 0", "Events: 0"],
        "Network Clear did not reset counts",
    )

    inspector.input_line.setText("help")
    inspector.run_button.click()
    require(inspector.tabs.currentWidget() is inspector.help_tab, "Run lost Help command")
    require(inspector.input_line.text() == "", "Run did not clear command")
    inspector.tabs.setCurrentWidget(inspector.console_tab)
    QTest.keyClick(inspector.input_line, Qt.Key.Key_Up)
    require(inspector.input_line.text() == "help", "Rust command history navigation failed")
    inspector.input_line.setText("info")
    QTest.keyClick(inspector.input_line, Qt.Key.Key_Return)
    require("Runtime information:" in inspector.console.toPlainText(), "Enter lost Info command")
    inspector.clear_button.click()
    require(len(inspector.console.history) == 1, "Console Clear did not reset Rust log history")
    require("Console cleared." in inspector.console.toPlainText(), "Console Clear did not reset output")
    inspector.update_status("Test")
    require(inspector.status_label.text() == "Status: Test", "Native status strip failed")
    require(inspector.status_pill.text() == "TEST", "Native status pill failed")

    quantum_names = (
        "q_status",
        "q_generation",
        "q_requests",
        "q_observed",
        "q_rekeys",
        "q_seed_age",
        "q_runtime",
        "q_health",
        "q_chain_short",
    )
    ai_names = (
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
    )
    for tab, names, initial in (
        (inspector.quantum_tab, quantum_names, "--"),
        (inspector.miniai_tab, ai_names, "0"),
    ):
        for name in names:
            widget = tab.findChild(QLabel, name)
            require(widget is not None, f"Missing C++ field: {name}")
            require(widget is getattr(inspector, name), f"Field not bound: {name}")
            require(widget.text() == initial, f"Unexpected default: {name}")
    require(
        inspector.quantum_chain is inspector.quantum_tab.findChild(QPlainTextEdit, "quantum_chain"),
        "Quantum chain view not bound",
    )
    require(inspector.quantum_chain.isReadOnly(), "Quantum chain must be read-only")
    require(
        "HTTP BLOCKS" not in " ".join(label.text().upper() for label in inspector.miniai_tab.findChildren(QLabel)),
        "HTTP Blocks returned to MiniAI",
    )

    expected = Counter(display_keys(keys) for _, keys, _ in shortcut_registry())
    if sys.platform == "darwin":
        expected.update(("⌘ Q", "⌘ ,", "⌘ H", "⌘ ⌥ H"))
    keys = inspector.shortcuts_tab.findChildren(QLabel, "DarkelfShortcutKey")
    require(Counter(label.text() for label in keys) == expected, "Shortcut list differs from Rust registry")
    require(
        "Normal Shutdown" in [label.text() for label in inspector.help_tab.findChildren(QLabel)],
        "Native Help content missing",
    )
    try:
        build_inspector_help(inspector.help_tab)
    except RuntimeError:
        pass
    else:
        raise AssertionError("Native layout allowed duplicate initialization")

    inspector.input_line.setText("unsubmitted input")
    inspector.applyAccent("#22aa88")
    for widget in (inspector, inspector.console, inspector.input_line, inspector.shortcut_test_field, inspector.status_pill):
        require("#22aa88" in widget.styleSheet(), "Native editor or shell accent did not synchronize")
    require(inspector.input_line.text() == "unsubmitted input", "Theme refresh erased console input")
    inspector.input_line.clear()
    require(all("#22aa88" in label.styleSheet() for label in keys), "Shortcut key color did not synchronize")
    require("#22aa88" in inspector.shortcut_clear_button.styleSheet(), "Clear button color did not synchronize")
    require("#22aa88" in inspector.shortcut_test_status.styleSheet(), "Ready status accent not synchronized")

    inspector.tabs.setCurrentWidget(inspector.shortcuts_tab)
    inspector.show()
    require(not inspector.network_tab.isVisible(), "Hidden network widget became visible")
    inspector.shortcut_test_field.setFocus()
    app.processEvents()
    QTest.keyClick(inspector.shortcut_test_field, Qt.Key.Key_T, Qt.KeyboardModifier.ControlModifier)
    require(inspector.shortcut_test_status.text() == "RECOGNIZED", "Rust shortcut recognition failed")
    require(inspector.shortcut_test_action.text() == "Matched action: new_tab", "Incorrect shortcut action")
    QTest.keyClick(inspector.shortcut_test_field, Qt.Key.Key_A)
    require(inspector.shortcut_test_status.text() == "NOT MATCHED", "Unknown shortcut wrongly recognized")
    inspector.shortcut_clear_button.click()
    require(inspector.shortcut_test_field.text() == "", "Clear did not reset input")
    require(inspector.shortcut_test_status.text() == "READY", "Clear did not reset status")
    require("#22aa88" in inspector.shortcut_test_status.styleSheet(), "Clear lost current accent")
    print("PASS: Native Inspector shell, Console, Quantum, MiniAI, Shortcuts and Help layouts")
    print("PASS: Console Run, Enter, Clear, Rust command history and hidden network logging")
    print("PASS: Rust shortcut recognition, accent synchronization, and Clear")
finally:
    inspector.refresh_timer.stop()
    inspector.close()
    app.processEvents()
