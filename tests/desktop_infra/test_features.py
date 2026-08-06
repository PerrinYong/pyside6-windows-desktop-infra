from desktop_infra.features import FeatureRegistry
from PySide6.QtWidgets import QTabWidget, QWidget


class StubFeature:
    def __init__(self, feature_id: str, shutdown_log: list[str]) -> None:
        self.feature_id = feature_id
        self.title = feature_id.title()
        self._widget = QWidget()
        self._shutdown_log = shutdown_log

    @property
    def widget(self) -> QWidget:
        return self._widget

    def shutdown(self) -> None:
        self._shutdown_log.append(self.feature_id)


def test_features_mount_once_and_shutdown_in_reverse(qtbot) -> None:
    shutdown_log: list[str] = []
    tabs = QTabWidget()
    qtbot.addWidget(tabs)
    registry = FeatureRegistry()
    registry.register(StubFeature("first", shutdown_log))
    registry.register(StubFeature("second", shutdown_log))

    registry.mount_into(tabs)
    registry.shutdown()

    assert tabs.count() == 2
    assert [tabs.tabText(index) for index in range(tabs.count())] == ["First", "Second"]
    assert shutdown_log == ["second", "first"]
