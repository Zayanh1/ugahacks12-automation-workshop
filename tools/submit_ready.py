#!/usr/bin/env python3
"""
SUBMIT READY  //  Byte's Student Toolkit  //  CASE 06  //  UGAHacks 12

Get homework ready to turn in:
  * renames a copy to your professor's format:   hw4.pdf -> Dawg_Byte_CSCI1302_HW4.pdf
  * zips a project folder WITHOUT the junk (.git, node_modules, __pycache__, .env ...)
  * warns you if the file is over the upload limit

    python tools/submit_ready.py hw4.pdf --course CSCI-1302 --as HW4
    python tools/submit_ready.py ./my_project --course CSCI-1302 --as Project1
    python tools/submit_ready.py ./my_hack --as Devpost --max-mb 35
    python tools/submit_ready.py --practice                     try it on practice files

Your originals are never changed: copies go into a "Ready to Submit" folder next to them.
The name pattern lives in my_config.json ("submit_pattern").
"""
from __future__ import annotations

import argparse
import re
import shutil
import sys
import zipfile
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from toolkit import PRACTICE_DIR, config, theme  # noqa: E402
from toolkit.files import free_name, human_size  # noqa: E402
from toolkit.theme import esc, out, tag  # noqa: E402

# Things that should never end up in a submission zip
JUNK_DIRS = {".git", "node_modules", "__pycache__", ".venv", "venv", "env", ".idea", ".vscode",
             ".next", ".pytest_cache", ".mypy_cache", ".gradle", ".DS_Store"}
JUNK_FILES = {".ds_store", "thumbs.db", "desktop.ini"}
JUNK_SUFFIXES = {".pyc", ".class", ".o"}
SECRET_FILES = re.compile(r"^\.env(\..*)?$", re.IGNORECASE)


def clean_piece(text: str, keep_dash: bool = False) -> str:
    allowed = r"[^A-Za-z0-9\-]" if keep_dash else r"[^A-Za-z0-9]"
    return re.sub(allowed, "", text.replace(" ", ""))


def build_name(pattern: str, cfg: dict, course: str, assignment: str) -> str:
    """'{last}_{first}_{course}_{assignment}' -> 'Dawg_Byte_CSCI1302_HW4'."""
    name = pattern.format(
        last=clean_piece(cfg["last_name"]),
        first=clean_piece(cfg["first_name"]),
        course=clean_piece(course),
        assignment=clean_piece(assignment, keep_dash=True),
        date=date.today().isoformat(),
    )
    return re.sub(r"_+", "_", name).strip("_") or "submission"


def is_junk(rel: Path) -> str | None:
    """Why a file should stay out of the zip (None = keep it)."""
    for part in rel.parts[:-1]:
        if part in JUNK_DIRS:
            return part + "/"
    name = rel.name
    if SECRET_FILES.match(name):
        return ".env (secrets!)"
    if name.lower() in JUNK_FILES:
        return name
    if rel.suffix.lower() in JUNK_SUFFIXES:
        return "*" + rel.suffix.lower()
    return None


def zip_folder(folder: Path, dest: Path) -> tuple[int, dict]:
    kept, skipped = 0, {}
    with zipfile.ZipFile(dest, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(folder.rglob("*")):
            if not f.is_file():
                continue
            rel = f.relative_to(folder)
            reason = is_junk(rel)
            if reason:
                skipped[reason] = skipped.get(reason, 0) + 1
                continue
            z.write(f, Path(folder.name) / rel)
            kept += 1
    return kept, skipped


def size_check(path: Path, max_mb: float) -> str:
    size = path.stat().st_size
    if size > max_mb * 1024 * 1024:
        return f"{tag('bad', 'TOO BIG')} {human_size(size)} is over the {max_mb:g} MB limit"
    return f"{tag('ok', 'SIZE OK')} {human_size(size)} (limit {max_mb:g} MB)"


def prepare(target: Path, cfg: dict, course: str, assignment: str, max_mb: float, out_dir: Path | None) -> Path:
    # STEP 2: INSPECT the file or folder
    target = target.expanduser().resolve()
    if not target.exists():
        raise FileNotFoundError(target)
    out_dir = out_dir or target.parent / "Ready to Submit"
    out_dir.mkdir(parents=True, exist_ok=True)
    # STEP 3: DECIDE the new name
    base = build_name(cfg["submit_pattern"], cfg, course, assignment or target.stem)

    # STEP 4: ACT - copy or zip (originals are never touched)
    if target.is_dir():
        dest = free_name(out_dir / f"{base}.zip")
        kept, skipped = zip_folder(target, dest)
        out(f"{tag('ok', 'ZIPPED')} {esc(target.name)}/  ->  [bold]{esc(dest.name)}[/]   ({kept} files)")
        for reason, n in sorted(skipped.items(), key=lambda kv: -kv[1]):
            out(f"         left out {n:>5} x {esc(reason)}")
        if any("secrets" in r for r in skipped):
            out(f"{tag('warn', 'NICE')} Your .env file (API keys!) stayed out of the zip.")
    else:
        dest = free_name(out_dir / f"{base}{target.suffix.lower()}")
        shutil.copy2(target, dest)
        out(f"{tag('ok', 'RENAMED')} {esc(target.name)}  ->  [bold]{esc(dest.name)}[/]")
    # STEP 5: VERIFY the upload limit
    out("         " + size_check(dest, max_mb))
    return dest


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(description="Rename and zip homework for submission.")
    ap.add_argument("paths", nargs="*", help="files or folders to get ready")
    ap.add_argument("--course", default="", help="e.g. CSCI-1302")
    ap.add_argument("--as", dest="assignment", default="", help="assignment name, e.g. HW4")
    ap.add_argument("--max-mb", type=float, default=25, help="upload limit in MB (default 25)")
    ap.add_argument("--out", type=Path, help="where to put the ready files")
    ap.add_argument("--practice", action="store_true", help="try it on the practice files")
    args = ap.parse_args(argv)

    cfg = config.load()
    theme.case_header(6, "Submit Ready", f"Pattern: {cfg['submit_pattern']}")
    # STEP 1: TRIGGER - you ran it right before turning something in
    if args.practice:
        jobs = [(PRACTICE_DIR / "Downloads" / "CSCI1302_HW4.pdf", "CSCI-1302", "HW4"),
                (PRACTICE_DIR / "my_project", "UGAHacks", "Devpost")]
        args.out = args.out or PRACTICE_DIR / "Ready to Submit"
        if not jobs[1][0].exists():
            out("Practice files missing. Run: python byte.py reset")
            sys.exit(1)
    elif not args.paths:
        ap.print_help()
        return
    else:
        jobs = [(Path(p), args.course, args.assignment) for p in args.paths]

    ready = []
    for target, course, assignment in jobs:
        try:
            ready.append(prepare(target, cfg, course, assignment, args.max_mb, args.out))
        except FileNotFoundError:
            out(f"{tag('bad', 'MISSING')} Can't find {esc(target)}")
        out()
    if ready:
        theme.case_closed(f"{len(ready)} ready in {esc(ready[0].parent)}")


if __name__ == "__main__":
    main()
