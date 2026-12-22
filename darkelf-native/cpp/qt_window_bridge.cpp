// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

#ifdef _WIN32
#define DARKELF_EXPORT __declspec(dllexport)
#else
#define DARKELF_EXPORT __attribute__((visibility("default")))
#endif
#include <QtCore/QCoreApplication>
#include <QtCore/QThread>
#include <QtCore/QtGlobal>
#include <QtWidgets/QApplication>
#include <QtWidgets/QMainWindow>
extern "C" DARKELF_EXPORT const char *darkelf_qt_window_version() noexcept {
    return QT_VERSION_STR;
}
extern "C" DARKELF_EXPORT int darkelf_qt_window_configure(void *pointer) noexcept {
    try {
        auto *app = qobject_cast<QApplication *>(QCoreApplication::instance());
        if (!app || QThread::currentThread() != app->thread() || !pointer) return -1;
        auto *window = static_cast<QMainWindow *>(pointer);
        window->setWindowTitle(QString());
        window->setWindowFlag(Qt::FramelessWindowHint, true);
        window->unsetCursor();
        window->resize(1200, 800);
        window->setMinimumSize(650, 440);
        return 1;
    } catch (...) { return -2; }
}

extern "C" DARKELF_EXPORT int darkelf_qt_window_resize_edges(void *pointer, int x, int y) noexcept {
    auto *app = qobject_cast<QApplication *>(QCoreApplication::instance());
    if (!app || QThread::currentThread() != app->thread() || !pointer) return -1;
    auto *w = static_cast<QMainWindow *>(pointer);
    if (w->isMaximized() || w->isFullScreen()) return 0;
    Qt::Edges edges;
    constexpr int margin = 7;
    if (x < margin) edges |= Qt::LeftEdge;
    else if (x >= w->width() - margin) edges |= Qt::RightEdge;
    if (y < margin) edges |= Qt::TopEdge;
    else if (y >= w->height() - margin) edges |= Qt::BottomEdge;
    return edges.toInt();
}

#include <QtWidgets/QLabel>
#include <algorithm>
extern "C" DARKELF_EXPORT int darkelf_qt_link_preview(void *label, void *view, const char *target) noexcept {
    try {
        auto *app = qobject_cast<QApplication *>(QCoreApplication::instance());
        if (!app || QThread::currentThread() != app->thread() || !label || !view || !target) return 0;
        auto *l = static_cast<QLabel *>(label);
        auto *v = static_cast<QWidget *>(view);
        const int available = std::min(700, v->width() - 16);
        if (!*target || available < 40) { l->hide(); return 1; }
        l->ensurePolished();
        const auto metrics = l->fontMetrics();
        l->setText(QStringLiteral("x"));
        const int inset = std::max(16, l->sizeHint().width() - metrics.horizontalAdvance(QStringLiteral("x")) + 4);
        l->setText(metrics.elidedText(QString::fromUtf8(target), Qt::ElideRight, std::max(1, available - inset)));
        const auto preferred = l->sizeHint();
        const int width = std::min(available, preferred.width() + 4);
        const int height = std::min(v->height(), std::max(preferred.height() + 2, metrics.height() + 14));
        l->setGeometry(0, std::max(0, v->height() - height), width, height);
        l->show(); l->raise();
        return 1;
    } catch (...) { return 0; }
}
