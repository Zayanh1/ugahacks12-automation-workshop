"""
Tests for Byte's Student Toolkit.   Run:  python -m unittest discover tests -v

Generated scripts are actually executed (preview -> apply -> undo) in temp folders,
in every language this computer can run.
"""
from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from datetime import datetime, timedelta
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))

from toolkit import builder  # noqa: E402
from toolkit.files import free_name  # noqa: E402
from tools import class_sorter, deadline_radar, submit_ready  # noqa: E402

FILES = ["Report.PDF", "resume_2027.docx", "IMG_001.jpg", "Lab 3 Writeup (1).DOCX", "notes.txt"]
LANGS = ["python"]
if shutil.which("powershell") or shutil.which("pwsh"):
    LANGS.append("powershell")
if shutil.which("bash"):
    LANGS.append("bash")


def make_folder(root: Path) -> Path:
    folder = root / "inbox"
    folder.mkdir()
    for name in FILES:
        (folder / name).write_text(name, encoding="utf-8")
    return folder


def names(folder: Path) -> set[str]:
    return {p.relative_to(folder).as_posix() for p in folder.rglob("*") if p.is_file()}


class ClassSorterTests(unittest.TestCase):
    CLASSES = {"CSCI-1302": ["csci1302", "1302", "java", "lab"], "MATH-2250": ["math2250", "2250", "calc"]}

    def test_matching(self):
        cases = {
            "CSCI1302_HW4.pdf": ("CSCI-1302", "Homework"),
            "1302 Lecture 7.pptx": ("CSCI-1302", "Lectures"),
            "MATH2250_Quiz2_review.pdf": ("MATH-2250", "Exams"),
            "Calc Lecture 12 notes.pdf": ("MATH-2250", "Lectures"),
            "Node.java": ("CSCI-1302", None),
            "resume_final_FINAL.pdf": (None, None),
            "collaboration.pdf": (None, None),  # "lab" must match whole words only
        }
        for name, (course, sub) in cases.items():
            with self.subTest(name=name):
                self.assertEqual(class_sorter.match_class(name, self.CLASSES), course)
                if course:
                    self.assertEqual(class_sorter.match_subfolder(name), sub)

    def test_plan_apply_undo(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            dl = tmp / "Downloads"
            (dl / "Documents").mkdir(parents=True)
            (dl / "CSCI1302_HW4.pdf").write_text("x")
            (dl / "Documents" / "math 2250 homework 5.pdf").write_text("x")
            (dl / "meme.jpg").write_text("x")
            sem = tmp / "Classes" / "Spring-2027"
            plan = class_sorter.plan_moves(dl, sem, self.CLASSES)
            self.assertEqual(len(plan), 2)
            moves, created = class_sorter.apply_moves(plan)
            self.assertTrue((sem / "CSCI-1302" / "Homework" / "CSCI1302_HW4.pdf").exists())
            self.assertTrue((sem / "MATH-2250" / "Homework" / "math 2250 homework 5.pdf").exists())
            self.assertTrue((dl / "meme.jpg").exists())


class DeadlineRadarTests(unittest.TestCase):
    ICS = (
        "BEGIN:VCALENDAR\r\nBEGIN:VEVENT\r\nSUMMARY:HW4 - Due\\, for real\r\n"
        "DTSTART:20270210T045900Z\r\nLOCATION:CSCI 1302\r\nEND:VEVENT\r\n"
        "BEGIN:VEVENT\r\nSUMMARY:A very long title that the calendar\r\n  wrapped onto two lines\r\n"
        "DTSTART;TZID=America/New_York:20270211T235900\r\nEND:VEVENT\r\n"
        "BEGIN:VEVENT\r\nSUMMARY:All day thing\r\nDTSTART;VALUE=DATE:20270212\r\nEND:VEVENT\r\n"
        "END:VCALENDAR\r\n"
    )

    def test_parse(self):
        events = deadline_radar.parse_ics(self.ICS)
        self.assertEqual(len(events), 3)
        self.assertEqual(events[0]["title"], "HW4 - Due, for real")
        self.assertEqual(events[0]["course"], "CSCI 1302")
        self.assertIn("wrapped onto two lines", events[1]["title"])
        self.assertEqual(events[2]["due"], datetime(2027, 2, 12, 23, 59))

    def test_csv(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "d.csv"
            p.write_text("course,title,due\nX,Thing,2027-02-07 09:00\nY,Other,2027-02-08\n", encoding="utf-8")
            events = deadline_radar.read_csv(p)
            self.assertEqual([e["due"] for e in events], [datetime(2027, 2, 7, 9, 0), datetime(2027, 2, 8, 23, 59)])

    def test_countdown(self):
        self.assertEqual(deadline_radar.countdown(timedelta(hours=5, minutes=3)), "in 5h")
        self.assertEqual(deadline_radar.countdown(timedelta(days=2, hours=4)), "in 2d 4h")


class SubmitReadyTests(unittest.TestCase):
    CFG = {"first_name": "Byte", "last_name": "Dawg", "submit_pattern": "{last}_{first}_{course}_{assignment}"}

    def test_name(self):
        self.assertEqual(submit_ready.build_name(self.CFG["submit_pattern"], self.CFG, "CSCI-1302", "HW 4"),
                         "Dawg_Byte_CSCI1302_HW4")
        self.assertEqual(submit_ready.build_name(self.CFG["submit_pattern"], self.CFG, "", "Lab5"), "Dawg_Byte_Lab5")

    def test_zip_skips_junk(self):
        with tempfile.TemporaryDirectory() as tmp:
            proj = Path(tmp) / "proj"
            for rel in ["src/app.py", "node_modules/a/index.js", ".git/HEAD", ".env", "src/__pycache__/x.pyc", "README.md"]:
                (proj / rel).parent.mkdir(parents=True, exist_ok=True)
                (proj / rel).write_text("x")
            dest = Path(tmp) / "out.zip"
            kept, skipped = submit_ready.zip_folder(proj, dest)
            with zipfile.ZipFile(dest) as z:
                inside = sorted(z.namelist())
            self.assertEqual(inside, ["proj/README.md", "proj/src/app.py"])
            self.assertIn(".env (secrets!)", skipped)


class FilesTests(unittest.TestCase):
    def test_free_name(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "a.txt"
            p.write_text("x")
            self.assertEqual(free_name(p).name, "a (1).txt")


class GeneratedScriptTests(unittest.TestCase):
    """Generate each template, then run preview / apply / undo for real."""

    def run_script(self, script: Path, lang: str, *args: str) -> str:
        cmd = builder.run_command(script, lang, *args)
        if lang == "powershell":  # -Apply / -Undo
            cmd = [a.replace("--apply", "-Apply").replace("--undo", "-Undo") for a in cmd]
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        return r.stdout

    def check(self, spec: dict, expected_after: set[str], undoable: bool = True):
        for lang in LANGS:
            with self.subTest(lang=lang, kind=spec["kind"], style=spec.get("rename_style", spec.get("action"))), \
                    tempfile.TemporaryDirectory() as tmp:
                tmp = Path(tmp)
                folder = make_folder(tmp)
                full = dict(spec, lang=lang, folder=str(folder), trigger="manual", title="test",
                            summary="test", filename="auto" + builder.EXT[lang], show_each=True)
                script = builder.write_script(full, tmp / "scripts")
                before = names(folder)
                self.run_script(script, lang)
                self.assertEqual(names(folder), before, "preview must not change anything")
                self.run_script(script, lang, "--apply")
                self.assertEqual(names(folder), expected_after)
                self.run_script(script, lang, "--apply")  # running twice is safe
                self.assertEqual(names(folder), expected_after)
                if undoable:
                    self.run_script(script, lang, "--undo")
                    self.assertEqual(names(folder), before)

    def test_sort_move(self):
        self.check({"kind": "sort", "rules": [(".pdf", "PDFs"), ("resume", "Career")], "action": "move"},
                   {"PDFs/Report.PDF", "Career/resume_2027.docx", "IMG_001.jpg", "Lab 3 Writeup (1).DOCX", "notes.txt"})

    def test_sort_copy(self):
        self.check({"kind": "sort", "rules": [(".jpg", "Photos")], "action": "copy"},
                   set(FILES) | {"Photos/IMG_001.jpg"}, undoable=False)

    def test_rename_prefix(self):
        self.check({"kind": "rename", "rename_style": "prefix", "rename_args": {"prefix": "CSCI1302_"},
                    "endings": [".pdf", ".docx"]},
                   {"CSCI1302_Report.PDF", "CSCI1302_resume_2027.docx", "IMG_001.jpg",
                    "CSCI1302_Lab 3 Writeup (1).DOCX", "notes.txt"})

    def test_rename_replace(self):
        self.check({"kind": "rename", "rename_style": "replace", "rename_args": {"old": "IMG_", "new": "Trip_"},
                    "endings": []},
                   {"Report.PDF", "resume_2027.docx", "Trip_001.jpg", "Lab 3 Writeup (1).DOCX", "notes.txt"})

    def test_rename_clean(self):
        self.check({"kind": "rename", "rename_style": "clean", "endings": []},
                   {"report.pdf", "resume-2027.docx", "img-001.jpg", "lab-3-writeup.docx", "notes.txt"})

    def test_rename_date(self):
        today = datetime.now().strftime("%Y-%m-%d")
        self.check({"kind": "rename", "rename_style": "date", "endings": [".txt"]},
                   {"Report.PDF", "resume_2027.docx", "IMG_001.jpg", "Lab 3 Writeup (1).DOCX", f"{today}_notes.txt"})

    def test_watch_generates_valid_python(self):
        spec = {"kind": "watch", "lang": "python", "folder": "~/Downloads", "trigger": "watch", "title": "w",
                "summary": "w", "filename": "w.py", "rules": [(".pdf", "PDFs")], "action": "move"}
        code = builder.generate(spec)
        compile(code, "w.py", "exec")
        self.assertIn("WATCH_EVERY = 5", code)

    def test_home_folder_literals(self):
        self.assertEqual(builder.folder_literal("~/Downloads", "powershell"), "(Join-Path $HOME 'Downloads')")
        self.assertEqual(builder.folder_literal("~/Downloads", "bash"), "\"$HOME\"/'Downloads'")
        self.assertEqual(builder.folder_literal("C:\\it's", "powershell"), "'C:\\it''s'")


if __name__ == "__main__":
    unittest.main()
