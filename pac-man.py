"""Entry point: ``python3 pac-man.py config.json``."""

import sys

from pacman.main import main

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
