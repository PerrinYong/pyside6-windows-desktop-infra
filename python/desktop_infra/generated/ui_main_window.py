# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'main_window.ui'
##
## Created by: Qt User Interface Compiler version 6.11.3
##
## WARNING! All changes made in this file will be lost when recompiling UI file!
################################################################################

from PySide6.QtCore import (QCoreApplication, QDate, QDateTime, QLocale,
    QMetaObject, QObject, QPoint, QRect,
    QSize, QTime, QUrl, Qt)
from PySide6.QtGui import (QBrush, QColor, QConicalGradient, QCursor,
    QFont, QFontDatabase, QGradient, QIcon,
    QImage, QKeySequence, QLinearGradient, QPainter,
    QPalette, QPixmap, QRadialGradient, QTransform)
from PySide6.QtWidgets import (QApplication, QFrame, QLabel, QMainWindow,
    QPlainTextEdit, QSizePolicy, QStatusBar, QTabWidget,
    QVBoxLayout, QWidget)

class Ui_MainWindow(object):
    def setupUi(self, MainWindow):
        if not MainWindow.objectName():
            MainWindow.setObjectName(u"MainWindow")
        MainWindow.resize(880, 620)
        MainWindow.setMinimumSize(QSize(720, 500))
        self.centralWidget = QWidget(MainWindow)
        self.centralWidget.setObjectName(u"centralWidget")
        self.rootLayout = QVBoxLayout(self.centralWidget)
        self.rootLayout.setSpacing(16)
        self.rootLayout.setObjectName(u"rootLayout")
        self.rootLayout.setContentsMargins(24, 24, 24, 24)
        self.headerFrame = QFrame(self.centralWidget)
        self.headerFrame.setObjectName(u"headerFrame")
        self.headerLayout = QVBoxLayout(self.headerFrame)
        self.headerLayout.setSpacing(4)
        self.headerLayout.setObjectName(u"headerLayout")
        self.headerLayout.setContentsMargins(0, 0, 0, 0)
        self.titleLabel = QLabel(self.headerFrame)
        self.titleLabel.setObjectName(u"titleLabel")

        self.headerLayout.addWidget(self.titleLabel)

        self.subtitleLabel = QLabel(self.headerFrame)
        self.subtitleLabel.setObjectName(u"subtitleLabel")

        self.headerLayout.addWidget(self.subtitleLabel)


        self.rootLayout.addWidget(self.headerFrame)

        self.featureTabs = QTabWidget(self.centralWidget)
        self.featureTabs.setObjectName(u"featureTabs")
        self.featureTabs.setDocumentMode(True)
        self.featureTabs.setMovable(True)

        self.rootLayout.addWidget(self.featureTabs)

        self.activityLog = QPlainTextEdit(self.centralWidget)
        self.activityLog.setObjectName(u"activityLog")
        self.activityLog.setMaximumSize(QSize(16777215, 130))
        self.activityLog.setReadOnly(True)

        self.rootLayout.addWidget(self.activityLog)

        MainWindow.setCentralWidget(self.centralWidget)
        self.statusBar = QStatusBar(MainWindow)
        self.statusBar.setObjectName(u"statusBar")
        MainWindow.setStatusBar(self.statusBar)

        self.retranslateUi(MainWindow)

        QMetaObject.connectSlotsByName(MainWindow)
    # setupUi

    def retranslateUi(self, MainWindow):
        MainWindow.setWindowTitle(QCoreApplication.translate("MainWindow", u"PySide6 Windows Desktop Infra", None))
        self.titleLabel.setText(QCoreApplication.translate("MainWindow", u"Windows Desktop Infrastructure", None))
        self.subtitleLabel.setText(QCoreApplication.translate("MainWindow", u"Designer-authored shell \u00b7 explicit features \u00b7 packaged Qt assets", None))
        self.activityLog.setPlaceholderText(QCoreApplication.translate("MainWindow", u"Lifecycle and feature activity appears here.", None))
    # retranslateUi

