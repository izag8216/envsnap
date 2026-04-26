"""CLI entry point for envsnap."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import click
import yaml  # type: ignore[import-untyped]

from envsnap.capture import capture_snapshot
from envsnap.diff import diff_snapshots
from envsnap.models import EnvironmentSnapshot
from envsnap.report import report_json, report_markdown, report_text
from envsnap.restore import restore_plan


def _write_output(data: str | dict[str, object], output: Path | None, format_name: str) -> None:
    """Write output to file or stdout."""
    if isinstance(data, dict):
        if format_name == "json":
            text = json.dumps(data, indent=2, ensure_ascii=False)
        else:
            text = yaml.dump(data, sort_keys=False, allow_unicode=True)
    else:
        text = data

    if output:
        output.write_text(text, encoding="utf-8")
        click.echo(f"Output written to {output}")
    else:
        click.echo(text)


@click.group()
@click.version_option(version="0.1.0", prog_name="envsnap")
def main() -> None:
    """Capture, diff, and restore development environment snapshots."""


@main.command()
@click.option(
    "--output",
    "-o",
    type=click.Path(path_type=Path),
    help="Output file path (default: stdout)",
)
@click.option(
    "--format",
    "-f",
    "fmt",
    type=click.Choice(["yaml", "json"]),
    default="yaml",
    help="Output format",
)
def capture(output: Path | None, fmt: str) -> None:
    """Capture current environment snapshot."""
    snapshot = capture_snapshot()
    data = snapshot.to_dict()
    _write_output(data, output, fmt)


@main.command()
@click.argument("old", type=click.Path(exists=True, path_type=Path))
@click.argument("new", type=click.Path(exists=True, path_type=Path))
@click.option(
    "--output",
    "-o",
    type=click.Path(path_type=Path),
    help="Output file path (default: stdout)",
)
@click.option(
    "--format",
    "-f",
    "fmt",
    type=click.Choice(["yaml", "json"]),
    default="yaml",
    help="Output format",
)
def diff(old: Path, new: Path, output: Path | None, fmt: str) -> None:
    """Compare two snapshots and show differences."""
    old_data = yaml.safe_load(old.read_text(encoding="utf-8"))
    new_data = yaml.safe_load(new.read_text(encoding="utf-8"))
    old_snap = EnvironmentSnapshot.from_dict(old_data)
    new_snap = EnvironmentSnapshot.from_dict(new_data)
    result = diff_snapshots(old_snap, new_snap)
    _write_output(result, output, fmt)


@main.command()
@click.argument("snapshot", type=click.Path(exists=True, path_type=Path))
@click.option(
    "--format",
    "-f",
    "fmt",
    type=click.Choice(["markdown", "text", "json"]),
    default="markdown",
    help="Report format",
)
@click.option(
    "--output",
    "-o",
    type=click.Path(path_type=Path),
    help="Output file path (default: stdout)",
)
def report(snapshot: Path, fmt: str, output: Path | None) -> None:
    """Generate formatted report from snapshot."""
    data = yaml.safe_load(snapshot.read_text(encoding="utf-8"))
    snap = EnvironmentSnapshot.from_dict(data)

    if fmt == "markdown":
        text = report_markdown(snap)
    elif fmt == "text":
        text = report_text(snap)
    else:
        text = report_json(snap)

    if output:
        output.write_text(text, encoding="utf-8")
        click.echo(f"Output written to {output}")
    else:
        click.echo(text)


@main.command()
@click.argument("snapshot", type=click.Path(exists=True, path_type=Path))
@click.option(
    "--dry-run/--no-dry-run",
    default=True,
    help="Show restoration commands without executing",
)
def restore(snapshot: Path, dry_run: bool) -> None:
    """Generate restoration plan from snapshot."""
    data = yaml.safe_load(snapshot.read_text(encoding="utf-8"))
    snap = EnvironmentSnapshot.from_dict(data)
    plan = restore_plan(snap)

    if not dry_run:
        click.echo("Live restore is not yet supported. Use --dry-run to preview.")
        sys.exit(1)

    click.echo("# Restoration Plan (dry-run)")
    click.echo("")
    for step in plan:
        click.echo(f"[{step['type'].upper()}] {step['action']}")
        if step["type"] == "runtime":
            click.echo(f"  Runtime: {step['name']} {step.get('version', '')}")
            if step.get("manager"):
                click.echo(f"  Manager: {step['manager']}")
        else:
            click.echo(f"  Manager: {step['manager']}")
            click.echo(f"  Packages: {step['count']}")
        click.echo(f"  Command: {step['command']}")
        click.echo("")


if __name__ == "__main__":
    main()
