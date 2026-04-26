"""Tests for envsnap.cli module."""

from __future__ import annotations

import json
from pathlib import Path
from unittest.mock import MagicMock, patch

from click.testing import CliRunner

from envsnap.cli import main

runner = CliRunner()


class TestCaptureCommand:
    @patch("envsnap.cli.capture_snapshot")
    def test_capture_to_stdout_yaml(self, mock_capture: MagicMock) -> None:
        mock_capture.return_value = MagicMock(
            to_dict=lambda: {
                "timestamp": "2026-04-18T00:00:00+00:00",
                "runtimes": [],
                "packages": [],
            }
        )
        result = runner.invoke(main, ["capture"])
        assert result.exit_code == 0
        assert "timestamp" in result.output

    @patch("envsnap.cli.capture_snapshot")
    def test_capture_to_stdout_json(self, mock_capture: MagicMock) -> None:
        mock_capture.return_value = MagicMock(
            to_dict=lambda: {
                "timestamp": "2026-04-18T00:00:00+00:00",
                "runtimes": [],
                "packages": [],
            }
        )
        result = runner.invoke(main, ["capture", "--format", "json"])
        assert result.exit_code == 0
        data = json.loads(result.output)
        assert "timestamp" in data

    @patch("envsnap.cli.capture_snapshot")
    def test_capture_to_file(self, mock_capture: MagicMock) -> None:
        mock_capture.return_value = MagicMock(
            to_dict=lambda: {
                "timestamp": "2026-04-18T00:00:00+00:00",
                "runtimes": [],
                "packages": [],
            }
        )
        with runner.isolated_filesystem():
            result = runner.invoke(main, ["capture", "--output", "snap.yml"])
            assert result.exit_code == 0
            assert Path("snap.yml").exists()


class TestDiffCommand:
    def test_diff_snapshots(self) -> None:
        old_data = {
            "timestamp": "2026-04-01T00:00:00+00:00",
            "runtimes": [{"name": "python", "version": "3.11.0", "path": "/usr/bin/python3"}],
            "packages": [{"name": "requests", "version": "2.30.0", "manager": "pip"}],
        }
        new_data = {
            "timestamp": "2026-04-18T00:00:00+00:00",
            "runtimes": [{"name": "python", "version": "3.12.0", "path": "/usr/bin/python3"}],
            "packages": [{"name": "requests", "version": "2.31.0", "manager": "pip"}],
        }
        with runner.isolated_filesystem():
            Path("old.yml").write_text(json.dumps(old_data), encoding="utf-8")
            Path("new.yml").write_text(json.dumps(new_data), encoding="utf-8")
            result = runner.invoke(main, ["diff", "old.yml", "new.yml"])
            assert result.exit_code == 0
            assert "changed" in result.output


class TestReportCommand:
    def test_report_markdown(self) -> None:
        data = {
            "timestamp": "2026-04-18T00:00:00+00:00",
            "runtimes": [{"name": "python", "version": "3.12.0", "path": "/usr/bin/python3"}],
            "packages": [],
        }
        with runner.isolated_filesystem():
            Path("snap.yml").write_text(json.dumps(data), encoding="utf-8")
            result = runner.invoke(main, ["report", "snap.yml", "--format", "markdown"])
            assert result.exit_code == 0
            assert "Environment Snapshot Report" in result.output

    def test_report_text(self) -> None:
        data = {
            "timestamp": "2026-04-18T00:00:00+00:00",
            "runtimes": [],
            "packages": [],
        }
        with runner.isolated_filesystem():
            Path("snap.yml").write_text(json.dumps(data), encoding="utf-8")
            result = runner.invoke(main, ["report", "snap.yml", "--format", "text"])
            assert result.exit_code == 0
            assert "Environment Snapshot" in result.output

    def test_report_json(self) -> None:
        data = {
            "timestamp": "2026-04-18T00:00:00+00:00",
            "runtimes": [],
            "packages": [],
        }
        with runner.isolated_filesystem():
            Path("snap.yml").write_text(json.dumps(data), encoding="utf-8")
            result = runner.invoke(main, ["report", "snap.yml", "--format", "json"])
            assert result.exit_code == 0
            assert "timestamp" in result.output


class TestRestoreCommand:
    def test_restore_dry_run(self) -> None:
        data = {
            "timestamp": "2026-04-18T00:00:00+00:00",
            "runtimes": [{"name": "python", "version": "3.12.0", "path": "/usr/bin/python3"}],
            "packages": [{"name": "requests", "version": "2.31.0", "manager": "pip"}],
        }
        with runner.isolated_filesystem():
            Path("snap.yml").write_text(json.dumps(data), encoding="utf-8")
            result = runner.invoke(main, ["restore", "snap.yml"])
            assert result.exit_code == 0
            assert "Restoration Plan" in result.output
            assert "Install Python" in result.output

    def test_restore_without_dry_run(self) -> None:
        data = {
            "timestamp": "2026-04-18T00:00:00+00:00",
            "runtimes": [],
            "packages": [],
        }
        with runner.isolated_filesystem():
            Path("snap.yml").write_text(json.dumps(data), encoding="utf-8")
            result = runner.invoke(main, ["restore", "--no-dry-run", "snap.yml"])
            assert result.exit_code == 1
            assert "not yet supported" in result.output


class TestVersion:
    def test_version_flag(self) -> None:
        result = runner.invoke(main, ["--version"])
        assert result.exit_code == 0
        assert "0.1.0" in result.output
