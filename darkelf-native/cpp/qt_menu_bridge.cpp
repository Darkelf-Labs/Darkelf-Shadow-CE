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
#include <QtGui/QColor>
#include <QtGui/QIcon>
#include <QtCore/QByteArray>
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

extern "C" int darkelf_ui_sheet(void *, int, const char *const *, int) noexcept;

extern "C" DARKELF_EXPORT int darkelf_qt_context_theme(void *target, const char *accent) noexcept
{
    try
    {
        if (!ready() || !target || !accent)
            return 0;
        const QColor rgb(QString::fromUtf8(accent));
        if (!rgb.isValid())
            return 0;
        auto *menu = static_cast<QMenu *>(target);
        menu->setAttribute(Qt::WA_TranslucentBackground);
        const auto color = rgb.name().toUtf8();
        const auto red = QByteArray::number(rgb.red());
        const auto green = QByteArray::number(rgb.green());
        const auto blue = QByteArray::number(rgb.blue());
        const char *values[]{color.constData(), red.constData(), green.constData(), blue.constData(), color.constData()};
        return darkelf_ui_sheet(menu, 41, values, 5);
    }
    catch (...)
    {
        return 0;
    }
}

// kind 0: page menu, kind 1: address menu. All actions are owned by QMenu;
// the caller retains browser-specific navigation and clipboard callbacks.
extern "C" DARKELF_EXPORT int darkelf_qt_context_build(
    void *target, int kind, void *const *icons, int count, unsigned int enabled, void **output) noexcept
{
    try
    {
        if (!ready() || !target || !icons || !output || (kind != 0 && kind != 1)
            || count != (kind == 0 ? 8 : 7))
            return 0;
        auto *menu = static_cast<QMenu *>(target);
        if (!menu->actions().isEmpty())
            return 0;
        for (int i = 0; i < count; ++i)
            if (!icons[i])
                return 0;
        const char *const pageLabels[]{
            "Back", "Forward", "Reload", "Find in Page", "Bookmark Page", "Copy", "Paste", "View Source"
        };
        const char *const addressLabels[]{"Undo", "Redo", "Cut", "Copy", "Paste", "Delete", "Select All"};
        const auto *labels = kind == 0 ? pageLabels : addressLabels;
        for (int i = 0; i < count; ++i)
        {
            if (kind == 0)
            {
                if (i == 3 || i == 5 || i == 7)
                    menu->addSeparator();
                if (i == 5)
                    menu->addSeparator();
            }
            else if (i == 2 || i == 6)
                menu->addSeparator();

            auto *action = menu->addAction(*static_cast<const QIcon *>(icons[i]), QString::fromUtf8(labels[i]));
            action->setEnabled((enabled & (1u << i)) != 0);
            output[i] = action;
        }
        return 1;
    }
    catch (...)
    {
        return 0;
    }
}

// Build the dynamic Script Shield menu from the current policy snapshot.
// No permissions are changed here: existing Python/Rust callbacks own them.
extern "C" DARKELF_EXPORT int darkelf_qt_shield_build(
    void *target, int available, const char *mode, const char *host, const char *permission,
    int javascriptEnabled, void **output, int count) noexcept
{
    try
    {
        if (!ready() || !target || !mode || !host || !permission || !output || count != 8)
            return 0;
        std::fill_n(output, count, nullptr);
        auto *menu = static_cast<QMenu *>(target);
        menu->clear();
        if (!available)
        {
            menu->addAction(QStringLiteral("Unavailable"))->setEnabled(false);
            return 1;
        }

        const auto shieldMode = QString::fromUtf8(mode);
        const auto site = QString::fromUtf8(host);
        const auto sitePermission = QString::fromUtf8(permission);
        const char *const modes[]{"standard", "enhanced", "strict"};
        const char *const modeLabels[]{"Standard", "Enhanced", "Strict (network only)"};
        for (int i = 0; i < 3; ++i)
        {
            auto *action = menu->addAction(QString::fromUtf8(modeLabels[i]));
            action->setCheckable(true);
            action->setChecked(shieldMode == QString::fromUtf8(modes[i]));
            output[i] = action;
        }
        menu->addSeparator();
        menu->addAction(site.isEmpty() ? QStringLiteral("No website selected") : site)->setEnabled(false);
        const bool standard = shieldMode == QStringLiteral("standard");
        if (!site.isEmpty() && !standard && sitePermission == QStringLiteral("blocked"))
            menu->addAction(QStringLiteral("External scripts blocked \u2014 video may not play"))->setEnabled(false);

        if (!javascriptEnabled)
            output[3] = menu->addAction(QStringLiteral("Enable global JavaScript"));
        if (standard)
            menu->addAction(QStringLiteral("Site rules paused in Standard mode"))->setEnabled(false);
        if (!site.isEmpty() && !standard)
        {
            const char *const permissions[]{"default", "temporary", "trusted", "blocked"};
            const char *const labels[]{
                "Use global mode / reset site", "Trust for session (allow scripts)",
                "Trust permanently (allow scripts)", "Block external scripts (may break video)"
            };
            for (int i = 0; i < 4; ++i)
            {
                auto *action = menu->addAction(QString::fromUtf8(labels[i]));
                action->setCheckable(true);
                action->setChecked(sitePermission == QString::fromUtf8(permissions[i]));
                output[4 + i] = action;
            }
        }
        return 1;
    }
    catch (...)
    {
        return 0;
    }
}
