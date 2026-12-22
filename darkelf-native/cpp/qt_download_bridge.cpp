// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only

#include <QtWidgets/QApplication>
#include <QtWidgets/QWidget>
#include <QtWidgets/QLabel>
#include <QtWidgets/QProgressBar>
#include <QtWidgets/QPushButton>
#include <QtWidgets/QHBoxLayout>
#include <QtWidgets/QFrame>
#include <QtCore/QThread>
static bool gui() { auto *a=QApplication::instance(); return a && QThread::currentThread()==a->thread(); }
extern "C" int darkelf_download_create(void *parent,const char *name,void **out) noexcept {
 try {
  if(!gui()||!parent||!name||!out)return 0;
  auto *w=static_cast<QWidget*>(parent); if(w->layout())return 0;
  auto *l=new QHBoxLayout(w);
  auto *label=new QLabel(QString::fromUtf8(name),w);
  auto *p=new QProgressBar(w); p->setRange(0,100);
  auto *b=new QPushButton(QStringLiteral("Cancel"),w);
  l->addWidget(label);l->addWidget(p);l->addWidget(b);
  out[0]=label;out[1]=p;out[2]=b;return 1;
 }catch(...){return 0;}
}
extern "C" int darkelf_download_progress(void *progress,int percent) noexcept {
 if(!gui()||!progress||percent < -1||percent>100)return 0;
 auto *p=static_cast<QProgressBar*>(progress);
 if(percent<0)p->setRange(0,0);else{p->setRange(0,100);p->setValue(percent);}return 1;
}
extern "C" int darkelf_badge_create(void *parent,const char *text,void **out) noexcept {
 try {
  if(!gui()||!parent||!text||!out)return 0;
  auto *w=static_cast<QFrame*>(parent);if(w->layout())return 0;
  auto *l=new QHBoxLayout(w);l->setContentsMargins(12,5,12,5);l->setSpacing(8);
  auto *dot=new QLabel(w);dot->setFixedSize(8,8);
  auto *label=new QLabel(QString::fromUtf8(text),w);label->setAlignment(Qt::AlignCenter);
  l->addWidget(dot);l->addWidget(label);w->setMinimumWidth(120);w->setMaximumHeight(34);
  out[0]=dot;out[1]=label;return 1;
 }catch(...){return 0;}
}
