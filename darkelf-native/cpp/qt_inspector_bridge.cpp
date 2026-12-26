// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

#include <array>
#include <stdexcept>
#include <utility>

#include <QtCore/QByteArray>
#include <QtCore/QJsonArray>
#include <QtCore/QJsonDocument>
#include <QtCore/QList>
#include <QtCore/QThread>
#include <QtGui/QColor>
#include <QtGui/QCursor>
#include <QtGui/QFont>
#include <QtWidgets/QApplication>
#include <QtWidgets/QFrame>
#include <QtWidgets/QGridLayout>
#include <QtWidgets/QHBoxLayout>
#include <QtWidgets/QLabel>
#include <QtWidgets/QLineEdit>
#include <QtWidgets/QPlainTextEdit>
#include <QtWidgets/QPushButton>
#include <QtWidgets/QScrollArea>
#include <QtWidgets/QSplitter>
#include <QtWidgets/QTabWidget>
#include <QtWidgets/QVBoxLayout>

#ifdef _WIN32
#define DARKELF_EXPORT __declspec(dllexport)
#else
#define DARKELF_EXPORT __attribute__((visibility("default")))
#endif

extern "C" int darkelf_ui_sheet(void *, int, const char *const *, int) noexcept;

namespace
{
constexpr auto panel = "#0b0f14";
constexpr auto panel2 = "#0f1720";
constexpr auto cardColor = "#111827";
constexpr auto border = "#243244";
constexpr auto foreground = "#e8f0ff";
constexpr auto muted = "#8f9bad";

bool onGuiThread()
{
    auto *app = QApplication::instance();
    return app && (QThread::currentThread() == app->thread());
}

template<typename... Args>
void sheet(QWidget *widget, int id, Args... args)
{
    const char *values[] = {args...};
    if (darkelf_ui_sheet(widget, id, values, sizeof...(args)) != 1)
        throw std::runtime_error("Darkelf Inspector stylesheet failed");
}

QLabel *label(const QString &text, QWidget *parent = nullptr)
{
    auto *result = new QLabel(parent);
    result->setTextFormat(Qt::PlainText);
    result->setText(text);
    return result;
}

QLabel *sectionTitle(const QString &title, const QString &subtitle, QWidget *parent)
{
    auto *result = label(title + QStringLiteral("\n") + subtitle, parent);
    sheet(result, 20, foreground, "Arial");
    return result;
}

QFrame *outerCard(QWidget *parent)
{
    auto *card = new QFrame(parent);
    card->setObjectName(QStringLiteral("DarkelfCard"));
    card->setFrameShape(QFrame::NoFrame);
    sheet(card, 21, panel, border);
    return card;
}

QString labelStyle(const char *color, int size, int weight)
{
    return QStringLiteral("color: %1; font-size: %2px; font-weight: %3; "
                          "background: transparent; border: none;")
        .arg(QString::fromLatin1(color)).arg(size).arg(weight);
}

QVBoxLayout *infoCard(QWidget *parent, const QString &title, QFrame *&card)
{
    card = outerCard(parent);
    auto *layout = new QVBoxLayout(card);
    layout->setContentsMargins(10, 8, 10, 8);
    layout->setSpacing(4);
    auto *heading = label(title, card);
    heading->setWordWrap(true);
    heading->setStyleSheet(labelStyle(foreground, 14, 600));
    layout->addWidget(heading);
    return layout;
}

struct CardGrid
{
    QWidget *content;
    QGridLayout *layout;
};

CardGrid scrollGrid(QWidget *tab, const QString &title, const QString &subtitle, int columns)
{
    auto *outer = new QVBoxLayout(tab);
    outer->setContentsMargins(12, 10, 12, 10);
    outer->setSpacing(6);
    outer->addWidget(sectionTitle(title, subtitle, tab));
    auto *scroll = new QScrollArea(tab);
    scroll->setWidgetResizable(true);
    scroll->setFrameShape(QFrame::NoFrame);
    scroll->setHorizontalScrollBarPolicy(Qt::ScrollBarAlwaysOff);
    scroll->setVerticalScrollBarPolicy(Qt::ScrollBarAsNeeded);
    auto *content = new QWidget(scroll);
    auto *grid = new QGridLayout(content);
    grid->setContentsMargins(2, 2, 2, 2);
    grid->setHorizontalSpacing(8);
    grid->setVerticalSpacing(8);
    for (int column = 0; column < columns; ++column)
        grid->setColumnStretch(column, 1);
    scroll->setWidget(content);
    outer->addWidget(scroll, 1);
    return {content, grid};
}

struct Shortcut
{
    QString keys;
    QString description;
};

struct ShortcutCategory
{
    QString name;
    QList<Shortcut> entries;
};

QString displayKeys(QString keys, bool mac)
{
    const auto primary = mac ? QStringLiteral("\u2318") : QStringLiteral("Ctrl");
    keys.replace(QStringLiteral("Primary"), primary);
    keys.replace(QStringLiteral("Qt Ctrl"), primary);
    keys.replace(QStringLiteral("Shift"), mac ? QStringLiteral("\u21e7") : QStringLiteral("Shift"));
    keys.replace(QStringLiteral("Alt"), mac ? QStringLiteral("\u2325") : QStringLiteral("Alt"));
    return keys;
}

bool parseRegistry(const char *json, bool mac, QList<ShortcutCategory> &categories)
{
    if (!json)
        return false;
    QJsonParseError error;
    const auto document = QJsonDocument::fromJson(QByteArray(json), &error);
    if (error.error != QJsonParseError::NoError || !document.isArray())
        return false;
    for (const auto &value : document.array())
    {
        if (!value.isArray())
            return false;
        const auto row = value.toArray();
        if (row.size() != 3 || !row[0].isString() || !row[1].isString() || !row[2].isString())
            return false;
        auto name = row[0].toString();
        if (name == QStringLiteral("Snapshots") || name == QStringLiteral("Window"))
            name = QStringLiteral("Window & Snapshots");
        if (name.isEmpty() || row[1].toString().isEmpty() || row[2].toString().isEmpty())
            return false;
        ShortcutCategory *category = nullptr;
        for (auto &candidate : categories)
        {
            if (candidate.name == name)
            {
                category = &candidate;
                break;
            }
        }
        if (!category)
        {
            categories.append(ShortcutCategory{name, {}});
            category = &categories.last();
        }
        category->entries.append(Shortcut{displayKeys(row[1].toString(), mac), row[2].toString()});
    }
    if (categories.isEmpty())
        return false;
    if (mac)
    {
        const ShortcutCategory application{
            QStringLiteral("Application"),
            {{QStringLiteral("\u2318 Q"), QStringLiteral("Quit")},
             {QStringLiteral("\u2318 ,"), QStringLiteral("Settings")},
             {QStringLiteral("\u2318 H"), QStringLiteral("Hide")},
             {QStringLiteral("\u2318 \u2325 H"), QStringLiteral("Hide others")}}
        };
        for (auto &candidate : categories)
        {
            if (candidate.name == application.name)
            {
                candidate = application;
                return true;
            }
        }
        categories.append(application);
    }
    return true;
}

using Stat = std::pair<const char *, const char *>;
constexpr std::array<Stat, 9> quantumStats{{
    {"Status", "q_status"}, {"Generation", "q_generation"}, {"Requests", "q_requests"},
    {"Observed", "q_observed"}, {"Rekeys", "q_rekeys"}, {"Seed Age", "q_seed_age"},
    {"Runtime", "q_runtime"}, {"Health", "q_health"}, {"Chain", "q_chain_short"}
}};
constexpr std::array<Stat, 11> miniaiStats{{
    {"State", "ai_state"}, {"Threat Score", "ai_threat"}, {"Trackers", "ai_trackers"},
    {"Intrusions", "ai_intrusions"}, {"Fingerprinting", "ai_fingerprint"}, {"Malware", "ai_malware"},
    {"Exploits", "ai_exploits"}, {"Unique Domains", "ai_domains"},
    {"Lockdown", "ai_lockdown"}, {"Panic Mode", "ai_panic"}, {"Uptime", "ai_uptime"}
}};

template<std::size_t N>
void dashboard(QWidget *tab, const std::array<Stat, N> &stats, bool miniai)
{
    auto *layout = new QVBoxLayout(tab);
    layout->setContentsMargins(12, 12, 12, 12);
    layout->setSpacing(10);
    layout->addWidget(sectionTitle(
        miniai ? QStringLiteral("MiniAI") : QStringLiteral("Darkelf Quantum"),
        miniai ? QStringLiteral("Threat Intelligence Dashboard") : QStringLiteral("Runtime Telemetry Dashboard"),
        tab));
    auto *surface = outerCard(tab);
    auto *grid = new QGridLayout(surface);
    grid->setContentsMargins(14, 14, 14, 14);
    grid->setHorizontalSpacing(14);
    grid->setVerticalSpacing(14);

    for (int index = 0; index < static_cast<int>(N); ++index)
    {
        const auto &[title, name] = stats[static_cast<std::size_t>(index)];
        auto *card = new QFrame(surface);
        sheet(card, miniai ? 31 : 28, cardColor, border);
        auto *column = new QVBoxLayout(card);
        column->setContentsMargins(10, 8, 10, 8);
        column->setSpacing(4);
        auto *titleLabel = label(QString::fromLatin1(title), card);
        sheet(titleLabel, miniai ? 32 : 29, muted);
        auto *valueLabel = label(miniai ? QStringLiteral("0") : QStringLiteral("--"), card);
        valueLabel->setObjectName(QString::fromLatin1(name));
        sheet(valueLabel, miniai ? 33 : 30, foreground);
        column->addWidget(titleLabel);
        column->addWidget(valueLabel);
        column->addStretch();
        const int row = index / 3;
        const int col = index % 3;
        if (miniai)
            grid->addWidget(card, row, 2 * col + (row == 3 ? 1 : 0), 1, 2);
        else
            grid->addWidget(card, row, col);
    }

    if (miniai)
        for (int col = 0; col < 6; ++col)
            grid->setColumnStretch(col, 1);

    layout->addWidget(surface);
    if (!miniai)
    {
        auto *chainCard = outerCard(tab);
        auto *chainLayout = new QVBoxLayout(chainCard);
        chainLayout->setContentsMargins(12, 12, 12, 12);
        chainLayout->setSpacing(8);
        chainLayout->addWidget(sectionTitle(QStringLiteral("Quantum Chain"),
                                           QStringLiteral("Current post-quantum chain"), chainCard));
        auto *chain = new QPlainTextEdit(chainCard);
        chain->setObjectName(QStringLiteral("quantum_chain"));
        chain->setReadOnly(true);
        chain->setContextMenuPolicy(Qt::NoContextMenu);
        chain->setMaximumHeight(90);
        chain->setPlainText(QStringLiteral("Unavailable"));
        sheet(chain, 24, panel, border, foreground);
        chainLayout->addWidget(chain);
        layout->addWidget(chainCard);
    }
    layout->addStretch();
}
}

extern "C" DARKELF_EXPORT int darkelf_inspector_dashboard(void *target, int kind) noexcept
{
    try
    {
        if (!onGuiThread() || !target || (kind != 0 && kind != 1))
            return 0;
        auto *tab = static_cast<QWidget *>(target);
        if (tab->layout())
            return 0;
        if (kind == 0)
            dashboard(tab, quantumStats, false);
        else
            dashboard(tab, miniaiStats, true);
        return 1;
    }
    catch (...)
    {
        return 0;
    }
}

extern "C" DARKELF_EXPORT int darkelf_inspector_help(void *target) noexcept
{
    try
    {
        if (!onGuiThread() || !target)
            return 0;
        auto *tab = static_cast<QWidget *>(target);
        if (tab->layout())
            return 0;
        const auto grid = scrollGrid(tab, QStringLiteral("Darkelf Inspector"),
                                     QStringLiteral("Integrated Runtime Diagnostics"), 2);
        constexpr std::array<Stat, 8> sections{{
            {"Overview", "Monitor browser activity, runtime diagnostics, Quantum telemetry and MiniAI statistics."},
            {"Console", "JavaScript execution in the active tab. Commands: help / ?, clear, history and info."},
            {"Darkelf Quantum", "Runtime health, generation, request counts, rekey operations, seed age and chain identifier."},
            {"MiniAI", "Threat score, trackers, intrusions, fingerprinting, malware, exploits, unique domains and uptime."},
            {"Defensive States", "MONITORING: normal operation. STANDBY: defensive mode inactive. ACTIVE: defensive response triggered."},
            {"Network", "Browser network activity and available request diagnostics."},
            {"Keyboard Shortcuts", "Native Rust shortcut matching, keyboard registry and application commands."},
            {"Normal Shutdown", "Quit normally or close the last browser window for orderly session cleanup."}
        }};
        for (int index = 0; index < static_cast<int>(sections.size()); ++index)
        {
            const auto &[title, description] = sections[static_cast<std::size_t>(index)];
            QFrame *card = nullptr;
            auto *layout = infoCard(grid.content, QString::fromLatin1(title), card);
            auto *body = label(QString::fromLatin1(description), card);
            body->setWordWrap(true);
            body->setTextInteractionFlags(Qt::TextSelectableByMouse);
            body->setStyleSheet(labelStyle(muted, 12, 400));
            layout->addWidget(body);
            layout->addStretch();
            grid.layout->addWidget(card, index / 2, index % 2);
        }
        grid.layout->setRowStretch(4, 1);
        return 1;
    }
    catch (...)
    {
        return 0;
    }
}

extern "C" DARKELF_EXPORT int darkelf_inspector_shortcuts(
    void *target, void *field, void *status, void *clear, void *action, const char *registry, int mac) noexcept
{
    try
    {
        if (!onGuiThread() || !target || !field || !status || !clear || !action || (mac != 0 && mac != 1))
            return 0;
        auto *tab = static_cast<QWidget *>(target);
        if (tab->layout())
            return 0;

        QList<ShortcutCategory> categories;
        if (!parseRegistry(registry, mac != 0, categories))
            return 0;
        const auto grid = scrollGrid(tab, QStringLiteral("Keyboard Shortcuts"),
                                     QStringLiteral("Native Rust Shortcut Registry"), 3);
        int index = 0;
        for (const auto &category : categories)
        {
            QFrame *card = nullptr;
            auto *layout = infoCard(grid.content, category.name, card);
            for (const auto &shortcut : category.entries)
            {
                auto *entry = new QHBoxLayout();
                entry->setSpacing(5);
                auto *description = label(shortcut.description, card);
                description->setWordWrap(true);
                description->setStyleSheet(labelStyle(foreground, 11, 400));
                auto *key = label(shortcut.keys, card);
                key->setObjectName(QStringLiteral("DarkelfShortcutKey"));
                key->setWordWrap(true);
                key->setAlignment(Qt::AlignRight | Qt::AlignVCenter);
                entry->addWidget(description, 3);
                entry->addWidget(key, 2);
                layout->addLayout(entry);
            }
            layout->addStretch();
            grid.layout->addWidget(card, index / 3, index % 3);
            ++index;
        }

        QFrame *tester = nullptr;
        auto *layout = infoCard(grid.content, QStringLiteral("Native Shortcut Tester"), tester);
        auto *instructions = label(QStringLiteral("Focus the input and press a browser shortcut."), tester);
        instructions->setStyleSheet(labelStyle(muted, 11, 400));
        instructions->setWordWrap(true);
        layout->addWidget(instructions);
        auto *controls = new QHBoxLayout();
        controls->setSpacing(8);
        auto *input = static_cast<QLineEdit *>(field);
        input->setMinimumHeight(30);
        input->setFixedHeight(32);
        input->setPlaceholderText(QStringLiteral("Press a shortcut..."));
        controls->addWidget(input, 1);
        auto *badge = static_cast<QLabel *>(status);
        badge->setFixedWidth(112);
        controls->addWidget(badge);
        auto *button = static_cast<QPushButton *>(clear);
        button->setFixedSize(76, 32);
        controls->addWidget(button);
        layout->addLayout(controls);
        auto *result = static_cast<QLabel *>(action);
        result->setWordWrap(true);
        result->setStyleSheet(labelStyle(muted, 11, 400));
        layout->addWidget(result);
        const int testerRow = (index + 2) / 3;
        grid.layout->addWidget(tester, testerRow, 0, 1, 3);
        grid.layout->setRowStretch(testerRow + 1, 1);
        return 1;
    }
    catch (...)
    {
        return 0;
    }
}

extern "C" DARKELF_EXPORT int darkelf_inspector_shortcut_accent(void *target, void *clear, const char *value) noexcept
{
    try
    {
        if (!onGuiThread() || !target || !clear || !value)
            return 0;
        const QColor color(QString::fromUtf8(value));
        if (!color.isValid())
            return 0;
        const auto accent = color.name();
        const auto *tab = static_cast<QWidget *>(target);
        for (auto *key : tab->findChildren<QLabel *>(QStringLiteral("DarkelfShortcutKey")))
            key->setStyleSheet(labelStyle(accent.toLatin1().constData(), 11, 600));
        auto *button = static_cast<QPushButton *>(clear);
        button->setStyleSheet(QStringLiteral(
            "QPushButton {color: %1; background: %2; border: 1px solid %1; border-radius: 6px;"
            "font-size: 11px; font-weight: 500; padding: 4px 8px;}"
            "QPushButton:hover {background: %3;}QPushButton:pressed {background: %4;}")
            .arg(accent, QString::fromLatin1(panel2), QString::fromLatin1(cardColor), QString::fromLatin1(panel)));
        return 1;
    }
    catch (...)
    {
        return 0;
    }
}

namespace
{
constexpr auto background = "#05070b";
constexpr auto fontUi = "Arial";
constexpr auto fontMono = "\"Menlo\", \"Monaco\", monospace";

QLabel *namedLabel(QWidget *parent, const char *name, const QString &text)
{
    auto *result = label(text, parent);
    result->setObjectName(QString::fromLatin1(name));
    return result;
}

QWidget *namedTab(QTabWidget *tabs, const char *name, const QString &title)
{
    auto *tab = new QWidget(tabs);
    tab->setObjectName(QString::fromLatin1(name));
    tabs->addTab(tab, title);
    return tab;
}
}

extern "C" DARKELF_EXPORT int darkelf_inspector_shell(
    void *target, void *status, void *quantum, void *miniai, void *statusText, void *rendererText) noexcept
{
    try
    {
        if (!onGuiThread() || !target || !status || !quantum || !miniai || !statusText || !rendererText)
            return 0;
        auto *widget = static_cast<QWidget *>(target);
        if (widget->layout())
            return 0;

        auto *root = new QVBoxLayout(widget);
        root->setContentsMargins(10, 10, 10, 10);
        root->setSpacing(8);
        auto *header = new QFrame(widget);
        header->setObjectName(QStringLiteral("DevToolsHeader"));
        auto *headerLayout = new QHBoxLayout(header);
        headerLayout->setContentsMargins(14, 10, 14, 10);
        headerLayout->setSpacing(10);
        auto *titles = new QVBoxLayout();
        titles->setSpacing(0);
        titles->addWidget(namedLabel(header, "DevToolsTitle", QStringLiteral("Darkelf Inspector")));
        titles->addWidget(namedLabel(header, "DevToolsSubtitle", QStringLiteral("Console \u2022 Quantum \u2022 MiniAI")));
        headerLayout->addLayout(titles);
        headerLayout->addStretch(1);
        for (void *pill : {status, quantum, miniai})
            headerLayout->addWidget(static_cast<QLabel *>(pill));
        root->addWidget(header);

        auto *tabs = new QTabWidget(widget);
        tabs->setObjectName(QStringLiteral("DevToolsTabs"));
        root->addWidget(tabs, 1);
        namedTab(tabs, "DarkelfInspectorConsoleTab", QStringLiteral("Console"));
        namedTab(tabs, "DarkelfInspectorQuantumTab", QStringLiteral("Quantum"));
        namedTab(tabs, "DarkelfInspectorMiniAITab", QStringLiteral("MiniAI"));
        namedTab(tabs, "DarkelfInspectorShortcutsTab", QStringLiteral("Shortcuts"));
        namedTab(tabs, "DarkelfInspectorHelpTab", QStringLiteral("Help"));

        // Retain logging hooks but never expose the removed Network tab.
        auto *network = new QWidget(widget);
        network->setObjectName(QStringLiteral("DarkelfInspectorNetworkTab"));
        network->hide();

        auto *strip = new QFrame(widget);
        strip->setObjectName(QStringLiteral("StatusStrip"));
        auto *stripLayout = new QHBoxLayout(strip);
        stripLayout->setContentsMargins(10, 4, 10, 4);
        stripLayout->setSpacing(16);
        for (void *ptr : {statusText, rendererText})
        {
            auto *item = static_cast<QLabel *>(ptr);
            item->setObjectName(QStringLiteral("StatusText"));
            stripLayout->addWidget(item);
        }
        stripLayout->addStretch(1);
        root->addWidget(strip);
        return 1;
    }
    catch (...)
    {
        return 0;
    }
}

extern "C" DARKELF_EXPORT int darkelf_inspector_console(void *target, void *output, void *input) noexcept
{
    try
    {
        if (!onGuiThread() || !target || !output || !input)
            return 0;
        auto *tab = static_cast<QWidget *>(target);
        if (tab->layout())
            return 0;
        auto *layout = new QVBoxLayout(tab);
        layout->setContentsMargins(8, 8, 8, 8);
        layout->setSpacing(8);
        auto *splitter = new QSplitter(Qt::Vertical, tab);
        splitter->setObjectName(QStringLiteral("ConsoleSplitter"));
        splitter->addWidget(static_cast<QPlainTextEdit *>(output));

        auto *card = outerCard(splitter);
        auto *row = new QHBoxLayout(card);
        row->setContentsMargins(10, 10, 10, 10);
        row->setSpacing(8);
        row->addWidget(static_cast<QLineEdit *>(input), 1);
        auto *run = new QPushButton(QStringLiteral("Run"), card);
        run->setObjectName(QStringLiteral("AccentButton"));
        auto *clear = new QPushButton(QStringLiteral("Clear"), card);
        clear->setObjectName(QStringLiteral("DarkelfInspectorConsoleClear"));
        for (auto *button : {run, clear})
        {
            button->setMinimumHeight(34);
            button->setCursor(Qt::PointingHandCursor);
            row->addWidget(button);
        }
        splitter->addWidget(card);
        splitter->setStretchFactor(0, 8);
        splitter->setStretchFactor(1, 1);
        layout->addWidget(splitter);
        return 1;
    }
    catch (...)
    {
        return 0;
    }
}

extern "C" DARKELF_EXPORT int darkelf_inspector_network(void *target) noexcept
{
    try
    {
        if (!onGuiThread() || !target)
            return 0;
        auto *tab = static_cast<QWidget *>(target);
        if (tab->layout())
            return 0;
        auto *layout = new QVBoxLayout(tab);
        layout->setContentsMargins(10, 10, 10, 10);
        layout->setSpacing(10);
        layout->addWidget(sectionTitle(QStringLiteral("Network Monitor"),
                                       QStringLiteral("Live Security / Network Events"), tab));
        auto *toolbar = new QHBoxLayout();
        toolbar->addWidget(namedLabel(tab, "DarkelfInspectorNetTotal", QStringLiteral("Requests: 0")));
        toolbar->addSpacing(20);
        toolbar->addWidget(namedLabel(tab, "DarkelfInspectorNetBlocked", QStringLiteral("Blocked: 0")));
        toolbar->addSpacing(20);
        toolbar->addWidget(namedLabel(tab, "DarkelfInspectorNetActive", QStringLiteral("Events: 0")));
        toolbar->addStretch();
        auto *clear = new QPushButton(QStringLiteral("Clear"), tab);
        clear->setObjectName(QStringLiteral("DarkelfInspectorNetClear"));
        toolbar->addWidget(clear);
        layout->addLayout(toolbar);
        auto *log = new QPlainTextEdit(tab);
        log->setObjectName(QStringLiteral("DarkelfInspectorNetworkLog"));
        log->setReadOnly(true);
        log->setLineWrapMode(QPlainTextEdit::NoWrap);
        log->setContextMenuPolicy(Qt::NoContextMenu);
        layout->addWidget(log, 1);
        return 1;
    }
    catch (...)
    {
        return 0;
    }
}

extern "C" DARKELF_EXPORT int darkelf_inspector_editor(
    void *target, int kind, const char *accent, int configure) noexcept
{
    try
    {
        if (!onGuiThread() || !target || !accent || kind < 0 || kind > 2)
            return 0;
        const QColor rgb(QString::fromUtf8(accent));
        if (!rgb.isValid())
            return 0;
        const auto color = rgb.name().toUtf8();

        if (kind == 0)
        {
            auto *editor = static_cast<QPlainTextEdit *>(target);
            if (configure)
            {
                editor->setReadOnly(true);
                editor->setLineWrapMode(QPlainTextEdit::NoWrap);
                editor->setMaximumBlockCount(5000);
                editor->setContextMenuPolicy(Qt::NoContextMenu);
                editor->setFont(QFont(QStringLiteral("Menlo"), 11));
            }
            sheet(editor, 22, background, foreground, border, color.constData(), fontMono);
        }
        else
        {
            auto *editor = static_cast<QLineEdit *>(target);
            if (configure && kind == 1)
            {
                editor->setFont(QFont(QStringLiteral("Menlo"), 11));
                editor->setPlaceholderText(QStringLiteral("Enter a Darkelf command..."));
                editor->setMinimumHeight(34);
            }
            else if (configure)
            {
                editor->setReadOnly(true);
                editor->setAlignment(Qt::AlignCenter);
                editor->setMinimumHeight(44);
                editor->setPlaceholderText(QStringLiteral("Click here and press a shortcut"));
            }
            sheet(editor, 23, panel2, foreground, border, kind == 1 ? fontMono : fontUi, color.constData());
        }
        return 1;
    }
    catch (...)
    {
        return 0;
    }
}

extern "C" DARKELF_EXPORT int darkelf_inspector_pill(void *target, const char *accent) noexcept
{
    try
    {
        if (!onGuiThread() || !target || !accent)
            return 0;
        const QColor rgb(QString::fromUtf8(accent));
        if (!rgb.isValid())
            return 0;
        const auto color = rgb.name().toUtf8();
        const auto red = QByteArray::number(rgb.red());
        const auto green = QByteArray::number(rgb.green());
        const auto blue = QByteArray::number(rgb.blue());
        auto *pill = static_cast<QLabel *>(target);
        pill->setFixedHeight(24);
        pill->setAlignment(Qt::AlignCenter);
        sheet(pill, 19, color.constData(), red.constData(), green.constData(), blue.constData(), color.constData(), fontUi);
        return 1;
    }
    catch (...)
    {
        return 0;
    }
}

extern "C" DARKELF_EXPORT int darkelf_inspector_theme(void *target, const char *accent, int floating) noexcept
{
    try
    {
        if (!onGuiThread() || !target || !accent)
            return 0;
        const QColor rgb(QString::fromUtf8(accent));
        if (!rgb.isValid())
            return 0;
        const auto color = rgb.name().toUtf8();
        const auto red = QByteArray::number(rgb.red());
        const auto green = QByteArray::number(rgb.green());
        const auto blue = QByteArray::number(rgb.blue());
        const auto *surface = floating ? "transparent" : background;
        sheet(static_cast<QWidget *>(target), 27,
              surface, foreground, fontUi, border,
              muted, border, panel, muted,
              red.constData(), green.constData(), blue.constData(), color.constData(),
              foreground, border, color.constData(), fontMono,
              border, red.constData(), green.constData(), blue.constData(),
              border, red.constData(), green.constData(), blue.constData(),
              border, border, red.constData(), green.constData(),
              blue.constData(), border, color.constData(), fontMono,
              color.constData(), border, color.constData(), color.constData(),
              border, muted, color.constData(), color.constData());
        return 1;
    }
    catch (...)
    {
        return 0;
    }
}
