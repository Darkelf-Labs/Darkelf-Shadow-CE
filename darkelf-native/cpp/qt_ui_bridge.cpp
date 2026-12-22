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
extern "C" DARKELF_EXPORT int darkelf_ui_sheet(void *ptr, int id, const char *const *values, int count) noexcept {
 try {
 auto *app=QApplication::instance(); if(!app || QThread::currentThread()!=app->thread() || !ptr || count<0 || (count && !values)) return 0;
 QString sheet;
 switch(id) {
 case 0: { // window_arrangement.py
 if(count!=0) return 0;
 sheet += QString::fromUtf8(R"D749QSS(border: none; background: transparent; padding: 0;)D749QSS");
 break; }
 case 1: { // window_arrangement.py
 if(count!=1) return 0;
 sheet += QString::fromUtf8(R"D749QSS(QPushButton#ShadowLayoutTile {background:#111722; border:1px solid #30394b; border-radius:10px;}QPushButton#ShadowLayoutTile:hover {background:#1a2130; border:1px solid )D749QSS");
 if(!values[0]) return 0; sheet += QString::fromUtf8(values[0]);
 sheet += QString::fromUtf8(R"D749QSS(;}QPushButton#ShadowLayoutTile:pressed {background:#252d3d;})D749QSS");
 break; }
 case 2: { // window_arrangement.py
 if(count!=0) return 0;
 sheet += QString::fromUtf8(R"D749QSS(color:#e8edf6; background:transparent; font-size:11px; font-weight:600;)D749QSS");
 break; }
 case 3: { // window_arrangement.py
 if(count!=0) return 0;
 sheet += QString::fromUtf8(R"D749QSS(QWidget#ShadowTitleBar {background:#050609;})D749QSS");
 break; }
 case 4: { // window_arrangement.py
 if(count!=0) return 0;
 sheet += QString::fromUtf8(R"D749QSS(QWidget#ShadowArrangementContent {background:#080b11; border-radius:12px;})D749QSS");
 break; }
 case 5: { // window_arrangement.py
 if(count!=0) return 0;
 sheet += QString::fromUtf8(R"D749QSS(color:#f5f6fb; font-size:14px; font-weight:700;)D749QSS");
 break; }
 case 6: { // window_arrangement.py
 if(count!=1) return 0;
 sheet += QString::fromUtf8(R"D749QSS(QPushButton {color:#f2f4fa; background:#161c27; border:1px solid #384255; border-radius:9px; padding:7px; font-weight:600; text-align:left;}QPushButton:hover {border-color:)D749QSS");
 if(!values[0]) return 0; sheet += QString::fromUtf8(values[0]);
 sheet += QString::fromUtf8(R"D749QSS(; background:#252b39;})D749QSS");
 break; }
 case 7: { // browser_downloads.py
 if(count!=1) return 0;
 sheet += QString::fromUtf8(R"D749QSS(
            QPushButton {
                background:)D749QSS");
 if(!values[0]) return 0; sheet += QString::fromUtf8(values[0]);
 sheet += QString::fromUtf8(R"D749QSS(;
                border:1px solid #555;
            }
            QPushButton:hover {
                border:2px solid white;
            }
            )D749QSS");
 break; }
 case 8: { // browser_features.py
 if(count!=1) return 0;
 sheet += QString::fromUtf8(R"D749QSS(
        QFrame {
            background:#11161d;
            border:1px solid #242b36;
            border-radius:16px;
        }

        QLabel {
            background:transparent;
            color:white;
        }

        QPushButton {
            background:#1a2028;
            border:1px solid #313b48;
            border-radius:10px;
            color:white;
            padding:6px 16px;
        }

        QPushButton:hover {
            border:1px solid )D749QSS");
 if(!values[0]) return 0; sheet += QString::fromUtf8(values[0]);
 sheet += QString::fromUtf8(R"D749QSS(;
        }
        )D749QSS");
 break; }
 case 9: { // browser_features.py
 if(count!=0) return 0;
 sheet += QString::fromUtf8(R"D749QSS(
            font-size:16px;
            font-weight:700;
            color:white;
        )D749QSS");
 break; }
 case 10: { // browser_features.py
 if(count!=0) return 0;
 sheet += QString::fromUtf8(R"D749QSS(
            color:#8f99a6;
            font-size:12px;
        )D749QSS");
 break; }
 case 11: { // browser_features.py
 if(count!=2) return 0;
 sheet += QString::fromUtf8(R"D749QSS(
        QWidget#BookmarkManagerBody {
            background:transparent;
            border:none;
        }

        QLabel {
            color:#e8edf5;
            background:transparent;
        }

        QFrame#panel {
            background:#111722;
            border:1px solid #242e3b;
            border-radius:14px;
        }

        QFrame#listCard {
            background:#0f1520;
            border:1px solid #212a36;
            border-radius:12px;
        }

        QPushButton {
            background:#141b27;
            color:#e8edf5;
            border:1px solid #2b3646;
            border-radius:10px;
            padding:8px 14px;
        }

        QPushButton:hover {
            border:1px solid )D749QSS");
 if(!values[0]) return 0; sheet += QString::fromUtf8(values[0]);
 sheet += QString::fromUtf8(R"D749QSS(;
        }

        QPushButton#accent {
            background:)D749QSS");
 if(!values[1]) return 0; sheet += QString::fromUtf8(values[1]);
 sheet += QString::fromUtf8(R"D749QSS(;
            color:#05070b;
            font-weight:700;
            border:none;
        }

        QScrollArea {
            border:none;
            background:transparent;
        }
        )D749QSS");
 break; }
 case 12: { // browser_features.py
 if(count!=0) return 0;
 sheet += QString::fromUtf8(R"D749QSS(font-size:16px;font-weight:700;color:white;)D749QSS");
 break; }
 case 13: { // browser_features.py
 if(count!=0) return 0;
 sheet += QString::fromUtf8(R"D749QSS(font-size:14px;font-weight:700;color:#c9d4e0;padding-top:2px;)D749QSS");
 break; }
 case 14: { // browser_features.py
 if(count!=0) return 0;
 sheet += QString::fromUtf8(R"D749QSS(QScrollArea { border: 0; background: transparent; } QScrollArea > QWidget > QWidget { background: transparent; })D749QSS");
 break; }
 case 15: { // browser_features.py
 if(count!=3) return 0;
 sheet += QString::fromUtf8(R"D749QSS(
        QFrame {
            background:#10131a;
            border-top:1px solid #20242d;
            border-bottom:1px solid #20242d;
        }

        QLineEdit {
            background:#161b24;
            color:white;
            border:1px solid #252b36;
            border-radius:8px;
            padding:5px 10px;
            selection-background-color:)D749QSS");
 if(!values[0]) return 0; sheet += QString::fromUtf8(values[0]);
 sheet += QString::fromUtf8(R"D749QSS(;
            selection-color:black;
        }

        QLineEdit:focus {
            border:1px solid )D749QSS");
 if(!values[1]) return 0; sheet += QString::fromUtf8(values[1]);
 sheet += QString::fromUtf8(R"D749QSS(;
        }

        QLabel {
            color:#8f99a6;
            background:transparent;
            font-size:12px;
        }

        QToolButton {
            background: transparent;
            border: none;
            color: #cfd8e3;
            border-radius: 8px;

            padding: 0;
        }

        QToolButton:hover {
            color:)D749QSS");
 if(!values[2]) return 0; sheet += QString::fromUtf8(values[2]);
 sheet += QString::fromUtf8(R"D749QSS(;
            background:rgba(255,255,255,.08);
        }

        QToolButton:pressed {
            background: rgba(255,255,255,.15);
        }
        )D749QSS");
 break; }
 case 16: { // browser_features.py
 if(count!=2) return 0;
 sheet += QString::fromUtf8(R"D749QSS(
            QDialog#DarkelfNukePanel { background: transparent; }
            QFrame#NukePanelCard {
                background-color: rgba(8, 11, 17, 215);
                border: 1px solid )D749QSS");
 if(!values[0]) return 0; sheet += QString::fromUtf8(values[0]);
 sheet += QString::fromUtf8(R"D749QSS(;
                border-radius: 18px;
            }
            QLabel { background: transparent; border: none; }
            QLabel#NukeTitle { color: #f2f4fa; font-size: 22px; font-weight: 700; }
            QLabel#NukeText { color: #a9b4c4; font-size: 13px; }
            QLabel#NukeWarning { color: #ff9696; font-size: 12px; }
            QPushButton {
                background: #161c27; color: #e9eef8;
                border: 1px solid #384255; border-radius: 10px;
                min-height: 38px; padding: 0 18px; font-size: 13px;
            }
            QPushButton:hover { border-color: )D749QSS");
 if(!values[1]) return 0; sheet += QString::fromUtf8(values[1]);
 sheet += QString::fromUtf8(R"D749QSS(; background: #222a38; }
            QPushButton#NukeConfirm {
                background: #4b1d27; color: #ffe7e7;
                border: 1px solid #b74b5a; font-weight: 700;
            }
            QPushButton#NukeConfirm:hover { background: #692631; border-color: #ff7888; }
        )D749QSS");
 break; }
 case 17: { // browser_features.py
 if(count!=1) return 0;
 sheet += QString::fromUtf8(R"D749QSS(
                background:)D749QSS");
 if(!values[0]) return 0; sheet += QString::fromUtf8(values[0]);
 sheet += QString::fromUtf8(R"D749QSS(;
                color:black;
                border-radius:21px;
                font-size:18px;
                font-weight:bold;
            )D749QSS");
 break; }
 case 18: { // browser_features.py
 if(count!=0) return 0;
 sheet += QString::fromUtf8(R"D749QSS(
                color:#7b8592;
                font-size:15px;
                padding:50px;
            )D749QSS");
 break; }
 case 19: { // darkelf_inspector.py
 if(count!=6) return 0;
 sheet += QString::fromUtf8(R"D749QSS(
            QLabel {
                color: )D749QSS");
 if(!values[0]) return 0; sheet += QString::fromUtf8(values[0]);
 sheet += QString::fromUtf8(R"D749QSS(;
                background: rgba()D749QSS");
 if(!values[1]) return 0; sheet += QString::fromUtf8(values[1]);
 sheet += QString::fromUtf8(R"D749QSS(, )D749QSS");
 if(!values[2]) return 0; sheet += QString::fromUtf8(values[2]);
 sheet += QString::fromUtf8(R"D749QSS(, )D749QSS");
 if(!values[3]) return 0; sheet += QString::fromUtf8(values[3]);
 sheet += QString::fromUtf8(R"D749QSS(, 0.10);
                border: 1px solid )D749QSS");
 if(!values[4]) return 0; sheet += QString::fromUtf8(values[4]);
 sheet += QString::fromUtf8(R"D749QSS(;
                border-radius: 12px;
                padding: 2px 10px;
                font-family: )D749QSS");
 if(!values[5]) return 0; sheet += QString::fromUtf8(values[5]);
 sheet += QString::fromUtf8(R"D749QSS(;
                font-size: 11px;
                font-weight: 700;
            }
        )D749QSS");
 break; }
 case 20: { // darkelf_inspector.py
 if(count!=2) return 0;
 sheet += QString::fromUtf8(R"D749QSS(
            QLabel {
                color: )D749QSS");
 if(!values[0]) return 0; sheet += QString::fromUtf8(values[0]);
 sheet += QString::fromUtf8(R"D749QSS(;
                font-family: )D749QSS");
 if(!values[1]) return 0; sheet += QString::fromUtf8(values[1]);
 sheet += QString::fromUtf8(R"D749QSS(;
                font-size: 14px;
                font-weight: 800;
                padding: 4px 0;
            }
        )D749QSS");
 break; }
 case 21: { // darkelf_inspector.py
 if(count!=2) return 0;
 sheet += QString::fromUtf8(R"D749QSS(
            QFrame#DarkelfCard {
                background: )D749QSS");
 if(!values[0]) return 0; sheet += QString::fromUtf8(values[0]);
 sheet += QString::fromUtf8(R"D749QSS(;
                border: 1px solid )D749QSS");
 if(!values[1]) return 0; sheet += QString::fromUtf8(values[1]);
 sheet += QString::fromUtf8(R"D749QSS(;
                border-radius: 14px;
            }
        )D749QSS");
 break; }
 case 22: { // darkelf_inspector.py
 if(count!=5) return 0;
 sheet += QString::fromUtf8(R"D749QSS(
            QPlainTextEdit {
                background: )D749QSS");
 if(!values[0]) return 0; sheet += QString::fromUtf8(values[0]);
 sheet += QString::fromUtf8(R"D749QSS(;
                color: )D749QSS");
 if(!values[1]) return 0; sheet += QString::fromUtf8(values[1]);
 sheet += QString::fromUtf8(R"D749QSS(;
                border: 1px solid )D749QSS");
 if(!values[2]) return 0; sheet += QString::fromUtf8(values[2]);
 sheet += QString::fromUtf8(R"D749QSS(;
                border-radius: 12px;
                padding: 10px;
                selection-background-color: )D749QSS");
 if(!values[3]) return 0; sheet += QString::fromUtf8(values[3]);
 sheet += QString::fromUtf8(R"D749QSS(;
                font-family: )D749QSS");
 if(!values[4]) return 0; sheet += QString::fromUtf8(values[4]);
 sheet += QString::fromUtf8(R"D749QSS(;
                font-size: 12px;
            }
        )D749QSS");
 break; }
 case 23: { // darkelf_inspector.py
 if(count!=5) return 0;
 sheet += QString::fromUtf8(R"D749QSS(
            QLineEdit {
                background: )D749QSS");
 if(!values[0]) return 0; sheet += QString::fromUtf8(values[0]);
 sheet += QString::fromUtf8(R"D749QSS(;
                color: )D749QSS");
 if(!values[1]) return 0; sheet += QString::fromUtf8(values[1]);
 sheet += QString::fromUtf8(R"D749QSS(;
                border: 1px solid )D749QSS");
 if(!values[2]) return 0; sheet += QString::fromUtf8(values[2]);
 sheet += QString::fromUtf8(R"D749QSS(;
                border-radius: 10px;
                padding: 7px 10px;
                font-family: )D749QSS");
 if(!values[3]) return 0; sheet += QString::fromUtf8(values[3]);
 sheet += QString::fromUtf8(R"D749QSS(;
                font-size: 12px;
            }

            QLineEdit:focus {
                border: 1px solid )D749QSS");
 if(!values[4]) return 0; sheet += QString::fromUtf8(values[4]);
 sheet += QString::fromUtf8(R"D749QSS(;
                background: #0d1320;
            }
        )D749QSS");
 break; }
 case 24: { // darkelf_inspector.py
 if(count!=3) return 0;
 sheet += QString::fromUtf8(R"D749QSS(
            QPlainTextEdit {
                background:)D749QSS");
 if(!values[0]) return 0; sheet += QString::fromUtf8(values[0]);
 sheet += QString::fromUtf8(R"D749QSS(;
                border:1px solid )D749QSS");
 if(!values[1]) return 0; sheet += QString::fromUtf8(values[1]);
 sheet += QString::fromUtf8(R"D749QSS(;
                border-radius:8px;
                color:)D749QSS");
 if(!values[2]) return 0; sheet += QString::fromUtf8(values[2]);
 sheet += QString::fromUtf8(R"D749QSS(;
                font-family:Menlo, Consolas, monospace;
                font-size:11px;
                padding:8px;
            }
        )D749QSS");
 break; }
 case 25: { // darkelf_inspector.py
 if(count!=3) return 0;
 sheet += QString::fromUtf8(R"D749QSS(
            QPlainTextEdit {
                background: )D749QSS");
 if(!values[0]) return 0; sheet += QString::fromUtf8(values[0]);
 sheet += QString::fromUtf8(R"D749QSS(;
                border: 1px solid )D749QSS");
 if(!values[1]) return 0; sheet += QString::fromUtf8(values[1]);
 sheet += QString::fromUtf8(R"D749QSS(;
                border-radius: 10px;
                color: )D749QSS");
 if(!values[2]) return 0; sheet += QString::fromUtf8(values[2]);
 sheet += QString::fromUtf8(R"D749QSS(;
                font-family: "Menlo";
                font-size: 12px;
                padding: 10px;
            }
        )D749QSS");
 break; }
 case 26: { // darkelf_inspector.py
 if(count!=3) return 0;
 sheet += QString::fromUtf8(R"D749QSS(
            QPlainTextEdit {
                background: )D749QSS");
 if(!values[0]) return 0; sheet += QString::fromUtf8(values[0]);
 sheet += QString::fromUtf8(R"D749QSS(;
                border: 1px solid )D749QSS");
 if(!values[1]) return 0; sheet += QString::fromUtf8(values[1]);
 sheet += QString::fromUtf8(R"D749QSS(;
                border-radius: 10px;
                color: )D749QSS");
 if(!values[2]) return 0; sheet += QString::fromUtf8(values[2]);
 sheet += QString::fromUtf8(R"D749QSS(;
                font-family: "Menlo";
                font-size: 12px;
                padding: 10px;
            }
        )D749QSS");
 break; }
 case 27: { // darkelf_inspector.py
 if(count!=40) return 0;
 sheet += QString::fromUtf8(R"D749QSS(

        QWidget {
            background: )D749QSS");
 if(!values[0]) return 0; sheet += QString::fromUtf8(values[0]);
 sheet += QString::fromUtf8(R"D749QSS(;
            color: )D749QSS");
 if(!values[1]) return 0; sheet += QString::fromUtf8(values[1]);
 sheet += QString::fromUtf8(R"D749QSS(;
            font-family: )D749QSS");
 if(!values[2]) return 0; sheet += QString::fromUtf8(values[2]);
 sheet += QString::fromUtf8(R"D749QSS(;
            font-size: 12px;
        }

        /* =====================================================
        Header
        ===================================================== */

        QFrame#DevToolsHeader {
            background: qlineargradient(
                x1:0, y1:0,
                x2:1, y2:0,
                stop:0 #0b1017,
                stop:1 #121923
            );

            border: 1px solid )D749QSS");
 if(!values[3]) return 0; sheet += QString::fromUtf8(values[3]);
 sheet += QString::fromUtf8(R"D749QSS(;
            border-radius: 14px;
        }

    QLabel#DevToolsTitle {
            color: white;
            font-size: 20px;
            font-weight: 800;
        }

        QLabel#DevToolsSubtitle {
            color: )D749QSS");
 if(!values[4]) return 0; sheet += QString::fromUtf8(values[4]);
 sheet += QString::fromUtf8(R"D749QSS(;
            font-size: 11px;
        }

        /* =====================================================
        Tabs
        ===================================================== */

        QTabWidget::pane {
            border: 1px solid )D749QSS");
 if(!values[5]) return 0; sheet += QString::fromUtf8(values[5]);
 sheet += QString::fromUtf8(R"D749QSS(;
            background: )D749QSS");
 if(!values[6]) return 0; sheet += QString::fromUtf8(values[6]);
 sheet += QString::fromUtf8(R"D749QSS(;
            border-radius: 12px;
            top: -1px;
        }

        QTabBar::tab {

            background: transparent;

            color: )D749QSS");
 if(!values[7]) return 0; sheet += QString::fromUtf8(values[7]);
 sheet += QString::fromUtf8(R"D749QSS(;

            min-width: 105px;

            padding: 9px 18px;

            margin-right: 4px;

            border-top-left-radius: 8px;
            border-top-right-radius: 8px;
        }

        QTabBar::tab:selected {

            color: white;

            background: rgba()D749QSS");
 if(!values[8]) return 0; sheet += QString::fromUtf8(values[8]);
 sheet += QString::fromUtf8(R"D749QSS(,)D749QSS");
 if(!values[9]) return 0; sheet += QString::fromUtf8(values[9]);
 sheet += QString::fromUtf8(R"D749QSS(,)D749QSS");
 if(!values[10]) return 0; sheet += QString::fromUtf8(values[10]);
 sheet += QString::fromUtf8(R"D749QSS(,.14);

            border-bottom: 2px solid )D749QSS");
 if(!values[11]) return 0; sheet += QString::fromUtf8(values[11]);
 sheet += QString::fromUtf8(R"D749QSS(;
        }

        QTabBar::tab:hover {

            color: white;

            background: rgba(255,255,255,.05);
        }

        /* =====================================================
        Console
        ===================================================== */

        QPlainTextEdit,
        QTextEdit {

            background: #070a0f;

            color: )D749QSS");
 if(!values[12]) return 0; sheet += QString::fromUtf8(values[12]);
 sheet += QString::fromUtf8(R"D749QSS(;

            border: 1px solid )D749QSS");
 if(!values[13]) return 0; sheet += QString::fromUtf8(values[13]);
 sheet += QString::fromUtf8(R"D749QSS(;

            border-radius: 12px;

            selection-background-color: )D749QSS");
 if(!values[14]) return 0; sheet += QString::fromUtf8(values[14]);
 sheet += QString::fromUtf8(R"D749QSS(;

            padding: 8px;

            font-family: )D749QSS");
 if(!values[15]) return 0; sheet += QString::fromUtf8(values[15]);
 sheet += QString::fromUtf8(R"D749QSS(;

            font-size: 12px;
        }

        /* =====================================================
        Tree
        ===================================================== */

        QTreeWidget {

            background: #090d13;

            border: 1px solid )D749QSS");
 if(!values[16]) return 0; sheet += QString::fromUtf8(values[16]);
 sheet += QString::fromUtf8(R"D749QSS(;

            border-radius: 10px;

            outline: none;
        }

        QTreeWidget::item {

            padding: 4px;
        }

        QTreeWidget::item:selected {

            background: rgba()D749QSS");
 if(!values[17]) return 0; sheet += QString::fromUtf8(values[17]);
 sheet += QString::fromUtf8(R"D749QSS(,)D749QSS");
 if(!values[18]) return 0; sheet += QString::fromUtf8(values[18]);
 sheet += QString::fromUtf8(R"D749QSS(,)D749QSS");
 if(!values[19]) return 0; sheet += QString::fromUtf8(values[19]);
 sheet += QString::fromUtf8(R"D749QSS(,.18);

            color: white;
        }

        /* =====================================================
        Tables
        ===================================================== */

        QTableWidget {

            background: #090d13;

            alternate-background-color: #0e131b;

            border: 1px solid )D749QSS");
 if(!values[20]) return 0; sheet += QString::fromUtf8(values[20]);
 sheet += QString::fromUtf8(R"D749QSS(;

            border-radius: 10px;

            gridline-color: #1d2d40;

            selection-background-color: rgba()D749QSS");
 if(!values[21]) return 0; sheet += QString::fromUtf8(values[21]);
 sheet += QString::fromUtf8(R"D749QSS(,)D749QSS");
 if(!values[22]) return 0; sheet += QString::fromUtf8(values[22]);
 sheet += QString::fromUtf8(R"D749QSS(,)D749QSS");
 if(!values[23]) return 0; sheet += QString::fromUtf8(values[23]);
 sheet += QString::fromUtf8(R"D749QSS(,.20);
        }

        QHeaderView::section {

            background: #10161f;

            color: white;

            padding: 6px;

            border: none;

            border-bottom: 1px solid )D749QSS");
 if(!values[24]) return 0; sheet += QString::fromUtf8(values[24]);
 sheet += QString::fromUtf8(R"D749QSS(;
        }

        /* =====================================================
        Lists
        ===================================================== */

        QListWidget {

            background: #090d13;

            border: 1px solid )D749QSS");
 if(!values[25]) return 0; sheet += QString::fromUtf8(values[25]);
 sheet += QString::fromUtf8(R"D749QSS(;

            border-radius: 10px;
        }

        QListWidget::item {

            padding: 8px;
        }

        QListWidget::item:selected {

            background: rgba()D749QSS");
 if(!values[26]) return 0; sheet += QString::fromUtf8(values[26]);
 sheet += QString::fromUtf8(R"D749QSS(,)D749QSS");
 if(!values[27]) return 0; sheet += QString::fromUtf8(values[27]);
 sheet += QString::fromUtf8(R"D749QSS(,)D749QSS");
 if(!values[28]) return 0; sheet += QString::fromUtf8(values[28]);
 sheet += QString::fromUtf8(R"D749QSS(,.16);
        }

        /* =====================================================
        Input
        ===================================================== */

        QLineEdit {

            background: #10161f;

            color: white;
    
            border: 1px solid )D749QSS");
 if(!values[29]) return 0; sheet += QString::fromUtf8(values[29]);
 sheet += QString::fromUtf8(R"D749QSS(;
    
            border-radius: 10px;

            padding: 7px 10px;

            selection-background-color: )D749QSS");
 if(!values[30]) return 0; sheet += QString::fromUtf8(values[30]);
 sheet += QString::fromUtf8(R"D749QSS(;

            font-family: )D749QSS");
 if(!values[31]) return 0; sheet += QString::fromUtf8(values[31]);
 sheet += QString::fromUtf8(R"D749QSS(;
        }

        QLineEdit:focus {

            border: 1px solid )D749QSS");
 if(!values[32]) return 0; sheet += QString::fromUtf8(values[32]);
 sheet += QString::fromUtf8(R"D749QSS(;
        }

        /* =====================================================
        Buttons
        ===================================================== */

        QPushButton {

            background: #161d28;

            color: white;

            border: 1px solid )D749QSS");
 if(!values[33]) return 0; sheet += QString::fromUtf8(values[33]);
 sheet += QString::fromUtf8(R"D749QSS(;

            border-radius: 10px;

            padding: 7px 14px;
        }

        QPushButton:hover {

            background: #202938;
        }

        QPushButton:pressed {

            background: #111722;
        }

        QPushButton#AccentButton {

            background: )D749QSS");
 if(!values[34]) return 0; sheet += QString::fromUtf8(values[34]);
 sheet += QString::fromUtf8(R"D749QSS(;

            color: white;

            border: none;

            font-weight: 700;
        }

        QPushButton#AccentButton:hover {
    
            background: )D749QSS");
 if(!values[35]) return 0; sheet += QString::fromUtf8(values[35]);
 sheet += QString::fromUtf8(R"D749QSS(;
        }

        /* =====================================================
        Splitters
        ===================================================== */

        QSplitter::handle {

            background: #151c26;
        }

        QSplitter::handle:horizontal {

            width: 2px;
        }

        QSplitter::handle:vertical {

            height: 2px;
        }

        /* =====================================================
        Status Strip
        ===================================================== */

        QFrame#StatusStrip {

            background: #0b1017;

            border: 1px solid )D749QSS");
 if(!values[36]) return 0; sheet += QString::fromUtf8(values[36]);
 sheet += QString::fromUtf8(R"D749QSS(;

            border-radius: 10px;
        }

        QLabel#StatusText {

            color: )D749QSS");
 if(!values[37]) return 0; sheet += QString::fromUtf8(values[37]);
 sheet += QString::fromUtf8(R"D749QSS(;

            padding-left: 4px;
        }

        /* =====================================================
        Scrollbars
        ===================================================== */

        QScrollBar:vertical {

            background: transparent;

            width: 10px;
        }

        QScrollBar::handle:vertical {

            background: #2d3748;

            border-radius: 5px;

            min-height: 28px;
        }

        QScrollBar::handle:vertical:hover {

            background: )D749QSS");
 if(!values[38]) return 0; sheet += QString::fromUtf8(values[38]);
 sheet += QString::fromUtf8(R"D749QSS(;
        }

        QScrollBar::add-line:vertical,
        QScrollBar::sub-line:vertical {

            height: 0px;
        }

        QScrollBar:horizontal {

            background: transparent;

            height: 10px;
        }

        QScrollBar::handle:horizontal {

            background: #2d3748;

            border-radius: 5px;

            min-width: 28px;
        }

        QScrollBar::handle:horizontal:hover {

            background: )D749QSS");
 if(!values[39]) return 0; sheet += QString::fromUtf8(values[39]);
 sheet += QString::fromUtf8(R"D749QSS(;
        }

        QScrollBar::add-line:horizontal,
        QScrollBar::sub-line:horizontal {

            width: 0px;
        }

        )D749QSS");
 break; }
 case 28: { // darkelf_inspector.py
 if(count!=2) return 0;
 sheet += QString::fromUtf8(R"D749QSS(
                QFrame {
                    background: )D749QSS");
 if(!values[0]) return 0; sheet += QString::fromUtf8(values[0]);
 sheet += QString::fromUtf8(R"D749QSS(;
                    border: 1px solid )D749QSS");
 if(!values[1]) return 0; sheet += QString::fromUtf8(values[1]);
 sheet += QString::fromUtf8(R"D749QSS(;
                    border-radius: 10px;
                }
            )D749QSS");
 break; }
 case 29: { // darkelf_inspector.py
 if(count!=1) return 0;
 sheet += QString::fromUtf8(R"D749QSS(
                color:)D749QSS");
 if(!values[0]) return 0; sheet += QString::fromUtf8(values[0]);
 sheet += QString::fromUtf8(R"D749QSS(;
                font-size:11px;
                font-weight:600;
                border:none;
            )D749QSS");
 break; }
 case 30: { // darkelf_inspector.py
 if(count!=1) return 0;
 sheet += QString::fromUtf8(R"D749QSS(
                color:)D749QSS");
 if(!values[0]) return 0; sheet += QString::fromUtf8(values[0]);
 sheet += QString::fromUtf8(R"D749QSS(;
                font-size:18px;
                font-weight:700;
                border:none;
            )D749QSS");
 break; }
 case 31: { // darkelf_inspector.py
 if(count!=2) return 0;
 sheet += QString::fromUtf8(R"D749QSS(
                QFrame {
                    background: )D749QSS");
 if(!values[0]) return 0; sheet += QString::fromUtf8(values[0]);
 sheet += QString::fromUtf8(R"D749QSS(;
                    border: 1px solid )D749QSS");
 if(!values[1]) return 0; sheet += QString::fromUtf8(values[1]);
 sheet += QString::fromUtf8(R"D749QSS(;
                    border-radius: 10px;
                }
            )D749QSS");
 break; }
 case 32: { // darkelf_inspector.py
 if(count!=1) return 0;
 sheet += QString::fromUtf8(R"D749QSS(
                color: )D749QSS");
 if(!values[0]) return 0; sheet += QString::fromUtf8(values[0]);
 sheet += QString::fromUtf8(R"D749QSS(;
                font-size: 11px;
                font-weight: 600;
                border: none;
            )D749QSS");
 break; }
 case 33: { // darkelf_inspector.py
 if(count!=1) return 0;
 sheet += QString::fromUtf8(R"D749QSS(
                color: )D749QSS");
 if(!values[0]) return 0; sheet += QString::fromUtf8(values[0]);
 sheet += QString::fromUtf8(R"D749QSS(;
                font-size: 18px;
                font-weight: 700;
                border: none;
            )D749QSS");
 break; }
 case 34: { // settings_pages.py
 if(count!=3) return 0;
 sheet += QString::fromUtf8(R"D749QSS(
        background:qlineargradient(
            x1:0,y1:0,
            x2:1,y2:1,
            stop:0 )D749QSS");
 if(!values[0]) return 0; sheet += QString::fromUtf8(values[0]);
 sheet += QString::fromUtf8(R"D749QSS(,
            stop:.5 )D749QSS");
 if(!values[1]) return 0; sheet += QString::fromUtf8(values[1]);
 sheet += QString::fromUtf8(R"D749QSS(,
            stop:1 )D749QSS");
 if(!values[2]) return 0; sheet += QString::fromUtf8(values[2]);
 sheet += QString::fromUtf8(R"D749QSS(
        );
        border-radius:14px;
        )D749QSS");
 break; }
 case 35: { // settings_pages.py
 if(count!=1) return 0;
 sheet += QString::fromUtf8(R"D749QSS(
        QLabel {
            color:white;
        }

        QFrame#SettingsCard {
            background:#11161d;
            border:1px solid #252c37;
            border-radius:20px;
        }

        QPushButton:hover {
            border:1px solid )D749QSS");
 if(!values[0]) return 0; sheet += QString::fromUtf8(values[0]);
 sheet += QString::fromUtf8(R"D749QSS(;
        }
        )D749QSS");
 break; }
 case 36: { // settings_pages.py
 if(count!=1) return 0;
 sheet += QString::fromUtf8(R"D749QSS(
            QPushButton{
                background:#171d27;
                color:white;
                border:1px solid #2c3443;
                border-radius:12px;
                padding:10px 20px;
                font-weight:600;
            }

            QPushButton:hover{
                border:1px solid )D749QSS");
 if(!values[0]) return 0; sheet += QString::fromUtf8(values[0]);
 sheet += QString::fromUtf8(R"D749QSS(;
                background:#1d2430;
            }
            )D749QSS");
 break; }
 case 37: { // settings_dialog.py
 if(count!=1) return 0;
 sheet += QString::fromUtf8(R"D749QSS(
        QPushButton { background:#131723; color:white; border:1px solid #252c3d;
                      border-radius:16px; font-size:18px; font-weight:600; }
        QPushButton:hover { border:1px solid )D749QSS");
 if(!values[0]) return 0; sheet += QString::fromUtf8(values[0]);
 sheet += QString::fromUtf8(R"D749QSS(; }
        QPushButton:pressed { background:#1a2030; }
        )D749QSS");
 break; }
 case 38: { // settings_dialog.py
 if(count!=11) return 0;
 sheet += QString::fromUtf8(R"D749QSS(
            QPushButton {
                background: transparent;
                color: #cfd6e4;

                border: 1px solid transparent;
                border-radius: 16px;

                padding: 10px 22px;
                text-align: left;

                font-size: 17px;
                font-weight: 600;
            }

            QPushButton:hover {
                background: rgba()D749QSS");
 if(!values[0]) return 0; sheet += QString::fromUtf8(values[0]);
 sheet += QString::fromUtf8(R"D749QSS(,)D749QSS");
 if(!values[1]) return 0; sheet += QString::fromUtf8(values[1]);
 sheet += QString::fromUtf8(R"D749QSS(,)D749QSS");
 if(!values[2]) return 0; sheet += QString::fromUtf8(values[2]);
 sheet += QString::fromUtf8(R"D749QSS(, 0.12);
                border: 1px solid )D749QSS");
 if(!values[3]) return 0; sheet += QString::fromUtf8(values[3]);
 sheet += QString::fromUtf8(R"D749QSS(;
                color: white;
            }

            QPushButton:checked {
                background: rgba()D749QSS");
 if(!values[4]) return 0; sheet += QString::fromUtf8(values[4]);
 sheet += QString::fromUtf8(R"D749QSS(,)D749QSS");
 if(!values[5]) return 0; sheet += QString::fromUtf8(values[5]);
 sheet += QString::fromUtf8(R"D749QSS(,)D749QSS");
 if(!values[6]) return 0; sheet += QString::fromUtf8(values[6]);
 sheet += QString::fromUtf8(R"D749QSS(, 0.20);
                border: 1px solid )D749QSS");
 if(!values[7]) return 0; sheet += QString::fromUtf8(values[7]);
 sheet += QString::fromUtf8(R"D749QSS(;
                color: white;
                font-weight: 700;
            }

            QPushButton:checked:hover {
                background: rgba()D749QSS");
 if(!values[8]) return 0; sheet += QString::fromUtf8(values[8]);
 sheet += QString::fromUtf8(R"D749QSS(,)D749QSS");
 if(!values[9]) return 0; sheet += QString::fromUtf8(values[9]);
 sheet += QString::fromUtf8(R"D749QSS(,)D749QSS");
 if(!values[10]) return 0; sheet += QString::fromUtf8(values[10]);
 sheet += QString::fromUtf8(R"D749QSS(, 0.30);
            }
            )D749QSS");
 break; }
 case 39: { // browser.py
 if(count!=0) return 0;
 sheet += QString::fromUtf8(R"D749QSS(
        QMainWindow {
            background-color: #000000;
        }

        QToolBar {
            background-color: #000000;
            border: none;
        }
        )D749QSS");
 break; }
 case 40: { // browser.py
 if(count!=0) return 0;
 sheet += QString::fromUtf8(R"D749QSS(
            QLabel#darkelfLinkPreview {
                background: #171a20;
                color: #e6e8ed;
                border: 1px solid #363b45;
                border-top-right-radius: 4px;
                padding: 4px 6px;
                font-size: 12px;
            }
        )D749QSS");
 break; }
 case 41: { // darkelf_context_menu.py
 if(count!=5) return 0;
 sheet += QString::fromUtf8(R"D749QSS(
        QMenu {
            background:rgba(13,17,24,214);
            border:1px solid )D749QSS");
 if(!values[0]) return 0; sheet += QString::fromUtf8(values[0]);
 sheet += QString::fromUtf8(R"D749QSS(;
            border-radius:14px;
            padding:8px;
            color:white;
        }

        QMenu::item {
            padding:10px 18px;
            border-radius:9px;
            margin:2px;
            color:white;
            background:transparent;
        }

        QMenu::item:selected {
            background: rgba()D749QSS");
 if(!values[1]) return 0; sheet += QString::fromUtf8(values[1]);
 sheet += QString::fromUtf8(R"D749QSS(, )D749QSS");
 if(!values[2]) return 0; sheet += QString::fromUtf8(values[2]);
 sheet += QString::fromUtf8(R"D749QSS(, )D749QSS");
 if(!values[3]) return 0; sheet += QString::fromUtf8(values[3]);
 sheet += QString::fromUtf8(R"D749QSS(, .20);
            border:1px solid )D749QSS");
 if(!values[4]) return 0; sheet += QString::fromUtf8(values[4]);
 sheet += QString::fromUtf8(R"D749QSS(;
            color:white;
        }

        QMenu::separator {
            height:1px;
            background:#242b38;
            margin:8px 10px;
        }
        )D749QSS");
 break; }
 default: return 0;
 }
 static_cast<QWidget*>(ptr)->setStyleSheet(sheet); return 1;
 } catch(...) { return 0; }
}
#include <QtWidgets/QHBoxLayout>
#include <QtWidgets/QLabel>
#include <QtWidgets/QProgressBar>
#include <QtWidgets/QPushButton>
extern "C" DARKELF_EXPORT int darkelf_download_row(void *parent, void *label, void *progress, void *button) noexcept {
 try {
 auto *app=QApplication::instance(); if(!app || QThread::currentThread()!=app->thread() || !parent || !label || !progress || !button) return 0;
 auto *w=static_cast<QWidget*>(parent); if(w->layout()) return 0;
 auto *l=new QHBoxLayout(w); auto *p=static_cast<QProgressBar*>(progress); p->setRange(0,100);
 l->addWidget(static_cast<QLabel*>(label)); l->addWidget(p); l->addWidget(static_cast<QPushButton*>(button)); return 1;
 } catch(...) { return 0; }
}
