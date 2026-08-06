from __future__ import annotations

from dataclasses import dataclass, field
from enum import StrEnum
from pathlib import Path


class OutputStream(StrEnum):
    STDOUT = "stdout"
    STDERR = "stderr"


@dataclass(frozen=True, slots=True)
class OutputEvent:
    target_id: str
    stream: OutputStream
    line: str


@dataclass(frozen=True, slots=True)
class TargetJob:
    target_id: str
    executable: Path
    arguments: tuple[str, ...] = ()
    working_directory: Path | None = None
    environment: dict[str, str] = field(default_factory=dict)
    timeout_seconds: float | None = None


@dataclass(frozen=True, slots=True)
class TargetResult:
    target_id: str
    return_code: int
    duration_seconds: float
    artifacts: tuple[Path, ...] = ()

    @property
    def succeeded(self) -> bool:
        return self.return_code == 0
