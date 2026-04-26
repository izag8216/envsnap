"""Compare two environment snapshots."""

from __future__ import annotations

from typing import Any

from envsnap.models import EnvironmentSnapshot, Package, RuntimeInfo


def _dictify_runtimes(runtimes: list[RuntimeInfo]) -> dict[str, dict[str, str | None]]:
    return {r.name: {"version": r.version, "path": r.path, "manager": r.manager} for r in runtimes}


def _dictify_packages(packages: list[Package]) -> dict[str, str]:
    return {p.name: p.version for p in packages}


def diff_snapshots(
    old: EnvironmentSnapshot,
    new: EnvironmentSnapshot,
) -> dict[str, Any]:
    """Compare two snapshots and return structured diff."""
    old_runtimes = _dictify_runtimes(old.runtimes)
    new_runtimes = _dictify_runtimes(new.runtimes)
    old_packages = _dictify_packages(old.packages)
    new_packages = _dictify_packages(new.packages)

    runtime_changes: list[dict[str, Any]] = []
    all_runtime_names = set(old_runtimes.keys()) | set(new_runtimes.keys())
    for name in sorted(all_runtime_names):
        if name in old_runtimes and name not in new_runtimes:
            runtime_changes.append({"name": name, "status": "removed", "old": old_runtimes[name]})
        elif name not in old_runtimes and name in new_runtimes:
            runtime_changes.append({"name": name, "status": "added", "new": new_runtimes[name]})
        elif old_runtimes[name] != new_runtimes[name]:
            runtime_changes.append(
                {
                    "name": name,
                    "status": "changed",
                    "old": old_runtimes[name],
                    "new": new_runtimes[name],
                }
            )

    package_changes: list[dict[str, Any]] = []
    all_package_names = set(old_packages.keys()) | set(new_packages.keys())
    for name in sorted(all_package_names):
        if name in old_packages and name not in new_packages:
            package_changes.append(
                {"name": name, "status": "removed", "old_version": old_packages[name]}
            )
        elif name not in old_packages and name in new_packages:
            package_changes.append(
                {"name": name, "status": "added", "new_version": new_packages[name]}
            )
        elif old_packages[name] != new_packages[name]:
            package_changes.append(
                {
                    "name": name,
                    "status": (
                        "upgraded"
                        if _version_cmp(new_packages[name], old_packages[name]) > 0
                        else "changed"
                    ),
                    "old_version": old_packages[name],
                    "new_version": new_packages[name],
                }
            )

    return {
        "old_timestamp": old.timestamp,
        "new_timestamp": new.timestamp,
        "runtime_changes": runtime_changes,
        "package_changes": package_changes,
        "summary": {
            "runtimes_added": sum(1 for r in runtime_changes if r["status"] == "added"),
            "runtimes_removed": sum(1 for r in runtime_changes if r["status"] == "removed"),
            "runtimes_changed": sum(1 for r in runtime_changes if r["status"] == "changed"),
            "packages_added": sum(1 for p in package_changes if p["status"] == "added"),
            "packages_removed": sum(1 for p in package_changes if p["status"] == "removed"),
            "packages_changed": sum(
                1 for p in package_changes if p["status"] in ("changed", "upgraded")
            ),
        },
    }


def _version_cmp(a: str, b: str) -> int:
    """Simple version comparison. Returns 1 if a > b, -1 if a < b, 0 if equal."""
    try:
        from packaging.version import Version

        va = Version(a)
        vb = Version(b)
        if va > vb:
            return 1
        if va < vb:
            return -1
        return 0
    except Exception:
        if a > b:
            return 1
        if a < b:
            return -1
        return 0
