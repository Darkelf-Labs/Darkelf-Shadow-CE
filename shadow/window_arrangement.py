# Copyright Darkelf Shadow CE contributors.
# SPDX-License-Identifier: LGPL-3.0-only

"""Darkelf Shadow: frameless traffic lights and visual window arrangement menu."""
from .native_qt import apply_native_sheet as _native_sheet

from PySide6.QtCore import Qt, QEvent, QTimer
from PySide6.QtGui import QCursor, QColor
from PySide6.QtWidgets import (
    QWidget,
    QPushButton,
    QHBoxLayout,
    QVBoxLayout,
    QGridLayout,
    QLabel,
    QFrame,
    QApplication,
)


from .native_qt import paint_light, paint_panel, paint_preview, position_arrangement_popup, arrangement_hovered, tile_window


class _TrafficLight(QPushButton):
    """Paint native-style circles without Qt stylesheet parsing warnings."""

    def __init__(self, color, glyph, tooltip, parent=None):
        super().__init__(parent)
        self._color = QColor(color)
        self._glyph = glyph
        self._hovered = False
        self.setObjectName("ShadowTrafficLight")
        self.setFixedSize(14, 14)
        # Native-looking controls: avoid delayed black tooltip labels over the dots.
        self.setToolTip("")
        self.setAccessibleName(tooltip)
        self.setCursor(Qt.ArrowCursor)
        self.setFlat(True)
        self.setText("")
        self.setAutoDefault(False)
        _native_sheet(self, 0)

    def paintEvent(self, event):
        paint_light(self, self._color, self._glyph, self._hovered)

    def enterEvent(self, event):
        self._hovered = True
        self.update()
        super().enterEvent(event)

    def leaveEvent(self, event):
        self._hovered = False
        self.update()
        super().leaveEvent(event)


class _LayoutPreview(QWidget):
    def __init__(self, layout_id, accent, parent=None):
        super().__init__(parent)
        self.layout_id, self.accent = layout_id, accent
        self.setFixedSize(76, 40)
        self.setAttribute(Qt.WA_TransparentForMouseEvents)

    def paintEvent(self, event):
        paint_preview(self, QColor(self.accent), self.layout_id)


class _LayoutTile(QPushButton):
    def __init__(self, label, layout_id, accent, callback, parent=None):
        super().__init__(parent)
        self.setObjectName("ShadowLayoutTile")
        self.setCursor(Qt.PointingHandCursor)
        self.setFixedSize(100, 72)
        _native_sheet(self, 1, format(accent))
        box = QVBoxLayout(self)
        box.setContentsMargins(4, 4, 4, 4)
        box.setSpacing(3)
        preview = _LayoutPreview(layout_id, accent, self)
        box.addWidget(preview, alignment=Qt.AlignHCenter)
        title = QLabel(label, self)
        title.setAlignment(Qt.AlignCenter)
        _native_sheet(title, 2)
        title.setAttribute(Qt.WA_TransparentForMouseEvents)
        box.addWidget(title)
        self.clicked.connect(callback)


class _ArrangementPanel(QFrame):
    def __init__(self, parent, flags):
        super().__init__(parent, flags)
        self.accent = QColor("#A855F7")

    def paintEvent(self, event):
        paint_panel(self, self.accent)


class ShadowTitleBar(QWidget):
    """Black draggable title bar; click green for fullscreen, hover for tiling."""

    def __init__(self, window):
        super().__init__(window)
        self._window = window
        self._drag_origin = None
        self.setMouseTracking(True)
        self.setObjectName("ShadowTitleBar")
        self.setFixedHeight(32)
        _native_sheet(self, 3)
        row = QHBoxLayout(self)
        row.setContentsMargins(12, 0, 12, 0)
        row.setSpacing(8)
        self.close_button = _TrafficLight("#ff5f57", "×", "Close", self)
        self.min_button = _TrafficLight("#febc2e", "−", "Minimize", self)
        self.green_button = _TrafficLight("#28c840", "+", "Click: fullscreen · Hover: arrange", self)
        for button in (self.close_button, self.min_button, self.green_button):
            row.addWidget(button)
        row.addStretch(1)
        self.close_button.clicked.connect(window.close)
        self.min_button.clicked.connect(window.showMinimized)
        self.green_button.clicked.connect(self._green_clicked)
        self.green_button.installEventFilter(self)
        self._hover_timer = QTimer(self)
        self._hover_timer.setSingleShot(True)
        self._hover_timer.setInterval(300)
        self._hover_timer.timeout.connect(self._open_if_hovered)
        self.menu = _ArrangementPanel(self, Qt.Tool | Qt.FramelessWindowHint | Qt.WindowDoesNotAcceptFocus)
        self.menu.setObjectName("ShadowArrangeMenu")
        self.menu.setAttribute(Qt.WA_TranslucentBackground)
        self.menu.setAttribute(Qt.WA_ShowWithoutActivating)
        self._dismiss_timer = QTimer(self)
        self._dismiss_timer.setInterval(75)
        self._dismiss_timer.timeout.connect(self._check_popup_hover)
        self._outside_ticks = 0
        self._rebuild_menu()

    def _accent(self):
        value = getattr(self._window, "accent_color", "#A855F7")
        color = QColor(value)
        return color.name() if color.isValid() else "#A855F7"

    def _green_clicked(self):
        self._hover_timer.stop()
        if self.menu.isVisible():
            self.menu.hide()
        self._dismiss_timer.stop()
        if QApplication.keyboardModifiers() & Qt.AltModifier:
            self.toggle_maximized()
        else:
            self._window.toggle_fullscreen()

    def eventFilter(self, watched, event):
        if watched is self.green_button:
            if event.type() == QEvent.Enter:
                self._hover_timer.start()
            elif event.type() in (QEvent.Leave, QEvent.MouseButtonPress):
                self._hover_timer.stop()
        return super().eventFilter(watched, event)

    def _open_if_hovered(self):
        if not self.green_button.isDown() and self.green_button.rect().contains(
            self.green_button.mapFromGlobal(QCursor.pos())
        ):
            self.show_arrangement_menu()

    def show_arrangement_menu(self):
        self._hover_timer.stop()
        if not self.menu.isVisible():
            self.refresh_outline()
            position_arrangement_popup(self.green_button, self.menu)
            self.menu.show()
            self._outside_ticks = 0
            self._dismiss_timer.start()

    def _check_popup_hover(self):
        if not self.menu.isVisible():
            self._dismiss_timer.stop()
            return
        if not self._window.isVisible() or not self._window.isActiveWindow():
            self.menu.hide()
            self._dismiss_timer.stop()
            return
        if arrangement_hovered(self.green_button, self.menu):
            self._outside_ticks = 0
        else:
            self._outside_ticks += 1
            if self._outside_ticks >= 3:
                self.menu.hide()
                self._dismiss_timer.stop()

    def refresh_outline(self):
        """Synchronize the popup perimeter with the browser accent."""
        accent = self._accent()
        if getattr(self, "_menu_accent", None) != accent:
            self._rebuild_menu()

    def _rebuild_menu(self):
        accent = self._accent()
        self._menu_accent = accent
        old_layout = self.menu.layout()
        if old_layout is not None:
            while old_layout.count():
                item = old_layout.takeAt(0)
                widget = item.widget()
                if widget is not None:
                    widget.hide()
                    widget.deleteLater()
        else:
            old_layout = QVBoxLayout(self.menu)
            old_layout.setContentsMargins(5, 5, 5, 5)
            old_layout.setSpacing(0)
        self.menu.accent = QColor(accent)
        self.menu.update()
        content = QWidget(self.menu)
        content.setObjectName("ShadowArrangementContent")
        _native_sheet(content, 4)
        outer = QVBoxLayout(content)
        outer.setContentsMargins(8, 7, 8, 8)
        outer.setSpacing(6)
        heading = QLabel("Window Arrangement", content)
        _native_sheet(heading, 5)
        outer.addWidget(heading)
        hint = QLabel("Click green for fullscreen", content)
        hint.setStyleSheet("color:#9ca8ba; font-size:10px;")
        outer.addWidget(hint)
        grid = QGridLayout()
        grid.setSpacing(5)
        items = [
            ("Left Half", "left", lambda: self.tile(0, 0, 1, 2)),
            ("Right Half", "right", lambda: self.tile(1, 0, 1, 2)),
            ("Left Third", "third_left", lambda: self.tile(0, 0, 1, 3)),
            ("Center Third", "third_center", lambda: self.tile(1, 0, 1, 3)),
            ("Right Third", "third_right", lambda: self.tile(2, 0, 1, 3)),
            ("Maximize", "maximize", self.toggle_maximized),
            ("Top Left", "quarter_tl", lambda: self.tile(0, 0, 1, 2, rows=2)),
            ("Top Right", "quarter_tr", lambda: self.tile(1, 0, 1, 2, rows=2)),
            ("Bottom Left", "quarter_bl", lambda: self.tile(0, 1, 1, 2, rows=2)),
            ("Bottom Right", "quarter_br", lambda: self.tile(1, 1, 1, 2, rows=2)),
        ]
        for i, (label, layout_id, callback) in enumerate(items):

            def select(checked=False, cb=callback):
                # QPushButton.clicked supplies a bool. Without the explicit
                # checked parameter it overwrites cb and crashes singleShot.
                self.menu.hide()
                QTimer.singleShot(0, cb)

            grid.addWidget(_LayoutTile(label, layout_id, accent, select, content), i // 2, i % 2)
        outer.addLayout(grid)
        fullscreen = QPushButton("⛶   Enter / Exit Fullscreen", content)
        fullscreen.setCursor(Qt.PointingHandCursor)
        _native_sheet(fullscreen, 6, format(accent))
        fullscreen.clicked.connect(lambda: (self.menu.hide(), QTimer.singleShot(0, self._window.toggle_fullscreen)))
        outer.addWidget(fullscreen)
        old_layout.addWidget(content)
        self.menu.adjustSize()

    def toggle_maximized(self):
        if self._window.isMaximized() or self._window.isFullScreen():
            self._window.showNormal()
        else:
            self._window.showMaximized()

    def tile(self, column, row, width_columns, columns, rows=1):
        tile_window(self._window, column, row, width_columns, columns, rows)

    def mouseDoubleClickEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.toggle_maximized()
            event.accept()
        else:
            super().mouseDoubleClickEvent(event)

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton and not self._window.isFullScreen():
            # On macOS, avoid startSystemMove(): Qt/Cocoa can report
            # "Window move completed without beginning" for frameless windows.
            # Use one consistent manual drag path for this title bar instead.
            # Child traffic-light buttons handle their own mouse presses.
            if not self._window.isMaximized():
                self._drag_origin = event.globalPosition().toPoint() - self._window.pos()
                event.accept()
                return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self._drag_origin is not None and event.buttons() & Qt.LeftButton:
            self._window.move(event.globalPosition().toPoint() - self._drag_origin)
            event.accept()
            return
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        self._drag_origin = None
        super().mouseReleaseEvent(event)
