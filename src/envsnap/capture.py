"""Capture development environment snapshots."""

from __future__ import annotations

import contextlib
import json
import platform
import shutil
import subprocess
from datetime import datetime, timezone
from typing import Any

from envsnap.models import EnvironmentSnapshot, Package, RuntimeInfo


def _run(
    cmd: list[str],
    capture_output: bool = True,
    check: bool = False,
) -> subprocess.CompletedProcess[str]:
    """Run a command and return CompletedProcess."""
    return subprocess.run(
        cmd,
        capture_output=capture_output,
        text=True,
        check=check,
    )


def _which(name: str) -> str | None:
    """Find executable path."""
    path = shutil.which(name)
    return path if path else None


def _get_version(cmd: list[str]) -> str | None:
    """Try to get version from a --version command."""
    try:
        result = _run(cmd)
        if result.returncode == 0:
            return result.stdout.strip().splitlines()[0].strip()
    except (OSError, subprocess.SubprocessError):
        pass
    return None


def capture_os_info() -> dict[str, Any]:
    """Capture OS and shell information."""
    shell = None
    with contextlib.suppress(OSError, subprocess.SubprocessError):
        shell = _run(["echo", "$SHELL"]).stdout.strip()

    return {
        "os": platform.platform(),
        "shell": shell,
    }


def capture_python() -> RuntimeInfo | None:
    """Capture Python runtime info."""
    path = _which("python") or _which("python3")
    if not path:
        return None
    version = _get_version([path, "--version"])
    manager = None
    if _which("pyenv"):
        manager = "pyenv"
    return RuntimeInfo(name="python", version=version, path=path, manager=manager)


def capture_node() -> RuntimeInfo | None:
    """Capture Node.js runtime info."""
    path = _which("node")
    if not path:
        return None
    version = _get_version([path, "--version"])
    manager = None
    if _which("nvm"):
        manager = "nvm"
    elif _which("fnm"):
        manager = "fnm"
    return RuntimeInfo(name="node", version=version, path=path, manager=manager)


def capture_ruby() -> RuntimeInfo | None:
    """Capture Ruby runtime info."""
    path = _which("ruby")
    if not path:
        return None
    version = _get_version([path, "--version"])
    manager = None
    if _which("rbenv"):
        manager = "rbenv"
    elif _which("rvm"):
        manager = "rvm"
    return RuntimeInfo(name="ruby", version=version, path=path, manager=manager)


def capture_go() -> RuntimeInfo | None:
    """Capture Go runtime info."""
    path = _which("go")
    if not path:
        return None
    version = _get_version([path, "version"])
    return RuntimeInfo(name="go", version=version, path=path)


def capture_rust() -> RuntimeInfo | None:
    """Capture Rust runtime info."""
    path = _which("rustc")
    if not path:
        return None
    version = _get_version([path, "--version"])
    manager = None
    if _which("rustup"):
        manager = "rustup"
    return RuntimeInfo(name="rust", version=version, path=path, manager=manager)


def capture_pip_packages() -> list[Package]:
    """Capture pip packages."""
    pip = _which("pip") or _which("pip3")
    if not pip:
        return []
    try:
        result = _run([pip, "list", "--format=json"])
        if result.returncode != 0:
            return []
        data = json.loads(result.stdout)
        return [Package(name=p["name"], version=p["version"], manager="pip") for p in data]
    except (OSError, subprocess.SubprocessError, json.JSONDecodeError):
        return []


def capture_npm_packages() -> list[Package]:
    """Capture npm global packages."""
    npm = _which("npm")
    if not npm:
        return []
    try:
        result = _run([npm, "list", "-g", "--depth=0", "--json"])
        if result.returncode != 0:
            return []
        data = json.loads(result.stdout)
        deps = data.get("dependencies", {})
        return [
            Package(name=name, version=info.get("version", "?"), manager="npm")
            for name, info in deps.items()
        ]
    except (OSError, subprocess.SubprocessError, json.JSONDecodeError):
        return []


def capture_brew_packages() -> list[Package]:
    """Capture Homebrew packages."""
    brew = _which("brew")
    if not brew:
        return []
    try:
        result = _run([brew, "list", "--formula", "--versions"])
        if result.returncode != 0:
            return []
        packages: list[Package] = []
        for line in result.stdout.strip().splitlines():
            parts = line.strip().split()
            if len(parts) >= 2:
                packages.append(Package(name=parts[0], version=parts[1], manager="brew"))
        return packages
    except (OSError, subprocess.SubprocessError):
        return []


def capture_gem_packages() -> list[Package]:
    """Capture gem packages."""
    gem = _which("gem")
    if not gem:
        return []
    try:
        result = _run([gem, "list"])
        if result.returncode != 0:
            return []
        packages: list[Package] = []
        for line in result.stdout.strip().splitlines():
            if "(" in line and ")" in line:
                name = line.split("(")[0].strip()
                version = line.split("(")[1].split(")")[0].strip()
                packages.append(Package(name=name, version=version, manager="gem"))
        return packages
    except (OSError, subprocess.SubprocessError):
        return []


def capture_snapshot() -> EnvironmentSnapshot:
    """Capture complete environment snapshot."""
    os_info = capture_os_info()
    runtimes: list[RuntimeInfo] = []
    packages: list[Package] = []

    for capture_func in [
        capture_python,
        capture_node,
        capture_ruby,
        capture_go,
        capture_rust,
    ]:
        info = capture_func()
        if info:
            runtimes.append(info)

    packages.extend(capture_pip_packages())
    packages.extend(capture_npm_packages())
    packages.extend(capture_brew_packages())
    packages.extend(capture_gem_packages())

    return EnvironmentSnapshot(
        timestamp=datetime.now(timezone.utc).isoformat(),
        os=os_info.get("os"),
        shell=os_info.get("shell"),
        runtimes=runtimes,
        packages=packages,
    )
