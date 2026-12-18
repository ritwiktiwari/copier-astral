"""Custom Jinja2 extensions for the Copier template."""

import re
import subprocess
import unicodedata
from datetime import datetime

from jinja2 import Environment
from jinja2.ext import Extension


def slugify(value: str) -> str:
    """Convert a string to a slug suitable for use as a Python package name.

    Args:
        value: The string to slugify.

    Returns:
        A lowercase string with spaces and special characters replaced by hyphens.
    """
    # Normalize unicode characters
    value = unicodedata.normalize("NFKD", value)
    value = value.encode("ascii", "ignore").decode("ascii")

    # Convert to lowercase and replace spaces/special chars with hyphens
    value = re.sub(r"[^\w\s-]", "", value.lower())
    value = re.sub(r"[-\s]+", "-", value).strip("-")

    return value


def git_config(key: str) -> str:
    """Get a value from git config.

    Args:
        key: The git config command to run (e.g., 'git config user.name').

    Returns:
        The git config value or empty string if not found.
    """
    try:
        result = subprocess.run(
            key.split(),
            capture_output=True,
            text=True,
            timeout=5,
        )
        return result.stdout.strip()
    except (subprocess.SubprocessError, FileNotFoundError):
        return ""


def github_username(_: str = "") -> str:
    """Get the GitHub username from gh CLI or git config.

    Tries the following sources in order:
    1. GitHub CLI (gh api user)
    2. git config github.user

    Args:
        _: Ignored input (allows use as filter).

    Returns:
        The GitHub username or empty string if not found.
    """
    # Try gh CLI first
    try:
        result = subprocess.run(
            ["gh", "api", "user", "--jq", ".login"],
            capture_output=True,
            text=True,
            timeout=10,
        )
        if result.returncode == 0 and result.stdout.strip():
            return result.stdout.strip()
    except (subprocess.SubprocessError, FileNotFoundError):
        pass

    # Fall back to git config github.user
    try:
        result = subprocess.run(
            ["git", "config", "github.user"],
            capture_output=True,
            text=True,
            timeout=5,
        )
        if result.returncode == 0 and result.stdout.strip():
            return result.stdout.strip()
    except (subprocess.SubprocessError, FileNotFoundError):
        pass

    return ""


class SlugifyExtension(Extension):
    """Jinja2 extension that provides the slugify filter."""

    def __init__(self, environment: Environment) -> None:
        """Initialize the extension.

        Args:
            environment: The Jinja2 environment.
        """
        super().__init__(environment)
        environment.filters["slugify"] = slugify


class GitExtension(Extension):
    """Jinja2 extension that provides git-related filters."""

    def __init__(self, environment: Environment) -> None:
        """Initialize the extension.

        Args:
            environment: The Jinja2 environment.
        """
        super().__init__(environment)
        environment.filters["git_config"] = git_config
        environment.filters["github_username"] = github_username


def current_year(_: str = "") -> str:
    """Return the current year.

    Args:
        _: Ignored input (allows use as filter).

    Returns:
        The current year as a string.
    """
    return str(datetime.now().year)


class CurrentYearExtension(Extension):
    """Jinja2 extension that provides the current year."""

    def __init__(self, environment: Environment) -> None:
        """Initialize the extension.

        Args:
            environment: The Jinja2 environment.
        """
        super().__init__(environment)
        environment.filters["current_year"] = current_year
        # ty's Jinja2 stubs incorrectly narrow globals; newer ty versions
        # may raise invalid-assignment here
        environment.globals["current_year"] = datetime.now().year  # type: ignore


_SHORT_ESCAPES = {
    '"': '\\"',
    "\\": "\\\\",
    "\b": "\\b",
    "\t": "\\t",
    "\n": "\\n",
    "\f": "\\f",
    "\r": "\\r",
}


def quoted_string(value: object) -> str:
    """Quote a value as a double-quoted string literal.

    The escapes used are common to TOML basic strings and Python string
    literals, so the result is valid in both.

    Args:
        value: The value to quote.

    Returns:
        The value as a double-quoted, escaped string literal.
    """
    escaped = []
    for char in str(value):
        if char in _SHORT_ESCAPES:
            escaped.append(_SHORT_ESCAPES[char])
        elif ord(char) < 0x20 or ord(char) == 0x7F:
            escaped.append(f"\\u{ord(char):04x}")
        else:
            escaped.append(char)
    return '"' + "".join(escaped) + '"'


def python_string(value: object) -> str:
    """Quote a value as a Python string literal, choosing quotes like ruff format.

    Double quotes are used unless the value contains more double quotes than
    single quotes, so generated code passes ``ruff format --check``.

    Args:
        value: The value to quote.

    Returns:
        The value as an escaped Python string literal.
    """
    text = str(value)
    if text.count('"') <= text.count("'"):
        return quoted_string(text)
    inner = quoted_string(text)[1:-1].replace('\\"', '"').replace("'", "\\'")
    return "'" + inner + "'"


def docstring_text(value: object) -> str:
    """Escape a value for use inside a triple-quoted Python docstring.

    Args:
        value: The value to escape.

    Returns:
        The escaped value, without surrounding quotes.
    """
    return quoted_string(value)[1:-1]


class QuotingExtension(Extension):
    """Jinja2 extension that provides filters for safely quoting free text."""

    def __init__(self, environment: Environment) -> None:
        """Initialize the extension.

        Args:
            environment: The Jinja2 environment.
        """
        super().__init__(environment)
        environment.filters["quoted_string"] = quoted_string
        environment.filters["python_string"] = python_string
        environment.filters["docstring_text"] = docstring_text
