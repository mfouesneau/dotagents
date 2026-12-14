"""Environment / .env loader with shell-env > .env > unset precedence.

Usage:
    from lib.secrets import require_key, get_optional, MissingKeyError
    ads_token = require_key("ADS_API_KEY")
    s2_token = get_optional("S2_API_KEY")
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv


class MissingKeyError(RuntimeError):
    """Raised when a required env var is unset in both shell and .env."""


def _find_env_file() -> Path:
    """Locate the .env file. Searches the skill directory by default."""
    return Path(__file__).resolve().parent.parent / ".env"


def _load_dotenv_once() -> None:
    """Load .env into os.environ, but never overwrite existing values.

    `dotenv.load_dotenv(override=False)` is the key: shell env wins.
    """
    env_path = _find_env_file()
    if env_path.exists():
        load_dotenv(env_path, override=False)


def require_key(name: str) -> str:
    """Return the value of `name`, or raise MissingKeyError."""
    _load_dotenv_once()
    value = os.environ.get(name)
    if value is None or value == "":
        raise MissingKeyError(
            f"{name} is not set. Add it to { _find_env_file() } "
            f"or set it in your shell environment (e.g., `export {name}=...`)."
        )
    return value


def get_optional(name: str) -> Optional[str]:
    """Return the value of `name`, or None if unset."""
    _load_dotenv_once()
    value = os.environ.get(name)
    return value if value else None
