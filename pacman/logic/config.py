"""Load the JSON config (with # comments), apply defaults and clamp values.
"""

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


@dataclass
class LevelConfig:
    width: int = 15
    height: int = 15


def default_levels() -> list[LevelConfig]:
    return [LevelConfig() for _ in range(MIN_LEVELS)]


@dataclass
class Config:
    highscore_filename: str = "highscores.json"
    lives: int = 3
    points_per_pacgum: int = 10
    points_per_superpacgum: int = 50
    points_per_ghost: int = 200
    seed: int = 42
    level_max_time: int = 90
    levels: list[LevelConfig] = field(default_factory=default_levels)


class ConfigError(ValueError):
    """Raised when the config file cannot be read at all."""
