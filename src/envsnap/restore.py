"""Restore environment from snapshot (dry-run only)."""

from __future__ import annotations

from typing import Any

from envsnap.models import EnvironmentSnapshot


def restore_plan(snapshot: EnvironmentSnapshot) -> list[dict[str, Any]]:
    """Generate restoration plan from snapshot (dry-run)."""
    plan: list[dict[str, Any]] = []

    for r in snapshot.runtimes:
        plan.append(
            {
                "type": "runtime",
                "action": "install",
                "name": r.name,
                "version": r.version,
                "manager": r.manager,
                "command": _install_runtime_command(r.name, r.version, r.manager),
            }
        )

    managers: dict[str, list[str]] = {}
    for p in snapshot.packages:
        managers.setdefault(p.manager, []).append(f"{p.name}=={p.version}")

    for manager, packages in sorted(managers.items()):
        cmd = _install_packages_command(manager, packages)
        plan.append(
            {
                "type": "packages",
                "action": "install",
                "manager": manager,
                "count": len(packages),
                "command": cmd,
            }
        )

    return plan


def _install_runtime_command(name: str, version: str | None, manager: str | None) -> str:
    """Generate install command for a runtime."""
    if manager == "pyenv":
        return f"pyenv install {version}" if version else "pyenv install <version>"
    if manager == "nvm":
        return f"nvm install {version}" if version else "nvm install <version>"
    if manager == "fnm":
        return f"fnm install {version}" if version else "fnm install <version>"
    if manager == "rbenv":
        return f"rbenv install {version}" if version else "rbenv install <version>"
    if manager == "rustup":
        return "rustup update"
    if name == "go":
        return "# Install Go from https://go.dev/dl/"
    if name == "node":
        return "# Install Node.js from https://nodejs.org/"
    if name == "python":
        return "# Install Python from https://www.python.org/"
    return f"# Install {name} manually"


def _install_packages_command(manager: str, packages: list[str]) -> str:
    """Generate install command for packages."""
    if manager == "pip":
        return f"pip install {' '.join(packages)}"
    if manager == "npm":
        return f"npm install -g {' '.join(packages)}"
    if manager == "brew":
        names = [p.split("==")[0] for p in packages]
        return f"brew install {' '.join(names)}"
    if manager == "gem":
        return f"gem install {' '.join(packages)}"
    return f"# Install via {manager}: {' '.join(packages)}"
