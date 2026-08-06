# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'lifecycle.ui'
##
## Created by: Qt User Interface Compiler version 6.11.1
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
from PySide6.QtWidgets import (QApplication, QFrame, QHBoxLayout, QLabel,
    QPushButton, QSizePolicy, QSpacerItem, QVBoxLayout,
    QWidget)

class Ui_LifecycleFeatureView(object):
    def setupUi(self, LifecycleFeatureView):
        if not LifecycleFeatureView.objectName():
            LifecycleFeatureView.setObjectName(u"LifecycleFeatureView")
        self.featureLayout = QVBoxLayout(LifecycleFeatureView)
        self.featureLayout.setSpacing(16)
        self.featureLayout.setObjectName(u"featureLayout")
        self.featureLayout.setContentsMargins(20, 20, 20, 20)
        self.descriptionLabel = QLabel(LifecycleFeatureView)
        self.descriptionLabel.setObjectName(u"descriptionLabel")
        self.descriptionLabel.setWordWrap(True)

        self.featureLayout.addWidget(self.descriptionLabel)

        self.stateFrame = QFrame(LifecycleFeatureView)
        self.stateFrame.setObjectName(u"stateFrame")
        self.stateFrame.setFrameShape(QFrame.StyledPanel)
        self.stateLayout = QHBoxLayout(self.stateFrame)
        self.stateLayout.setObjectName(u"stateLayout")
        self.stateCaptionLabel = QLabel(self.stateFrame)
        self.stateCaptionLabel.setObjectName(u"stateCaptionLabel")

        self.stateLayout.addWidget(self.stateCaptionLabel)

        self.stateLabel = QLabel(self.stateFrame)
        self.stateLabel.setObjectName(u"stateLabel")

        self.stateLayout.addWidget(self.stateLabel)

        self.stateSpacer = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.stateLayout.addItem(self.stateSpacer)


        self.featureLayout.addWidget(self.stateFrame)

        self.commandLayout = QHBoxLayout()
        self.commandLayout.setObjectName(u"commandLayout")
        self.startButton = QPushButton(LifecycleFeatureView)
        self.startButton.setObjectName(u"startButton")

        self.commandLayout.addWidget(self.startButton)

        self.pauseButton = QPushButton(LifecycleFeatureView)
        self.pauseButton.setObjectName(u"pauseButton")

        self.commandLayout.addWidget(self.pauseButton)

        self.stopButton = QPushButton(LifecycleFeatureView)
        self.stopButton.setObjectName(u"stopButton")

        self.commandLayout.addWidget(self.stopButton)


        self.featureLayout.addLayout(self.commandLayout)

        self.verticalSpacer = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.featureLayout.addItem(self.verticalSpacer)


        self.retranslateUi(LifecycleFeatureView)

        QMetaObject.connectSlotsByName(LifecycleFeatureView)
    # setupUi

    def retranslateUi(self, LifecycleFeatureView):
        self.descriptionLabel.setText(QCoreApplication.translate("LifecycleFeatureView", u"This feature is mounted into the visual shell through the feature registry.", None))
        self.stateCaptionLabel.setText(QCoreApplication.translate("LifecycleFeatureView", u"Current state", None))
        self.stateLabel.setText(QCoreApplication.translate("LifecycleFeatureView", u"idle", None))
        self.startButton.setText(QCoreApplication.translate("LifecycleFeatureView", u"Start", None))
        self.pauseButton.setText(QCoreApplication.translate("LifecycleFeatureView", u"Pause / Resume", None))
        self.stopButton.setText(QCoreApplication.translate("LifecycleFeatureView", u"Stop", None))
        pass
    # retranslateUi

