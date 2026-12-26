// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

#include <array>
#include <stdexcept>

#include <QtCore/QThread>
#include <QtCore/QVariant>
#include <QtGui/QAction>
#include <QtGui/QColor>
#include <QtGui/QMouseEvent>
#include <QtWidgets/QApplication>
#include <QtWidgets/QFrame>
#include <QtWidgets/QGridLayout>
#include <QtWidgets/QHBoxLayout>
#include <QtWidgets/QLabel>
#include <QtWidgets/QPushButton>
#include <QtWidgets/QScrollArea>
#include <QtWidgets/QSizePolicy>
#include <QtWidgets/QVBoxLayout>

#ifdef _WIN32
#define DARKELF_EXPORT __declspec(dllexport)
#else
#define DARKELF_EXPORT __attribute__((visibility("default")))
#endif

extern "C" int darkelf_settings_static(void *, int) noexcept;
extern "C" int darkelf_settings_header(void *, const char *, const char *) noexcept;
extern "C" int darkelf_settings_row(void *, const char *, const char *, void *, void **) noexcept;
extern "C" int darkelf_badge_create(void *, const char *, void **) noexcept;
extern "C" int darkelf_settings_badge(void *, void *, const char *) noexcept;
extern "C" int darkelf_settings_quantum_badge(void *, const char *) noexcept;
extern "C" int darkelf_settings_quantum_badge_color(void *, const char *) noexcept;
extern "C" int darkelf_settings_chip(void *, const char *, const char *, void **) noexcept;
extern "C" int darkelf_settings_chip_color(void *, void *, const char *) noexcept;
extern "C" int darkelf_settings_accent(void *, const char *) noexcept;
extern "C" int darkelf_ui_sheet(void *, int, const char *const *, int) noexcept;

namespace
{
constexpr int privacyPage = 0;
constexpr int quantumPage = 1;
constexpr int aboutPage = 2;
constexpr int appearancePage = 3;

bool guiThread()
{
    auto *app = QApplication::instance();
    return app && QThread::currentThread() == app->thread();
}

void require(int result)
{
    if (result != 1)
        throw std::runtime_error("Native settings page construction or styling failed");
}

template<typename... Args>
void sheet(QWidget *widget, int id, Args... args)
{
    const char *values[] = {args...};
    require(darkelf_ui_sheet(widget, id, values, sizeof...(args)));
}

QLabel *label(QWidget *parent, const char *text, int style)
{
    auto *result = new QLabel(QString::fromUtf8(text), parent);
    require(darkelf_settings_static(result, style));
    return result;
}

void cardAccent(QFrame *card, const QColor &color)
{
    card->setStyleSheet(QStringLiteral(
        "QFrame#SettingsCard{background:qlineargradient(x1:0,y1:0,x2:0,y2:1,"
        "stop:0 #121821,stop:1 #0D1219);border:1px solid rgba(%1,%2,%3,.18);border-radius:22px;}")
        .arg(color.red()).arg(color.green()).arg(color.blue()));
}

QVBoxLayout *card(QVBoxLayout *parent, const char *title, const QColor &color)
{
    auto *frame = new QFrame(parent->parentWidget());
    frame->setObjectName(QStringLiteral("SettingsCard"));
    cardAccent(frame, color);
    auto *layout = new QVBoxLayout(frame);
    layout->setContentsMargins(24, 24, 24, 24);
    layout->setSpacing(18);
    if (*title)
        layout->addWidget(label(frame, title, 17));
    parent->addWidget(frame);
    return layout;
}

QVBoxLayout *scrollPage(QWidget *page, int kind)
{
    auto *root = new QVBoxLayout(page);
    root->setContentsMargins(0, 0, 0, 0);
    auto *scroll = new QScrollArea(page);
    scroll->setWidgetResizable(true);
    scroll->setFrameShape(QFrame::NoFrame);
    if (kind == aboutPage || kind == appearancePage)
        scroll->setHorizontalScrollBarPolicy(Qt::ScrollBarAlwaysOff);
    const int styles[] = {5, 6, 7, 13};
    require(darkelf_settings_static(scroll, styles[kind]));
    auto *container = new QWidget(scroll);
    auto *layout = new QVBoxLayout(container);
    if (kind == aboutPage)
    {
        layout->setContentsMargins(12, 8, 12, 20);
        auto *content = new QWidget(container);
        content->setSizePolicy(QSizePolicy::Expanding, QSizePolicy::Preferred);
        layout->addWidget(content, 1);
        layout = new QVBoxLayout(content);
        layout->setContentsMargins(0, 0, 0, 0);
        layout->setSpacing(24);
    }
    else if (kind == appearancePage)
    {
        layout->setContentsMargins(0, 0, 8, 0);
        layout->setSpacing(14);
    }
    else
    {
        layout->setContentsMargins(22, 12, 22, 32);
        layout->setSpacing(32);
    }
    scroll->setWidget(container);
    root->addWidget(scroll);
    return layout;
}

void header(QVBoxLayout *layout, const char *title, const char *subtitle)
{
    auto *widget = new QWidget(layout->parentWidget());
    require(darkelf_settings_header(widget, title, subtitle));
    layout->addWidget(widget);
}

void divider(QVBoxLayout *layout)
{
    auto *frame = new QFrame(layout->parentWidget());
    frame->setFrameShape(QFrame::HLine);
    require(darkelf_settings_static(frame, 3));
    layout->addWidget(frame);
}

struct Status
{
    const char *name;
    const char *initial;
    const char *title;
    const char *description;
};

template<std::size_t N>
void statuses(QVBoxLayout *parent, const std::array<Status, N> &items, const QColor &accent)
{
    const auto color = accent.name().toUtf8();
    bool first = true;
    for (const auto &item : items)
    {
        if (!first)
            divider(parent);
        first = false;
        auto *row = new QFrame(parent->parentWidget());
        auto *badge = new QFrame(row);
        badge->setObjectName(QStringLiteral("DarkelfNativeStatusBadge"));
        void *out[2] = {};
        require(darkelf_badge_create(badge, item.initial, out));
        auto *dot = static_cast<QLabel *>(out[0]);
        auto *value = static_cast<QLabel *>(out[1]);
        dot->setObjectName(QStringLiteral("DarkelfNativeStatusDot"));
        value->setObjectName(QString::fromLatin1(item.name));
        value->setTextFormat(Qt::PlainText);
        require(darkelf_settings_badge(badge, dot, color.constData()));
        void *description = nullptr;
        require(darkelf_settings_row(row, item.title, item.description, badge, &description));
        if (QString::fromLatin1(item.name) == QStringLiteral("profile_badge"))
            static_cast<QLabel *>(description)->setObjectName(QStringLiteral("profile_description"));
        parent->addWidget(row);
    }
}

void buildPrivacy(QWidget *page, const QColor &accent)
{
    auto *layout = scrollPage(page, privacyPage);
    header(layout, "Privacy & Security", "Session privacy and configured protections.");
    statuses(card(layout, "Browser Security", accent), std::array<Status, 4>{{
        {"javascript_badge", "Enabled", "JavaScript", "JavaScript setting for this profile."},
        {"fp_badge", "Smart", "Fingerprint Defense", "Smart Canvas adapts protection by site, with compatibility exceptions."},
        {"https_badge", "Preferred", "HTTPS", "HTTPS preferred for addresses entered without a scheme."},
        {"webrtc_badge", "Configured", "WebRTC", "Native/JavaScript blocking; compatibility exceptions apply."}
    }}, accent);
    statuses(card(layout, "Private Browsing", accent), std::array<Status, 6>{{
        {"cookies_badge", "Checking", "Cookies", "Cookie persistence follows the active profile setting."},
        {"cache_badge", "Checking", "HTTP Cache", "Cache storage follows the active profile setting."},
        {"history_badge", "Disabled", "Browsing History", "Session browsing traces are cleared on normal exit."},
        {"profile_badge", "Checking", "Browser Profile", "Current profile mode."},
        {"bookmarks_badge", "Session", "Bookmarks", "Session-only bookmarks stored in memory."},
        {"quantum_badge", "Active", "Darkelf Quantum", "Session seeds, hash chaining and runtime health checks."}
    }}, accent);
    statuses(card(layout, "Network Protection", accent), std::array<Status, 3>{{
        {"tracker_badge", "Active", "Tracker Blocking", "EasyList and heuristic filtering."},
        {"referrer_badge", "Protected", "Referrer Protection", "Limit cross-site information leakage."},
        {"miniai_badge", "Monitoring", "MiniAI Sentinel", "Real-time network monitoring."}
    }}, accent);
    statuses(card(layout, "Content Filtering", accent), std::array<Status, 2>{{
        {"rules_badge", "Loaded", "Network Rules", "Tracker and advertising filter lists."},
        {"rule_count_badge", "0", "Rules Loaded", "Current active filter rules."}
    }}, accent);
}

void buildQuantum(QWidget *page, const QColor &accent)
{
    auto *layout = scrollPage(page, quantumPage);
    header(layout, "Darkelf Quantum", "Session state, runtime health and watchdog checks.");
    statuses(card(layout, "Runtime Health", accent), std::array<Status, 4>{{
        {"status_badge", "Active", "Quantum Engine", "Current Quantum runtime status."},
        {"watchdog_badge", "Healthy", "Watchdog", "Checks Quantum session-state health."},
        {"integrity_badge", "Checking", "Integrity", "Checks chain presence and session-state consistency."},
        {"session_badge", "Checking", "Session", "Current Quantum session state."}
    }}, accent);
    statuses(card(layout, "Session Statistics", accent), std::array<Status, 5>{{
        {"generation_badge", "0", "Generation", "Current Quantum generation."},
        {"rekeys_badge", "0", "Rekeys", "Quantum runtime resets."},
        {"requests_badge", "0", "Observed Requests", "Requests recorded by Quantum."},
        {"tabs_badge", "0", "Tracked Seeds", "Tracked session and tab seeds."},
        {"seed_age_badge", "0s", "Session Age", "Age of the active Quantum seed."}
    }}, accent);

    auto *monitor = card(layout, "Runtime Monitoring", accent);
    struct Row { const char *title; const char *description; };
    constexpr std::array<Row, 4> monitoring{{
        {"Watchdog Monitoring", "Checks Quantum runtime state."},
        {"Automatic Recovery", "Reinitializes missing or invalid session state when possible."},
        {"Chain Monitoring", "Checks that session chain state exists."},
        {"Bounded Memory", "Session-only bounded Quantum memory."}
    }};
    const auto color = accent.name().toUtf8();
    bool first = true;
    for (const auto &item : monitoring)
    {
        if (!first)
            divider(monitor);
        first = false;
        auto *row = new QFrame(monitor->parentWidget());
        row->setObjectName(QStringLiteral("DarkelfNativeQuantumStaticRow"));
        void *description = nullptr;
        require(darkelf_settings_row(row, item.title, item.description, nullptr, &description));
        require(darkelf_settings_quantum_badge(row, color.constData()));
        monitor->addWidget(row);
    }

    auto *defenses = card(layout, "Quantum Defenses", accent);
    auto *description = label(defenses->parentWidget(),
        "Darkelf Quantum uses SHA3 hash chaining, per-tab seeds, bounded "
        "session state and watchdog health checks. Its state is kept in "
        "memory and cleared when the session ends.", 2);
    description->setWordWrap(true);
    defenses->addWidget(description);
    layout->addStretch();
}

QFrame *chip(QWidget *parent, const char *text, const char *accent)
{
    auto *frame = new QFrame(parent);
    frame->setObjectName(QStringLiteral("DarkelfNativeSettingsChip"));
    void *out = nullptr;
    require(darkelf_settings_chip(frame, text, accent, &out));
    static_cast<QLabel *>(out)->setObjectName(QStringLiteral("DarkelfNativeChipLabel"));
    return frame;
}

void buildAbout(QWidget *page, const QColor &accent)
{
    auto *layout = scrollPage(page, aboutPage);
    header(layout, "About", "Darkelf Shadow Privacy Browser");
    auto *about = card(layout, "", accent);
    auto *logo = new QLabel(about->parentWidget());
    logo->setObjectName(QStringLiteral("DarkelfSettingsLogo"));
    logo->setAlignment(Qt::AlignCenter);
    about->addWidget(logo);
    auto *title = label(about->parentWidget(), "Darkelf Shadow", 8);
    title->setAlignment(Qt::AlignCenter);
    about->addWidget(title);
    const auto color = accent.name().toUtf8();
    auto *badges = new QHBoxLayout();
    badges->addStretch();
    // Python still provides the existing release version text.
    auto *versionChip = chip(about->parentWidget(), "Version", color.constData());
    badges->addWidget(versionChip);
    badges->addWidget(chip(about->parentWidget(), "LGPL-3.0", color.constData()));
    auto *version = versionChip->findChild<QLabel *>(QStringLiteral("DarkelfNativeChipLabel"));
    version->setProperty("darkelfVersionChip", true);
    badges->addStretch();
    about->addLayout(badges);
    about->addSpacing(8);
    auto *description = label(about->parentWidget(),
        "Darkelf Shadow is a privacy browser built on Qt WebEngine, with "
        "tracker filtering, Smart Canvas, WebRTC defenses and MiniAI Sentinel. "
        "PyPI uses off-the-record browsing; the macOS app uses a named profile "
        "with website-storage cleanup on normal exit.", 9);
    description->setWordWrap(true);
    about->addWidget(description);

    auto *features = card(layout, "Protection Features", accent);
    auto *flow = new QGridLayout();
    flow->setHorizontalSpacing(8);
    flow->setVerticalSpacing(8);
    constexpr std::array<const char *, 6> featureNames{{
        "Private Mode", "Tracker Block", "HTTPS", "Fingerprints", "WebRTC Block", "MiniAI Sentinel"
    }};
    for (int index = 0; index < static_cast<int>(featureNames.size()); ++index)
        flow->addWidget(chip(features->parentWidget(), featureNames[index], color.constData()), index / 3, index % 3);
    features->addLayout(flow);

    auto *resources = card(layout, "Resources", accent);
    auto *grid = new QGridLayout();
    grid->setHorizontalSpacing(8);
    grid->setVerticalSpacing(8);
    struct Resource { const char *text; const char *url; };
    constexpr std::array<Resource, 4> links{{
        {"GitHub", "https://github.com/Darkelf-Labs/Darkelf-Shadow-CE"},
        {"PyPI", "https://pypi.org/project/darkelf-shadow/"},
        {"Report Issue", "https://github.com/Darkelf-Labs/Darkelf-Shadow-CE/issues"},
        {"License", "https://www.gnu.org/licenses/lgpl-3.0.html"}
    }};
    for (int index = 0; index < static_cast<int>(links.size()); ++index)
    {
        const auto &link = links[index];
        auto *button = new QPushButton(QString::fromLatin1(link.text), resources->parentWidget());
        button->setObjectName(QStringLiteral("DarkelfSettingsResource"));
        button->setProperty("darkelfResourceUrl", QString::fromLatin1(link.url));
        button->setCursor(Qt::PointingHandCursor);
        sheet(button, 36, color.constData());
        grid->addWidget(button, index / 2, index % 2);
    }
    resources->addLayout(grid);
    auto *footer = label(layout->parentWidget(), "\xc2\xa9 2025 Dr. Kevin Moore \xe2\x80\xa2 Darkelf Project \xe2\x80\xa2 Shadow Edition", 10);
    footer->setAlignment(Qt::AlignCenter);
    layout->addWidget(footer);
    layout->addStretch();
}

class ThemeFrame final : public QFrame
{
public:
    ThemeFrame(QWidget *parent, const char *name, const std::array<const char *, 3> &colors)
        : QFrame(parent), selection(new QAction(this))
    {
        setObjectName(QStringLiteral("DarkelfNativeThemeCard"));
        selection->setObjectName(QStringLiteral("DarkelfNativeThemeAction"));
        selection->setProperty("darkelfTheme", QString::fromLatin1(name));
        setCursor(Qt::PointingHandCursor);
        setMinimumSize(0, 128);
        setMaximumHeight(142);
        setSizePolicy(QSizePolicy::Expanding, QSizePolicy::Preferred);
        require(darkelf_settings_static(this, 11));
        auto *layout = new QVBoxLayout(this);
        layout->setContentsMargins(12, 12, 12, 12);
        auto *preview = new QFrame(this);
        preview->setMinimumHeight(70);
        sheet(preview, 34, colors[0], colors[1], colors[2]);
        layout->addWidget(preview);
        layout->addWidget(label(this, name, 12));
    }

protected:
    void mousePressEvent(QMouseEvent *event) override
    {
        if (event->button() == Qt::LeftButton)
            selection->trigger();
        QFrame::mousePressEvent(event);
    }

private:
    QAction *selection;
};

void buildAppearance(QWidget *page, const QColor &accent)
{
    auto *layout = scrollPage(page, appearancePage);
    layout->addWidget(label(layout->parentWidget(), "Appearance", 14));
    layout->addWidget(label(layout->parentWidget(), "Customize Darkelf's appearance.", 15));
    auto *accentCard = card(layout, "Accent Color", accent);
    auto *colorGrid = new QGridLayout();
    colorGrid->setHorizontalSpacing(8);
    colorGrid->setVerticalSpacing(10);
    constexpr std::array<const char *, 10> colors{{
        "#A855F7", "#3B82F6", "#10B981", "#EF4444", "#F97316",
        "#06B6D4", "#EC4899", "#EAB308", "#8B5CF6", "#14B8A6"
    }};
    for (int index = 0; index < static_cast<int>(colors.size()); ++index)
    {
        auto *button = new QPushButton(accentCard->parentWidget());
        button->setObjectName(QStringLiteral("DarkelfNativeAccentButton"));
        button->setProperty("darkelfColor", QString::fromLatin1(colors[index]));
        button->setAccessibleName(QString::fromLatin1(colors[index]));
        require(darkelf_settings_accent(button, colors[index]));
        colorGrid->addWidget(button, index / 5, index % 5, Qt::AlignCenter);
    }
    accentCard->addLayout(colorGrid);

    auto *themeCard = card(layout, "Background", accent);
    auto *grid = new QGridLayout();
    grid->setHorizontalSpacing(10);
    grid->setVerticalSpacing(10);
    struct Theme { const char *name; std::array<const char *, 3> colors; };
    constexpr std::array<Theme, 6> themes{{
        {"Aurora", {"#2E026D", "#A855F7", "#34D399"}},
        {"Nebula", {"#000428", "#004e92", "#8E2DE2"}},
        {"Void", {"#050505", "#111111", "#2b2b2b"}},
        {"Matrix", {"#031403", "#0B6E4F", "#00ff66"}},
        {"Circuit", {"#07131F", "#0F4C81", "#4ADEDE"}},
        {"Graded", {"#1f2937", "#374151", "#9ca3af"}}
    }};
    for (int index = 0; index < static_cast<int>(themes.size()); ++index)
        grid->addWidget(new ThemeFrame(themeCard->parentWidget(), themes[index].name, themes[index].colors),
                        index / 2, index % 2);
    themeCard->addLayout(grid);
    layout->addStretch();
}

void updateAccent(QWidget *page, int kind, const QColor &accent)
{
    const auto color = accent.name().toUtf8();
    for (auto *frame : page->findChildren<QFrame *>(QStringLiteral("SettingsCard")))
        cardAccent(frame, accent);
    for (auto *badge : page->findChildren<QFrame *>(QStringLiteral("DarkelfNativeStatusBadge")))
    {
        auto *dot = badge->findChild<QLabel *>(QStringLiteral("DarkelfNativeStatusDot"), Qt::FindDirectChildrenOnly);
        require(dot ? darkelf_settings_badge(badge, dot, color.constData()) : 0);
    }
    for (auto *row : page->findChildren<QFrame *>(QStringLiteral("DarkelfNativeQuantumStaticRow")))
        require(darkelf_settings_quantum_badge_color(row, color.constData()));
    for (auto *frame : page->findChildren<QFrame *>(QStringLiteral("DarkelfNativeSettingsChip")))
    {
        auto *value = frame->findChild<QLabel *>(QStringLiteral("DarkelfNativeChipLabel"), Qt::FindDirectChildrenOnly);
        require(value ? darkelf_settings_chip_color(frame, value, color.constData()) : 0);
    }
    for (auto *button : page->findChildren<QPushButton *>(QStringLiteral("DarkelfSettingsResource")))
        sheet(button, 36, color.constData());
    for (auto *frame : page->findChildren<QFrame *>(QStringLiteral("DarkelfNativeThemeCard")))
    {
        require(darkelf_settings_static(frame, 11));
        auto style = frame->styleSheet();
        style.replace(QStringLiteral("border:2px solid #A855F7;"),
                      QStringLiteral("border:2px solid %1;").arg(accent.name()));
        frame->setStyleSheet(style);
    }
    if (kind == appearancePage)
        sheet(page, 35, color.constData());
}
}

extern "C" DARKELF_EXPORT int darkelf_settings_page_build(void *target, int kind, const char *value) noexcept
{
    try
    {
        if (!guiThread() || !target || !value || kind < privacyPage || kind > appearancePage)
            return 0;
        auto *page = static_cast<QWidget *>(target);
        const QColor accent(QString::fromUtf8(value));
        if (page->layout() || !accent.isValid())
            return 0;

        switch (kind)
        {
        case privacyPage: buildPrivacy(page, accent); break;
        case quantumPage: buildQuantum(page, accent); break;
        case aboutPage: buildAbout(page, accent); break;
        case appearancePage: buildAppearance(page, accent); break;
        default: return 0;
        }
        page->setProperty("darkelfSettingsPageKind", kind);
        updateAccent(page, kind, accent);
        return 1;
    }
    catch (...)
    {
        return 0;
    }
}

extern "C" DARKELF_EXPORT int darkelf_settings_page_accent(void *target, const char *value) noexcept
{
    try
    {
        if (!guiThread() || !target || !value)
            return 0;
        auto *page = static_cast<QWidget *>(target);
        const QColor accent(QString::fromUtf8(value));
        const auto kindValue = page->property("darkelfSettingsPageKind");
        if (!kindValue.isValid() || !accent.isValid())
            return 0;
        const int kind = kindValue.toInt();
        if (kind < privacyPage || kind > appearancePage)
            return 0;
        updateAccent(page, kind, accent);
        return 1;
    }
    catch (...)
    {
        return 0;
    }
}
