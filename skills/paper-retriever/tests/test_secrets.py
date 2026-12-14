"""Tests for env-var / .env loading precedence."""
import os
from pathlib import Path
from unittest import mock

import pytest

from lib.secrets import MissingKeyError, get_optional, require_key, _find_env_file


def test_require_key_returns_value_from_environ():
    with mock.patch.dict(os.environ, {"TEST_KEY_X": "from_env"}, clear=True):
        assert require_key("TEST_KEY_X") == "from_env"


def test_require_key_raises_missing_with_clear_message(tmp_path, monkeypatch):
    monkeypatch.delenv("TEST_KEY_X", raising=False)
    monkeypatch.setattr("lib.secrets._find_env_file", lambda: tmp_path / ".env")
    (tmp_path / ".env").write_text("")  # empty .env
    with pytest.raises(MissingKeyError) as exc:
        require_key("TEST_KEY_X")
    assert "TEST_KEY_X" in str(exc.value)
    assert ".env" in str(exc.value) or "shell" in str(exc.value).lower()


def test_get_optional_returns_none_when_missing(tmp_path, monkeypatch):
    monkeypatch.delenv("TEST_KEY_X", raising=False)
    monkeypatch.setattr("lib.secrets._find_env_file", lambda: tmp_path / ".env")
    (tmp_path / ".env").write_text("")
    assert get_optional("TEST_KEY_X") is None


def test_shell_env_wins_over_dotenv(tmp_path, monkeypatch):
    """Shell env must take precedence over .env file."""
    monkeypatch.setenv("TEST_KEY_X", "from_shell")
    monkeypatch.setattr("lib.secrets._find_env_file", lambda: tmp_path / ".env")
    (tmp_path / ".env").write_text("TEST_KEY_X=from_dotenv\n")
    assert require_key("TEST_KEY_X") == "from_shell"


def test_dotenv_used_when_shell_env_unset(tmp_path, monkeypatch):
    monkeypatch.delenv("TEST_KEY_X", raising=False)
    monkeypatch.setattr("lib.secrets._find_env_file", lambda: tmp_path / ".env")
    (tmp_path / ".env").write_text("TEST_KEY_X=from_dotenv\n")
    assert require_key("TEST_KEY_X") == "from_dotenv"


def test_missing_dotenv_file_uses_shell_env_only(tmp_path, monkeypatch):
    monkeypatch.setenv("TEST_KEY_X", "from_shell")
    monkeypatch.setattr("lib.secrets._find_env_file", lambda: tmp_path / "no_such.env")
    assert require_key("TEST_KEY_X") == "from_shell"
