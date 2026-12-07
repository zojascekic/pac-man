"""Tests for command-line argument handling."""

from pathlib import Path

import pytest

from pacman.main import check_arguments, main


def test_no_argument_is_an_error() -> None:
    """Running without a config file exits with code 1."""
    assert main([]) == 1


def test_two_arguments_is_an_error() -> None:
    """More than one argument is refused."""
    assert main(["a.json", "b.json"]) == 1


def test_missing_file_is_an_error(tmp_path: Path) -> None:
    """A config path that does not exist is refused."""
    with pytest.raises(ValueError):
        check_arguments([str(tmp_path / "missing.json")])


def test_wrong_extension_is_an_error(tmp_path: Path) -> None:
    """A file that is not .json is refused."""
    config = tmp_path / "config.txt"
    config.write_text("{}")
    with pytest.raises(ValueError):
        check_arguments([str(config)])


def test_existing_json_file_is_accepted(tmp_path: Path) -> None:
    """An existing .json file is accepted."""
    config = tmp_path / "config.json"
    config.write_text("{}")
    assert check_arguments([str(config)]) == config
