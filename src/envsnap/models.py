"""Data models for envsnap snapshots."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class RuntimeInfo:
    """Information about a language runtime."""

    name: str
    version: str | None
    path: str | None
    manager: str | None = None  # e.g., pyenv, nvm, rbenv


@dataclass
class Package:
    """Information about an installed package."""

    name: str
    version: str
    manager: str  # pip, npm, brew, etc.


@dataclass
class EnvironmentSnapshot:
    """Complete snapshot of a development environment."""

    timestamp: str
    os: str | None = None
    shell: str | None = None
    runtimes: list[RuntimeInfo] = field(default_factory=list)
    packages: list[Package] = field(default_factory=list)
    custom: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        """Convert snapshot to dictionary."""
        return {
            "timestamp": self.timestamp,
            "os": self.os,
            "shell": self.shell,
            "runtimes": [
                {
                    "name": r.name,
                    "version": r.version,
                    "path": r.path,
                    "manager": r.manager,
                }
                for r in self.runtimes
            ],
            "packages": [
                {"name": p.name, "version": p.version, "manager": p.manager} for p in self.packages
            ],
            "custom": self.custom,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> EnvironmentSnapshot:
        """Create snapshot from dictionary."""
        return cls(
            timestamp=data["timestamp"],
            os=data.get("os"),
            shell=data.get("shell"),
            runtimes=[
                RuntimeInfo(
                    name=r["name"],
                    version=r.get("version"),
                    path=r.get("path"),
                    manager=r.get("manager"),
                )
                for r in data.get("runtimes", [])
            ],
            packages=[
                Package(
                    name=p["name"],
                    version=p["version"],
                    manager=p["manager"],
                )
                for p in data.get("packages", [])
            ],
            custom=data.get("custom", {}),
        )
