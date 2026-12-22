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
#include <QtWidgets/QToolBar>
#include <QtWidgets/QToolButton>
#include <QtCore/QVariant>
extern "C" DARKELF_EXPORT const char *darkelf_qt_build_version() noexcept {
    return QT_VERSION_STR;
}
extern "C" DARKELF_EXPORT int darkelf_qt_toolbar_configure(void *pointer) noexcept {
    try {
        auto *app = qobject_cast<QApplication *>(QCoreApplication::instance());
        if (!app || QThread::currentThread() != app->thread() || !pointer) return -1;
        // Borrowed pointer supplied by Shiboken; never retained or deleted.
        auto *toolbar = static_cast<QToolBar *>(pointer);
        toolbar->setMovable(false);
        toolbar->setIconSize(QSize(24, 24));
        if (toolbar->property("darkelfPhase1Requested").toBool()) {
            const QString style = QString::fromUtf8(R"QSS(
        QToolButton {
            background: transparent;
            border: none;
            border-radius: 10px;
        }
        QToolButton:hover { background: rgba(255,255,255,.08); }
        QToolButton:pressed { background: rgba(255,255,255,.15); }
        )QSS");
            int bookmarks = 0;
            int navigation = 0;
            for (auto *button : toolbar->findChildren<QToolButton *>()) {
                const auto role = button->property("darkelfPhase1Role").toString();
                if (role == QStringLiteral("bookmark")) {
                    button->setStyleSheet(style);
                    ++bookmarks;
                } else if (role == QStringLiteral("navigation")) {
                    button->setAutoRaise(true);
                    button->setStyleSheet(style);
                    ++navigation;
                }
            }
            toolbar->setProperty("darkelfPhase1Applied", bookmarks == 1 && navigation == 3);
        }
        return 1;
    } catch (...) { return -2; }
}
