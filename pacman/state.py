"""Shared game state: the contract between game logic and rendering.

Logic modules update the state; the UI only reads it to draw a frame.
Positions are (x, y) grid cells, not pixels; y grows downwards.
"""

from dataclasses import dataclass, field
from enum import Enum, auto
from typing import TypeAlias

Position: TypeAlias = tuple[int, int]
"""A grid cell as (x, y)."""


class Direction(Enum):
    """A movement direction.

    Each value is the (dx, dy) step on the grid, so moving is
    ``(x + dx, y + dy)``. NONE means standing still.
    """

    UP = (0, -1)
    DOWN = (0, 1)
    LEFT = (-1, 0)
    RIGHT = (1, 0)
    NONE = (0, 0)


class GhostMode(Enum):
    """What a ghost is currently doing.

    CHASE: hunts the player. FRIGHTENED: edible, runs away after a
    super-pacgum. EATEN: was eaten, waits in its corner to respawn.
    """

    CHASE = auto()
    FRIGHTENED = auto()
    EATEN = auto()


class Phase(Enum):
    """Which screen or part of the game loop is active."""

    MENU = auto()
    PLAYING = auto()
    PAUSED = auto()
    GAME_OVER = auto()
    VICTORY = auto()
    NAME_ENTRY = auto()
    HIGHSCORES = auto()
    INSTRUCTIONS = auto()


@dataclass
class Cell:
    """One square of the maze.

    Attributes:
        walls: The sides of the cell that are blocked by a wall.
        closed: True for the fully closed "42" cells, which hold no
            pacgums and can never be entered.
    """

    walls: set[Direction] = field(default_factory=set)
    closed: bool = False

    def has_wall(self, direction: Direction) -> bool:
        """Check whether this cell has a wall on one side.

        Args:
            direction: The side to check.

        Returns:
            True if that side is blocked by a wall.
        """
        return direction in self.walls


@dataclass
class Player:
    """The Pac-Man controlled by the player.

    Attributes:
        pos: Current grid position.
        direction: Direction the player is moving in.
        next_direction: Last direction key pressed; applied as soon as
            the turn is possible, so turns can be pressed early.
    """

    pos: Position
    direction: Direction = Direction.NONE
    next_direction: Direction = Direction.NONE


@dataclass
class Ghost:
    """One of the four ghosts.

    Attributes:
        ghost_id: Number from 0 to 3; the UI uses it to pick the colour.
        pos: Current grid position.
        home: The corner the ghost starts in and respawns in.
        mode: What the ghost is currently doing.
        respawn_timer: Seconds left before an eaten ghost comes back.
    """

    ghost_id: int
    pos: Position
    home: Position
    mode: GhostMode = GhostMode.CHASE
    respawn_timer: float = 0.0


@dataclass
class HighscoreEntry:
    """One line of the highscore table.

    Attributes:
        name: Player name, at most 10 letters, digits or spaces.
        score: Final score, a non-negative integer.
    """

    name: str
    score: int


@dataclass
class GameState:
    """Everything needed to draw one frame of the game.

    Game logic changes it; the UI only reads it.

    Attributes:
        grid: The maze, indexed as ``grid[y][x]``.
        width: Maze width in cells.
        height: Maze height in cells.
        player: The player.
        ghosts: The four ghosts.
        pacgums: Positions of the small pacgums still on the board.
        super_pacgums: Positions of the super-pacgums still on the board.
        score: Current score; never decreases.
        lives: Lives left.
        level: Current level number, starting at 1.
        time_left: Seconds left before the level time runs out.
        frightened_time_left: Seconds left while ghosts are edible.
        phase: Which screen or part of the game loop is active.
        cheat_mode: True while cheat mode is on.
        highscores: The top 10 scores, shown in the main menu.
    """

    grid: list[list[Cell]]
    width: int
    height: int
    player: Player
    ghosts: list[Ghost]
    pacgums: set[Position]
    super_pacgums: set[Position]
    score: int = 0
    lives: int = 3
    level: int = 1
    time_left: float = 90.0
    frightened_time_left: float = 0.0
    phase: Phase = Phase.MENU
    cheat_mode: bool = False
    highscores: list[HighscoreEntry] = field(default_factory=list)
