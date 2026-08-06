from __future__ import annotations

import logging
import sys

from PySide6.QtCore import QFile, QIODevice, QTimer
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication, QMainWindow

from .asyncio_service import AsyncioService
from .feature_modules import LifecycleFeature
from .features import FeatureRegistry
from .generated import resources_rc as _resources_rc  # noqa: F401
from .generated.ui_main_window import Ui_MainWindow
from .paths import ApplicationPaths
from .qt_bridge import QtSignalBridge
from .services import ServiceContainer
from .settings import SettingsStore
from .state_machine import StateMachine, default_app_state_machine


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)
        self.setWindowIcon(QIcon(":/infra/app-mark.svg"))
        self.ui.statusBar.showMessage("Infrastructure ready")

    def mount_features(self, features: FeatureRegistry) -> None:
        features.mount_into(self.ui.featureTabs)

    def append_activity(self, message: str) -> None:
        self.ui.activityLog.appendPlainText(message)


def build_container() -> ServiceContainer:
    paths = ApplicationPaths.discover("PySide6WindowsDesktopInfra", "YourOrganization")
    paths.ensure_writable_directories()
    settings_store = SettingsStore(paths.config / "settings.json")
    settings_store.save(settings_store.load())

    container = ServiceContainer()
    container.add(ApplicationPaths, paths)
    container.add(SettingsStore, settings_store)
    container.add(StateMachine, default_app_state_machine())
    container.add(QtSignalBridge, QtSignalBridge())
    container.add(AsyncioService, AsyncioService())
    return container


def build_features(container: ServiceContainer, window: MainWindow) -> FeatureRegistry:
    registry = FeatureRegistry()
    registry.register(
        LifecycleFeature(
            container.get(StateMachine),
            container.get(QtSignalBridge),
            window.append_activity,
        )
    )
    return registry


def load_text_resource(path: str) -> str:
    resource = QFile(path)
    if not resource.open(QIODevice.OpenModeFlag.ReadOnly | QIODevice.OpenModeFlag.Text):
        raise FileNotFoundError(f"Qt resource not found: {path}")
    content = resource.readAll().data()
    if isinstance(content, memoryview):
        content = content.tobytes()
    return content.decode("utf-8")


def run(*, smoke_test: bool = False) -> int:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    application = QApplication([argument for argument in sys.argv if argument != "--smoke-test"])
    application.setApplicationName("PySide6 Windows Desktop Infra")
    application.setOrganizationName("YourOrganization")
    application.setStyleSheet(load_text_resource(":/infra/base.qss"))

    container = build_container()
    window = MainWindow()
    features = build_features(container, window)
    window.mount_features(features)
    application.aboutToQuit.connect(features.shutdown)
    application.aboutToQuit.connect(container.get(AsyncioService).close)
    window.show()
    if smoke_test:
        QTimer.singleShot(100, application.quit)
    return application.exec()
