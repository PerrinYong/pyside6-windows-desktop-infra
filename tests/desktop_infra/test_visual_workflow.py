from desktop_infra.app import MainWindow
from desktop_infra.feature_modules import LifecycleFeature
from desktop_infra.features import FeatureRegistry
from desktop_infra.qt_bridge import QtSignalBridge
from desktop_infra.state_machine import AppState, default_app_state_machine
from PySide6.QtCore import Qt


def test_designer_shell_mounts_and_runs_feature(qtbot) -> None:
    state_machine = default_app_state_machine()
    bridge = QtSignalBridge()
    window = MainWindow()
    qtbot.addWidget(window)
    registry = FeatureRegistry()
    feature = LifecycleFeature(state_machine, bridge, window.append_activity)
    registry.register(feature)
    window.mount_features(registry)

    qtbot.mouseClick(feature.ui.startButton, Qt.MouseButton.LeftButton)

    assert window.ui.featureTabs.count() == 1
    assert state_machine.state is AppState.ACTIVE
    assert feature.ui.stateLabel.text() == "active"
    assert "idle -> starting" in window.ui.activityLog.toPlainText()
    registry.shutdown()
