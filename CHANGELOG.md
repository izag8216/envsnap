# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2026-04-26

### Added

- Initial release
- `envsnap capture` -- snapshot runtime versions and package lists
- `envsnap diff` -- compare two snapshots and show changes
- `envsnap report` -- generate formatted reports from snapshots
- `envsnap restore` -- dry-run restoration from snapshot
- Support for Python, Node.js, Ruby, Go, Rust runtimes
- Support for pip, npm, yarn, pnpm, brew, gem packages
- YAML and JSON output formats
- Rich terminal output with color-coded diffs
