// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

#include <QtWidgets/QApplication>
#include <QtWidgets/QMenu>
#include <QtWidgets/QWidgetAction>
#include <QtWidgets/QPushButton>
#include <QtWidgets/QGridLayout>
#include <QtGui/QScreen>
#include <QtGui/QPainter>
#include <QtGui/QIcon>
#include <QtGui/QPalette>
#include <QtGui/QPixmap>
#include <algorithm>
#include <QtCore/QVariant>
extern "C" int darkelf_shield_position(void *ptr) noexcept {
 auto m=static_cast<QMenu*>(ptr); if(!m)return 0;
 auto p=qobject_cast<QMenu*>(m->parentWidget()); if(!m->isVisible()||!p)return 1;
 auto r=p->frameGeometry(); auto a=p->mapToGlobal(p->actionGeometry(m->menuAction()).topLeft());
 auto screen=QApplication::screenAt(r.center()); if(!screen)screen=p->screen(); if(!screen)return 0;
 auto b=screen->availableGeometry(); int w=m->width(),h=m->height(),left=r.left()-w-8,right=r.right()+9;
 int x=left>=b.left()?left:right+w-1<=b.right()?right:std::max(b.left(),std::min(left,b.right()-w+1));
 m->move(x,std::max(b.top(),std::min(a.y(),b.bottom()-h+1))); return 1;
}
extern "C" int darkelf_local_icon(void *out,const char *color,int size,int kind) noexcept {
 if(!out||!color||size<=0||size>1024)return 0;
 QPixmap pix(size,size); pix.fill(Qt::transparent); QPainter p(&pix); p.setRenderHint(QPainter::Antialiasing);
 QPen pen{QColor(QString::fromUtf8(color))}; pen.setWidth(2); if(kind==1)pen.setCapStyle(Qt::RoundCap); p.setPen(pen);
 if(kind==0){double w=size*.42,h=size*.34,x=(size-w)/2,y=size*.48; p.drawRoundedRect(QRectF(x,y,w,h),2,2);p.drawArc(QRect(int(x),int(size*.18),int(w),int(size*.50)),0,180*16);}
 else {double m=size*.25;p.drawLine(QPointF(m,m),QPointF(size-m,size-m));p.drawLine(QPointF(size-m,m),QPointF(m,size-m));}
 p.end(); *static_cast<QIcon*>(out)=QIcon(pix);return 1;
}
extern "C" int darkelf_accent_palette(const char *color) noexcept {
 if(!color||!qApp)return 0; QColor c(QString::fromUtf8(color)); if(!c.isValid())return 0;
 auto p=qApp->palette(); for(auto role:{QPalette::Text,QPalette::ButtonText,QPalette::Highlight,QPalette::Link,QPalette::LinkVisited})p.setColor(role,c);
 p.setColor(QPalette::HighlightedText,QColor("#0a0b10"));qApp->setPalette(p);return 1;
}
extern "C" int darkelf_ui_sheet(void*,int,const char*const*,int) noexcept;
extern "C" int darkelf_color_palette(void *ptr,void **out) noexcept {
 if(!ptr||!out)return 0; auto menu=static_cast<QMenu*>(ptr); auto palette=new QWidget(menu); auto grid=new QGridLayout(palette);grid->setSpacing(2);grid->setContentsMargins(4,4,4,4);
 const char *colors[]={"#34C759","#444444","#666666","#999999","#ff4d4f","#ff7a45","#ffa940","#ffd666","#73d13d","#36cfc9","#40a9ff","#597ef7","#9254de","#f759ab","#bfbfbf","#FFFFFF","#FFC0CB","#00BFA6","#FF6F61","#8BC34A","#FFB6C1","#FFD700","#7B68EE","#20B2AA"};
 for(int i=0;i<24;++i){auto b=new QPushButton(palette);b->setFixedSize(20,20);b->setProperty("darkelfColor",QString::fromUtf8(colors[i]));const char *args[]={colors[i]};if(!darkelf_ui_sheet(b,7,args,1)){delete palette;return 0;}grid->addWidget(b,i/8,i%8);out[i]=b;}
 auto action=new QWidgetAction(menu);action->setDefaultWidget(palette);menu->addAction(action);return 1;
}
