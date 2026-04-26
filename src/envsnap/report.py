"""Generate formatted reports from snapshots."""

from __future__ import annotations

from envsnap.models import EnvironmentSnapshot


def report_markdown(snapshot: EnvironmentSnapshot) -> str:
    """Generate Markdown report from snapshot."""
    lines: list[str] = []
    lines.append("# Environment Snapshot Report")
    lines.append("")
    lines.append(f"- **Timestamp**: {snapshot.timestamp}")
    if snapshot.os:
        lines.append(f"- **OS**: {snapshot.os}")
    if snapshot.shell:
        lines.append(f"- **Shell**: {snapshot.shell}")
    lines.append("")

    lines.append("## Runtimes")
    lines.append("")
    if snapshot.runtimes:
        lines.append("| Runtime | Version | Path | Manager |")
        lines.append("|---------|---------|------|---------|")
        for r in snapshot.runtimes:
            version = r.version or "unknown"
            path = r.path or "unknown"
            manager = r.manager or "-"
            lines.append(f"| {r.name} | {version} | `{path}` | {manager} |")
    else:
        lines.append("_No runtimes detected._")
    lines.append("")

    lines.append("## Packages")
    lines.append("")
    if snapshot.packages:
        managers: dict[str, list[str]] = {}
        for p in snapshot.packages:
            managers.setdefault(p.manager, []).append(f"{p.name}=={p.version}")
        for manager in sorted(managers.keys()):
            lines.append(f"### {manager}")
            lines.append("")
            for pkg in sorted(managers[manager]):
                lines.append(f"- {pkg}")
            lines.append("")
    else:
        lines.append("_No packages detected._")
    lines.append("")

    return "\n".join(lines)


def report_json(snapshot: EnvironmentSnapshot) -> str:
    """Generate JSON report from snapshot."""
    import json

    return json.dumps(snapshot.to_dict(), indent=2, ensure_ascii=False)


def report_text(snapshot: EnvironmentSnapshot) -> str:
    """Generate plain text report from snapshot."""
    lines: list[str] = []
    lines.append("Environment Snapshot")
    lines.append("=" * 40)
    lines.append(f"Timestamp: {snapshot.timestamp}")
    if snapshot.os:
        lines.append(f"OS: {snapshot.os}")
    if snapshot.shell:
        lines.append(f"Shell: {snapshot.shell}")
    lines.append("")

    lines.append("Runtimes")
    lines.append("-" * 40)
    if snapshot.runtimes:
        for r in snapshot.runtimes:
            version = r.version or "unknown"
            manager = f" ({r.manager})" if r.manager else ""
            lines.append(f"  {r.name}: {version}{manager}")
    else:
        lines.append("  (none)")
    lines.append("")

    lines.append("Packages")
    lines.append("-" * 40)
    if snapshot.packages:
        managers: dict[str, list[str]] = {}
        for p in snapshot.packages:
            managers.setdefault(p.manager, []).append(f"{p.name}=={p.version}")
        for manager in sorted(managers.keys()):
            lines.append(f"  [{manager}]")
            for pkg in sorted(managers[manager]):
                lines.append(f"    {pkg}")
    else:
        lines.append("  (none)")
    lines.append("")

    return "\n".join(lines)
