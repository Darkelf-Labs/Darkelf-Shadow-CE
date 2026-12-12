#include <QtCore/QCoreApplication>
#include <QtCore/QThread>
#include <QtCore/QtGlobal>
#include <QtWidgets/QApplication>
#include <QtWidgets/QMainWindow>
extern "C" __attribute__((visibility("default"))) const char *darkelf_qt_build_version() noexcept {
    return QT_VERSION_STR;
}
extern "C" __attribute__((visibility("default"))) int darkelf_qt_window_configure(void *pointer) noexcept {
    try {
        auto *app = qobject_cast<QApplication *>(QCoreApplication::instance());
        if (!app || QThread::currentThread() != app->thread() || !pointer) return -1;
        auto *window = static_cast<QMainWindow *>(pointer);
        window->setWindowTitle(QString());
        window->setWindowFlag(Qt::FramelessWindowHint, true);
        window->unsetCursor();
        window->resize(1200, 800);
        window->setMinimumSize(650, 440);
        return 1;
    } catch (...) { return -2; }
}
