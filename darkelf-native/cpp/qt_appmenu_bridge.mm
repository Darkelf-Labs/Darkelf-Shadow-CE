// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

#import <AppKit/AppKit.h>
#include <QtGui/QColor>
#include <QtCore/QThread>
#include <QtWidgets/QApplication>
#define API extern "C" __attribute__((visibility("default")))
using MenuCallback = void (*)(int);
static MenuCallback callback = nullptr;
static NSMenu *shadowMenu = nil;
static NSMenu *originalMenu = nil;
static NSMenuItem *installedItem = nil;
static NSString *originalTitle = nil;
static NSColor *accent = nil;
static bool ready() { auto *app = QApplication::instance(); return app && QThread::currentThread() == app->thread() && [NSThread isMainThread]; }
@interface ShadowMenuTarget : NSObject
- (void)activate:(id)sender;
@end
@implementation ShadowMenuTarget
- (void)activate:(id)sender { NSInteger tag = [sender tag]; if (tag == 8) [NSApp hide:nil]; else if (tag == 9) [NSApp hideOtherApplications:nil]; else if (callback) callback((int)tag); }
@end
static ShadowMenuTarget *target = nil;
@interface ShadowAccentRow : NSView {
    NSString *label;
    BOOL hovered;
}
- (instancetype)initWithTitle:(NSString *)title;
- (void)clearHover;
@end
static ShadowAccentRow *activeRow = nil;
@implementation ShadowAccentRow
- (instancetype)initWithTitle:(NSString *)title {
    if ((self = [super initWithFrame:NSMakeRect(0,0,270,29)])) { label = [title copy]; hovered = NO; [self setAccessibilityLabel:title]; [self setAccessibilityRole:NSAccessibilityButtonRole]; }
    return self;
}
- (void)dealloc { if (activeRow == self) activeRow = nil; [label release]; [super dealloc]; }
- (BOOL)isFlipped { return YES; }
- (void)updateTrackingAreas {
    [super updateTrackingAreas];
    for (NSTrackingArea *area in [[self.trackingAreas copy] autorelease]) [self removeTrackingArea:area];
    NSTrackingArea *area = [[NSTrackingArea alloc] initWithRect:NSZeroRect options:NSTrackingMouseEnteredAndExited|NSTrackingMouseMoved|NSTrackingActiveAlways|NSTrackingInVisibleRect owner:self userInfo:nil];
    [self addTrackingArea:area]; [area release];
}
- (void)clearHover { hovered = NO; if (activeRow == self) activeRow = nil; [self setNeedsDisplay:YES]; }
- (void)activateHover { if (activeRow && activeRow != self) [activeRow clearHover]; activeRow = self; hovered = YES; [self setNeedsDisplay:YES]; }
- (void)mouseEntered:(NSEvent *)event { (void)event; [self activateHover]; }
- (void)mouseMoved:(NSEvent *)event { (void)event; [self activateHover]; }
- (void)mouseExited:(NSEvent *)event { (void)event; [self clearHover]; }
- (void)viewWillMoveToWindow:(NSWindow *)window { [self clearHover]; [super viewWillMoveToWindow:window]; }
- (void)drawRect:(NSRect)rect {
    (void)rect;
    if (hovered) { [(accent ?: NSColor.controlAccentColor) setFill]; [[NSBezierPath bezierPathWithRoundedRect:NSInsetRect(self.bounds,5,2) xRadius:7 yRadius:7] fill]; }
    NSColor *fg = NSColor.labelColor;
    if (hovered) { NSColor *rgb = [(accent ?: NSColor.controlAccentColor) colorUsingColorSpace:NSColorSpace.sRGBColorSpace]; CGFloat luminance = 0.2126*rgb.redComponent+0.7152*rgb.greenComponent+0.0722*rgb.blueComponent; fg = luminance > 0.55 ? NSColor.blackColor : NSColor.whiteColor; }
    [label drawAtPoint:NSMakePoint(15,6) withAttributes:@{NSFontAttributeName:[NSFont systemFontOfSize:14],NSForegroundColorAttributeName:fg}];
    NSMenuItem *item = self.enclosingMenuItem;
    NSString *key = item.keyEquivalent;
    if (key.length) {
        NSString *prefix = (item.keyEquivalentModifierMask & NSEventModifierFlagOption) ? @"⌥⌘" : @"⌘";
        NSString *shortcut = [prefix stringByAppendingString:key.uppercaseString];
        NSDictionary *attrs = @{NSFontAttributeName:[NSFont systemFontOfSize:12],NSForegroundColorAttributeName:hovered ? fg : NSColor.secondaryLabelColor};
        [shortcut drawAtPoint:NSMakePoint(self.bounds.size.width-15-[shortcut sizeWithAttributes:attrs].width,7) withAttributes:attrs];
    }
}
- (BOOL)accessibilityPerformPress { NSMenuItem *item = self.enclosingMenuItem; if (!item || !item.enabled) return NO; NSInteger tag = item.tag; [self clearHover]; [item.menu cancelTracking]; if (tag == 8) [NSApp performSelector:@selector(hide:) withObject:nil afterDelay:0]; else if (tag == 9) [NSApp performSelector:@selector(hideOtherApplications:) withObject:nil afterDelay:0]; else if (callback) callback((int)tag); return YES; }
- (void)mouseUp:(NSEvent *)event { if (NSPointInRect([self convertPoint:event.locationInWindow fromView:nil],self.bounds)) [self accessibilityPerformPress]; }
@end
static void restoreMenu() {
    if (installedItem && installedItem.submenu == shadowMenu) { installedItem.submenu = originalMenu; installedItem.title = originalTitle; }
    [installedItem release]; installedItem = nil;
    [originalMenu release]; originalMenu = nil;
    [originalTitle release]; originalTitle = nil;
}
static void addItem(NSString *title, int tag, NSString *key, bool custom) {
    NSMenuItem *item = [[NSMenuItem alloc] initWithTitle:title action:@selector(activate:) keyEquivalent:key];
    item.target = target; item.tag = tag;
    if (custom) { ShadowAccentRow *row = [[ShadowAccentRow alloc] initWithTitle:title]; item.view = row; [row release]; }
    [shadowMenu addItem:item]; [item release];
}
API int darkelf_appmenu_install(MenuCallback cb) noexcept {
    @autoreleasepool { @try {
        if (!ready() || !cb || !NSApp.mainMenu || NSApp.mainMenu.numberOfItems == 0) return 0;
        callback = cb;
        NSMenuItem *item = [NSApp.mainMenu itemAtIndex:0];
        if (item == installedItem && item.submenu == shadowMenu) return 1;
        restoreMenu();
        if (!shadowMenu) {
            target = [[ShadowMenuTarget alloc] init];
            shadowMenu = [[NSMenu alloc] initWithTitle:@"Darkelf Shadow"];
            shadowMenu.autoenablesItems = NO;
            addItem(@"About Darkelf Shadow",1,@"",true);
            addItem(@"Settings…",2,@",",true);
            [shadowMenu addItem:NSMenuItem.separatorItem];
            addItem(@"License & Attribution",3,@"",true);
            addItem(@"Darkelf on PyPI",4,@"",true);
            addItem(@"GitHub Repository",5,@"",true);
            [shadowMenu addItem:NSMenuItem.separatorItem];
            addItem(@"Hide Darkelf Shadow",8,@"h",true);
            addItem(@"Hide Others",9,@"h",true);
            [shadowMenu.itemArray.lastObject setKeyEquivalentModifierMask:NSEventModifierFlagCommand|NSEventModifierFlagOption];
            [shadowMenu addItem:NSMenuItem.separatorItem];
            addItem(@"Quit Darkelf Shadow",6,@"q",true);
        }
        installedItem = [item retain]; originalMenu = [item.submenu retain]; originalTitle = [item.title copy];
        item.title = @"Darkelf Shadow"; item.submenu = shadowMenu;
        return 1;
    } @catch (NSException *e) { (void)e; return 0; } }
}
API int darkelf_appmenu_accent(const char *hex) noexcept {
    @autoreleasepool { @try {
        if (!ready() || !hex) return 0;
        QColor c(QString::fromUtf8(hex)); if (!c.isValid()) return 0;
        NSColor *next = [NSColor colorWithSRGBRed:c.redF() green:c.greenF() blue:c.blueF() alpha:1];
        [next retain]; [accent release]; accent = next;
        for (NSMenuItem *item in shadowMenu.itemArray) [item.view setNeedsDisplay:YES];
        return 1;
    } @catch (NSException *e) { (void)e; return 0; } }
}
API int darkelf_appmenu_count() noexcept { return ready() && installedItem.submenu == shadowMenu && shadowMenu ? (int)shadowMenu.numberOfItems : 0; }
API void darkelf_appmenu_uninstall() noexcept {
    @autoreleasepool { @try { if (!ready()) return; callback = nullptr; if (activeRow) [activeRow clearHover]; restoreMenu(); [shadowMenu release]; shadowMenu = nil; [target release]; target = nil; [accent release]; accent = nil; } @catch (NSException *e) { (void)e; } }
}
