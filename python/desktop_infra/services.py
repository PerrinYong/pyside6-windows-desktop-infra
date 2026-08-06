from __future__ import annotations

from typing import TypeVar, cast

T = TypeVar("T")


class ServiceContainer:
    """A minimal explicit registry intended for use only at the composition root."""

    def __init__(self) -> None:
        self._instances: dict[type[object], object] = {}

    def add(self, service_type: type[T], instance: T) -> None:
        if service_type in self._instances:
            raise ValueError(f"service already registered: {service_type.__qualname__}")
        if not isinstance(instance, service_type):
            raise TypeError(f"{instance!r} does not implement {service_type.__qualname__}")
        self._instances[cast(type[object], service_type)] = instance

    def get(self, service_type: type[T]) -> T:
        try:
            instance = self._instances[cast(type[object], service_type)]
        except KeyError as exc:
            raise LookupError(f"service not registered: {service_type.__qualname__}") from exc
        return cast(T, instance)
