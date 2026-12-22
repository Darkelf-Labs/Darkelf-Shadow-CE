// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

#ifdef _WIN32
#define DARKELF_EXPORT __declspec(dllexport)
#else
#define DARKELF_EXPORT __attribute__((visibility("default")))
#endif
#include <QtCore/QThread>
#include <QtWidgets/QApplication>
#include <QtWidgets/QLineEdit>
#include <QtWidgets/QToolButton>
#include <QtWidgets/QMenu>
#define API extern "C" DARKELF_EXPORT
API const char *darkelf_style_version() noexcept { return QT_VERSION_STR; }
API int darkelf_style_0(void *p, const char *a0, const char *a1) noexcept { try { auto *app = QApplication::instance(); if (!app || QThread::currentThread() != app->thread() || !p) return 0; auto q = QString::fromUtf8(R"QSS(
        QLineEdit {
            background: #10131a;
            color: #eafaf0;

            border: 1px solid #252b36;
            border-radius: 12px;

            padding: 8px 12px;

            selection-background-color: @@1@@;
            selection-color: #0a0b10;
        }

        QLineEdit:focus {
            border: 1px solid @@2@@;
        }
        )QSS"); q.replace(QString::fromUtf8("@@1@@"), QString::fromUtf8(a0)); q.replace(QString::fromUtf8("@@2@@"), QString::fromUtf8(a1)); static_cast<QLineEdit *>(p)->setStyleSheet(q); return 1; } catch (...) { return 0; } }
API int darkelf_style_1(void *p, const char *a0) noexcept { try { auto *app = QApplication::instance(); if (!app || QThread::currentThread() != app->thread() || !p) return 0; auto q = QString::fromUtf8(R"QSS(
        QToolButton {
            background: transparent;
            color: white;
            border: none;

            font-size: 28px;
            font-weight: 900;

            padding: 0px;
            margin: 0px;
        }

        QToolButton:hover {
            color: @@1@@;
        }
        )QSS"); q.replace(QString::fromUtf8("@@1@@"), QString::fromUtf8(a0)); static_cast<QToolButton *>(p)->setStyleSheet(q); return 1; } catch (...) { return 0; } }
API int darkelf_style_2(void *p, const char *a0) noexcept { try { auto *app = QApplication::instance(); if (!app || QThread::currentThread() != app->thread() || !p) return 0; auto q = QString::fromUtf8(R"QSS(
        QToolButton {
            background: transparent;
            color: @@1@@;
            border: none;
            font-size: 16px;
        }

        QToolButton:hover {
            color: white;
        }
        )QSS"); q.replace(QString::fromUtf8("@@1@@"), QString::fromUtf8(a0)); static_cast<QToolButton *>(p)->setStyleSheet(q); return 1; } catch (...) { return 0; } }
API int darkelf_style_3(void *p) noexcept { try { auto *app = QApplication::instance(); if (!app || QThread::currentThread() != app->thread() || !p) return 0; auto q = QString::fromUtf8(R"QSS(
            QMainWindow {
                background-color: #0b0f14;
            }

            QWidget {
                background-color: #0b0f14;
                color: white;
            }

            QLineEdit {
                background-color: #111;
                color: white;
                border: 1px solid #444;
                border-radius: 6px;
                padding: 4px;
            }

            QToolBar {
                background-color: #0b0f14;
                border-bottom: 1px solid #222;
            }

            QPushButton {
                background-color: #111;
                color: white;
                border: 1px solid #444;
                border-radius: 4px;
            }

            QMenu {
                background-color: #0b0f14;
                border: 1px solid #222;
                padding: 4px;
            }

            QMenu::item {
                color: #eafaf0;
                padding: 6px 18px;
            }

            QMenu::separator {
                height: 1px;
                background: #222;
                margin: 4px 6px;
            }
        )QSS"); static_cast<QApplication *>(p)->setStyleSheet(q); return 1; } catch (...) { return 0; } }
API int darkelf_style_4(void *p, const char *a0) noexcept { try { auto *app = QApplication::instance(); if (!app || QThread::currentThread() != app->thread() || !p) return 0; auto q = QString::fromUtf8(R"QSS(
            QToolButton {
                background: transparent;
                color: white;
                border: none;

                font-size: 28px;
                font-weight: 900;
            }

            QToolButton:hover {
                color: @@1@@;
            }
            )QSS"); q.replace(QString::fromUtf8("@@1@@"), QString::fromUtf8(a0)); static_cast<QToolButton *>(p)->setStyleSheet(q); return 1; } catch (...) { return 0; } }
API int darkelf_style_5(void *p, const char *a0, const char *a1, const char *a2, const char *a3, const char *a4) noexcept { try { auto *app = QApplication::instance(); if (!app || QThread::currentThread() != app->thread() || !p) return 0; auto q = QString::fromUtf8(R"QSS(
            QMenu {
                background: rgba(11,15,20,248);
                border: 1px solid @@1@@;
                border-radius: 14px;
                padding: 8px;
            }

            QMenu::item {
                color: white;
                font-size: 14px;
                padding: 11px 30px 11px 15px;
                margin: 2px;
                border-radius: 10px;
            }

            QMenu::item:selected {
                background: rgba(@@2@@,@@3@@,@@4@@,0.20);
                border: 1px solid @@5@@;
                color: white;
            }

            QMenu#darkelfToolbarMenu::right-arrow {
                image: none;
                width: 1px;
                height: 1px;
                background: transparent;
                border: none;
            }

            QMenu::separator {
                height:1px;
                background:#222;
                margin:6px 8px;
            }
            )QSS"); q.replace(QString::fromUtf8("@@1@@"), QString::fromUtf8(a0)); q.replace(QString::fromUtf8("@@2@@"), QString::fromUtf8(a1)); q.replace(QString::fromUtf8("@@3@@"), QString::fromUtf8(a2)); q.replace(QString::fromUtf8("@@4@@"), QString::fromUtf8(a3)); q.replace(QString::fromUtf8("@@5@@"), QString::fromUtf8(a4)); static_cast<QMenu *>(p)->setStyleSheet(q); return 1; } catch (...) { return 0; } }

#include <QtWidgets/QDialog>
#include <QtWidgets/QPushButton>
#include <QtWidgets/QFrame>
#include <QtWidgets/QLabel>
#include <QtWidgets/QHBoxLayout>
#include <QtWidgets/QVBoxLayout>
#include <QtWidgets/QStackedWidget>
#include <QtGui/QPainter>
static bool settingsReady(){auto *a=QApplication::instance();return a && QThread::currentThread()==a->thread();}
API int darkelf_settings_shell(void *d, void *stack, void *a, void *b, void *q, void *about, void *close) noexcept {
 try { if(!settingsReady() || !d || !stack || !a || !b || !q || !about || !close) return 0;
 auto *dialog=static_cast<QDialog*>(d); auto *pages=static_cast<QStackedWidget*>(stack);
 auto *root=new QHBoxLayout(dialog); root->setContentsMargins(0,0,0,0); root->setSpacing(0);
 auto *sidebar=new QFrame(dialog); sidebar->setObjectName("Sidebar"); sidebar->setFixedWidth(260);
 auto *side=new QVBoxLayout(sidebar); side->setContentsMargins(18,18,18,18); side->setSpacing(16);
 auto *title=new QLabel("Settings",sidebar); title->setStyleSheet("font-size:28px; font-weight:800; margin-bottom:8px;"); side->addWidget(title);
 for(void *ptr:{a,b,q,about}) {auto *btn=static_cast<QPushButton*>(ptr); btn->setCursor(Qt::PointingHandCursor); btn->setCheckable(true); btn->setMinimumHeight(44); btn->setFixedWidth(200); side->addWidget(btn);}
 side->addStretch(); auto *end=static_cast<QPushButton*>(close); end->setCursor(Qt::PointingHandCursor); end->setFixedSize(200,48); side->addWidget(end,0,Qt::AlignHCenter); root->addWidget(sidebar);
 auto *content=new QFrame(dialog); content->setObjectName("Content"); auto *layout=new QVBoxLayout(content); layout->setContentsMargins(20,18,20,18); layout->addWidget(pages); root->addWidget(content);
 return 1; } catch(...) {return 0;}
}
API int darkelf_settings_toggle(void *ptr,double offset,int checked) noexcept {
 try {if(!settingsReady()||!ptr)return 0; auto *w=static_cast<QWidget*>(ptr); QPainter p(w); if(!p.isActive())return 0; p.setRenderHint(QPainter::Antialiasing); p.setBrush(checked?w->palette().highlight().color():QColor("#394150")); p.setPen(Qt::NoPen); p.drawRoundedRect(w->rect(),16,16); p.setBrush(Qt::white); p.drawEllipse(QRectF(offset,3,26,26)); return 1;}catch(...){return 0;}
}

API int darkelf_settings_static(void *ptr,int id) noexcept {try {if(!settingsReady()||!ptr)return 0; auto *w=static_cast<QWidget*>(ptr); switch(id){
case 0: w->setStyleSheet(QString::fromUtf8(R"DARKQSS(
        QDialog{
            background:#090b12;
            border:1px solid #22283a;
            border-radius:28px;
        }

        QLabel{
            color:white;
            background:transparent;
        }

        QFrame#Sidebar{
            background:#070910;
            border-right:1px solid #1b2130;
            border-top-left-radius:28px;
            border-bottom-left-radius:28px;
        }

        QFrame#Content{
            background:#090b12;
            border-top-right-radius:28px;
            border-bottom-right-radius:28px;
        }
        )DARKQSS")); break;
case 1: w->setStyleSheet(QString::fromUtf8(R"DARKQSS(
        QLabel{
            color:white;
            font-size:16px;
            font-weight:600;
            background:transparent;
        }
        )DARKQSS")); break;
case 2: w->setStyleSheet(QString::fromUtf8(R"DARKQSS(
        QLabel{
            color:#98A2B3;
            font-size:13px;
            background:transparent;
        }
        )DARKQSS")); break;
case 3: w->setStyleSheet(QString::fromUtf8(R"DARKQSS(
        color:#252C37;
        background:#252C37;
        min-height:1px;
        max-height:1px;
        )DARKQSS")); break;
case 4: w->setStyleSheet(QString::fromUtf8(R"DARKQSS(
        color:white;
        font-size:34px;
        font-weight:800;
        )DARKQSS")); break;
case 5: w->setStyleSheet(QString::fromUtf8(R"DARKQSS(
        QScrollArea{
            border:none;
            background:transparent;
        }
        )DARKQSS")); break;
case 6: w->setStyleSheet(QString::fromUtf8(R"DARKQSS(
        QScrollArea{
            border:none;
            background:transparent;
        }
        )DARKQSS")); break;
case 7: w->setStyleSheet(QString::fromUtf8(R"DARKQSS(
        QScrollArea{
            border:none;
            background:transparent;
        }
        )DARKQSS")); break;
case 8: w->setStyleSheet(QString::fromUtf8(R"DARKQSS(
        color:white;
        font-size:30px;
        font-weight:800;
        )DARKQSS")); break;
case 9: w->setStyleSheet(QString::fromUtf8(R"DARKQSS(
        color:#98A2B3;
        font-size:15px;
        line-height:24px;
        )DARKQSS")); break;
case 10: w->setStyleSheet(QString::fromUtf8(R"DARKQSS(
        QLabel{
            color:#697586;
            font-size:12px;
            padding:20px;
        }
        )DARKQSS")); break;
case 11: w->setStyleSheet(QString::fromUtf8(R"DARKQSS(
        QFrame{
            background:#10131a;
            border:1px solid #2a3140;
            border-radius:18px;
        }

        QFrame:hover{
            border:2px solid #A855F7;
        }
        )DARKQSS")); break;
case 12: w->setStyleSheet(QString::fromUtf8(R"DARKQSS(
        color:white;
        font-size:16px;
        font-weight:600;
        )DARKQSS")); break;
case 13: w->setStyleSheet(QString::fromUtf8(R"DARKQSS(QScrollArea { background: transparent; border: none; })DARKQSS")); break;
case 14: w->setStyleSheet(QString::fromUtf8(R"DARKQSS(
        font-size:34px;
        color:white;
        font-weight:800;
        )DARKQSS")); break;
case 15: w->setStyleSheet(QString::fromUtf8(R"DARKQSS(
        color:#9aa5b2;
        font-size:15px;
        )DARKQSS")); break;
case 16: w->setStyleSheet(QString::fromUtf8(R"DARKQSS(
            color:#97A3B5;
            font-size:15px;
            )DARKQSS")); break;
case 17: w->setStyleSheet(QString::fromUtf8(R"DARKQSS(
                color:white;
                font-size:22px;
                font-weight:700;
            )DARKQSS")); break;
case 18: w->setStyleSheet(QString::fromUtf8(R"DARKQSS(
                color:white;
                font-size:30px;
                font-weight:700;
            )DARKQSS")); break;
default:return 0;}return 1;}catch(...){return 0;}}

#include <QtWidgets/QLabel>
#include <QtWidgets/QSizePolicy>
API int darkelf_settings_header(void *ptr,const char *title,const char *sub) noexcept {try {
 if(!settingsReady()||!ptr||!title||!sub)return 0; auto *w=static_cast<QWidget*>(ptr); if(w->layout())return 0;
 auto *l=new QVBoxLayout(w); l->setContentsMargins(0,0,0,0); auto *a=new QLabel(QString::fromUtf8(title)); darkelf_settings_static(a,4); l->addWidget(a);
 if(*sub){auto *b=new QLabel(QString::fromUtf8(sub));darkelf_settings_static(b,16);l->addWidget(b);}return 1;}catch(...){return 0;}}
API int darkelf_settings_row(void *ptr,const char *title,const char *desc,void *right,void **out) noexcept {try {
 if(!settingsReady()||!ptr||!title||!desc||!out)return 0; auto *w=static_cast<QWidget*>(ptr);if(w->layout())return 0;*out=nullptr;
 auto *l=new QHBoxLayout(w);l->setContentsMargins(8,18,8,18);l->setSpacing(16);auto *left=new QVBoxLayout;left->setSpacing(4);
 auto *a=new QLabel(QString::fromUtf8(title));darkelf_settings_static(a,1);left->addWidget(a);
 if(*desc){auto *b=new QLabel(QString::fromUtf8(desc));b->setWordWrap(true);darkelf_settings_static(b,2);left->addWidget(b);*out=b;}
 l->addLayout(left,1);if(right){auto *b=static_cast<QWidget*>(right);b->setSizePolicy(QSizePolicy::Fixed,QSizePolicy::Fixed);l->addWidget(b,0,Qt::AlignRight|Qt::AlignVCenter);}return 1;}catch(...){return 0;}}
API int darkelf_settings_accent(void *ptr,const char *color) noexcept {try {if(!settingsReady()||!ptr||!color)return 0;auto *b=static_cast<QPushButton*>(ptr);b->setCursor(Qt::PointingHandCursor);b->setFixedSize(36,36);b->setStyleSheet(QString::fromUtf8("QPushButton{background:%1;border:none;border-radius:18px;} QPushButton:hover{border:3px solid white;} QPushButton:pressed{border:3px solid black;}").arg(QString::fromUtf8(color)));return 1;}catch(...){return 0;}}
API int darkelf_settings_badge(void *ptr,void *dot,const char *color) noexcept {try {if(!settingsReady()||!ptr||!dot||!color)return 0;auto c=QString::fromUtf8(color);QColor rgb(c);static_cast<QWidget*>(ptr)->setStyleSheet(QString::fromUtf8("QFrame {background:rgba(%1,%2,%3,.08);border:1px solid %4;border-radius:17px;} QLabel {background:transparent;color:%4;font-size:12px;font-weight:700;}").arg(rgb.red()).arg(rgb.green()).arg(rgb.blue()).arg(c));static_cast<QWidget*>(dot)->setStyleSheet(QString::fromUtf8("background:%1;border-radius:4px;min-width:8px;max-width:8px;min-height:8px;max-height:8px;").arg(c));return 1;}catch(...){return 0;}}

API int darkelf_settings_chip_color(void *ptr,void *label,const char *color) noexcept {try {if(!settingsReady()||!ptr||!label||!color)return 0;auto c=QString::fromUtf8(color);QColor rgb(c);static_cast<QWidget*>(ptr)->setStyleSheet(QString::fromUtf8("QFrame {background:rgba(%1,%2,%3,0.15);border:1px solid %4;border-radius:10px;}").arg(rgb.red()).arg(rgb.green()).arg(rgb.blue()).arg(c));static_cast<QWidget*>(label)->setStyleSheet(QString::fromUtf8("color:%1;font-weight:700;font-size:12px;").arg(c));return 1;}catch(...){return 0;}}
API int darkelf_settings_chip(void *ptr,const char *text,const char *color,void **out) noexcept {try {if(!settingsReady()||!ptr||!text||!color||!out)return 0;auto *w=static_cast<QWidget*>(ptr);if(w->layout())return 0;auto *l=new QHBoxLayout(w);l->setContentsMargins(10,4,10,4);auto *a=new QLabel(QString::fromUtf8(text));l->addWidget(a);*out=a;return darkelf_settings_chip_color(ptr,a,color);}catch(...){return 0;}}

// Static Quantum badges are owned entirely by their Qt row.
API int darkelf_settings_quantum_badge_color(void *ptr,const char *color) noexcept {try {
 if(!settingsReady()||!ptr||!color)return 0;
 auto *row=static_cast<QWidget*>(ptr);
 auto *badge=row->findChild<QFrame*>(QStringLiteral("darkelfQuantumStaticBadge"),Qt::FindDirectChildrenOnly);
 if(!badge)return 0;
 auto *dot=badge->findChild<QLabel*>(QStringLiteral("darkelfQuantumStaticDot"),Qt::FindDirectChildrenOnly);
 return dot?darkelf_settings_badge(badge,dot,color):0;
}catch(...){return 0;}}
API int darkelf_settings_quantum_badge(void *ptr,const char *color) noexcept {try {
 if(!settingsReady()||!ptr||!color)return 0;
 auto *row=static_cast<QWidget*>(ptr); auto *layout=qobject_cast<QHBoxLayout*>(row->layout());
 if(!layout||row->findChild<QFrame*>(QStringLiteral("darkelfQuantumStaticBadge"),Qt::FindDirectChildrenOnly))return 0;
 auto *badge=new QFrame(row); badge->setObjectName(QStringLiteral("darkelfQuantumStaticBadge"));
 auto *inner=new QHBoxLayout(badge); inner->setContentsMargins(12,5,12,5); inner->setSpacing(8);
 auto *dot=new QLabel(badge); dot->setObjectName(QStringLiteral("darkelfQuantumStaticDot")); dot->setFixedSize(8,8);
 auto *label=new QLabel(QStringLiteral("Enabled"),badge); label->setAlignment(Qt::AlignCenter);
 inner->addWidget(dot); inner->addWidget(label); badge->setMinimumWidth(120); badge->setMaximumHeight(34);
 badge->setSizePolicy(QSizePolicy::Fixed,QSizePolicy::Fixed);
 layout->addWidget(badge,0,Qt::AlignRight|Qt::AlignVCenter);
 return darkelf_settings_quantum_badge_color(row,color);
}catch(...){return 0;}}
