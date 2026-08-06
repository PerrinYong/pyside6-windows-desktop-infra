from __future__ import annotations

from PySide6.QtCore import QObject, Signal, Slot


class QtSignalBridge(QObject):
    """Marshals worker results onto the QObject's GUI thread."""

    state_changed = Signal(str)
    progress = Signal(str, int)
    failure = Signal(str)

    @Slot(str)
    def publish_state(self, state: str) -> None:
        self.state_changed.emit(state)

    @Slot(str, int)
    def publish_progress(self, target: str, percent: int) -> None:
        self.progress.emit(target, percent)

    @Slot(str)
    def publish_failure(self, message: str) -> None:
        self.failure.emit(message)
