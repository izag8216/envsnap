# Usage Guide

## Capturing Snapshots

Capture your current environment:

```bash
envsnap capture
```

Save to a file:

```bash
envsnap capture --output env.yml
envsnap capture -o env.json --format json
```

## Comparing Environments

Capture two snapshots over time and compare:

```bash
envsnap capture --output before.yml
# ... install or update packages ...
envsnap capture --output after.yml
envsnap diff before.yml after.yml
```

Save the diff:

```bash
envsnap diff before.yml after.yml --output changes.yml
```

## Generating Reports

Markdown report for documentation:

```bash
envsnap report snapshot.yml --format markdown --output report.md
```

Plain text for terminal viewing:

```bash
envsnap report snapshot.yml --format text
```

JSON for programmatic use:

```bash
envsnap report snapshot.yml --format json > report.json
```

## Restoration Planning

Preview commands to recreate an environment:

```bash
envsnap restore snapshot.yml --dry-run
```

Output can be redirected to a shell script:

```bash
envsnap restore snapshot.yml --dry-run > restore.sh
```

## CI/CD Integration

Capture before and after builds:

```bash
envsnap capture --output env_before.yml
make build
envsnap capture --output env_after.yml
envsnap diff env_before.yml env_after.yml --format json > env_changes.json
```
