// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

#ifdef _WIN32
#define DARKELF_EXPORT __declspec(dllexport)
#else
#define DARKELF_EXPORT __attribute__((visibility("default")))
#endif
#include <QtCore/QThread>
#include <QtWidgets/QApplication>
#include <QtWidgets/QWidget>
#include <QtGui/QPainter>
#include <QtGui/QScreen>
#include <algorithm>
#include <cstdint>
#define API extern "C" DARKELF_EXPORT
static bool ready(){auto *a=QApplication::instance();return a && QThread::currentThread()==a->thread();}
API const char *darkelf_qt_arrangement_version() noexcept {return QT_VERSION_STR;}
API int darkelf_qt_arrangement_light(void *widget, unsigned rgba, int glyph, int hovered) noexcept {
 try {if(!ready()||!widget)return 0; QPainter p(static_cast<QWidget*>(widget)); if(!p.isActive())return 0;
 QColor c=QColor::fromRgba(rgba); p.setRenderHint(QPainter::Antialiasing);p.setPen(QPen(c.darker(135),0.8));p.setBrush(c);p.drawEllipse(QRectF(0.8,0.8,12.4,12.4));
 if(hovered){p.setPen(QPen(QColor("#343039"),1.4));if(glyph==0){p.drawLine(5,5,9,9);p.drawLine(9,5,5,9);}else{p.drawLine(4,7,10,7);if(glyph==2)p.drawLine(7,4,7,10);}}return 1;}catch(...){return 0;}
}
API int darkelf_qt_arrangement_panel(void *widget,unsigned rgba) noexcept {
 try {if(!ready()||!widget)return 0;auto *w=static_cast<QWidget*>(widget);QPainter p(w);if(!p.isActive())return 0;p.setRenderHint(QPainter::Antialiasing);p.setPen(QPen(QColor::fromRgba(rgba),1));p.setBrush(QColor("#080b11"));p.drawRoundedRect(QRectF(w->rect()).adjusted(0.5,0.5,-0.5,-0.5),14,14);return 1;}catch(...){return 0;}
}
// Exact ties-to-even rounding for nonnegative screen dimensions and tile indices.
static int split(int size,int index,int count){int64_t n=int64_t(size)*index;auto q=n/count,r=n%count;return int(q+(2*r>count||(2*r==count&&q%2)));}
API int darkelf_qt_arrangement_rect(int x,int y,int w,int h,int col,int row,int span,int cols,int rows,int *out) noexcept {
 if(!out||w<0||h<0||cols<1||rows<1||col<0||row<0||span<1||col>=cols||span>cols-col||row>=rows)return 0;
 int l=split(w,col,cols),r=split(w,col+span,cols),t=split(h,row,rows),b=split(h,row+1,rows);out[0]=x+l;out[1]=y+t;out[2]=std::max(1,r-l);out[3]=std::max(1,b-t);return 1;
}

API int darkelf_qt_arrangement_preview(void *ptr,unsigned rgba,int key) noexcept {
 try {if(!ready()||!ptr)return 0; auto *w=static_cast<QWidget*>(ptr); QPainter p(w); if(!p.isActive())return 0;
 p.setRenderHint(QPainter::Antialiasing); p.scale(w->width()/100.0,w->height()/54.0); p.setPen(QPen(QColor("#536071"),1)); p.setBrush(QColor("#151b26")); p.drawRoundedRect(QRectF(3,3,94,48),5,5);
 auto cell=[&](double x,double y,double width,double height,bool selected){p.setPen(Qt::NoPen);p.setBrush(QColor(selected?QColor::fromRgba(rgba):QColor("#343c4e")));p.drawRoundedRect(QRectF(x,y,width,height),3,3);};
 if(key<2){cell(6,6,43,42,key==0);cell(51,6,43,42,key==1);}
 else if(key<5){for(int i=0;i<3;++i)cell(6+i*88.0/3+1,6,88.0/3-2,42,i==key-2);}
 else if(key<9){for(int i=0;i<4;++i)cell(6+(i%2)*44+1,6+(i/2)*21+1,42,19,i==key-5);}
 else if(key==9)cell(6,6,88,42,true);else cell(18,8,64,38,true);return 1;
 }catch(...){return 0;}
}


#include <QtGui/QCursor>
API int darkelf_qt_arrangement_popup(void *button, void *panel) noexcept {
 try {
    if (!ready() || !button || !panel) return -1;
    auto *b = static_cast<QWidget*>(button), *p = static_cast<QWidget*>(panel);
    p->adjustSize();
    auto pos = b->mapToGlobal(QPoint(0, b->height()+2));
    auto *screen = b->screen();
    if (!screen) screen = QApplication::primaryScreen();
    if (screen) {
        const auto area = screen->availableGeometry();
        pos.setX(std::max(area.left(), std::min(pos.x(), area.right()-p->width()+1)));
        pos.setY(std::max(area.top(), std::min(pos.y(), area.bottom()-p->height()+1)));
    }
    p->move(pos);
    return 1;
 } catch (...) { return -1; }
}
API int darkelf_qt_arrangement_hover(void *button, void *panel) noexcept {
 try {
    if (!ready() || !button || !panel) return -1;
    auto *b = static_cast<QWidget*>(button), *p = static_cast<QWidget*>(panel);
    const QRect bounds(b->mapToGlobal(QPoint(0,0)), b->size());
    return bounds.united(p->frameGeometry()).adjusted(-4,-4,4,4).contains(QCursor::pos());
 } catch (...) { return -1; }
}
API int darkelf_qt_arrangement_tile(void *window, int col, int row, int span, int cols, int rows) noexcept {
 try {
    if (!ready() || !window) return -1;
    auto *w = static_cast<QWidget*>(window);
    if (w->isFullScreen() || w->isMaximized()) w->showNormal();
    auto *screen = w->screen();
    if (!screen) screen = QApplication::primaryScreen();
    if (!screen) return 0;
    const auto a = screen->availableGeometry();
    int out[4];
    if (!darkelf_qt_arrangement_rect(a.x(),a.y(),a.width(),a.height(),col,row,span,cols,rows,out)) return -1;
    w->setGeometry(out[0],out[1],out[2],out[3]);
    return 1;
 } catch (...) { return -1; }
}
