// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

#ifdef _WIN32
#define DARKELF_EXPORT __declspec(dllexport)
#else
#define DARKELF_EXPORT __attribute__((visibility("default")))
#endif
#include <QtWidgets/QApplication>
#include <QtWidgets/QWidget>
#include <QtCore/QVariant>
#include <QtWidgets/QLabel>
#include <QtWidgets/QPushButton>
#include <QtWidgets/QVBoxLayout>
#include <QtWidgets/QHBoxLayout>
#include <QtWidgets/QFormLayout>
#include <QtWidgets/QFrame>
#include <QtGui/QColor>
#include <QtGui/QPixmap>
#include <QtGui/QPainter>
#include <QtGui/QIcon>
#include <QtCore/QSysInfo>
#include <QtCore/QThread>
#define API extern "C" DARKELF_EXPORT
extern "C" int darkelf_panel_init(void*,const char*,int,int,void**) noexcept;
extern "C" int darkelf_panel_refresh(void*,const char*) noexcept;
extern "C" int darkelf_panel_show(void*,void*) noexcept;
using AboutCallback = void (*)(int);
static bool ready() { auto *app = QApplication::instance(); return app && QThread::currentThread() == app->thread(); }
static QLabel *label(const QString &text, QWidget *parent) { auto *l = new QLabel(text,parent); l->setTextFormat(Qt::PlainText); l->setAlignment(Qt::AlignCenter); return l; }
static void style(QWidget *d, const QColor &c) {
    auto *body = d->findChild<QWidget *>(QStringLiteral("shadowAboutBody"));
    if (!body) return;
    if (auto *logo = body->findChild<QLabel *>(QStringLiteral("aboutLogo"))) {
        QPixmap pix(logo->property("sourcePixmap").value<QPixmap>());
        if (!pix.isNull()) {
            QPainter painter(&pix);
            painter.setCompositionMode(QPainter::CompositionMode_SourceIn);
            painter.fillRect(pix.rect(), c);
            painter.end();
            logo->setPixmap(pix);
        }
    }
    if (auto *button = body->findChild<QPushButton *>(QStringLiteral("aboutSettings"))) {
        QPixmap pix(24,24); pix.fill(Qt::transparent);
        QPainter painter(&pix); painter.setRenderHint(QPainter::Antialiasing);
        painter.setPen(QPen(c,2)); painter.drawEllipse(5,5,14,14); painter.drawEllipse(9,9,6,6);
        for (int i=0;i<4;++i) { painter.save(); painter.translate(12,12); painter.rotate(i*90); painter.drawLine(0,-11,0,-7); painter.restore(); }
        painter.end(); button->setIcon(QIcon(pix));
    }
    body->setStyleSheet(QStringLiteral("QLabel {color:#e6e7ed;background:transparent;} QLabel#aboutTitle {color:%1;font-size:25px;font-weight:700;} QFrame#aboutDetails {background:#20212b;border-radius:10px;} QPushButton {color:#e6e7ed;background:#292b35;border:1px solid #40424e;border-radius:7px;padding:8px;} QPushButton:hover {border-color:%1;} ").arg(c.name()));
}
API int darkelf_about_refresh(void *parent, const char *hex) noexcept {
    try { if (!ready() || !parent || !hex) return 0; QColor c(QString::fromUtf8(hex)); if (!c.isValid()) return 0; auto *d = static_cast<QWidget *>(parent)->findChild<QWidget *>(QStringLiteral("shadowAbout"),Qt::FindDirectChildrenOnly); if (d) { darkelf_panel_refresh(d,hex); style(d,c); } return 1; } catch (...) { return 0; }
}
API int darkelf_about_show(void *parent, const char *hex, const char *version, const char *engine, const char *webengine, const char *nativeVersion, const char *icon, AboutCallback cb) noexcept {
    try {
        if (!ready() || !parent || !hex || !version || !engine || !webengine || !nativeVersion || !icon || !cb) return 0;
        auto *w = static_cast<QWidget *>(parent); QColor c(QString::fromUtf8(hex)); if (!c.isValid()) return 0;
        auto *d = w->findChild<QWidget *>(QStringLiteral("shadowAbout"),Qt::FindDirectChildrenOnly);
        if (!d) {
            d = new QWidget(w,Qt::Tool|Qt::FramelessWindowHint); d->setObjectName(QStringLiteral("shadowAbout"));
            void *out[3] = {};
            if (!darkelf_panel_init(d,"About Darkelf Shadow",540,530,out)) { delete d; return 0; }
            auto *body = new QWidget(static_cast<QWidget *>(out[0])); body->setObjectName(QStringLiteral("shadowAboutBody"));
            static_cast<QVBoxLayout *>(out[2])->addWidget(body);
            auto *layout = new QVBoxLayout(body); layout->setContentsMargins(24,8,24,20); layout->setSpacing(10);
            auto *logo = label(QString(),body); QPixmap pix(QString::fromUtf8(icon)); logo->setObjectName(QStringLiteral("aboutLogo")); if (!pix.isNull()) logo->setProperty("sourcePixmap", pix.scaled(100,100,Qt::KeepAspectRatio,Qt::SmoothTransformation)); layout->addWidget(logo);
            auto *title = label(QStringLiteral("Darkelf Shadow"),body); title->setObjectName(QStringLiteral("aboutTitle")); layout->addWidget(title);
            layout->addWidget(label(QStringLiteral("Community Edition · Version %1").arg(QString::fromUtf8(version)),body));
            auto *details = new QFrame(body); details->setObjectName(QStringLiteral("aboutDetails")); auto *form = new QFormLayout(details); form->setContentsMargins(16,12,16,12); form->setSpacing(8);
            auto add = [&](const QString &key,const QString &value) { auto *k = label(key,details); k->setAlignment(Qt::AlignLeft); auto *v = label(value,details); v->setAlignment(Qt::AlignRight); form->addRow(k,v); };
            add(QStringLiteral("Chromium"),QString::fromUtf8(engine)); add(QStringLiteral("Qt"),QString::fromLatin1(qVersion())); add(QStringLiteral("QtWebEngine"),QString::fromUtf8(webengine)); add(QStringLiteral("Darkelf Native"),QString::fromUtf8(nativeVersion)); add(QStringLiteral("Architecture"),QSysInfo::currentCpuArchitecture()); layout->addWidget(details);
            layout->addWidget(label(QStringLiteral("Privacy · Security · Open Source"),body)); layout->addWidget(label(QStringLiteral("© 2025–2026 Darkelf Labs / Dr. Kevin Moore\nLGPL-3.0-only"),body));
            auto *buttons = new QHBoxLayout; const char *names[] = {"Website","GitHub","Licenses","Settings"}; const int actions[] = {7,5,3,2};
            for (int i=0;i<4;++i) { auto *b = new QPushButton(QString::fromLatin1(names[i]),body); int action = actions[i]; if (action==2) b->setObjectName(QStringLiteral("aboutSettings")); QObject::connect(b,&QPushButton::clicked,d,[d,cb,action] { if (action==2) d->hide(); cb(action); }); buttons->addWidget(b); } layout->addLayout(buttons);
        }
        style(d,c); if (!darkelf_panel_refresh(d,hex)) return 0; return darkelf_panel_show(d,w);
    } catch (...) { return 0; }
}
