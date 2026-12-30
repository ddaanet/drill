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


def processed(text: str) -> str:
    """Run process_lines over exact file contents."""
    return "".join(md.process_lines(text.splitlines(keepends=True)))
