#include <QtCore/QCoreApplication>
#include <QtCore/QThread>
#include <QtCore/QtGlobal>
#include <QtWidgets/QApplication>
#include <QtWidgets/QToolBar>
extern "C" __attribute__((visibility("default"))) const char *darkelf_qt_build_version() noexcept {
    return QT_VERSION_STR;
}
extern "C" __attribute__((visibility("default"))) int darkelf_qt_toolbar_configure(void *pointer) noexcept {
    try {
        auto *app = qobject_cast<QApplication *>(QCoreApplication::instance());
        if (!app || QThread::currentThread() != app->thread() || !pointer) return -1;
        // Borrowed pointer supplied by Shiboken; never retained or deleted.
        auto *toolbar = static_cast<QToolBar *>(pointer);
        toolbar->setMovable(false);
        toolbar->setIconSize(QSize(24, 24));
        return 1;
    } catch (...) { return -2; }
}
