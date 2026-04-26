# Contributing to envsnap

Thank you for your interest in contributing to envsnap!

## Development Setup

```bash
git clone https://github.com/izag8216/envsnap.git
cd envsnap
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
```

## Running Tests

```bash
pytest
```

With coverage report:

```bash
pytest --cov=envsnap --cov-report=term-missing
```

## Code Style

We use `ruff` for linting and formatting:

```bash
ruff check src tests
ruff format src tests
```

Type checking with `mypy`:

```bash
mypy src/envsnap
```

## Pull Request Process

1. Fork the repository and create your branch from `main`
2. Add tests for any new functionality
3. Ensure all tests pass and coverage remains >= 80%
4. Update documentation if needed
5. Submit the PR with a clear description

## Commit Convention

We follow [Conventional Commits](https://www.conventionalcommits.org/):

- `feat:` new feature
- `fix:` bug fix
- `docs:` documentation only
- `style:` formatting, missing semicolons, etc.
- `refactor:` code change that neither fixes a bug nor adds a feature
- `test:` adding or updating tests
- `chore:` build process or auxiliary tool changes
