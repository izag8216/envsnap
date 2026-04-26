"""Tests for envsnap.capture module."""

from __future__ import annotations

import json
from unittest.mock import MagicMock, patch

from envsnap.capture import (
    capture_brew_packages,
    capture_gem_packages,
    capture_npm_packages,
    capture_os_info,
    capture_pip_packages,
    capture_python,
    capture_snapshot,
)
from envsnap.models import EnvironmentSnapshot, Package, RuntimeInfo


class TestCaptureOsInfo:
    def test_returns_dict_with_os(self) -> None:
        info = capture_os_info()
        assert "os" in info
        assert info["os"] is not None


class TestCapturePython:
    @patch("envsnap.capture._which")
    def test_returns_none_when_not_found(self, mock_which: MagicMock) -> None:
        mock_which.return_value = None
        assert capture_python() is None

    @patch("envsnap.capture._which")
    @patch("envsnap.capture._get_version")
    def test_returns_runtime_info(self, mock_version: MagicMock, mock_which: MagicMock) -> None:
        mock_which.side_effect = lambda x: "/usr/bin/python3" if x == "python3" else None
        mock_version.return_value = "Python 3.12.0"
        info = capture_python()
        assert info is not None
        assert info.name == "python"
        assert info.version == "Python 3.12.0"


class TestCapturePipPackages:
    @patch("envsnap.capture._which")
    def test_returns_empty_when_pip_not_found(self, mock_which: MagicMock) -> None:
        mock_which.return_value = None
        assert capture_pip_packages() == []

    @patch("envsnap.capture._run")
    @patch("envsnap.capture._which")
    def test_parses_json_output(self, mock_which: MagicMock, mock_run: MagicMock) -> None:
        mock_which.return_value = "/usr/bin/pip"
        mock_run.return_value = MagicMock(
            returncode=0,
            stdout=json.dumps([{"name": "requests", "version": "2.31.0"}]),
        )
        packages = capture_pip_packages()
        assert len(packages) == 1
        assert packages[0].name == "requests"
        assert packages[0].version == "2.31.0"


class TestCaptureNpmPackages:
    @patch("envsnap.capture._which")
    def test_returns_empty_when_npm_not_found(self, mock_which: MagicMock) -> None:
        mock_which.return_value = None
        assert capture_npm_packages() == []


class TestCaptureBrewPackages:
    @patch("envsnap.capture._which")
    def test_returns_empty_when_brew_not_found(self, mock_which: MagicMock) -> None:
        mock_which.return_value = None
        assert capture_brew_packages() == []

    @patch("envsnap.capture._run")
    @patch("envsnap.capture._which")
    def test_parses_list_output(self, mock_which: MagicMock, mock_run: MagicMock) -> None:
        mock_which.return_value = "/opt/homebrew/bin/brew"
        mock_run.return_value = MagicMock(returncode=0, stdout="git 2.42.0\nnode 21.0.0\n")
        packages = capture_brew_packages()
        assert len(packages) == 2
        assert packages[0].name == "git"
        assert packages[1].name == "node"


class TestCaptureGemPackages:
    @patch("envsnap.capture._which")
    def test_returns_empty_when_gem_not_found(self, mock_which: MagicMock) -> None:
        mock_which.return_value = None
        assert capture_gem_packages() == []


class TestCaptureSnapshot:
    @patch("envsnap.capture.capture_os_info")
    @patch("envsnap.capture.capture_python")
    @patch("envsnap.capture.capture_node")
    @patch("envsnap.capture.capture_ruby")
    @patch("envsnap.capture.capture_go")
    @patch("envsnap.capture.capture_rust")
    @patch("envsnap.capture.capture_pip_packages")
    @patch("envsnap.capture.capture_npm_packages")
    @patch("envsnap.capture.capture_brew_packages")
    @patch("envsnap.capture.capture_gem_packages")
    def test_returns_snapshot(
        self,
        mock_gem: MagicMock,
        mock_brew: MagicMock,
        mock_npm: MagicMock,
        mock_pip: MagicMock,
        mock_rust: MagicMock,
        mock_go: MagicMock,
        mock_ruby: MagicMock,
        mock_node: MagicMock,
        mock_python: MagicMock,
        mock_os: MagicMock,
    ) -> None:
        mock_os.return_value = {"os": "Darwin", "shell": "/bin/zsh"}
        mock_python.return_value = RuntimeInfo(
            name="python", version="3.12.0", path="/usr/bin/python3"
        )
        mock_node.return_value = None
        mock_ruby.return_value = None
        mock_go.return_value = None
        mock_rust.return_value = None
        mock_pip.return_value = [Package(name="requests", version="2.31.0", manager="pip")]
        mock_npm.return_value = []
        mock_brew.return_value = []
        mock_gem.return_value = []

        snap = capture_snapshot()
        assert isinstance(snap, EnvironmentSnapshot)
        assert snap.os == "Darwin"
        assert len(snap.runtimes) == 1
        assert len(snap.packages) == 1
