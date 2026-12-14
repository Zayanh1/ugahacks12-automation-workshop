"""
my_config.json: tell Byte about you once, and every tool uses it.

Run `python byte.py setup` to create it. The file is git-ignored because it can
hold your private eLC calendar link.
"""
from __future__ import annotations

import copy
import json
from datetime import date
from pathlib import Path

from toolkit import PRACTICE_DIR, REPO_ROOT

CONFIG_FILE = REPO_ROOT / "my_config.json"


def current_semester(today: date | None = None) -> str:
    today = today or date.today()
    season = "Spring" if today.month <= 5 else "Summer" if today.month <= 7 else "Fall"
    return f"{season}-{today.year}"


DEFAULTS = {
    "first_name": "Byte",
    "last_name": "Dawg",
    "semester": current_semester(),
    "classes_root": "~/Classes",
    "downloads": "~/Downloads",
    # course code -> words that show up in that class's file names
    "classes": {
        "CSCI-1302": ["csci1302", "1302", "java", "lab"],
        "MATH-2250": ["math2250", "2250", "calc", "calculus"],
        "ENGL-1102": ["engl1102", "1102", "essay"],
    },
    "study_links": [
        "https://uga.view.usg.edu",
        "https://outlook.office.com/mail/",
        "https://ugahacks.com",
    ],
    # eLC calendar subscription links (private! keep them only in this file)
    "calendar_feeds": [],
    # optional CSV with columns: course,title,due   (due like 2027-02-07 23:59)
    "deadlines_csv": "",
    "submit_pattern": "{last}_{first}_{course}_{assignment}",
    "backup_to": "",  # blank = auto-detect OneDrive / iCloud Drive / Google Drive
    "keep_backups": 5,
}

PATH_KEYS = ("classes_root", "downloads", "deadlines_csv", "backup_to")


def exists() -> bool:
    return CONFIG_FILE.exists()


def load_raw() -> dict:
    cfg = copy.deepcopy(DEFAULTS)
    if CONFIG_FILE.exists():
        cfg.update(json.loads(CONFIG_FILE.read_text(encoding="utf-8")))
    return cfg


def load(practice: bool = False) -> dict:
    """Settings with paths expanded. practice=True points everything at practice/."""
    cfg = load_raw()
    if practice:
        cfg.update(
            downloads=str(PRACTICE_DIR / "Downloads"),
            classes_root=str(PRACTICE_DIR / "Classes"),
            backup_to=str(PRACTICE_DIR / "CloudDrive"),
            calendar_feeds=[str(PRACTICE_DIR / "elc_calendar.ics")],
            deadlines_csv=str(PRACTICE_DIR / "deadlines.csv"),
            classes=copy.deepcopy(DEFAULTS["classes"]),  # practice files use the sample classes
        )
    for key in PATH_KEYS:
        cfg[key] = Path(cfg[key]).expanduser() if cfg[key] else None
    return cfg


def semester_dir(cfg: dict) -> Path:
    return cfg["classes_root"] / cfg["semester"]


def save(cfg: dict) -> Path:
    clean = {k: (str(v) if isinstance(v, Path) else v) for k, v in cfg.items()}
    CONFIG_FILE.write_text(json.dumps(clean, indent=2) + "\n", encoding="utf-8")
    return CONFIG_FILE
