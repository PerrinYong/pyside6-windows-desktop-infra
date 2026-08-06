import pytest
from desktop_infra.state_machine import AppState, TransitionError, default_app_state_machine


def test_valid_transition_emits_committed_state() -> None:
    machine = default_app_state_machine()
    observed: list[AppState] = []
    machine.after_transition.connect(lambda transition: observed.append(transition.target))

    machine.transition(AppState.STARTING)

    assert machine.state is AppState.STARTING
    assert observed == [AppState.STARTING]


def test_invalid_transition_has_no_side_effect() -> None:
    machine = default_app_state_machine()
    with pytest.raises(TransitionError):
        machine.transition(AppState.PAUSED)
    assert machine.state is AppState.IDLE
