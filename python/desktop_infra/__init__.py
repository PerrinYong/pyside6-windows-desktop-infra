"""Reusable foundations for a stateful Qt desktop application."""

from .asyncio_service import AsyncioService
from .events import DispatchError, Subscription, TransactionalSignal
from .services import ServiceContainer
from .state_machine import AppState, StateMachine, Transition, TransitionError

__all__ = [
    "AppState",
    "AsyncioService",
    "DispatchError",
    "ServiceContainer",
    "StateMachine",
    "Subscription",
    "TransactionalSignal",
    "Transition",
    "TransitionError",
]
