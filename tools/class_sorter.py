#!/usr/bin/env python3
"""
CLASS SORTER  //  Byte's Student Toolkit  //  CASE 04  //  UGAHacks 12

Finds class files in your Downloads (like "csci1302_hw4.pdf" or "1302 Lecture 7.pptx")
and moves them into  Classes/<Semester>/<COURSE>/<Homework|Lectures|Exams|Notes>.

    python tools/class_sorter.py --practice            preview on the practice folder
    python tools/class_sorter.py --practice --apply    move the practice files
    python tools/class_sorter.py --practice --undo     put them back
    python tools/class_sorter.py --watch --apply       sort new downloads the moment they land
    (leave off --practice to use your real folders from my_config.json)

Your classes and the words that identify them live in my_config.json
(run `python byte.py setup`). Preview by default; never deletes; never overwrites.
"""
from __future__ import annotations

import argparse
import re
import shutil
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from toolkit import config, theme  # noqa: E402
from toolkit.files import free_name, is_skippable, make_dirs, save_undo, undo  # noqa: E402
from toolkit.theme import esc, out, tag  # noqa: E402

# Which subfolder? First rule with a matching word wins.
SUBFOLDER_RULES = [
    ("Exams", ["exam", "quiz", "midterm", "final exam", "study guide", "review"]),
    ("Homework", ["hw", "homework", "assignment", "pset", "problem set", "lab", "project", "essay", "writeup"]),
    ("Lectures", ["lecture", "lec", "slides", "slide", "chapter"]),
    ("Notes", ["notes", "note"]),
]


def words(text: str) -> str:
    """'CSCI1302_HW4.pdf' -> ' csci 1302 hw 4 pdf '  (so we can match whole words)."""
    text = text.lower()
    text = re.sub(r"([a-z])([0-9])", r"\1 \2", text)
    text = re.sub(r"([0-9])([a-z])", r"\1 \2", text)
    return " " + " ".join(re.findall(r"[a-z0-9]+", text)) + " "


def mentions(name_words: str, keyword: str) -> bool:
    return words(keyword) in name_words


def match_class(filename: str, classes: dict) -> str | None:
    """The class whose keywords show up most in the file name (None if no class matches)."""
    name_words = words(filename)
    best, best_hits = None, 0
    for course, keywords in classes.items():
        hits = sum(mentions(name_words, k) for k in keywords + [course])
        if hits > best_hits:
            best, best_hits = course, hits
    return best


def match_subfolder(filename: str) -> str | None:
    name_words = words(filename)
    for folder, keywords in SUBFOLDER_RULES:
        if any(mentions(name_words, k) for k in keywords):
            return folder
    return None


def find_files(source: Path, skip_inside: Path) -> list[Path]:
    """Loose files in source, plus one level of subfolders (e.g. Downloads/Documents)."""
    found = []
    for item in sorted(source.iterdir()):
        if item.is_file() and not is_skippable(item):
            found.append(item)
        elif item.is_dir() and not item.name.startswith(".") and item.resolve() != skip_inside.resolve():
            found += [f for f in sorted(item.iterdir()) if f.is_file() and not is_skippable(f)]
    return found


def plan_moves(source: Path, semester_dir: Path, classes: dict) -> list[tuple[Path, Path, str, str]]:
    """STEP 2 + 3: INSPECT the folder and DECIDE where each class file goes."""
    plan, taken = [], set()
    for f in find_files(source, semester_dir.parent):
        course = match_class(f.name, classes)
        if not course:
            continue  # not a class file: leave it alone
        sub = match_subfolder(f.name) or ""
        dest = free_name(semester_dir / course / sub / f.name, taken)
        taken.add(dest)
        plan.append((f, dest, course, sub or "(class folder)"))
    return plan


def apply_moves(plan) -> tuple[list, list]:
    """STEP 4: ACT. Returns (moves, created_dirs) for the undo log."""
    moves, created = [], []
    for src, dest, *_ in plan:
        make_dirs(dest.parent, created)
        dest = free_name(dest)
        shutil.move(str(src), str(dest))
        moves.append((src, dest))
    return moves, created


def show(plan, applied: bool) -> None:
    label = tag("ok", "MOVED") if applied else tag("plan", "PLAN")
    theme.table(
        ["", "File", "Class", "Folder"],
        [[label, esc(src.name), course, sub] for src, _, course, sub in plan],
    )


def run_once(cfg, apply: bool, undo_name: str) -> int:
    source, semester_dir = cfg["downloads"], config.semester_dir(cfg)
    plan = plan_moves(source, semester_dir, cfg["classes"])
    if not plan:
        out("No class files found. (Tip: add more keywords for your classes in my_config.json)")
        return 0
    if apply:
        moves, created = apply_moves(plan)
        save_undo(undo_name, moves, created)
    show(plan, apply)
    # STEP 5: VERIFY
    per_class = {}
    for _, _, course, _ in plan:
        per_class[course] = per_class.get(course, 0) + 1
    summary = ", ".join(f"{c}: {n}" for c, n in per_class.items())
    if apply:
        theme.case_closed(f"Moved {len(plan)} class files into {esc(semester_dir)}  ({summary})")
    else:
        out(f"\nFound {len(plan)} class files  ({summary})")
        theme.preview_notice()
    return len(plan)


def watch(cfg, apply: bool, undo_name: str, every: float = 2.0) -> None:
    """TRIGGER = a new file landed. Checks every few seconds until Ctrl+C."""
    out(f"{tag('info', 'STAKEOUT')} Watching {esc(cfg['downloads'])} (Ctrl+C to stop)"
        + ("" if apply else "  [preview: add --apply to really move files]"))
    seen: set = set()
    all_moves, all_created = [], []
    try:
        while True:
            plan = plan_moves(cfg["downloads"], config.semester_dir(cfg), cfg["classes"])
            # only touch files that finished downloading (unchanged for 2+ seconds)
            fresh = [p for p in plan if p[0] not in seen and time.time() - p[0].stat().st_mtime > 2]
            for item in fresh:
                src, dest, course, sub = item
                if apply:
                    moves, created = apply_moves([item])
                    all_moves += moves
                    all_created += created
                    save_undo(undo_name, all_moves, all_created)
                    out(f"{tag('ok', 'MOVED')} {esc(src.name)} -> {course}/{sub}")
                else:
                    seen.add(src)
                    out(f"{tag('plan', 'WOULD MOVE')} {esc(src.name)} -> {course}/{sub}")
            time.sleep(every)
    except KeyboardInterrupt:
        out(f"\nStakeout over. Moved {len(all_moves)} files.")


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(description="Move class files into your class folders.")
    ap.add_argument("--apply", action="store_true", help="actually move files (default is preview)")
    ap.add_argument("--undo", action="store_true", help="put back everything from the last run")
    ap.add_argument("--watch", action="store_true", help="keep watching for new downloads")
    ap.add_argument("--practice", action="store_true", help="use the practice folder")
    args = ap.parse_args(argv)

    cfg = config.load(practice=args.practice)
    undo_name = "class_sorter_practice" if args.practice else "class_sorter"
    theme.case_header(4, "Class Sorter", f"{cfg['downloads']}  ->  {config.semester_dir(cfg)}")

    # STEP 1: TRIGGER - you ran it, --watch, or a schedule from byte.py
    if args.undo:
        restored, skipped, when = undo(undo_name)
        if when is None:
            out("Nothing to undo.")
        else:
            out(f"{tag('ok', 'UNDONE')} Put {restored} files back (from the run at {when}).")
        return
    if not cfg["downloads"].is_dir():
        out(f"{tag('bad', 'MISSING')} Can't find {esc(cfg['downloads'])}. Try: python byte.py reset")
        sys.exit(1)
    if args.watch:
        watch(cfg, args.apply, undo_name)
    else:
        run_once(cfg, args.apply, undo_name)


if __name__ == "__main__":
    main()
