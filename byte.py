#!/usr/bin/env python3
"""
BYTE'S STUDENT TOOLKIT  //  UGAHacks 12 automation workshop

    python byte.py              the menu
    python byte.py setup        tell Byte about you (once)
    python byte.py tools        run any tool
    python byte.py schedule     make a tool run on its own
    python byte.py unschedule   stop a scheduled tool
    python byte.py build        Case Builder: build your own automation
    python byte.py quests       side quests
    python byte.py reset        rebuild the practice folder
"""
from __future__ import annotations

import platform
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from toolkit import REPO_ROOT, config, practice, schedule, theme  # noqa: E402
from toolkit.theme import ask, choose, confirm, esc, out, tag  # noqa: E402

WINDOWS = platform.system() == "Windows"
TOOLS_DIR = REPO_ROOT / "tools"

# name, kind, script, what it does
TOOLS = [
    ("Study Mode", "shell", "study_mode", "open your study links + a focus timer that talks"),
    ("Downloads Rescue", "shell", "downloads_rescue", "sort the mess in Downloads into folders"),
    ("Semester Setup", "shell", "semester_setup", "make a folder for every class"),
    ("Class Sorter", "python", "class_sorter", "move class files into the right class folder"),
    ("Deadline Radar", "python", "deadline_radar", "what's due on eLC this week"),
    ("Submit Ready", "python", "submit_ready", "rename + zip homework for submission"),
    ("Backup Vault", "python", "backup_vault", "back up your classes to the cloud"),
]


def flag(name: str) -> str:
    """PowerShell wants -Apply, bash and Python want --apply."""
    return "-" + name.title().replace("-", "") if WINDOWS else "--" + name


def py(script: str, *args: str) -> list[str]:
    return [sys.executable, str(TOOLS_DIR / f"{script}.py"), *args]


def run(argv: list[str]) -> None:
    out(f"[dim]$ {esc(subprocess.list2cmdline(argv) if WINDOWS else ' '.join(argv))}[/]")
    try:
        subprocess.run(argv, cwd=REPO_ROOT)
    except KeyboardInterrupt:
        pass
    except FileNotFoundError as exc:
        out(f"{tag('bad', 'OOPS')} Couldn't start {esc(exc.filename)}.")


def where() -> bool:
    """True = practice folder."""
    return choose("Use which files?", ["Practice folder (safe)", "My real files"]).startswith("Practice")


def mode() -> str:
    return choose("What should it do?", ["Preview (change nothing)", "Apply (do it for real)", "Undo the last run"])


# ---------------------------------------------------------------- tools menu
def run_tool(name: str) -> None:
    _, kind, script, _ = next(t for t in TOOLS if t[0] == name)
    args: list[str] = []

    if script == "study_mode":
        if choose("How long?", ["Quick demo (15 seconds)", "Real session (4 x 25 min)"]).startswith("Quick"):
            args.append(flag("demo"))
    elif script in ("downloads_rescue", "class_sorter"):
        if where():
            args.append(flag("practice") if kind == "shell" else "--practice")
        m = mode()
        if m.startswith("Apply"):
            args.append(flag("apply") if kind == "shell" else "--apply")
        elif m.startswith("Undo"):
            args.append(flag("undo") if kind == "shell" else "--undo")
    elif script == "semester_setup":
        if where():
            args.append(flag("practice"))
        else:
            cfg = config.load()
            classes = list(cfg["classes"])
            args += (["-Classes", ",".join(classes), "-Semester", cfg["semester"]] if WINDOWS
                     else ["--semester", cfg["semester"], *classes])
    elif script == "submit_ready":
        if where():
            args.append("--practice")
        else:
            target = ask("Drag the file or folder here (or type its path)").strip().strip('"').strip("'")
            course = ask("Course", next(iter(config.load()["classes"]), ""))
            assignment = ask("Assignment name (e.g. HW4)")
            args += [target, "--course", course, "--as", assignment]
    elif script in ("deadline_radar", "backup_vault"):
        if where():
            args.append("--practice")

    if kind == "shell":
        run(schedule.interactive_shell_argv(script, *args))
    else:
        run(py(script, *args))


def tools_menu() -> None:
    labels = [f"{name:<17} {what}" for name, _, _, what in TOOLS] + ["Back"]
    pick = choose("Which tool?", labels)
    if pick != "Back":
        run_tool(pick.split("  ")[0].strip())


# ---------------------------------------------------------------- setup
def setup() -> None:
    theme.case_header(0, "Setup", "Tell Byte about you once. Every tool reads it from my_config.json.")
    cfg = config.load_raw()
    cfg["first_name"] = ask("First name", cfg["first_name"])
    cfg["last_name"] = ask("Last name", cfg["last_name"])

    codes = ask("Your class codes, separated by commas", ", ".join(cfg["classes"]))
    classes = {}
    for code in [c.strip().upper().replace(" ", "-") for c in codes.split(",") if c.strip()]:
        auto = [code.replace("-", "").lower()] + [p for p in code.split("-")[1:] if p]
        old_extra = [k for k in cfg["classes"].get(code, []) if k not in auto]
        extra = ask(f"Other words in {code} file names (e.g. java, lab) - optional", ", ".join(old_extra))
        classes[code] = auto + [w.strip().lower() for w in extra.split(",") if w.strip()]
    cfg["classes"] = classes
    cfg["semester"] = ask("Semester folder name", cfg["semester"])

    links = ask("Study Mode links, separated by commas", ", ".join(cfg["study_links"]))
    cfg["study_links"] = [link.strip() for link in links.split(",") if link.strip()]

    out()
    out("[bold]eLC calendar link[/] (for Deadline Radar). In eLC: [accent]Calendar -> Subscribe[/] -> copy the link.")
    out("[dim]Treat it like a password. It stays in my_config.json, which never gets committed.[/]")
    feed = ask("Paste it here (or leave blank to skip)", cfg["calendar_feeds"][0] if cfg["calendar_feeds"] else "")
    if feed and not feed.lower().startswith(("http://", "https://", "webcal://")):
        out(f"{tag('warn', 'HMM')} That doesn't look like a link, saving it anyway.")
    cfg["calendar_feeds"] = [feed] if feed else []

    patterns = ["{last}_{first}_{course}_{assignment}", "{course}_{assignment}_{last}{first}",
                "{last}_{assignment}", "Type my own"]
    pat = choose("How do your professors want files named?",
                 [f"{p}" for p in patterns])
    cfg["submit_pattern"] = ask("Pattern ({last} {first} {course} {assignment} {date})",
                                cfg["submit_pattern"]) if pat == "Type my own" else pat

    from tools.backup_vault import detect_cloud

    detected = detect_cloud()
    cfg["backup_to"] = ask("Back up to which folder?", cfg["backup_to"] or (str(detected) if detected else ""))

    path = config.save(cfg)
    theme.case_closed(f"Saved {esc(path.name)}. Every tool now knows about you.")
    if confirm("Create your class folders now (Semester Setup)?", True):
        run_tool_semester_real(cfg)


def run_tool_semester_real(cfg: dict) -> None:
    classes = list(cfg["classes"])
    args = (["-Classes", ",".join(classes), "-Semester", cfg["semester"]] if WINDOWS
            else ["--semester", cfg["semester"], *classes])
    run(schedule.interactive_shell_argv("semester_setup", *args))


# ---------------------------------------------------------------- schedules
def schedulable() -> list[dict]:
    return [
        dict(label="Deadline Radar  - every morning, as a notification", id="DeadlineRadar",
             argv=[schedule.background_python(), str(TOOLS_DIR / "deadline_radar.py"), "--notify"],
             time="08:00", day=None, needs_config=True),
        dict(label="Downloads Rescue - every Sunday evening", id="DownloadsRescue",
             argv=schedule.shell_argv("downloads_rescue", flag("apply")), time="18:00", day="SUN",
             needs_config=False),
        dict(label="Class Sorter    - every Sunday evening (after Rescue)", id="ClassSorter",
             argv=[schedule.background_python(), str(TOOLS_DIR / "class_sorter.py"), "--apply"],
             time="18:05", day="SUN", needs_config=True),
        dict(label="Backup Vault    - every night", id="BackupVault",
             argv=[schedule.background_python(), str(TOOLS_DIR / "backup_vault.py")],
             time="21:00", day=None, needs_config=True),
    ]


def schedule_menu() -> None:
    theme.case_header(8, "Schedule", "Make a tool run by itself, so it keeps working after today.")
    items = schedulable()
    pick = choose("Schedule which?", [i["label"] for i in items] + ["Back"])
    if pick == "Back":
        return
    item = next(i for i in items if i["label"] == pick)
    if item["needs_config"] and not config.exists():
        out(f"{tag('warn', 'FIRST')} Run setup first so the tool knows your folders: [bold]python byte.py setup[/]")
        return
    when = ask("What time? (24-hour HH:MM)", item["time"])
    day = item["day"]
    if day:
        day = choose("Which day?", schedule.DAYS)
    p = schedule.plan(item["id"], item["argv"], when, day)
    out()
    out(f"Byte will run [bold]{esc(item['label'].split(' - ')[0].strip())}[/] {p['when']} with:")
    out(f"[dim]{esc(p['show'])}[/]")
    if platform.system() == "Darwin" and item["id"] in ("DownloadsRescue", "ClassSorter"):
        out("[dim]Mac tip: if it can't see Downloads, allow it in System Settings -> Privacy & Security -> Files and Folders.[/]")
    if not confirm("Add this schedule?", True):
        return
    ok, msg = schedule.add(p)
    out(f"{tag('ok' if ok else 'bad', 'SCHEDULED' if ok else 'NOT SCHEDULED')} {esc(msg)}")
    if ok:
        out("Undo any time with: [bold]python byte.py unschedule[/]")


def unschedule_menu() -> None:
    active = [i for i in schedulable() if schedule.is_scheduled(i["id"])]
    if not active:
        out("Nothing is scheduled.")
        return
    pick = choose("Stop which?", [i["label"] for i in active] + ["Back"])
    if pick == "Back":
        return
    item = next(i for i in active if i["label"] == pick)
    ok, msg = schedule.remove(item["id"])
    out(f"{tag('ok' if ok else 'bad', 'REMOVED' if ok else 'OOPS')} {esc(msg)}")


# ---------------------------------------------------------------- the rest
def quests() -> None:
    text = (REPO_ROOT / "CHALLENGES.md").read_text(encoding="utf-8")
    if theme.HAS_RICH:
        from rich.markdown import Markdown

        theme.console.print(Markdown(text))
    else:
        print(text)


def reset() -> None:
    path = practice.reset()
    out(f"{tag('ok', 'FRESH')} Practice folder rebuilt: {esc(path)}")


def build() -> None:
    from toolkit.builder import run_builder

    run_builder()


COMMANDS = {
    "setup": setup, "tools": tools_menu, "schedule": schedule_menu, "unschedule": unschedule_menu,
    "build": build, "quests": quests, "reset": reset,
}

MENU = [
    ("Setup         - tell Byte about you (do this once)", setup),
    ("Toolkit       - run any of the 7 tools", tools_menu),
    ("Schedule      - make a tool run on its own", schedule_menu),
    ("Unschedule    - stop a scheduled tool", unschedule_menu),
    ("Case Builder  - build your own automation", build),
    ("Side Quests   - challenges to try next", quests),
    ("Reset practice folder", reset),
    ("Quit", None),
]


def main() -> None:
    if not (REPO_ROOT / "practice").exists():
        practice.reset()
    if len(sys.argv) > 1:
        cmd = sys.argv[1].lower()
        if cmd not in COMMANDS:
            print(__doc__)
            sys.exit(1)
        COMMANDS[cmd]()
        return
    theme.banner("CASE FILE: AUTOMATION", "Byte's Student Toolkit")
    if not config.exists():
        out(f"{tag('info', 'NEW HERE?')} Start with [bold]Setup[/], or jump into the [bold]Toolkit[/] with the practice folder.\n")
    while True:
        label = choose("Choose your file:", [m[0] for m in MENU])
        action = dict(MENU)[label]
        if action is None:
            out("Case closed. Go build something.")
            return
        action()
        out()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nBye!")
