# User Guide

## Getting Started with Your Generated Project

### 1. Initialize the repository and install dependencies

```bash
cd my-project
git init -b main
make install
```

### 2. Activate the virtual environment

```bash
source .venv/bin/activate
```

### 3. Run the prek hooks

If you enabled prek, install the hooks and run them to resolve any initial formatting issues:

```bash
prek install
prek run -a
```

### 4. Verify everything works

```bash
make verify
make test
```

### 5. Create your GitHub repository and push

```bash
git add .
git commit -m "init: generate project from copier-astral"
git remote add origin https://github.com/YOUR_USERNAME/my-project.git
git push -u origin main
```

!!! important
    If you enabled docs during setup, you must manually enable GitHub Pages in your repository. Go to **Settings → Pages → Source** and select **GitHub Actions**. Without this, the docs workflow will fail.

### 6. Set up external services (optional)

- **Codecov**: Add your `CODECOV_TOKEN` as a [repository secret](https://docs.github.com/en/actions/security-for-github-actions/security-guides/using-secrets-in-github-actions#creating-secrets-for-a-repository)
- **PyPI**: Releases use [trusted publishing](https://docs.pypi.org/trusted-publishers/), so no API token or secret is needed. On PyPI, [add a trusted publisher](https://docs.pypi.org/trusted-publishers/adding-a-publisher/) for your project with workflow `release.yml` and environment `pypi`, then create an environment named `pypi` in your repository under **Settings → Environments**
- **Renovate**: Install the [Renovate GitHub App](https://github.com/apps/renovate) and grant it access to your repository. Renovate will open pull requests automatically when new versions of GitHub Actions or Python dependencies (via `pyproject.toml`) are available

### Setting Up Renovate

1. Go to [github.com/apps/renovate](https://github.com/apps/renovate) and click **Install**
2. Choose your GitHub account or organization
3. Under **Repository access**, select **Only select repositories** and pick your repository (or choose **All repositories** if you prefer)
4. Click **Install & Authorize**
5. Renovate will open an onboarding pull request titled `Configure Renovate` — review it and merge it to activate
6. From that point on, Renovate will automatically open PRs when new versions of your dependencies are available

!!! tip
    The `renovate.json` in your project is pre-configured to manage GitHub Actions, `pyproject.toml` dependencies, and the `uv.lock` lockfile. No further configuration is needed.

### Security Scanning

If you enabled security scanning, the CI pipeline includes:

- **Gitleaks** — scans your git history for hardcoded secrets and credentials
- **pysentry-rs** — scans Python dependencies for known vulnerabilities (`make pysentry`)
- **Semgrep** — static application security testing (SAST) for common code vulnerabilities; the job fails on blocking findings

These run on every push to `main` and on every pull request targeting `main`. The Semgrep job skips runs triggered by Dependabot or Renovate to avoid permission issues.

With GitHub Actions enabled, workflows are also linted on every run (`make lint-workflows`):

- **actionlint** — catches workflow syntax and expression errors
- **zizmor** — audits workflows for security issues such as unpinned actions, overly broad permissions, persisted credentials and cache poisoning

All actions are pinned to full commit SHAs, and Renovate keeps those SHAs up to date. Workflows grant `GITHUB_TOKEN` only the permissions each job needs, and checkouts don't persist credentials.

## Development Commands

All commands are available via `make`:

| Command | Description |
|---------|-------------|
| `make install` | Install all dependencies |
| `make verify` | Run all checks without changing files: `lint`, `format-check`, `type-check`, plus `lint-workflows` if GitHub Actions is enabled |
| `make fix` | Auto-fix lint and format issues |
| `make lint` | Lint with ruff |
| `make format` | Format with ruff |
| `make format-check` | Check formatting without changing files |
| `make type-check` | Type-check with ty |
| `make test` | Run tests |
| `make test-cov` | Run tests with coverage |
| `make test-matrix` | Run tests on every Python version in your matrix, via hatch |
| `make test-matrix-cov` | Same as `test-matrix`, with coverage |
| `make lint-workflows` | Lint GitHub Actions workflows with actionlint and zizmor *(GitHub Actions enabled)* |
| `make pysentry` | Scan dependencies for known vulnerabilities *(security scanning enabled)* |
| `make docs` | Build documentation in strict mode *(docs enabled)* |
| `make docs-serve` | Serve documentation at `http://localhost:8000` *(docs enabled)* |

## Releasing a New Version

The version lives in `pyproject.toml`, and the package reads `__version__` from it at runtime.

1. Bump the version and commit it:

    ```bash
    uv version --bump minor   # or major / patch
    git commit -am "chore: release v$(uv version --short)"
    ```

2. Tag the commit and push:

    ```bash
    git tag "v$(uv version --short)"
    git push origin main --tags
    ```

3. If PyPI publishing is enabled, the `release.yml` workflow then:
    - Checks that the tag matches the version in `pyproject.toml`, and stops if it doesn't
    - Builds the distribution
    - Publishes to PyPI
    - Creates a GitHub release with a changelog generated by git-cliff

## Generated Project Structure

```
my-project/
├── src/
│   └── my_project/
│       ├── __init__.py
│       ├── py.typed
│       └── cli.py           # If CLI enabled
├── tests/
│   ├── __init__.py
│   ├── conftest.py
│   └── test_my_project.py
├── docs/                     # If docs enabled
│   ├── index.md
│   ├── api.md
│   └── contributing.md
├── .github/
│   └── workflows/           # If GitHub Actions enabled
│       ├── ci.yml
│       ├── release.yml      # Placeholder if PyPI publishing disabled
│       └── docs.yml         # Placeholder if docs disabled
├── Makefile                 # Development commands
├── pyproject.toml           # Single source of truth
├── zensical.toml            # If docs enabled
├── cliff.toml               # Changelog config
├── .pre-commit-config.yaml  # If prek enabled
├── Dockerfile               # If Docker enabled
├── .dockerignore            # If Docker enabled
├── renovate.json            # If Renovate enabled
├── README.md
├── CHANGELOG.md
├── LICENSE
├── .copier-answers.yml      # Your answers, used by `copier update`
└── .gitignore
```

## Updating Existing Projects

Copier can update a project to a newer template version. It reads your original answers and the template version from `.copier-answers.yml`, so keep that file committed and don't edit it by hand.

```bash
cd my-project
copier update --trust
```

Commit or stash your changes first: Copier needs a clean working tree, and it shows conflicts as merge markers for you to resolve.
