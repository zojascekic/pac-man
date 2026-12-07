*This project has been created as part of the 42 curriculum by <login1>, <login2>.*

# Pac-Man

## Description

A Pac-Man game in Python with mazes from the assigned A-Maze-ing package. Work in progress.

## Instructions

Requires Python 3.10 or later.

```sh
make install   # create .venv and install dependencies
make run       # python3 pac-man.py config.json
make lint      # flake8 and mypy
make test      # pytest
```

## Configuration

To do.

## Highscore

To do.

## Maze Generation

To do.

## Implementation

To do.

## General Software Architecture

```
pac-man.py         entry point
pacman/main.py     argument checks and top-level error guard
pacman/state.py    GameState: contract between logic and UI
pacman/logic/      config, maze adapter, movement, ghosts, game rules, highscores, cheats
pacman/ui/         window, renderer, screens
tests/             pytest tests (not graded)
vendor/            provided mazegenerator wheel
docs/project-management/   project management documents
```

## Project Management

See [docs/project-management](docs/project-management/).

## Resources

To do, including how AI was used.
