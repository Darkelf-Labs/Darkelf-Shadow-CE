// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

#include <QtWidgets/QWidget>
#include <QtGui/QRegion>
#include <QtGui/QPainterPath>
#include <QtWidgets/QApplication>
#include <QtCore/QThread>
extern "C" int darkelf_qt_corner_mask(void *p,int radius) noexcept {
    try { auto *app=QApplication::instance(); if (!p || !app || QThread::currentThread()!=app->thread()) return 0;
        auto *w=static_cast<QWidget*>(p); QPainterPath path; path.addRoundedRect(w->rect(),qMax(0,radius),qMax(0,radius)); w->setMask(QRegion(path.toFillPolygon().toPolygon())); return 1;
    } catch (...) { return 0; }
}
extern "C" int darkelf_qt_macos_corners(void*,double,const char*) noexcept { return 0; }
