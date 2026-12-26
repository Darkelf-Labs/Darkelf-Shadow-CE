// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

#ifdef _WIN32
#define DARKELF_EXPORT __declspec(dllexport)
#else
#define DARKELF_EXPORT __attribute__((visibility("default")))
#endif
#include <algorithm>
#include <array>
#include <QtCore/QByteArray>
#include <QtCore/QPointer>
#include <QtCore/QTimer>
#include <QtGui/QAction>
#include <QtGui/QColor>
#include <QtGui/QCursor>
#include <QtGui/QIcon>
#include <QtGui/QShowEvent>
#include <QtWidgets/QLineEdit>
#include <QtWidgets/QMainWindow>
#include <QtWidgets/QMenu>
#include <QtWidgets/QProxyStyle>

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

extern "C" int darkelf_qt_menu_align(void *, void *) noexcept;
extern "C" int darkelf_shield_position(void *) noexcept;
extern "C" int darkelf_style_0(void *, const char *, const char *) noexcept;
extern "C" int darkelf_style_1(void *, const char *) noexcept;
extern "C" int darkelf_style_5(void *, const char *, const char *, const char *, const char *, const char *) noexcept;

namespace
{
bool toolbarReady()
{
    auto *app = QApplication::instance();
    return app && QThread::currentThread() == app->thread();
}

class LeftSubmenuStyle final : public QProxyStyle
{
    void drawPrimitive(PrimitiveElement element, const QStyleOption *option,
                       QPainter *painter, const QWidget *widget) const override
    {
        if (element == PE_IndicatorArrowRight && qobject_cast<const QMenu *>(widget)
            && widget->objectName() == QStringLiteral("darkelfToolbarMenu"))
            return;
        QProxyStyle::drawPrimitive(element, option, painter, widget);
    }
};

class AlignedToolbarMenu final : public QMenu
{
public:
    AlignedToolbarMenu(QWidget *parent, QToolButton *button) : QMenu(parent), anchor(button)
    {
        setMinimumWidth(240);
    }

protected:
    void showEvent(QShowEvent *event) override
    {
        QMenu::showEvent(event);
        align();
        QTimer::singleShot(0, this, [this] { align(); });
    }

private:
    void align()
    {
        if (isVisible() && anchor)
            darkelf_qt_menu_align(this, anchor.data());
    }
    QPointer<QToolButton> anchor;
};

class SpacedShieldMenu final : public QMenu
{
public:
    explicit SpacedShieldMenu(QWidget *parent) : QMenu(QStringLiteral("Script Shield"), parent) {}

protected:
    void showEvent(QShowEvent *event) override
    {
        QMenu::showEvent(event);
        darkelf_shield_position(this);
        QTimer::singleShot(0, this, [this] {
            if (isVisible())
                darkelf_shield_position(this);
        });
    }
};

enum IconSlot
{
    Back, Forward, Reload, Bookmark, Find, JavaMenu, Inspector, Shield, Nuke, Settings,
    JavaToolbar, Hotkey, Lock, Clear, IconCount
};

constexpr int toolbarOutputCount = 20;

const QIcon &toolbarIcon(void *const *icons, IconSlot index)
{
    return *static_cast<const QIcon *>(icons[index]);
}
}

extern "C" DARKELF_EXPORT int darkelf_qt_toolbar_menu_theme(
    void *menuPointer, void *shieldPointer, const char *value) noexcept
{
    try
    {
        if (!toolbarReady() || !menuPointer || !shieldPointer || !value)
            return 0;
        const QColor rgb(QString::fromUtf8(value));
        if (!rgb.isValid())
            return 0;
        auto *menu = static_cast<QMenu *>(menuPointer);
        auto *shield = static_cast<QMenu *>(shieldPointer);
        const auto color = rgb.name().toUtf8();
        const auto red = QByteArray::number(rgb.red());
        const auto green = QByteArray::number(rgb.green());
        const auto blue = QByteArray::number(rgb.blue());
        if (darkelf_style_5(menu, color.constData(), red.constData(), green.constData(),
                            blue.constData(), color.constData()) != 1)
            return 0;
        shield->setStyleSheet(menu->styleSheet());
        return 1;
    }
    catch (...)
    {
        return 0;
    }
}

// Icon pointers are borrowed only during this call. QIcon copies and QObject
// parents own everything subsequently used by the toolbar.
extern "C" DARKELF_EXPORT int darkelf_qt_toolbar_build(
    void *target, const char *accent, void *const *icons, int iconCount,
    void **output, int outputCount) noexcept
{
    try
    {
        if (!toolbarReady() || !target || !accent || !icons || !output
            || iconCount != IconCount || outputCount != toolbarOutputCount)
            return 0;
        std::fill_n(output, outputCount, nullptr);
        for (int i = 0; i < iconCount; ++i)
            if (!icons[i])
                return 0;
        const QColor rgb(QString::fromUtf8(accent));
        if (!rgb.isValid())
            return 0;
        const auto color = rgb.name().toUtf8();
        auto *window = static_cast<QMainWindow *>(target);
        if (window->findChild<QToolBar *>(QStringLiteral("DarkelfNativeToolbar"), Qt::FindDirectChildrenOnly))
            return 0;

        auto *toolbar = new QToolBar(window);
        toolbar->setObjectName(QStringLiteral("DarkelfNativeToolbar"));
        auto *menuButton = new QToolButton(toolbar);
        menuButton->setText(QStringLiteral("\u2261"));
        menuButton->setFixedSize(40, 40);
        menuButton->setPopupMode(QToolButton::InstantPopup);
        if (darkelf_style_1(menuButton, color.constData()) != 1)
            return 0;

        auto *menu = new AlignedToolbarMenu(window, menuButton);
        menu->setObjectName(QStringLiteral("darkelfToolbarMenu"));
        auto *style = new LeftSubmenuStyle();
        style->setParent(menu);
        menu->setStyle(style);
        menu->setAttribute(Qt::WA_TranslucentBackground);

        auto *bookmarkAction = menu->addAction(toolbarIcon(icons, Bookmark), QStringLiteral("Bookmarks"));
        auto *findAction = menu->addAction(toolbarIcon(icons, Find), QStringLiteral("Find"));
        menu->addSeparator();
        auto *jsMenuAction = menu->addAction(toolbarIcon(icons, JavaMenu), QStringLiteral("JavaScript"));
        auto *developerAction = menu->addAction(toolbarIcon(icons, Inspector), QStringLiteral("Darkelf Inspector"));
        auto *shield = new SpacedShieldMenu(menu);
        shield->setAttribute(Qt::WA_TranslucentBackground, true);
        shield->setIcon(toolbarIcon(icons, Shield));
        menu->addMenu(shield);
        menu->addSeparator();

        // Preserve the palette button as a hidden compatibility widget.
        auto *colorButton = new QToolButton(toolbar);
        colorButton->setPopupMode(QToolButton::InstantPopup);
        colorButton->hide();

        menu->addSeparator();
        auto *nukeMenuAction = menu->addAction(toolbarIcon(icons, Nuke), QStringLiteral("Nuke Browser"));
        menuButton->setMenu(menu);
        auto *backAction = new QAction(toolbarIcon(icons, Back), QStringLiteral("Back"), window);
        auto *forwardAction = new QAction(toolbarIcon(icons, Forward), QStringLiteral("Forward"), window);
        auto *reloadAction = new QAction(toolbarIcon(icons, Reload), QStringLiteral("Reload"), window);
        auto *javaAction = new QAction(toolbarIcon(icons, JavaToolbar), QStringLiteral("JavaScript"), window);
        javaAction->setCheckable(true);
        javaAction->setChecked(true);
        javaAction->setToolTip(QStringLiteral("Enable/Disable JavaScript globally"));
        auto *nukeAction = new QAction(toolbarIcon(icons, Nuke), QStringLiteral("Nuke"), window);
        menu->addSeparator();
        auto *settingsAction = menu->addAction(toolbarIcon(icons, Settings), QStringLiteral("Settings"));

        for (auto *action : {backAction, forwardAction, reloadAction})
            toolbar->addAction(action);
        toolbar->addSeparator();

        auto *address = new QLineEdit(toolbar);
        address->setContextMenuPolicy(Qt::CustomContextMenu);
        address->setPlaceholderText(QStringLiteral("Search or enter URL"));
        auto *lockAction = address->addAction(toolbarIcon(icons, Lock), QLineEdit::LeadingPosition);
        lockAction->setVisible(false);
        auto *clearAction = address->addAction(toolbarIcon(icons, Clear), QLineEdit::TrailingPosition);
        clearAction->setVisible(false);
        QObject::connect(clearAction, &QAction::triggered, address, &QLineEdit::clear);
        QObject::connect(address, &QLineEdit::textChanged, clearAction, [clearAction](const QString &text) {
            clearAction->setVisible(!text.isEmpty());
        });
        if (darkelf_style_0(address, color.constData(), color.constData()) != 1)
            return 0;
        toolbar->addWidget(address);

        auto *hotkeyAction = new QAction(toolbarIcon(icons, Hotkey), QStringLiteral("Hotkeys"), window);
        auto *bookmarkButton = new QToolButton(toolbar);
        bookmarkButton->setIcon(toolbarIcon(icons, Bookmark));
        bookmarkButton->setToolTip(QStringLiteral("Bookmark Current Page"));
        bookmarkButton->setCursor(Qt::PointingHandCursor);
        bookmarkButton->setFixedSize(36, 36);
        toolbar->addWidget(bookmarkButton);
        toolbar->addWidget(menuButton);

        std::array<QToolButton *, 3> navigationButtons{};
        int index = 0;
        for (auto *action : {backAction, forwardAction, reloadAction})
        {
            auto *button = qobject_cast<QToolButton *>(toolbar->widgetForAction(action));
            if (!button)
                return 0;
            navigationButtons[index++] = button;
            button->setProperty("darkelfPhase1Role", QStringLiteral("navigation"));
        }
        bookmarkButton->setProperty("darkelfPhase1Role", QStringLiteral("bookmark"));
        toolbar->setProperty("darkelfPhase1Requested", true);
        const bool styled = darkelf_qt_toolbar_configure(toolbar) == 1
            && toolbar->property("darkelfPhase1Applied").toBool();
        toolbar->setProperty("darkelfPhase1Requested", false);
        for (auto *button : navigationButtons)
            button->setProperty("darkelfPhase1Role", QVariant());
        bookmarkButton->setProperty("darkelfPhase1Role", QVariant());
        if (!styled || darkelf_qt_toolbar_menu_theme(menu, shield, color.constData()) != 1)
            return 0;
        toolbar->addSeparator();

        const std::array<void *, toolbarOutputCount> result{
            toolbar, menuButton, shield, colorButton, backAction, forwardAction, reloadAction,
            bookmarkAction, findAction, jsMenuAction, developerAction, nukeMenuAction, settingsAction,
            javaAction, nukeAction, address, lockAction, clearAction, hotkeyAction, bookmarkButton
        };
        std::copy(result.begin(), result.end(), output);
        return 1;
    }
    catch (...)
    {
        return 0;
    }
}
