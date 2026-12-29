#!/usr/bin/env python
"""Launcher for Debug Dungeon: The ElePHPant's Quest."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

from debugdungeon.main import main  # noqa: E402

if __name__ == "__main__":
    sys.exit(main())
