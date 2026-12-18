.PHONY: verify fix lint lint-workflows format type-check install test docs docs-serve

# Verify - check everything without making changes
verify: lint format-check type-check lint-workflows

# Fix - automatically fix what can be fixed
fix:
	uv run ruff check --fix .
	uv run ruff format .

# Individual targets
lint:
	uv run ruff check .

format-check:
	uv run ruff format --check .

format:
	uv run ruff format .

type-check:
	uv run ty check

lint-workflows:
	uv run actionlint .github/workflows/*.yml
	uv run zizmor --min-severity low .github/workflows

# Install dependencies
install:
	uv sync --all-groups

# Run tests
test:
	uv run pytest tests/ -v

# Documentation
docs:
	uv run --group docs zensical build --strict

docs-serve:
	uv run --group docs zensical serve

# Secret scanning
secrets:
	gitleaks detect --redact 80

# Dependency audit
pysentry:
	uv run pysentry-rs
