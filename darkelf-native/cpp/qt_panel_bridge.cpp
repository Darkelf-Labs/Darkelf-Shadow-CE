// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

#include <QtWidgets/QApplication>
#include <QtWidgets/QWidget>
#include <QtWidgets/QFrame>
#include <QtWidgets/QLabel>
#include <QtWidgets/QPushButton>
#include <QtWidgets/QVBoxLayout>
#include <QtWidgets/QHBoxLayout>
#include <QtGui/QMouseEvent>
#include <QtGui/QScreen>
#include <QtGui/QColor>
#include <QtCore/QTimer>
#include <QtCore/QThread>
#include <algorithm>
#include <QtCore/QVariant>
extern "C" int darkelf_qt_macos_corners(void*,double,const char*) noexcept;
class PanelEvents final : public QObject {
 QWidget *panel; QWidget *header; QPoint origin; bool dragging=false;
public:
 PanelEvents(QWidget *p,QWidget *h):QObject(p),panel(p),header(h){p->installEventFilter(this);h->installEventFilter(this);}
 void refresh(){
  QString color=panel->property("darkelfPanelAccent").toString();
  bool native=panel->isVisible() && darkelf_qt_macos_corners(panel,18,QColor(color).name(QColor::HexArgb).toUtf8().constData())==1;
  if(native)panel->clearMask();
  QString sheet=QString::fromUtf8(R"QSS(
            QWidget { background-color: transparent; }
            QFrame#DarkelfFloatingSurface {
                background-color: rgba(8, 9, 13, 215);
                border: 1px solid #292B35;
                border-radius: 18px;
            }
            QFrame#DarkelfFloatingHeader {
                background-color: transparent;
                border: none;
                border-top-left-radius: 18px;
                border-top-right-radius: 18px;
            }
            QLabel#DarkelfFloatingTitle {
                background: transparent;
                border: none;
                color: #F4F4F7;
                font-size: 14px;
                font-weight: 650;
            }
            QPushButton#DarkelfFloatingClose {
                color: #C9CBD4;
                background: #191B23;
                border: 1px solid #30333D;
                border-radius: 9px;
                font-size: 19px;
            }
            QPushButton#DarkelfFloatingClose:hover {
                color: white;
                background: #333642;
            }
        )QSS");
  sheet.replace("#292B35",native?QStringLiteral("transparent"):color);
  if(native){sheet.replace("border-radius: 18px;","border-radius: 0px;");sheet.replace("border-top-left-radius: 18px;","border-top-left-radius: 0px;");sheet.replace("border-top-right-radius: 18px;","border-top-right-radius: 0px;");}
  panel->setStyleSheet(sheet);
 }
 bool eventFilter(QObject *obj,QEvent *e) override {
  if(obj==panel){if(e->type()==QEvent::Show) QTimer::singleShot(0,this,[this]{refresh();}); if(e->type()==QEvent::Resize && panel->isVisible())refresh();}
  if(obj==header){
   if(e->type()==QEvent::MouseButtonPress){auto *m=static_cast<QMouseEvent*>(e);if(m->button()==Qt::LeftButton){origin=m->globalPosition().toPoint()-panel->pos();dragging=true;m->accept();return true;}}
   if(e->type()==QEvent::MouseMove){auto *m=static_cast<QMouseEvent*>(e);if(dragging && (m->buttons() & Qt::LeftButton)){panel->move(m->globalPosition().toPoint()-origin);m->accept();return true;}}
   if(e->type()==QEvent::MouseButtonRelease)dragging=false;
  }return QObject::eventFilter(obj,e);
 }
};
extern "C" int darkelf_panel_init(void *p,const char *title,int w,int h,void **out) noexcept {try{
 auto *panel=static_cast<QWidget*>(p); if(!panel||!title||!out)return 0;
 panel->setWindowTitle(QString::fromUtf8(title));panel->setAttribute(Qt::WA_TranslucentBackground);panel->setAttribute(Qt::WA_DeleteOnClose,false);panel->setMinimumSize(460,340);panel->resize(w,h);
 auto *outer=new QVBoxLayout(panel);outer->setContentsMargins(0,0,0,0);outer->setSpacing(0);
 auto *surface=new QFrame(panel);surface->setObjectName("DarkelfFloatingSurface");outer->addWidget(surface);
 auto *content=new QVBoxLayout(surface);content->setContentsMargins(1,1,1,1);content->setSpacing(0);
 auto *header=new QFrame(surface);header->setObjectName("DarkelfFloatingHeader");header->setFixedHeight(48);
 auto *layout=new QHBoxLayout(header);layout->setContentsMargins(20,0,12,0);auto *label=new QLabel(QString::fromUtf8(title),header);label->setObjectName("DarkelfFloatingTitle");layout->addWidget(label);layout->addStretch(1);
 auto *close=new QPushButton(QString::fromUtf8("×"),header);close->setObjectName("DarkelfFloatingClose");close->setFixedSize(30,30);close->setToolTip("Close panel");QObject::connect(close,&QPushButton::clicked,panel,&QWidget::hide);layout->addWidget(close);content->addWidget(header);
 auto *body=new QVBoxLayout;body->setContentsMargins(0,0,0,0);body->setSpacing(0);content->addLayout(body,1);
 auto *events=new PanelEvents(panel,header);panel->setProperty("darkelfPanelEvents",QVariant::fromValue(static_cast<QObject*>(events)));out[0]=surface;out[1]=header;out[2]=body;return 1;
}catch(...){return 0;}}
extern "C" int darkelf_panel_refresh(void *p,const char *color) noexcept {try{auto *panel=static_cast<QWidget*>(p);if(!panel||!color)return 0;auto *events=static_cast<PanelEvents*>(panel->property("darkelfPanelEvents").value<QObject*>());if(!events)return 0;panel->setProperty("darkelfPanelAccent",QString::fromUtf8(color));events->refresh();return 1;}catch(...){return 0;}}
extern "C" int darkelf_panel_show(void *p,void *b) noexcept {try{auto *panel=static_cast<QWidget*>(p);auto *browser=static_cast<QWidget*>(b);if(!panel||!browser)return 0;if(!panel->isVisible()){auto *screen=browser->screen();if(!screen)screen=QApplication::primaryScreen();auto a=screen?screen->availableGeometry():browser->geometry();int w=std::min(panel->width(),std::max(460,a.width()-32)),h=std::min(panel->height(),std::max(340,a.height()-32));panel->resize(w,h);auto c=browser->frameGeometry().center();panel->move(std::max(a.left(),std::min(c.x()-w/2,a.right()-w+1)),std::max(a.top(),std::min(c.y()-h/2,a.bottom()-h+1)));}panel->show();panel->raise();panel->activateWindow();return 1;}catch(...){return 0;}}
