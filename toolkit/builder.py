"""
CASE BUILDER: answer a few questions, get a real automation script you own.

The script it writes is plain Python, PowerShell or Bash with the 5 loop steps
labeled, preview-by-default, --apply to act, and an undo log. It doesn't need
this toolkit to run.
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
from datetime import date
from pathlib import Path

from toolkit import PRACTICE_DIR, REPO_ROOT, theme
from toolkit.theme import ask, choose, confirm, esc, out, tag

TEMPLATES = Path(__file__).parent / "templates"
OUTPUT_DIR = REPO_ROOT / "my_automations"
EXT = {"python": ".py", "powershell": ".ps1", "bash": ".sh"}

TRIGGER_NOTES = {
    "manual": "You run it yourself, whenever you need it.",
    "schedule": "Runs on a schedule. Windows: Task Scheduler (schtasks). Mac/Linux: cron or launchd. "
                "See Side Quest 6 in CHALLENGES.md.",
    "watch": "Keeps watching FOLDER and acts the moment a matching file shows up.",
}


# ---------------------------------------------------------------- cleaning input
def safe_pattern(text: str) -> str:
    """Rule patterns: letters, numbers, spaces, dots, dashes, underscores only."""
    return re.sub(r"[^a-z0-9 ._\-]", "", text.lower()).strip()


def safe_folder(text: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9 _\-+&()]", "", text).strip(" .")
    return cleaned or "Sorted"


def safe_text(text: str) -> str:
    """Prefix / replace text that ends up inside file names."""
    return re.sub(r'[\\/:*?"<>|$`\']', "", text)


def script_name(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_") or "my_automation"


# ---------------------------------------------------------------- literals per language
def ps_str(s: str) -> str:
    return "'" + s.replace("'", "''") + "'"


def sh_str(s: str) -> str:
    return "'" + s.replace("'", "'\\''") + "'"


def folder_literal(folder: str, lang: str) -> str:
    home = folder.startswith("~/") or folder.startswith("~\\") or folder == "~"
    rest = folder[2:] if home else folder
    if lang == "python":
        return json.dumps(folder)
    if lang == "powershell":
        return f"(Join-Path $HOME {ps_str(rest)})" if home and rest else ("$HOME" if home else ps_str(folder))
    return f'"$HOME"/{sh_str(rest)}' if home and rest else ('"$HOME"' if home else sh_str(folder))


def render_rules(rules: list[tuple[str, str]], lang: str) -> str:
    lines = []
    for pattern, folder in rules:
        if lang == "python":
            lines.append(f"    {json.dumps(pattern)}: {json.dumps(folder)},")
        elif lang == "powershell":
            lines.append(f"    {ps_str(pattern)} = {ps_str(folder)}")
        else:
            glob = f'*"{pattern}")' if pattern.startswith(".") else f'*"{pattern}"*)'
            lines.append(f"    {glob} echo {sh_str(folder)} ;;")
    return "\n".join(lines)


RENAME = {
    "prefix": {
        "python": ('PREFIX = {prefix}   # added to the front of every name',
                   "    if file.name.startswith(PREFIX):\n        return None  # already renamed: skip it\n"
                   "    return PREFIX + file.name"),
        "powershell": ("$Prefix = {prefix}   # added to the front of every name",
                       "    if ($f.Name.StartsWith($Prefix)) { return $null }  # already renamed\n"
                       "    return $Prefix + $f.Name"),
        "bash": ("PREFIX={prefix}   # added to the front of every name",
                 '  case "$name" in "$PREFIX"*) return ;; esac   # already renamed\n'
                 '  printf \'%s\' "$PREFIX$name"'),
    },
    "replace": {
        "python": ("OLD = {old}   # find this...\nNEW = {new}   # ...and swap in this",
                   "    if OLD not in file.name:\n        return None\n    return file.name.replace(OLD, NEW)"),
        "powershell": ("$Old = {old}   # find this...\n$New = {new}   # ...and swap in this",
                       "    if (-not $f.Name.Contains($Old)) { return $null }\n    return $f.Name.Replace($Old, $New)"),
        "bash": ("OLD={old}   # find this...\nNEW={new}   # ...and swap in this",
                 '  case "$name" in *"$OLD"*) ;; *) return ;; esac\n  printf \'%s\' "${{name//"$OLD"/"$NEW"}}"'),
    },
    "clean": {
        "python": ("# Clean names: 'Lab 3 Writeup (1).DOCX' -> 'lab-3-writeup.docx'",
                   '    stem = re.sub(r" \\(\\d+\\)$", "", file.stem)          # drop " (1)" copy markers\n'
                   '    stem = re.sub(r"[^a-z0-9]+", "-", stem.lower()).strip("-")\n'
                   "    return stem + file.suffix.lower()"),
        "powershell": ("# Clean names: 'Lab 3 Writeup (1).DOCX' -> 'lab-3-writeup.docx'",
                       "    $stem = $f.BaseName -replace ' \\(\\d+\\)$', ''   # drop \" (1)\" copy markers\n"
                       "    $stem = ($stem.ToLower() -replace '[^a-z0-9]+', '-').Trim('-')\n"
                       "    return $stem + $f.Extension.ToLower()"),
        "bash": ("# Clean names: 'Lab 3 Writeup (1).DOCX' -> 'lab-3-writeup.docx'",
                 '  case "$name" in *.*) base="${{name%.*}}"; ext=".$(printf \'%s\' "${{name##*.}}" | tr \'[:upper:]\' \'[:lower:]\')" ;; *) base="$name"; ext="" ;; esac\n'
                 "  base=\"$(printf '%s' \"$base\" | sed -E 's/ \\([0-9]+\\)$//' | tr '[:upper:]' '[:lower:]' | sed -E 's/[^a-z0-9]+/-/g; s/^-+//; s/-+$//')\"\n"
                 '  printf \'%s\' "$base$ext"'),
    },
    "date": {
        "python": ("# Put the file's date in front: 'notes.pdf' -> '2027-02-06_notes.pdf'",
                   '    if re.match(r"\\d{{4}}-\\d{{2}}-\\d{{2}}_", file.name):\n        return None  # already dated\n'
                   '    day = datetime.fromtimestamp(file.stat().st_mtime).strftime("%Y-%m-%d")\n'
                   '    return f"{{day}}_{{file.name}}"'),
        "powershell": ("# Put the file's date in front: 'notes.pdf' -> '2027-02-06_notes.pdf'",
                       "    if ($f.Name -match '^\\d{{4}}-\\d{{2}}-\\d{{2}}_') {{ return $null }}  # already dated\n"
                       "    return $f.LastWriteTime.ToString('yyyy-MM-dd') + '_' + $f.Name"),
        "bash": ("# Put the file's date in front: 'notes.pdf' -> '2027-02-06_notes.pdf'",
                 '  case "$name" in [0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]_*) return ;; esac   # already dated\n'
                 '  printf \'%s_%s\' "$(date -r "$path" +%Y-%m-%d)" "$name"'),
    },
}
RENAME_LABELS = {
    "prefix": "Add something to the front  (hw4.pdf -> CSCI1302_hw4.pdf)",
    "replace": "Swap some text  (IMG_ -> Trip_)",
    "clean": "Clean up messy names  (Lab 3 Writeup (1).DOCX -> lab-3-writeup.docx)",
    "date": "Put the date in front  (notes.pdf -> 2027-02-06_notes.pdf)",
}


def _quote(value: str, lang: str) -> str:
    return json.dumps(value) if lang == "python" else ps_str(value) if lang == "powershell" else sh_str(value)


def generate(spec: dict) -> str:
    """Turn the answers into source code. Pure function (easy to test)."""
    lang, kind = spec["lang"], spec["kind"]
    tmpl_kind = "sort" if kind == "watch" else kind
    text = (TEMPLATES / f"{tmpl_kind}{EXT[lang]}.tmpl").read_text(encoding="utf-8")
    show = spec.get("show_each", True)
    values = {
        "TITLE": spec["title"].upper(),
        "DATE": date.today().isoformat(),
        "SUMMARY": spec["summary"],
        "FILENAME": spec["filename"],
        "TRIGGER_NOTE": TRIGGER_NOTES[spec["trigger"]],
        "FOLDER": folder_literal(spec["folder"], lang),
        "SHOW_EACH": {"python": str(show), "powershell": "$" + str(show).lower(), "bash": "1" if show else "0"}[lang],
        "WATCH_EVERY": "5" if kind == "watch" else "0",
    }
    if tmpl_kind == "sort":
        values["RULES"] = render_rules(spec["rules"], lang)
        values["ACTION"] = spec.get("action", "move")
    else:
        style = spec["rename_style"]
        settings, body = RENAME[style][lang]
        args = {k: _quote(v, lang) for k, v in spec.get("rename_args", {}).items()}
        values["SETTINGS"] = settings.format(**args)
        values["NEW_NAME_BODY"] = body.replace("{{", "{").replace("}}", "}")  # bodies use {{ }} for literal braces
        endings = spec.get("endings", [])
        values["ENDINGS"] = {
            "python": json.dumps(endings),
            "powershell": ", ".join(ps_str(e) for e in endings),
            "bash": " ".join(endings),
        }[lang]
    for key, value in values.items():
        text = text.replace(f"<<{key}>>", value)
    return text


def write_script(spec: dict, out_dir: Path = OUTPUT_DIR) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / spec["filename"]
    # Windows PowerShell 5.1 needs a BOM to read non-English characters correctly
    encoding = "utf-8-sig" if spec["lang"] == "powershell" else "utf-8"
    path.write_text(generate(spec), encoding=encoding, newline="\n" if spec["lang"] == "bash" else None)
    return path


def run_command(path: Path, lang: str, *args: str) -> list[str] | None:
    if lang == "python":
        return [sys.executable, str(path), *args]
    if lang == "powershell":
        exe = shutil.which("powershell") or shutil.which("pwsh")
        return [exe, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(path), *args] if exe else None
    exe = shutil.which("bash")
    return [exe, str(path), *args] if exe else None


# ---------------------------------------------------------------- the interview
def parse_rule(text: str) -> tuple[str, str] | None:
    parts = re.split(r"\s*(?:->|=>|=)\s*", text.strip(), maxsplit=1)
    if len(parts) != 2:
        return None
    pattern, folder = safe_pattern(parts[0]), safe_folder(parts[1])
    return (pattern, folder) if pattern else None


def ai_prompt_flow() -> None:
    out()
    out("Some jobs need more than a template. Byte will write a prompt you can paste into any AI chatbot.")
    task = ask("Describe the chore in one sentence")
    lang = choose("Which language?", ["Python", "PowerShell", "Bash"])
    folder = ask("Which folder should it be allowed to touch?", "~/Downloads")
    prompt = (
        f"Write a {lang} script that automates this: {task}\n\n"
        "Requirements:\n"
        "- Organize it in 5 clearly labeled sections: STEP 1 TRIGGER, STEP 2 INSPECT, STEP 3 DECIDE, "
        "STEP 4 ACT, STEP 5 VERIFY.\n"
        "- By default it only PREVIEWS (prints what it would do). It only changes files when run with --apply.\n"
        "- It must never delete files, and never overwrite a file (add ' (1)' to the name instead).\n"
        f"- It may only touch files inside: {folder}\n"
        "- Log every change to an undo file and support --undo.\n"
        "- Put the settings I might change (folders, rules) at the top.\n"
        "- Explain each line with a short comment for a beginner.\n"
    )
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    path = OUTPUT_DIR / "my_prompt.txt"
    path.write_text(prompt, encoding="utf-8")
    out()
    out(f"[dim]{esc(prompt)}[/]")
    theme.case_closed(f"Saved to {esc(path)}. Paste it into an AI chatbot.")
    out("[bold]Before you run what it gives you:[/] find the 5 steps, check it only touches your folder,")
    out("and run the preview first. The AI writes it; you're the one who has to check it.")


def run_builder() -> None:
    theme.case_header(9, "Case Builder", "Answer a few questions. Byte writes the script. Then you make it yours.")
    kinds = {
        "Sort files into folders (by type, or by words in the name)": "sort",
        "Rename a bunch of files": "rename",
        "Watch a folder and sort new files the moment they appear": "watch",
        "Something else (Byte writes you an AI prompt)": "other",
    }
    kind = kinds[choose("What chore do you do over and over?", list(kinds))]
    if kind == "other":
        ai_prompt_flow()
        return

    if kind == "watch":
        lang = "python"
        out("[dim]Watchers are written in Python.[/]")
    else:
        lang = {"Python (works everywhere)": "python", "PowerShell (Windows)": "powershell",
                "Bash (Mac / Linux)": "bash"}[choose("Which language?", ["Python (works everywhere)",
                                                                       "PowerShell (Windows)", "Bash (Mac / Linux)"])]

    # STEP 1
    if kind == "watch":
        trigger = "watch"
    else:
        trigger = "schedule" if choose("STEP 1: TRIGGER - when should it run?",
                                       ["When I run it", "On a schedule"]) == "On a schedule" else "manual"
    # STEP 2
    practice_downloads = str(PRACTICE_DIR / "Downloads")
    out("[dim]Tip: test on the practice folder first. Change the folder in the script later.[/]")
    folder = ask("STEP 2: INSPECT - which folder?", practice_downloads).strip().strip('"').strip("'")

    spec = {"kind": kind, "lang": lang, "trigger": trigger, "folder": folder}

    # STEP 3 + 4
    if kind in ("sort", "watch"):
        out()
        out("STEP 3: DECIDE - add rules like [bold].pdf -> PDFs[/] (by type) or [bold]resume -> Career[/] (by word).")
        out("[dim]Press Enter on an empty line when you're done.[/]")
        rules: list[tuple[str, str]] = []
        examples = [".pdf -> PDFs", "resume -> Career"]
        while True:
            default = examples[len(rules)] if len(rules) < len(examples) else ""
            text = ask(f"Rule {len(rules) + 1}", default)
            if not text:
                if rules:
                    break
                out("Add at least one rule.")
                continue
            rule = parse_rule(text)
            if rule:
                rules.append(rule)
                out(f"  {tag('ok', 'RULE')} {esc(rule[0])} -> {esc(rule[1])}/")
            else:
                out("  Write it like:  .pdf -> PDFs")
        spec["rules"] = rules
        spec["action"] = "copy" if choose("STEP 4: ACT - move the files, or copy them?",
                                          ["Move", "Copy (originals stay put)"]).startswith("Copy") else "move"
        what = "sorts" if spec["action"] == "move" else "copies"
        rule_text = ", ".join(f"{p} -> {f}" for p, f in rules)
        spec["summary"] = f"{'Watches and ' if kind == 'watch' else ''}{what} files in {folder} into folders ({rule_text})."
    else:
        style = {v: k for k, v in RENAME_LABELS.items()}[choose("STEP 3: DECIDE - how should names change?",
                                                                 list(RENAME_LABELS.values()))]
        spec["rename_style"] = style
        if style == "prefix":
            spec["rename_args"] = {"prefix": safe_text(ask("What goes in front?", "CSCI1302_"))}
        elif style == "replace":
            spec["rename_args"] = {"old": safe_text(ask("Find this text", "IMG_")),
                                   "new": safe_text(ask("Replace it with", "Trip_"))}
        endings = ask("Only files ending in (e.g. .jpg .png), or blank for all", "")
        spec["endings"] = [e if e.startswith(".") else "." + e
                           for e in (safe_pattern(x) for x in endings.replace(",", " ").split()) if e]
        spec["summary"] = f"Renames files in {folder}: {RENAME_LABELS[style].split('  (')[0].lower()}."

    # STEP 5
    spec["show_each"] = choose("STEP 5: VERIFY - what should it report?",
                               ["Every file, then a summary", "Just the summary"]).startswith("Every")

    name = script_name(ask("Name your script", "my_automation"))
    spec["filename"] = name + EXT[lang]
    spec["title"] = name.replace("_", " ")
    path = write_script(spec)
    lines = path.read_text(encoding="utf-8").count("\n")
    theme.case_closed(f"Wrote {esc(path.relative_to(REPO_ROOT))} ({lines} lines, every step labeled).")

    cmd = run_command(path, lang)
    if cmd and confirm("Run the preview now?", True):
        out(f"[dim]$ {esc(' '.join(cmd))}[/]")
        subprocess.run(cmd)
    elif not cmd:
        out(f"{tag('warn', 'NOTE')} This computer can't run {lang} scripts, but the file is ready for one that can.")

    flag = "-Apply" if lang == "powershell" else "--apply"
    out()
    out(f"{tag('tape', 'YOUR MISSION')}")
    out(f"  1. Open [bold]{esc(path.relative_to(REPO_ROOT))}[/] in your editor.")
    out("  2. Find [bold]STEP 3[/] and change or add one rule.")
    out(f"  3. Run it again (preview), then with [bold]{flag}[/] when it looks right.")
