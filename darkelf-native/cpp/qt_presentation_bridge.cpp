// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only
#include <QtWidgets/QtWidgets>
#include <QtGui/QPainter>
#include <stdexcept>
#include <QtCore/QThread>
#ifdef _WIN32
#define API extern "C" __declspec(dllexport)
#else
#define API extern "C" __attribute__((visibility("default")))
#endif
extern "C" int darkelf_ui_sheet(void*,int,const char*const*,int) noexcept;
extern "C" int darkelf_qt_arrangement_preview(void*,unsigned,int) noexcept;
namespace {
bool ready(){auto *a=QApplication::instance();return a && QThread::currentThread()==a->thread();}
void sheet(QWidget *w,int id,const char *a=nullptr){const char *v[]={a,a,a}; if(!darkelf_ui_sheet(w,id,v,a?(id==11?2:id==15?3:1):0)) throw std::runtime_error("style");}
QLabel *label(const char *s,QWidget *p){auto *l=new QLabel(QString::fromUtf8(s),p);l->setTextFormat(Qt::PlainText);return l;}
void urlStyle(QLabel *l,int width){l->setMaximumWidth(width);l->setSizePolicy(QSizePolicy::Ignored,QSizePolicy::Preferred);l->setWordWrap(false);}
class Preview final: public QWidget {unsigned color;int key;public: Preview(QWidget *p,unsigned c,int k):QWidget(p),color(c),key(k){setFixedSize(76,40);setAttribute(Qt::WA_TransparentForMouseEvents);}void paintEvent(QPaintEvent*) override{darkelf_qt_arrangement_preview(this,color,key);}};
}
API int darkelf_presentation_find(void *ptr,void **out) noexcept {try{
 if(!ready()||!ptr||!out)return 0;auto *w=static_cast<QWidget*>(ptr);if(w->layout())return 0;
 w->hide();w->setFixedHeight(42);auto *l=new QHBoxLayout(w);l->setContentsMargins(12,4,12,4);l->setSpacing(8);l->setAlignment(Qt::AlignVCenter);
 auto *edit=new QLineEdit(w);edit->setPlaceholderText("Find in page");edit->setFixedHeight(32);edit->setSizePolicy(QSizePolicy::Expanding,QSizePolicy::Fixed);
 auto *count=label("",w);l->addWidget(label("Find",w));l->addWidget(edit);l->addWidget(count);out[0]=edit;out[1]=count;
 const char *names[]={"Previous match","Next match","Close Find bar"};for(int i=0;i<3;++i){auto *b=new QToolButton(w);b->setToolTip(names[i]);b->setAccessibleName(names[i]);b->setFixedSize(32,32);b->setIconSize(QSize(18,18));b->setToolButtonStyle(Qt::ToolButtonIconOnly);if(i==2)l->addStretch();l->addWidget(b);out[i+2]=b;}return 1;
 }catch(...){return 0;}}
API int darkelf_presentation_find_icon(void *ptr,int key,const char *color) noexcept {try{
 if(!ready()||!ptr||!color||key<0||key>2)return 0;auto *b=static_cast<QToolButton*>(ptr);auto ratio=b->devicePixelRatioF();QPixmap pix(qRound(18*ratio),qRound(18*ratio));pix.setDevicePixelRatio(ratio);pix.fill(Qt::transparent);QPainter p(&pix);p.setRenderHint(QPainter::Antialiasing);QPen pen(QColor(QString::fromUtf8(color)),2);pen.setCapStyle(Qt::RoundCap);pen.setJoinStyle(Qt::RoundJoin);p.setPen(pen);if(key==2){p.drawLine(5,5,13,13);p.drawLine(13,5,5,13);}else if(key==0){p.drawLine(11,4,6,9);p.drawLine(6,9,11,14);}else{p.drawLine(7,4,12,9);p.drawLine(12,9,7,14);}p.end();b->setIcon(QIcon(pix));return 1;
 }catch(...){return 0;}}
API int darkelf_presentation_bookmarks(void *ptr,const char *accent,void **out) noexcept {try{
 if(!ready()||!ptr||!accent||!out)return 0;auto *w=static_cast<QWidget*>(ptr);if(w->layout())return 0;w->setObjectName("BookmarkManagerBody");sheet(w,11,accent);auto *root=new QVBoxLayout(w);root->setContentsMargins(22,20,22,18);root->setSpacing(14);
 auto *title=label("Bookmarks",w);title->setStyleSheet(QString("font-size:26px;font-weight:800;color:%1;").arg(QString::fromUtf8(accent)));auto *sub=label("Save, open, and manage your current page bookmarks.",w);sub->setStyleSheet("color:#9aa6b4;font-size:13px;");root->addWidget(title);root->addWidget(sub);
 auto *panel=new QFrame(w);panel->setObjectName("panel");auto *pl=new QVBoxLayout(panel);pl->setContentsMargins(16,14,16,14);pl->setSpacing(10);auto *pt=label("No Active Page",panel);sheet(pt,12);auto *url=label("No URL available",panel);urlStyle(url,720);url->setStyleSheet("color:#90a0b2;font-size:12px;");auto *row=new QHBoxLayout;row->setContentsMargins(0,2,0,0);row->setSpacing(8);auto *save=new QPushButton("Save Current Page",panel);save->setObjectName("accent");auto *close=new QPushButton("Close",panel);row->addStretch();row->addWidget(close);row->addWidget(save);pl->addWidget(pt);pl->addWidget(url);pl->addLayout(row);root->addWidget(panel);
 auto *heading=label("Saved Bookmarks",w);sheet(heading,13);root->addWidget(heading);auto *scroll=new QScrollArea(w);scroll->setWidgetResizable(true);scroll->setHorizontalScrollBarPolicy(Qt::ScrollBarAlwaysOff);scroll->setFrameShape(QFrame::NoFrame);sheet(scroll,14);auto *holder=new QWidget;holder->setMinimumWidth(0);holder->setSizePolicy(QSizePolicy::Ignored,QSizePolicy::Preferred);auto *cards=new QVBoxLayout(holder);cards->setContentsMargins(0,0,0,0);cards->setSpacing(10);cards->setAlignment(Qt::AlignTop);scroll->setWidget(holder);root->addWidget(scroll,1);
 out[0]=title;out[1]=pt;out[2]=url;out[3]=save;out[4]=close;out[5]=scroll;out[6]=cards;return 1;
 }catch(...){return 0;}}
API int darkelf_presentation_card(void *ptr,const char *accent,void **out) noexcept {try{
 if(!ready()||!ptr||!accent||!out)return 0;auto *w=static_cast<QWidget*>(ptr);if(w->layout())return 0;sheet(w,8,accent);auto *outer=new QVBoxLayout(w);outer->setContentsMargins(18,18,18,18);outer->setSpacing(10);auto *top=new QHBoxLayout;auto *icon=label("",w);icon->setFixedSize(42,42);icon->setAlignment(Qt::AlignCenter);auto *labels=new QVBoxLayout;auto *title=label("",w);urlStyle(title,620);sheet(title,9);auto *url=label("",w);urlStyle(url,620);sheet(url,10);labels->addWidget(title);labels->addWidget(url);top->addWidget(icon);top->addSpacing(12);top->addLayout(labels,1);outer->addLayout(top);auto *row=new QHBoxLayout;row->addStretch();auto *open=new QPushButton("Open",w);auto *remove=new QPushButton("Remove",w);row->addWidget(open);row->addWidget(remove);outer->addLayout(row);out[0]=icon;out[1]=title;out[2]=url;out[3]=open;out[4]=remove;return 1;
 }catch(...){return 0;}}
API int darkelf_presentation_shelf(void *ptr,void **out) noexcept {try{if(!ready()||!ptr||!out)return 0;auto *w=static_cast<QWidget*>(ptr);if(w->layout())return 0;out[0]=new QVBoxLayout(w);return 1;}catch(...){return 0;}}
API int darkelf_presentation_tile(void *ptr,const char *accent,const char *name,int key) noexcept {try{if(!ready()||!ptr||!accent||!name)return 0;auto *w=static_cast<QPushButton*>(ptr);if(w->layout())return 0;w->setObjectName("ShadowLayoutTile");w->setCursor(Qt::PointingHandCursor);w->setFixedSize(100,72);sheet(w,1,accent);auto *box=new QVBoxLayout(w);box->setContentsMargins(4,4,4,4);box->setSpacing(3);box->addWidget(new Preview(w,QColor(QString::fromUtf8(accent)).rgba(),key),0,Qt::AlignHCenter);auto *title=label(name,w);title->setAlignment(Qt::AlignCenter);sheet(title,2);title->setAttribute(Qt::WA_TransparentForMouseEvents);box->addWidget(title);return 1;}catch(...){return 0;}}
