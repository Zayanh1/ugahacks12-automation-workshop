"""Small, careful file helpers shared by the tools."""
from __future__ import annotations

import json
import shutil
from datetime import datetime
from pathlib import Path

from toolkit import STATE_DIR

PARTIAL_DOWNLOADS = {".crdownload", ".part", ".download", ".tmp", ".partial"}
JUNK_NAMES = {".ds_store", "desktop.ini", "thumbs.db"}


def is_skippable(path: Path) -> bool:
    """Hidden files, OS junk and downloads that are still in progress."""
    name = path.name.lower()
    return name.startswith(".") or name in JUNK_NAMES or path.suffix.lower() in PARTIAL_DOWNLOADS


def free_name(path: Path, taken: set | None = None) -> Path:
    """Never overwrite anything: report.pdf -> report (1).pdf -> report (2).pdf ..."""
    taken = taken if taken is not None else set()
    candidate, n = path, 1
    while candidate.exists() or candidate in taken:
        candidate = path.with_name(f"{path.stem} ({n}){path.suffix}")
        n += 1
    return candidate


def make_dirs(folder: Path, created: list) -> None:
    """mkdir -p, remembering which folders are new so undo can remove them."""
    missing = []
    p = folder
    while not p.exists():
        missing.append(p)
        p = p.parent
    for d in reversed(missing):
        d.mkdir()
        created.append(d)


def human_size(n: float) -> str:
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024 or unit == "GB":
            return f"{n:.0f} {unit}" if unit == "B" else f"{n:.1f} {unit}"
        n /= 1024
    return f"{n:.1f} GB"


# ---- undo log ---------------------------------------------------------------
def _undo_file(tool: str) -> Path:
    return STATE_DIR / "undo" / f"{tool}.json"


def save_undo(tool: str, moves: list, created_dirs: list) -> None:
    f = _undo_file(tool)
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(
        json.dumps(
            {
                "when": datetime.now().isoformat(timespec="seconds"),
                "moves": [[str(a), str(b)] for a, b in moves],
                "created_dirs": [str(d) for d in created_dirs],
            },
            indent=2,
        ),
        encoding="utf-8",
    )


def undo(tool: str) -> tuple[int, int, str | None]:
    """Put every file from the last run back. Returns (restored, skipped, when)."""
    f = _undo_file(tool)
    if not f.exists():
        return 0, 0, None
    log = json.loads(f.read_text(encoding="utf-8"))
    restored = skipped = 0
    for src, dest in reversed(log["moves"]):
        src, dest = Path(src), Path(dest)
        if dest.exists() and not src.exists():
            src.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(dest), str(src))
            restored += 1
        else:
            skipped += 1
    for d in sorted(log["created_dirs"], key=len, reverse=True):
        try:
            Path(d).rmdir()  # only succeeds if empty
        except OSError:
            pass
    f.unlink()
    return restored, skipped, log["when"]
