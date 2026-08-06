from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path

from platformdirs import user_config_path, user_data_path, user_log_path


def application_base_path() -> Path:
    """Return a stable base for both source runs and frozen executables."""

    if getattr(sys, "frozen", False) or "__compiled__" in globals():
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parents[1]


@dataclass(frozen=True, slots=True)
class ApplicationPaths:
    config: Path
    data: Path
    logs: Path
    resources: Path

    @classmethod
    def discover(cls, app_name: str, app_author: str) -> ApplicationPaths:
        return cls(
            config=user_config_path(app_name, app_author),
            data=user_data_path(app_name, app_author),
            logs=user_log_path(app_name, app_author),
            resources=application_base_path() / "resources",
        )

    def ensure_writable_directories(self) -> None:
        for path in (self.config, self.data, self.logs):
            path.mkdir(parents=True, exist_ok=True)
