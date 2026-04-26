"""Additional tests for envsnap.capture to improve coverage."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

from envsnap.capture import (
    _get_version,
    _which,
    capture_brew_packages,
    capture_gem_packages,
    capture_go,
    capture_node,
    capture_npm_packages,
    capture_ruby,
    capture_rust,
)


class TestWhich:
    def test_found(self) -> None:
        result = _which("python3")
        assert result is not None

    def test_not_found(self) -> None:
        result = _which("definitely_not_a_real_command_12345")
        assert result is None


class TestGetVersion:
    @patch("envsnap.capture._run")
    def test_success(self, mock_run: MagicMock) -> None:
        mock_run.return_value = MagicMock(returncode=0, stdout="Python 3.12.0\n")
        result = _get_version(["python3", "--version"])
        assert result == "Python 3.12.0"

    @patch("envsnap.capture._run")
    def test_failure(self, mock_run: MagicMock) -> None:
        mock_run.return_value = MagicMock(returncode=1, stdout="")
        result = _get_version(["fake", "--version"])
        assert result is None


class TestCaptureNode:
    @patch("envsnap.capture._which")
    @patch("envsnap.capture._get_version")
    def test_with_nvm(self, mock_version: MagicMock, mock_which: MagicMock) -> None:
        def which_side_effect(cmd: str) -> str | None:
            if cmd == "node":
                return "/usr/bin/node"
            if cmd == "nvm":
                return "/usr/bin/nvm"
            return None

        mock_which.side_effect = which_side_effect
        mock_version.return_value = "v21.0.0"
        result = capture_node()
        assert result is not None
        assert result.name == "node"
        assert result.manager == "nvm"

    @patch("envsnap.capture._which")
    @patch("envsnap.capture._get_version")
    def test_with_fnm(self, mock_version: MagicMock, mock_which: MagicMock) -> None:
        def which_side_effect(cmd: str) -> str | None:
            if cmd == "node":
                return "/usr/bin/node"
            if cmd == "fnm":
                return "/usr/bin/fnm"
            return None

        mock_which.side_effect = which_side_effect
        mock_version.return_value = "v21.0.0"
        result = capture_node()
        assert result is not None
        assert result.manager == "fnm"


class TestCaptureRuby:
    @patch("envsnap.capture._which")
    @patch("envsnap.capture._get_version")
    def test_with_rbenv(self, mock_version: MagicMock, mock_which: MagicMock) -> None:
        def which_side_effect(cmd: str) -> str | None:
            if cmd == "ruby":
                return "/usr/bin/ruby"
            if cmd == "rbenv":
                return "/usr/bin/rbenv"
            return None

        mock_which.side_effect = which_side_effect
        mock_version.return_value = "ruby 3.2.0"
        result = capture_ruby()
        assert result is not None
        assert result.manager == "rbenv"

    @patch("envsnap.capture._which")
    @patch("envsnap.capture._get_version")
    def test_with_rvm(self, mock_version: MagicMock, mock_which: MagicMock) -> None:
        def which_side_effect(cmd: str) -> str | None:
            if cmd == "ruby":
                return "/usr/bin/ruby"
            if cmd == "rvm":
                return "/usr/bin/rvm"
            return None

        mock_which.side_effect = which_side_effect
        mock_version.return_value = "ruby 3.2.0"
        result = capture_ruby()
        assert result is not None
        assert result.manager == "rvm"


class TestCaptureGo:
    @patch("envsnap.capture._which")
    @patch("envsnap.capture._get_version")
    def test_found(self, mock_version: MagicMock, mock_which: MagicMock) -> None:
        mock_which.return_value = "/usr/bin/go"
        mock_version.return_value = "go version go1.21.0"
        result = capture_go()
        assert result is not None
        assert result.name == "go"

    @patch("envsnap.capture._which")
    def test_not_found(self, mock_which: MagicMock) -> None:
        mock_which.return_value = None
        assert capture_go() is None


class TestCaptureRust:
    @patch("envsnap.capture._which")
    @patch("envsnap.capture._get_version")
    def test_with_rustup(self, mock_version: MagicMock, mock_which: MagicMock) -> None:
        def which_side_effect(cmd: str) -> str | None:
            if cmd == "rustc":
                return "/usr/bin/rustc"
            if cmd == "rustup":
                return "/usr/bin/rustup"
            return None

        mock_which.side_effect = which_side_effect
        mock_version.return_value = "rustc 1.75.0"
        result = capture_rust()
        assert result is not None
        assert result.manager == "rustup"


class TestCaptureNpmPackages:
    @patch("envsnap.capture._which")
    def test_not_found(self, mock_which: MagicMock) -> None:
        mock_which.return_value = None
        assert capture_npm_packages() == []

    @patch("envsnap.capture._run")
    @patch("envsnap.capture._which")
    def test_parses_npm_output(self, mock_which: MagicMock, mock_run: MagicMock) -> None:
        mock_which.return_value = "/usr/bin/npm"
        mock_run.return_value = MagicMock(
            returncode=0,
            stdout=(
                '{"dependencies": {'
                '"lodash": {"version": "4.17.21"},'
                '"express": {"version": "4.18.0"}}}'
            ),
        )
        result = capture_npm_packages()
        assert len(result) == 2
        names = {p.name for p in result}
        assert names == {"lodash", "express"}

    @patch("envsnap.capture._run")
    @patch("envsnap.capture._which")
    def test_npm_failure(self, mock_which: MagicMock, mock_run: MagicMock) -> None:
        mock_which.return_value = "/usr/bin/npm"
        mock_run.return_value = MagicMock(returncode=1, stdout="")
        assert capture_npm_packages() == []


class TestCaptureBrewPackages:
    @patch("envsnap.capture._run")
    @patch("envsnap.capture._which")
    def test_brew_failure(self, mock_which: MagicMock, mock_run: MagicMock) -> None:
        mock_which.return_value = "/opt/homebrew/bin/brew"
        mock_run.return_value = MagicMock(returncode=1, stdout="")
        assert capture_brew_packages() == []


class TestCaptureGemPackages:
    @patch("envsnap.capture._which")
    def test_not_found(self, mock_which: MagicMock) -> None:
        mock_which.return_value = None
        assert capture_gem_packages() == []

    @patch("envsnap.capture._run")
    @patch("envsnap.capture._which")
    def test_parses_gem_output(self, mock_which: MagicMock, mock_run: MagicMock) -> None:
        mock_which.return_value = "/usr/bin/gem"
        mock_run.return_value = MagicMock(returncode=0, stdout="rails (7.1.0)\nnokogiri (1.15.0)\n")
        result = capture_gem_packages()
        assert len(result) == 2
        assert result[0].name == "rails"
        assert result[0].version == "7.1.0"

    @patch("envsnap.capture._run")
    @patch("envsnap.capture._which")
    def test_gem_failure(self, mock_which: MagicMock, mock_run: MagicMock) -> None:
        mock_which.return_value = "/usr/bin/gem"
        mock_run.return_value = MagicMock(returncode=1, stdout="")
        assert capture_gem_packages() == []
