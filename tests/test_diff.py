"""Tests for envsnap.diff module."""

from __future__ import annotations

from envsnap.diff import diff_snapshots
from envsnap.models import EnvironmentSnapshot, Package, RuntimeInfo


class TestDiffSnapshots:
    def test_no_changes(self) -> None:
        old = EnvironmentSnapshot(
            timestamp="2026-04-01T00:00:00+00:00",
            runtimes=[RuntimeInfo(name="python", version="3.12.0", path="/usr/bin/python3")],
            packages=[Package(name="requests", version="2.31.0", manager="pip")],
        )
        new = EnvironmentSnapshot(
            timestamp="2026-04-18T00:00:00+00:00",
            runtimes=[RuntimeInfo(name="python", version="3.12.0", path="/usr/bin/python3")],
            packages=[Package(name="requests", version="2.31.0", manager="pip")],
        )
        result = diff_snapshots(old, new)
        assert result["summary"]["runtimes_changed"] == 0
        assert result["summary"]["packages_changed"] == 0

    def test_runtime_added(self) -> None:
        old = EnvironmentSnapshot(timestamp="2026-04-01T00:00:00+00:00")
        new = EnvironmentSnapshot(
            timestamp="2026-04-18T00:00:00+00:00",
            runtimes=[RuntimeInfo(name="node", version="21.0.0", path="/usr/bin/node")],
        )
        result = diff_snapshots(old, new)
        assert result["summary"]["runtimes_added"] == 1
        assert any(r["status"] == "added" for r in result["runtime_changes"])

    def test_runtime_removed(self) -> None:
        old = EnvironmentSnapshot(
            timestamp="2026-04-01T00:00:00+00:00",
            runtimes=[RuntimeInfo(name="node", version="21.0.0", path="/usr/bin/node")],
        )
        new = EnvironmentSnapshot(timestamp="2026-04-18T00:00:00+00:00")
        result = diff_snapshots(old, new)
        assert result["summary"]["runtimes_removed"] == 1

    def test_package_upgraded(self) -> None:
        old = EnvironmentSnapshot(
            timestamp="2026-04-01T00:00:00+00:00",
            packages=[Package(name="requests", version="2.30.0", manager="pip")],
        )
        new = EnvironmentSnapshot(
            timestamp="2026-04-18T00:00:00+00:00",
            packages=[Package(name="requests", version="2.31.0", manager="pip")],
        )
        result = diff_snapshots(old, new)
        assert result["summary"]["packages_changed"] == 1
        assert result["package_changes"][0]["status"] == "upgraded"
