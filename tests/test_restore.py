"""Tests for envsnap.restore module."""

from __future__ import annotations

from envsnap.models import EnvironmentSnapshot, Package, RuntimeInfo
from envsnap.restore import restore_plan


class TestRestorePlan:
    def test_empty_snapshot(self) -> None:
        snap = EnvironmentSnapshot(timestamp="2026-04-18T00:00:00+00:00")
        plan = restore_plan(snap)
        assert plan == []

    def test_runtime_install(self) -> None:
        snap = EnvironmentSnapshot(
            timestamp="2026-04-18T00:00:00+00:00",
            runtimes=[
                RuntimeInfo(
                    name="python", version="3.12.0", path="/usr/bin/python3", manager="pyenv"
                )
            ],
        )
        plan = restore_plan(snap)
        assert len(plan) == 1
        assert plan[0]["type"] == "runtime"
        assert plan[0]["name"] == "python"
        assert "pyenv install" in plan[0]["command"]

    def test_package_install(self) -> None:
        snap = EnvironmentSnapshot(
            timestamp="2026-04-18T00:00:00+00:00",
            packages=[Package(name="requests", version="2.31.0", manager="pip")],
        )
        plan = restore_plan(snap)
        assert len(plan) == 1
        assert plan[0]["type"] == "packages"
        assert plan[0]["manager"] == "pip"
        assert "pip install" in plan[0]["command"]
