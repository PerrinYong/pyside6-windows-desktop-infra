import pytest
from desktop_infra.events import DispatchError, TransactionalSignal


def test_handlers_are_ordered_and_compensated_in_reverse() -> None:
    trace: list[str] = []
    signal: TransactionalSignal[str] = TransactionalSignal("start")
    signal.connect(
        lambda _: trace.append("first"),
        priority=10,
        compensate=lambda _: trace.append("undo-first"),
    )

    def fail(_: str) -> None:
        trace.append("second")
        raise RuntimeError("boom")

    signal.connect(fail, priority=20)

    with pytest.raises(DispatchError):
        signal.emit("payload")

    assert trace == ["first", "second", "undo-first"]


def test_subscription_is_idempotent() -> None:
    values: list[int] = []
    signal: TransactionalSignal[int] = TransactionalSignal("value")
    subscription = signal.connect(values.append)
    subscription.close()
    subscription.close()
    signal.emit(3)
    assert values == []
