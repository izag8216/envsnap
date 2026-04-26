"""Additional tests for envsnap.restore to improve coverage."""

from __future__ import annotations

from envsnap.models import EnvironmentSnapshot, RuntimeInfo
from envsnap.restore import (
    _install_packages_command,
    _install_runtime_command,
    restore_plan,
)


class TestInstallRuntimeCommand:
    def test_pyenv(self) -> None:
        assert "pyenv install 3.12.0" == _install_runtime_command("python", "3.12.0", "pyenv")

    def test_nvm(self) -> None:
        assert "nvm install 21.0.0" == _install_runtime_command("node", "21.0.0", "nvm")

    def test_fnm(self) -> None:
        assert "fnm install 21.0.0" == _install_runtime_command("node", "21.0.0", "fnm")

    def test_rbenv(self) -> None:
        assert "rbenv install 3.2.0" == _install_runtime_command("ruby", "3.2.0", "rbenv")

    def test_rustup(self) -> None:
        assert "rustup update" == _install_runtime_command("rust", "1.75.0", "rustup")

    def test_go(self) -> None:
        assert "go.dev" in _install_runtime_command("go", "1.21.0", None)

    def test_unknown(self) -> None:
        assert "Install fake manually" in _install_runtime_command("fake", "1.0.0", None)

    def test_no_version(self) -> None:
        assert "<version>" in _install_runtime_command("python", None, "pyenv")


class TestInstallPackagesCommand:
    def test_pip(self) -> None:
        cmd = _install_packages_command("pip", ["requests==2.31.0", "click==8.0.0"])
        assert "pip install" in cmd
        assert "requests==2.31.0" in cmd

    def test_npm(self) -> None:
        cmd = _install_packages_command("npm", ["lodash==4.17.21"])
        assert "npm install -g" in cmd

    def test_brew(self) -> None:
        cmd = _install_packages_command("brew", ["git==2.42.0", "node==21.0.0"])
        assert "brew install" in cmd
        assert "git" in cmd
        assert "==" not in cmd  # brew does not use ==

    def test_gem(self) -> None:
        cmd = _install_packages_command("gem", ["rails==7.1.0"])
        assert "gem install" in cmd

    def test_unknown_manager(self) -> None:
        cmd = _install_packages_command("unknown", ["pkg==1.0.0"])
        assert "unknown" in cmd


class TestRestorePlanEdgeCases:
    def test_multiple_runtimes(self) -> None:
        snap = EnvironmentSnapshot(
            timestamp="2026-04-18T00:00:00+00:00",
            runtimes=[
                RuntimeInfo(
                    name="python", version="3.12.0", path="/usr/bin/python3", manager="pyenv"
                ),
                RuntimeInfo(name="node", version="21.0.0", path="/usr/bin/node", manager="nvm"),
            ],
        )
        plan = restore_plan(snap)
        assert len(plan) == 2
        assert plan[0]["name"] == "python"
        assert plan[1]["name"] == "node"

    def test_multiple_package_managers(self) -> None:
        from envsnap.models import Package

        snap = EnvironmentSnapshot(
            timestamp="2026-04-18T00:00:00+00:00",
            packages=[
                Package(name="requests", version="2.31.0", manager="pip"),
                Package(name="lodash", version="4.17.21", manager="npm"),
            ],
        )
        plan = restore_plan(snap)
        assert len(plan) == 2
        managers = {p["manager"] for p in plan}
        assert managers == {"pip", "npm"}
