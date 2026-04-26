"""Tests for envsnap.report module."""

from __future__ import annotations

import json

from envsnap.models import EnvironmentSnapshot, Package, RuntimeInfo
from envsnap.report import report_json, report_markdown, report_text


class TestReportMarkdown:
    def test_includes_runtime_table(self) -> None:
        snap = EnvironmentSnapshot(
            timestamp="2026-04-18T00:00:00+00:00",
            os="Darwin",
            runtimes=[RuntimeInfo(name="python", version="3.12.0", path="/usr/bin/python3")],
        )
        text = report_markdown(snap)
        assert "python" in text
        assert "3.12.0" in text
        assert "Darwin" in text

    def test_includes_packages(self) -> None:
        snap = EnvironmentSnapshot(
            timestamp="2026-04-18T00:00:00+00:00",
            packages=[Package(name="requests", version="2.31.0", manager="pip")],
        )
        text = report_markdown(snap)
        assert "requests==2.31.0" in text


class TestReportJson:
    def test_valid_json_output(self) -> None:
        snap = EnvironmentSnapshot(
            timestamp="2026-04-18T00:00:00+00:00",
            runtimes=[RuntimeInfo(name="python", version="3.12.0", path="/usr/bin/python3")],
        )
        text = report_json(snap)
        data = json.loads(text)
        assert data["timestamp"] == "2026-04-18T00:00:00+00:00"


class TestReportText:
    def test_includes_header(self) -> None:
        snap = EnvironmentSnapshot(
            timestamp="2026-04-18T00:00:00+00:00",
            os="Darwin",
        )
        text = report_text(snap)
        assert "Environment Snapshot" in text
        assert "Darwin" in text
