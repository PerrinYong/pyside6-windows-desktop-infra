from __future__ import annotations

from typing import Protocol

from PySide6.QtWidgets import QTabWidget, QWidget


class FeatureModule(Protocol):
    """A UI feature that can be mounted into the application shell."""

    feature_id: str
    title: str

    @property
    def widget(self) -> QWidget: ...

    def shutdown(self) -> None: ...


class FeatureRegistry:
    """Owns feature identity, mounting order, and reverse-order shutdown."""

    def __init__(self) -> None:
        self._features: list[FeatureModule] = []
        self._feature_ids: set[str] = set()
        self._mounted = False
        self._closed = False

    def register(self, feature: FeatureModule) -> None:
        if self._mounted:
            raise RuntimeError("features cannot be registered after mounting")
        if feature.feature_id in self._feature_ids:
            raise ValueError(f"feature already registered: {feature.feature_id}")
        self._feature_ids.add(feature.feature_id)
        self._features.append(feature)

    def mount_into(self, tabs: QTabWidget) -> None:
        if self._mounted:
            raise RuntimeError("features are already mounted")
        self._mounted = True
        for feature in self._features:
            tabs.addTab(feature.widget, feature.title)

    def shutdown(self) -> None:
        if self._closed:
            return
        self._closed = True
        for feature in reversed(self._features):
            feature.shutdown()
