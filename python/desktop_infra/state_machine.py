from __future__ import annotations

from dataclasses import dataclass
from enum import Enum, StrEnum
from threading import RLock

from .events import TransactionalSignal


class AppState(StrEnum):
    IDLE = "idle"
    STARTING = "starting"
    ACTIVE = "active"
    PAUSED = "paused"
    STOPPING = "stopping"
    FAILED = "failed"


@dataclass(frozen=True, slots=True)
class Transition[S: Enum]:
    source: S
    target: S
    reason: str = ""


class TransitionError(RuntimeError):
    pass


class StateMachine[S: Enum]:
    """A serialized state machine with transactional pre/post transition hooks."""

    def __init__(self, initial: S, allowed: set[tuple[S, S]]) -> None:
        self._state = initial
        self._allowed = frozenset(allowed)
        self._lock = RLock()
        self.before_transition: TransactionalSignal[Transition[S]] = TransactionalSignal(
            "before_transition"
        )
        self.after_transition: TransactionalSignal[Transition[S]] = TransactionalSignal(
            "after_transition"
        )

    @property
    def state(self) -> S:
        with self._lock:
            return self._state

    def can_transition(self, target: S) -> bool:
        with self._lock:
            return (self._state, target) in self._allowed

    def transition(self, target: S, *, reason: str = "") -> Transition[S]:
        with self._lock:
            source = self._state
            if source == target:
                return Transition(source, target, reason)
            if (source, target) not in self._allowed:
                raise TransitionError(f"transition not allowed: {source!r} -> {target!r}")

            transition = Transition(source, target, reason)
            self.before_transition.emit(transition)
            self._state = target
            try:
                self.after_transition.emit(transition)
            except Exception:
                self._state = source
                raise
            return transition


def default_app_state_machine() -> StateMachine[AppState]:
    allowed = {
        (AppState.IDLE, AppState.STARTING),
        (AppState.STARTING, AppState.ACTIVE),
        (AppState.STARTING, AppState.FAILED),
        (AppState.ACTIVE, AppState.PAUSED),
        (AppState.PAUSED, AppState.ACTIVE),
        (AppState.ACTIVE, AppState.STOPPING),
        (AppState.PAUSED, AppState.STOPPING),
        (AppState.STOPPING, AppState.IDLE),
        (AppState.STOPPING, AppState.FAILED),
        (AppState.FAILED, AppState.IDLE),
    }
    return StateMachine(AppState.IDLE, allowed)
