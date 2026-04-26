<p align="center">
  <a href="https://github.com/izag8216/envsnap">
    <img src="assets/header.svg" alt="envsnap header" width="100%">
  </a>
</p>

<div align="center">

[![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge)](LICENSE)
[![CI](https://img.shields.io/badge/CI-GitHub_Actions-2088FF?style=for-the-badge&logo=github-actions&logoColor=white)](https://github.com/izag8216/envsnap/actions)
[![Version](https://img.shields.io/badge/Version-0.1.0-blueviolet?style=for-the-badge)](https://github.com/izag8216/envsnap/releases)

**[English](README.md) | [日本語](README.ja.md)**

</div>

---

## Overview

`envsnap` is a lightweight CLI tool that captures, compares, and reports your development environment state -- runtime versions and package lists across Python, Node.js, Ruby, Go, Rust, and Homebrew.

Whether you are migrating to a new machine, debugging "works on my machine" issues, or tracking environment drift over time, envsnap gives you structured, diffable snapshots in YAML or JSON.

## Features

- **Multi-runtime support** -- Python, Node.js, Ruby, Go, Rust (with version managers like pyenv, nvm, rbenv)
- **Multi-package-manager support** -- pip, npm, Homebrew, gem
- **Diff two snapshots** -- see what changed: added, removed, or upgraded packages and runtimes
- **Rich reports** -- Markdown, plain text, or JSON output
- **Dry-run restore** -- generate restoration commands from any snapshot
- **Zero-config defaults** -- works out of the box; no setup required

## Installation

### From PyPI (recommended)

```bash
pip install envsnap
```

### With uv

```bash
uv tool install envsnap
```

### From source

```bash
git clone https://github.com/izag8216/envsnap.git
cd envsnap
pip install -e ".[dev]"
```

## Quick Start

### Capture a snapshot

```bash
envsnap capture --output env_20260418.yml
```

### Compare two snapshots

```bash
envsnap diff env_20260401.yml env_20260418.yml
```

### Generate a report

```bash
envsnap report env_20260418.yml --format markdown --output report.md
```

### Preview restoration

```bash
envsnap restore env_20260418.yml --dry-run
```

## Commands

| Command | Description |
|---------|-------------|
| `envsnap capture` | Capture current environment snapshot |
| `envsnap diff <old> <new>` | Compare two snapshots |
| `envsnap report <snapshot>` | Generate formatted report |
| `envsnap restore <snapshot>` | Show restoration plan (dry-run) |

Use `--help` with any command for detailed options.

## Example Output

### Capture (YAML)

```yaml
timestamp: "2026-04-18T12:00:00+00:00"
os: "macOS-14.4-arm64-arm-64bit"
shell: "/bin/zsh"
runtimes:
  - name: "python"
    version: "Python 3.12.0"
    path: "/usr/local/bin/python3"
    manager: "pyenv"
  - name: "node"
    version: "v21.0.0"
    path: "/usr/local/bin/node"
    manager: "nvm"
packages:
  - name: "requests"
    version: "2.31.0"
    manager: "pip"
  - name: "git"
    version: "2.42.0"
    manager: "brew"
```

### Diff Summary

```yaml
summary:
  runtimes_added: 0
  runtimes_removed: 0
  runtimes_changed: 1
  packages_added: 3
  packages_removed: 1
  packages_changed: 5
```

## Development

See [CONTRIBUTING.md](CONTRIBUTING.md) for setup instructions.

```bash
pytest              # run tests
ruff check src tests # lint
mypy src/envsnap     # type check
```

## License

MIT License -- see [LICENSE](LICENSE) for details.

---

> Generated with [yusaku](https://github.com/izag8216) -- OSS Idea Generator & Builder
