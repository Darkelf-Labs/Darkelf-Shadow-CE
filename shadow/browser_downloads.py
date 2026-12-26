# Copyright Darkelf Shadow CE contributors.
# SPDX-License-Identifier: LGPL-3.0-only

from .native_qt import create_download_row, update_download_progress, presentation_widgets
from darkelf_native import NativeDownloadState

from PySide6.QtWidgets import QWidget, QVBoxLayout, QMenu

from PySide6.QtGui import QColor


class DownloadItem(QWidget):
    def __init__(self, download):
        super().__init__()

        self.download = download
        self._native_state = NativeDownloadState()

        self.label, self.progress, self.cancel = create_download_row(self, download.downloadFileName())

        self.cancel.clicked.connect(self._handle_click)

        download.receivedBytesChanged.connect(self.update_progress)
        download.totalBytesChanged.connect(self.update_progress)
        download.stateChanged.connect(self.handle_state)

    def update_progress(self):
        total = self.download.totalBytes()
        received = self.download.receivedBytes()

        percent = self._native_state.update(received, total)
        update_download_progress(self.progress, percent)

    def handle_state(self, state):

        label = self._native_state.transition(state.value)
        if label == "Done":
            self.progress.setValue(100)
        if label is not None:
            self.cancel.setText(label)

    def _handle_click(self):
        self._native_state.transition(self.download.state().value)
        if self._native_state.should_cancel():
            self.download.cancel()
        else:
            self.setParent(None)
            self.deleteLater()


class DownloadShelf(QWidget):
    def __init__(self):
        super().__init__()

        (self.layout,) = presentation_widgets("shelf", self, (QVBoxLayout,))

    def add_download(self, download):

        item = DownloadItem(download)
        self.layout.addWidget(item)

        item.destroyed.connect(self._check_empty)

    def _check_empty(self):

        if self.layout.count() == 0:
            self.hide()


def create_color_palette_menu(parent, callback):

    menu = QMenu(parent)

    from .native_qt import populate_color_palette

    for button, color in populate_color_palette(menu):
        button.clicked.connect(lambda _, c=color: callback(QColor(c)))
    return menu
