// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

#ifdef _WIN32
#define DARKELF_EXPORT __declspec(dllexport)
#else
#define DARKELF_EXPORT __attribute__((visibility("default")))
#endif
#include <QtCore/QThread>
#include <QtWidgets/QApplication>
#include <QtWidgets/QMenu>
#include <QtWidgets/QToolButton>
#include <QtGui/QScreen>
#include <QtGui/QAction>
#include <algorithm>
#define API extern "C" DARKELF_EXPORT
static bool ready() { auto *app = QApplication::instance(); return app && QThread::currentThread() == app->thread(); }
API const char *darkelf_qt_menu_version() noexcept { return QT_VERSION_STR; }
API void *darkelf_qt_menu_action(void *menu, const char *text) noexcept {
    try { if (!ready() || !menu || !text) return nullptr; return static_cast<QMenu *>(menu)->addAction(QString::fromUtf8(text)); } catch (...) { return nullptr; }
}
API int darkelf_qt_menu_align(void *menu, void *button) noexcept {
    try {
        if (!ready() || !menu || !button) return 0;
        auto *m = static_cast<QMenu *>(menu); auto *b = static_cast<QToolButton *>(button);
        if (!m->isVisible()) return 1;
        auto *w = b->window(); auto bounds = w->rect().translated(w->mapToGlobal(QPoint(0,0)));
        auto *s = b->screen(); if (!s) s = QApplication::primaryScreen();
        if (s) bounds = bounds.intersected(s->availableGeometry());
        if (bounds.isEmpty()) return 1;
        auto a = b->mapToGlobal(QPoint(b->width(), b->height()));
        m->move(std::max(bounds.left()+4, std::min(a.x()-m->width(), bounds.right()-m->width()-3)), std::max(bounds.top()+4, std::min(a.y()+2, bounds.bottom()-m->height()-3)));
        return 1;
    } catch (...) { return 0; }
}
