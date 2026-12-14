"""
The practice folder: fake student files to safely try every tool on.

    python byte.py reset        rebuild practice/ from practice_seed/
    python -m toolkit.practice --write-seed   (maintainers) regenerate practice_seed/
"""
from __future__ import annotations

import shutil
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

from toolkit import PRACTICE_DIR, SEED_DIR

# A realistic, messy student Downloads folder.
SEED_DOWNLOADS = [
    "syllabus.pdf", "syllabus (1).pdf", "syllabus (2).pdf",
    "CSCI1302_HW4.pdf", "csci1302_hw3_solutions.pdf", "1302 Lecture 7.pptx",
    "CSCI 1302 Lab3 writeup.docx", "Lab3.java", "Node.java",
    "MATH2250_Quiz2_review.pdf", "math 2250 homework 5.pdf", "Calc Lecture 12 notes.pdf",
    "ENGL1102_essay_draft.docx", "ENGL 1102 Midterm study guide.docx",
    "Screenshot 2027-01-14 at 10.22.31 PM.png", "Screenshot 2027-01-20 091512.png",
    "IMG_4821.HEIC", "IMG_4822.JPG", "meme.jpg", "download.png", "Byte_sticker.png",
    "resume_final_FINAL.pdf", "Resume v3.docx", "Untitled document.docx",
    "ZoomInstaller.exe", "GoogleChrome.dmg", "python-3.13.1-amd64.exe",
    "budget.xlsx", "roommate_chores.xlsx", "data.csv",
    "project.zip", "hackathon-starter-main.zip",
    "lofi_study_mix.mp3", "voice memo.m4a",
    "campus_map.pdf", "parking_permit_receipt.pdf",
    "notes.txt", "todo.md", "main.py", "index.html",
]


def write_seed() -> None:
    """Regenerate practice_seed/Downloads (committed to the repo)."""
    downloads = SEED_DIR / "Downloads"
    if downloads.exists():
        shutil.rmtree(downloads)
    downloads.mkdir(parents=True)
    for name in SEED_DOWNLOADS:
        (downloads / name).write_text(f"Practice file for Byte's Student Toolkit: {name}\n", encoding="utf-8")
    old = downloads / "old stuff"
    old.mkdir()
    (old / "keep me where I am.txt").write_text("Folders are left alone.\n", encoding="utf-8")


def _write_project(root: Path) -> None:
    """A hackathon project with the junk professors and Devpost don't want."""
    files = {
        "README.md": "# Study Buddy\nA UGAHacks 12 project.\n",
        "src/app.py": "print('hello from study buddy')\n",
        "src/utils.py": "def add(a, b):\n    return a + b\n",
        "src/__pycache__/app.cpython-313.pyc": "compiled junk",
        "web/index.html": "<h1>Study Buddy</h1>\n",
        ".env": "API_KEY=practice-not-a-real-secret\n",
        ".DS_Store": "mac junk",
        ".git/HEAD": "ref: refs/heads/main\n",
        ".git/config": "[core]\n",
    }
    for i in range(40):
        files[f"node_modules/some-package-{i}/index.js"] = "module.exports = {};\n" * 50
    for rel, text in files.items():
        p = root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")


PRACTICE_DEADLINES = [
    # hours from now, title, course
    (5, "HW4 - Due", "CSCI 1302"),
    (29, "Quiz 3 - Due", "MATH 2250"),
    (52, "Essay 2 Draft - Due", "ENGL 1102"),
    (98, "Lab 5 - Due", "CSCI 1302"),
    (146, "Midterm Exam", "MATH 2250"),
    (260, "Final Project Proposal - Due", "CSCI 1302"),  # outside the 7-day window
]


def write_practice_calendar(path: Path, now: datetime | None = None) -> None:
    """An eLC-style .ics file with deadlines relative to *now*, so it never goes stale."""
    now = (now or datetime.now(timezone.utc)).astimezone(timezone.utc)
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Byte Student Toolkit//Practice eLC//EN"]
    for i, (hours, title, course) in enumerate(PRACTICE_DEADLINES):
        due = (now + timedelta(hours=hours)).replace(minute=59, second=0, microsecond=0)
        stamp = due.strftime("%Y%m%dT%H%M%SZ")
        lines += [
            "BEGIN:VEVENT",
            f"UID:practice-{i}@byte",
            f"DTSTART:{stamp}",
            f"DTEND:{stamp}",
            f"SUMMARY:{title}",
            f"LOCATION:{course}",
            "END:VEVENT",
        ]
    lines.append("END:VCALENDAR")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\r\n".join(lines) + "\r\n", encoding="utf-8")


def reset() -> Path:
    """Rebuild practice/ from scratch. Only ever touches the practice/ folder."""
    if PRACTICE_DIR.exists():
        shutil.rmtree(PRACTICE_DIR)
    shutil.copytree(SEED_DIR, PRACTICE_DIR)
    downloads = PRACTICE_DIR / "Downloads"
    (downloads / ".DS_Store").write_text("hidden junk Byte should ignore", encoding="utf-8")
    (downloads / "big_video.mp4.crdownload").write_text("still downloading", encoding="utf-8")
    _write_project(PRACTICE_DIR / "my_project")
    (PRACTICE_DIR / "CloudDrive").mkdir()
    write_practice_calendar(PRACTICE_DIR / "elc_calendar.ics")
    (PRACTICE_DIR / "deadlines.csv").write_text(
        "course,title,due\n"
        f"UGAHacks,Submit project on Devpost,{(datetime.now() + timedelta(days=2)).strftime('%Y-%m-%d')} 09:00\n"
        f"Career,Internship application (Google),{(datetime.now() + timedelta(days=4)).strftime('%Y-%m-%d')} 23:59\n",
        encoding="utf-8",
    )
    return PRACTICE_DIR


if __name__ == "__main__":
    if "--write-seed" in sys.argv:
        write_seed()
        print(f"Wrote {SEED_DIR / 'Downloads'}")
    else:
        print(f"Practice folder ready: {reset()}")
