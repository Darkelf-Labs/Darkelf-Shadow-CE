// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

#import <AppKit/AppKit.h>
#import <QuartzCore/QuartzCore.h>
#include <QtWidgets/QApplication>
#include <QtWidgets/QWidget>
#include <QtCore/QThread>
#include <QtGui/QRegion>
#include <QtGui/QColor>
#include <algorithm>
#include <cmath>

static QWidget *checked_widget(void *p) {
    auto *app = qobject_cast<QApplication *>(QCoreApplication::instance());
    return app && QThread::currentThread() == app->thread() && p ? static_cast<QWidget *>(p) : nullptr;
}
extern "C" __attribute__((visibility("default"))) int darkelf_qt_corner_mask(void *p, int radius) noexcept {
    try {
        auto *w = checked_widget(p);
        if (!w) return 0;
        const int width = w->width(), height = w->height();
        radius = std::min({std::max(0, radius), width / 2, height / 2});
        QRegion region(0, radius, width, height - 2 * radius);
        for (int y = 0; y < radius; ++y) {
            const double dy = radius - y - 0.5;
            const int inset = std::max(0, int(std::ceil(radius - std::sqrt(double(radius)*radius - dy*dy) - 0.5)));
            region |= QRegion(inset, y, width - 2*inset, 1);
            region |= QRegion(inset, height - 1 - y, width - 2*inset, 1);
        }
        w->setMask(region);
        return 1;
    } catch (...) { return 0; }
}
extern "C" __attribute__((visibility("default"))) int darkelf_qt_macos_corners(void *p, double radius, const char *border) noexcept {
    @autoreleasepool {
        @try {
            try {
                auto *w = checked_widget(p);
                if (!w) return 0;
                NSView *view = reinterpret_cast<NSView *>(w->winId());
                NSWindow *window = [view window];
                NSView *content = [window contentView];
                if (!window || !content) return 0;
                [content setWantsLayer:YES];
                CALayer *layer = [content layer];
                if (!layer) return 0;
                [window setOpaque:NO];
                [window setBackgroundColor:[NSColor clearColor]];
                [layer setCornerRadius:radius];
                [layer setMasksToBounds:YES];
                if ([layer respondsToSelector:@selector(setCornerCurve:)])
                    [layer setCornerCurve:kCACornerCurveContinuous];
                if (border) {
                    QColor c(QString::fromUtf8(border));
                    NSColor *native = [NSColor colorWithSRGBRed:c.redF() green:c.greenF() blue:c.blueF() alpha:c.alphaF()];
                    CGColorRef cg = [native CGColor];
                    if (!cg) return 0;
                    [layer setBorderColor:cg];
                    [layer setBorderWidth:1.0];
                }
                [window setHasShadow:YES];
                [window invalidateShadow];
                return 1;
            } catch (...) { return 0; }
        } @catch (NSException *exception) { return 0; }
    }
}
