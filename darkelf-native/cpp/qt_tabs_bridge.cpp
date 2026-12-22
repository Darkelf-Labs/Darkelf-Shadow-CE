// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

#ifdef _WIN32
#define DARKELF_EXPORT __declspec(dllexport)
#else
#define DARKELF_EXPORT __attribute__((visibility("default")))
#endif
#include <QtCore/QThread>
#include <QtWidgets/QApplication>
#include <QtWidgets/QTabWidget>
#include <QtWidgets/QToolButton>
#include <QtGui/QColor>
#define API extern "C" DARKELF_EXPORT
static bool ready() { auto *app = QApplication::instance(); return app && QThread::currentThread() == app->thread(); }
API const char *darkelf_qt_tabs_version() noexcept { return QT_VERSION_STR; }
static QString rgba(const QColor &c, const char *alpha) {
    return QString::fromUtf8("rgba(%1, %2, %3, %4)").arg(c.red()).arg(c.green()).arg(c.blue()).arg(QString::fromUtf8(alpha));
}
API int darkelf_qt_tabs_style(void *tabs, const char *accent) noexcept {
    try {
        if (!ready() || !tabs || !accent) return 0;
        const auto name = QString::fromUtf8(accent); const QColor c(name); if (!c.isValid()) return 0;
        static_cast<QTabWidget *>(tabs)->setStyleSheet(QString::fromUtf8(R"QSS(
        QTabWidget::pane {
            border: 0;
        }

        QTabBar {
            background: #0b0f14;
        }

        QTabBar::tab {
            background: transparent;
            color: #d6d9df;

            padding: 6px 14px;

            border-radius: 14px;
            border: 1px solid transparent;

            margin: 3px;
        }

        QTabBar::tab:hover {
            background: %1;
            border: 1px solid %4;
            color: white;
        }

        QTabBar::tab:selected {
            background: %2;
            border: 1px solid %4;

            color: white;
            font-weight: 700;
        }

        QTabBar::tab:selected:hover {
            background: %3;
        }
        
        QTabBar::close-button {
            image: url(:/qt-project.org/styles/commonstyle/images/standardbutton-close-16.png);
            width: 10px;
            height: 10px;
            padding: 2px;
            background: transparent;
            border: none;
        }

        QTabBar::close-button:hover {
            background: transparent;
        }
        )QSS").arg(rgba(c,"0.20"), rgba(c,"0.25"), rgba(c,"0.35"), name));
        return 1;
    } catch (...) { return 0; }
}
API int darkelf_qt_tabs_plus_style(void *button, const char *accent) noexcept {
    try {
        if (!ready() || !button || !accent) return 0;
        const auto name = QString::fromUtf8(accent); if (!QColor(name).isValid()) return 0;
        static_cast<QToolButton *>(button)->setStyleSheet(QString::fromUtf8(R"QSS(
        QToolButton {
            background: transparent;
            color: %1;
            border: none;

            font-size: 22px;
            font-weight: 400;

            padding-bottom: 4px;
            padding-right: 6px;
        }

        QToolButton:hover {
            color: white;
        }
        )QSS").arg(name));
        return 1;
    } catch (...) { return 0; }
}
API int darkelf_qt_tabs_configure(void *tabs, void *button, const char *accent) noexcept {
    try {
        if (!ready() || !tabs || !button || !accent) return 0;
        auto *t = static_cast<QTabWidget *>(tabs); auto *b = static_cast<QToolButton *>(button);
        t->setTabsClosable(true); t->setMovable(true); t->setDocumentMode(false); t->setIconSize(QSize(18,18));
        b->setText(QString::fromUtf8("+")); b->setCursor(Qt::PointingHandCursor); b->setFixedSize(32,32);
        return darkelf_qt_tabs_plus_style(b, accent);
    } catch (...) { return 0; }
}

API int darkelf_qt_tabs_select(void *tabs, int index) noexcept {
    try {
        if (!ready() || !tabs) return 0;
        auto *t = static_cast<QTabWidget *>(tabs);
        if (index < 0 || index >= t->count()) return 0;
        t->setCurrentIndex(index);
        return 1;
    } catch (...) { return 0; }
}
