// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

#include <QtGui/QIcon>
#include <QtGui/QPixmap>
#include <QtGui/QPainter>
#include <QtGui/QColor>
#include <QtGui/QPixmapCache>
#include <QtSvg/QSvgRenderer>
#include <QtCore/QByteArray>
extern "C" int darkelf_icon_render(void *out,const char *name,const char *color,int size,const char *svg) noexcept {
 try {
  if(!out||!name||!color||!svg||size<=0||size>1024)return 0;
  QColor rgb(QString::fromUtf8(color)); if(!rgb.isValid())return 0;
  QString key=QStringLiteral("darkelf-icon:")+QString::fromUtf8(name)+":"+rgb.name(QColor::HexArgb)+":"+QString::number(size);
  QPixmap pix;
  if(!QPixmapCache::find(key,&pix)){
   QSvgRenderer renderer{QByteArray(svg)};if(!renderer.isValid())return 0;
   int dpr=QByteArray(name)=="source"?1:2;
   pix=QPixmap(size*dpr,size*dpr);pix.setDevicePixelRatio(dpr);pix.fill(Qt::transparent);
   QPainter painter(&pix);painter.setOpacity(rgb.alphaF());renderer.render(&painter,QRectF(0,0,size,size));painter.end();QPixmapCache::insert(key,pix);
  }
  *static_cast<QIcon*>(out)=QIcon(pix);return 1;
 }catch(...){return 0;}
}
