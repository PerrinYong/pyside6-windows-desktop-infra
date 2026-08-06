from __future__ import annotations

import json
import os
import tempfile
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True, slots=True)
class DesktopSettings:
    theme: str = "system"
    max_parallel_targets: int = 4
    operation_timeout_seconds: float = 30.0

    @classmethod
    def from_mapping(cls, value: dict[str, Any]) -> DesktopSettings:
        settings = cls(
            theme=str(value.get("theme", "system")),
            max_parallel_targets=int(value.get("max_parallel_targets", 4)),
            operation_timeout_seconds=float(value.get("operation_timeout_seconds", 30.0)),
        )
        if settings.max_parallel_targets < 1:
            raise ValueError("max_parallel_targets must be positive")
        if settings.operation_timeout_seconds <= 0:
            raise ValueError("operation_timeout_seconds must be positive")
        return settings


class SettingsStore:
    """Loads settings defensively and saves with an atomic same-directory replace."""

    def __init__(self, path: Path) -> None:
        self.path = path

    def load(self) -> DesktopSettings:
        if not self.path.exists():
            return DesktopSettings()
        with self.path.open("r", encoding="utf-8") as stream:
            value = json.load(stream)
        if not isinstance(value, dict):
            raise ValueError("settings root must be an object")
        return DesktopSettings.from_mapping(value)

    def save(self, settings: DesktopSettings) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        handle, temporary_name = tempfile.mkstemp(
            prefix=f".{self.path.name}.", suffix=".tmp", dir=self.path.parent
        )
        try:
            with os.fdopen(handle, "w", encoding="utf-8", newline="\n") as stream:
                json.dump(asdict(settings), stream, ensure_ascii=False, indent=2, sort_keys=True)
                stream.write("\n")
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(temporary_name, self.path)
        except Exception:
            try:
                os.unlink(temporary_name)
            except FileNotFoundError:
                pass
            raise
