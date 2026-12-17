"""Locate bin/drill-markdown and import its lib package for the tests."""

import importlib
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPT = REPO_ROOT / "bin" / "drill-markdown"
LIB = REPO_ROOT / "lib"

if str(LIB) not in sys.path:
    sys.path.insert(0, str(LIB))

md = importlib.import_module("drill_markdown")


def block_ends(lines: list[str]) -> dict[int, int]:
    """Map the first line of each fenced block to the index after its last."""
    blocks = importlib.import_module("drill_markdown.fences").find_fenced_blocks(lines)
    return {start: block.end for start, block in blocks.items()}
