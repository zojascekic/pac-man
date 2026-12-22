"""Command-line handling and top-level error guard for the game."""

from pathlib import Path
from pacman.logic.config import load_config

USAGE = "Usage: python3 pac-man.py <config.json>"


def check_arguments(args: list[str]) -> Path:
    """Validate the command-line arguments.

    Args:
        args: The arguments after the script name.

    Returns:
        The path to the configuration file.

    Raises:
        ValueError: If the arguments are not exactly one existing .json file.
    """
    if len(args) != 1:
        raise ValueError(f"expected exactly one argument.\n{USAGE}")
    path = Path(args[0])
    if path.suffix.lower() != ".json":
        raise ValueError(f"'{path}' is not a .json file.\n{USAGE}")
    if not path.is_file():
        raise ValueError(f"config file '{path}' not found.")
    return path


def main(args: list[str]) -> int:
    """Run the game.

    Args:
        args: The arguments after the script name.

    Returns:
        The process exit code: 0 on success, 1 on error.
    """
    try:
        config_path = check_arguments(args)
        config = load_config(config_path)
        print(f"Config loaded: {len(config.levels)} "
              f"levels, {config.lives} lives")
        # TODO(#5): open the window, run the loop.
        print(f"Config file: {config_path} (game not implemented yet)")
    except ValueError as error:
        print(f"Error: {error}")
        return 1
    except KeyboardInterrupt:
        return 0
    except Exception as error:  # last guard: never show a traceback
        print(f"Unexpected error: {error}")
        return 1
    return 0
