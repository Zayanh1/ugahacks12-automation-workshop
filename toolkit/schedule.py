"""
Make a tool run on its own: Task Scheduler on Windows, launchd on macOS.

Nothing here runs without the person confirming first. byte.py shows the exact
command, then calls add() only after a "yes".
"""
from __future__ import annotations

import platform
import plistlib
import subprocess
import sys
from pathlib import Path

from toolkit import STATE_DIR

DAYS = ["MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"]
_LAUNCHD_WEEKDAY = {"SUN": 0, "MON": 1, "TUE": 2, "WED": 3, "THU": 4, "FRI": 5, "SAT": 6}
SYSTEM = platform.system()


def background_python() -> str:
    """pythonw.exe on Windows runs without flashing a console window."""
    exe = Path(sys.executable)
    if SYSTEM == "Windows":
        quiet = exe.with_name("pythonw.exe")
        if quiet.exists():
            return str(quiet)
    return str(exe)


def _task_name(task_id: str) -> str:
    return f"ByteToolkit\\{task_id}"


def _plist_path(task_id: str) -> Path:
    return Path.home() / "Library" / "LaunchAgents" / f"edu.ugahacks.byte.{task_id}.plist"


def plan(task_id: str, argv: list[str], time: str = "08:00", day: str | None = None) -> dict:
    """Work out what would be scheduled, without doing it. day=None means daily."""
    hour, minute = (int(x) for x in time.split(":"))
    when = f"every {day.title()} at {time}" if day else f"every day at {time}"
    if SYSTEM == "Windows":
        cmd = ["schtasks", "/Create", "/TN", _task_name(task_id), "/TR", subprocess.list2cmdline(argv),
               "/SC", "WEEKLY" if day else "DAILY", "/ST", f"{hour:02d}:{minute:02d}", "/F"]
        if day:
            cmd += ["/D", day]
        return {"kind": "schtasks", "cmd": cmd, "when": when, "show": subprocess.list2cmdline(cmd)}
    if SYSTEM == "Darwin":
        interval = {"Hour": hour, "Minute": minute}
        if day:
            interval["Weekday"] = _LAUNCHD_WEEKDAY[day]
        log = STATE_DIR / "logs" / f"{task_id}.log"
        plist = {
            "Label": f"edu.ugahacks.byte.{task_id}",
            "ProgramArguments": argv,
            "StartCalendarInterval": interval,
            "StandardOutPath": str(log),
            "StandardErrorPath": str(log),
        }
        path = _plist_path(task_id)
        return {"kind": "launchd", "plist": plist, "path": path, "when": when,
                "show": f"write {path}\nlaunchctl load -w {path}"}
    # Linux / Codespaces: show a cron line instead of editing crontab for them
    dow = "*" if not day else str(_LAUNCHD_WEEKDAY[day])
    line = f"{minute} {hour} * * {dow} " + " ".join(f'"{a}"' for a in argv)
    return {"kind": "cron", "line": line, "when": when,
            "show": f"crontab -e   then add this line:\n{line}"}


def add(p: dict) -> tuple[bool, str]:
    if p["kind"] == "schtasks":
        task_command = p["cmd"][p["cmd"].index("/TR") + 1]
        if len(task_command) > 261:  # Task Scheduler's limit
            return False, ("The folder path is too long for Task Scheduler. Move this repo somewhere "
                           "shorter (like C:\\byte-toolkit) and try again.")
        r = subprocess.run(p["cmd"], capture_output=True, text=True)
        return r.returncode == 0, (r.stdout + r.stderr).strip()
    if p["kind"] == "launchd":
        (STATE_DIR / "logs").mkdir(parents=True, exist_ok=True)
        p["path"].parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["launchctl", "unload", str(p["path"])], capture_output=True)
        p["path"].write_bytes(plistlib.dumps(p["plist"]))
        r = subprocess.run(["launchctl", "load", "-w", str(p["path"])], capture_output=True, text=True)
        return r.returncode == 0, (r.stdout + r.stderr).strip() or f"Saved {p['path']}"
    return False, "Automatic scheduling isn't set up for this system. Add the cron line above yourself."


def remove(task_id: str) -> tuple[bool, str]:
    if SYSTEM == "Windows":
        r = subprocess.run(["schtasks", "/Delete", "/TN", _task_name(task_id), "/F"],
                           capture_output=True, text=True)
        return r.returncode == 0, (r.stdout + r.stderr).strip()
    if SYSTEM == "Darwin":
        path = _plist_path(task_id)
        if not path.exists():
            return False, "That tool isn't scheduled."
        subprocess.run(["launchctl", "unload", "-w", str(path)], capture_output=True)
        path.unlink()
        return True, f"Removed {path}"
    return False, "Remove the line from `crontab -e` yourself."


def is_scheduled(task_id: str) -> bool:
    if SYSTEM == "Windows":
        r = subprocess.run(["schtasks", "/Query", "/TN", _task_name(task_id)],
                           capture_output=True, text=True)
        return r.returncode == 0
    if SYSTEM == "Darwin":
        return _plist_path(task_id).exists()
    return False


def shell_argv(script_stem: str, *args: str) -> list[str]:
    """How to launch one of the Level 1 shell scripts on this system."""
    from toolkit import REPO_ROOT

    if SYSTEM == "Windows":
        script = REPO_ROOT / "shell" / "windows" / f"{script_stem}.ps1"
        return ["powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass",
                "-WindowStyle", "Hidden", "-File", str(script), *args]
    script = REPO_ROOT / "shell" / "mac" / f"{script_stem}.sh"
    return ["/bin/bash", str(script), *args]


def interactive_shell_argv(script_stem: str, *args: str) -> list[str]:
    argv = shell_argv(script_stem, *args)
    if SYSTEM == "Windows":
        argv.remove("-WindowStyle")
        argv.remove("Hidden")
    else:
        argv[0] = "bash"
    return argv
