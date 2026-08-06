from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from threading import RLock


class DispatchError(RuntimeError):
    """Raised when a lifecycle handler fails after compensations have run."""

    def __init__(self, signal_name: str, handler_name: str) -> None:
        super().__init__(f"{signal_name!r} failed in handler {handler_name!r}")
        self.signal_name = signal_name
        self.handler_name = handler_name


@dataclass(frozen=True, slots=True)
class _Listener[T]:
    token: int
    priority: int
    handler: Callable[[T], None]
    compensate: Callable[[T], None] | None


class Subscription:
    """An idempotent handle for disconnecting an event listener."""

    def __init__(self, disconnect: Callable[[], None]) -> None:
        self._disconnect = disconnect
        self._closed = False

    def close(self) -> None:
        if not self._closed:
            self._closed = True
            self._disconnect()

    def __enter__(self) -> Subscription:
        return self

    def __exit__(self, *_: object) -> None:
        self.close()


class TransactionalSignal[T]:
    """Runs ordered handlers and compensates completed work on failure.

    Listener mutation is protected by a lock, while user handlers execute outside
    the lock. A listener added during an emission participates in the next emission.
    """

    def __init__(self, name: str) -> None:
        self.name = name
        self._listeners: dict[int, _Listener[T]] = {}
        self._next_token = 0
        self._lock = RLock()

    def connect(
        self,
        handler: Callable[[T], None],
        *,
        priority: int = 100,
        compensate: Callable[[T], None] | None = None,
    ) -> Subscription:
        with self._lock:
            token = self._next_token
            self._next_token += 1
            self._listeners[token] = _Listener(token, priority, handler, compensate)

        return Subscription(lambda: self._remove(token))

    def emit(self, value: T) -> None:
        with self._lock:
            listeners = sorted(self._listeners.values(), key=lambda item: item.priority)

        completed: list[_Listener[T]] = []
        for listener in listeners:
            try:
                listener.handler(value)
            except Exception as exc:
                for previous in reversed(completed):
                    if previous.compensate is not None:
                        try:
                            previous.compensate(value)
                        except Exception:
                            # Compensation failures should be logged by the application,
                            # but must not hide the initiating exception.
                            pass
                name = getattr(listener.handler, "__qualname__", repr(listener.handler))
                raise DispatchError(self.name, name) from exc
            completed.append(listener)

    def _remove(self, token: int) -> None:
        with self._lock:
            self._listeners.pop(token, None)
