# API Reference

## Models

### `EnvironmentSnapshot`

```python
@dataclass
class EnvironmentSnapshot:
    timestamp: str
    os: str | None
    shell: str | None
    runtimes: list[RuntimeInfo]
    packages: list[Package]
    custom: dict[str, Any]
```

### `RuntimeInfo`

```python
@dataclass
class RuntimeInfo:
    name: str
    version: str | None
    path: str | None
    manager: str | None  # e.g., pyenv, nvm
```

### `Package`

```python
@dataclass
class Package:
    name: str
    version: str
    manager: str  # pip, npm, brew, gem
```

## Functions

### `capture_snapshot() -> EnvironmentSnapshot`

Capture the current environment. Detects installed runtimes and packages automatically.

### `diff_snapshots(old, new) -> dict`

Compare two snapshots and return a structured diff with:

- `runtime_changes`: added, removed, changed
- `package_changes`: added, removed, upgraded, changed
- `summary`: counts per category

### `restore_plan(snapshot) -> list[dict]`

Generate a dry-run restoration plan with install commands per runtime and package manager.

## CLI Commands

All commands support `--help` for detailed usage.

### `envsnap capture`

| Option | Description |
|--------|-------------|
| `-o, --output PATH` | Output file (default: stdout) |
| `-f, --format {yaml,json}` | Output format (default: yaml) |

### `envsnap diff`

| Argument | Description |
|----------|-------------|
| `OLD` | Path to old snapshot file |
| `NEW` | Path to new snapshot file |

| Option | Description |
|--------|-------------|
| `-o, --output PATH` | Output file (default: stdout) |
| `-f, --format {yaml,json}` | Output format (default: yaml) |

### `envsnap report`

| Argument | Description |
|----------|-------------|
| `SNAPSHOT` | Path to snapshot file |

| Option | Description |
|--------|-------------|
| `-f, --format {markdown,text,json}` | Report format (default: markdown) |
| `-o, --output PATH` | Output file (default: stdout) |

### `envsnap restore`

| Argument | Description |
|----------|-------------|
| `SNAPSHOT` | Path to snapshot file |

| Option | Description |
|--------|-------------|
| `--dry-run` | Show commands without executing (default) |
