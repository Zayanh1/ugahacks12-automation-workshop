"""Shared helpers for Byte's Student Toolkit (UGAHacks 12)."""
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
STATE_DIR = REPO_ROOT / ".byte"          # undo logs, caches (git-ignored)
PRACTICE_DIR = REPO_ROOT / "practice"    # safe fake files for the workshop (git-ignored)
SEED_DIR = REPO_ROOT / "practice_seed"   # the committed originals practice/ is rebuilt from
