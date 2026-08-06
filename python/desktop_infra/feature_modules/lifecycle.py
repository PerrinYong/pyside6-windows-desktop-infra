from __future__ import annotations

from collections.abc import Callable

from PySide6.QtCore import Slot
from PySide6.QtWidgets import QWidget

from ..events import Subscription
from ..generated.ui_lifecycle_feature import Ui_LifecycleFeatureView
from ..qt_bridge import QtSignalBridge
from ..state_machine import AppState, StateMachine, Transition


class LifecycleFeature(QWidget):
    feature_id = "lifecycle"
    title = "Lifecycle"

    def __init__(
        self,
        state_machine: StateMachine[AppState],
        bridge: QtSignalBridge,
        activity_sink: Callable[[str], None],
    ) -> None:
        super().__init__()
        self._state_machine = state_machine
        self._bridge = bridge
        self._activity_sink = activity_sink
        self.ui = Ui_LifecycleFeatureView()
        self.ui.setupUi(self)

        self.ui.startButton.clicked.connect(self._start)
        self.ui.pauseButton.clicked.connect(self._pause_or_resume)
        self.ui.stopButton.clicked.connect(self._stop)
        self._subscription: Subscription = state_machine.after_transition.connect(
            self._publish_transition
        )
        bridge.state_changed.connect(self._render_state)
        self._render_state(state_machine.state.value)

    @property
    def widget(self) -> QWidget:
        return self

    def shutdown(self) -> None:
        self._subscription.close()

    def _publish_transition(self, transition: Transition[AppState]) -> None:
        self._activity_sink(
            f"state: {transition.source.value} -> {transition.target.value}"
        )
        self._bridge.publish_state(transition.target.value)

    @Slot(str)
    def _render_state(self, state: str) -> None:
        self.ui.stateLabel.setText(state)

    @Slot()
    def _start(self) -> None:
        if self._state_machine.state is not AppState.IDLE:
            return
        self._state_machine.transition(AppState.STARTING, reason="user requested start")
        self._state_machine.transition(AppState.ACTIVE, reason="startup completed")

    @Slot()
    def _pause_or_resume(self) -> None:
        if self._state_machine.state is AppState.ACTIVE:
            self._state_machine.transition(AppState.PAUSED)
        elif self._state_machine.state is AppState.PAUSED:
            self._state_machine.transition(AppState.ACTIVE)

    @Slot()
    def _stop(self) -> None:
        if self._state_machine.state in {AppState.ACTIVE, AppState.PAUSED}:
            self._state_machine.transition(AppState.STOPPING, reason="user requested stop")
            self._state_machine.transition(AppState.IDLE, reason="cleanup completed")
