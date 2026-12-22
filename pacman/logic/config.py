"""Load the JSON config (with # comments), apply defaults and clamp values."""

import json
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


MIN_LEVELS = 10
LIVES_RANGE = (1, 9)
POINTS_RANGE = (0, 10000)
TIME_RANGE = (10, 600)
WIDTH_RANGE = (14, 50)
HEIGHT_RANGE = (10, 50)
SEED_RANGE = (0, 2**31)

KNOWN_KEYS = {
    "highscore_filename",
    "lives",
    "points_per_pacgum",
    "points_per_super_pacgum",
    "points_per_ghost",
    "seed",
    "level_max_time",
    "levels",
}


@dataclass
class LevelConfig:
    """Size of one level's maze.

    Attributes:
        width: Maze width in cells.
        height: Maze height in cells.
    """

    width: int = 15
    height: int = 15


def default_levels() -> list[LevelConfig]:
    """Build the fallback level list.

    Returns:
        MIN_LEVELS levels, all with the default size.
    """
    return [LevelConfig() for _ in range(MIN_LEVELS)]


@dataclass
class Config:
    """The validated game settings.

    Attributes:
        highscore_filename: File the highscores are saved in.
        lives: Lives the player starts with.
        points_per_pacgum: Points for eating a small pacgum.
        points_per_super_pacgum: Points for eating a super-pacgum.
        points_per_ghost: Points for eating an edible ghost.
        seed: Maze seed for level 1 (0 means random).
        level_max_time: Seconds allowed per level.
        levels: Maze size of each level, at least MIN_LEVELS.
    """

    highscore_filename: str = "highscores.json"
    lives: int = 3
    points_per_pacgum: int = 10
    points_per_super_pacgum: int = 50
    points_per_ghost: int = 200
    seed: int = 42
    level_max_time: int = 90
    levels: list[LevelConfig] = field(default_factory=default_levels)


class ConfigError(ValueError):
    """Raised when the config file cannot be read at all."""


def _warn(message: str) -> None:
    """Print a config warning to stderr.

    Args:
        message: What was wrong and which value is used instead.
    """
    print(f"Config: {message}", file=sys.stderr)


def _strip_comments(text: str) -> str:
    """Blank out comment lines so the rest can be parsed as JSON.

    Comment lines are replaced by empty lines instead of removed, so
    line numbers in JSON error messages still match the file.

    Args:
        text: The raw content of the config file.

    Returns:
        The same text with every line starting with "#" made empty.
    """
    lines = text.splitlines()
    cleaned_text: list[str] = []
    for line in lines:
        if not line.strip().startswith("#"):
            cleaned_text.append(line)
        else:
            cleaned_text.append("")
    return "\n".join(cleaned_text)


def _get_int(
        data: dict[str, Any],
        key: str,
        default: int,
        low: int,
        high: int
        ) -> int:
    """Read an integer setting, falling back or clamping when invalid.

    Args:
        data: The parsed JSON object to read from.
        key: Name of the setting.
        default: Value used when the setting is missing or not an int.
        low: Smallest allowed value.
        high: Largest allowed value.

    Returns:
        A valid integer between low and high.
    """
    if key not in data:
        return default

    value = data[key]
    if isinstance(value, bool) or not isinstance(value, int):
        _warn(f"'{key}' = {value!r} is not a whole number, using {default}")
        return default

    if value < low:
        _warn(f"'{key}' = {value!r} is below {low}, using {low}")
        return low

    if value > high:
        _warn(f"'{key}' = {value!r} is above {high}, using {high}")
        return high

    return value


def _get_str(data: dict[str, Any], key: str, default: str) -> str:
    """Read a non-empty string setting, falling back when invalid.

    Args:
        data: The parsed JSON object to read from.
        key: Name of the setting.
        default: Value used when the setting is missing or invalid.

    Returns:
        A non-empty string.
    """
    if key not in data:
        return default

    value = data[key]
    if not isinstance(value, str) or not value.strip():
        _warn(f"'{key}' = {value!r} is not a valid file name, "
              f"using {default!r}")
        return default
    return value


def _get_levels(data: dict[str, Any]) -> list[LevelConfig]:
    """Read the list of levels, skipping bad entries.

    Invalid widths and heights are fixed by _get_int. If fewer than
    MIN_LEVELS valid levels remain, default levels are added.

    Args:
        data: The parsed JSON object to read from.

    Returns:
        At least MIN_LEVELS level configurations.
    """
    if "levels" not in data:
        return default_levels()

    raw = data["levels"]

    if not isinstance(raw, list):
        _warn(f"'levels' = {raw!r} is not a list, using default levels")
        return default_levels()

    levels: list[LevelConfig] = []

    for number, entry in enumerate(raw, start=1):
        if not isinstance(entry, dict):
            _warn(f"level {number} = {entry!r} is not an object, ignored")
            continue

        width = _get_int(entry, "width", 15, *WIDTH_RANGE)
        height = _get_int(entry, "height", 15, *HEIGHT_RANGE)
        levels.append(LevelConfig(width, height))

    if len(levels) < MIN_LEVELS:
        _warn(f"only {len(levels)} levels, adding default "
              f"levels up to {MIN_LEVELS}")
        while len(levels) < MIN_LEVELS:
            levels.append(LevelConfig())
    return levels


def parse_config(text: str) -> Config:
    """Turn the text of a config file into a Config.

    Never raises: broken JSON or a wrong shape gives all defaults, and
    each missing or invalid value falls back to its default with a warning.

    Args:
        text: The full content of the config file, comments included.

    Returns:
        The validated configuration.
    """
    defaults = Config()

    try:
        data = json.loads(_strip_comments(text))
    except json.JSONDecodeError as error:
        _warn(f"invalid JSON on line {error.lineno} ({error.msg}), "
              "using all defaults")
        return defaults

    if not isinstance(data, dict):
        _warn("the file must contain a JSON object { ... }, "
              "using all defaults")
        return defaults

    for key in data:
        if key not in KNOWN_KEYS:
            _warn(f"unknown key {key!r} ignored")

    return Config(
        highscore_filename=_get_str(
            data, "highscore_filename", defaults.highscore_filename),
        lives=_get_int(
            data, "lives", defaults.lives, *LIVES_RANGE),
        points_per_pacgum=_get_int(
            data, "points_per_pacgum", defaults.points_per_pacgum,
            *POINTS_RANGE),
        points_per_super_pacgum=_get_int(
            data, "points_per_super_pacgum",
            defaults.points_per_super_pacgum, *POINTS_RANGE),
        points_per_ghost=_get_int(
            data, "points_per_ghost", defaults.points_per_ghost,
            *POINTS_RANGE),
        seed=_get_int(
            data, "seed", defaults.seed, *SEED_RANGE),
        level_max_time=_get_int(
            data, "level_max_time", defaults.level_max_time, *TIME_RANGE),
        levels=_get_levels(data),
    )


def load_config(path: Path) -> Config:
    """Read a config file and turn it into a Config.

    Args:
        path: Path to the JSON config file.

    Returns:
        The validated configuration.

    Raises:
        ConfigError: If the file cannot be read as UTF-8 text.
    """
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as error:
        raise ConfigError(
            f"cannot read config file '{path}': {error}") from error
    return parse_config(text)
