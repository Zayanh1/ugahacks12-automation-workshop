#!/usr/bin/env python3
"""
DEADLINE RADAR  //  Byte's Student Toolkit  //  CASE 05  //  UGAHacks 12

Shows everything due in the next 7 days, from your eLC calendar (and an optional
deadlines.csv for things that aren't on eLC), sorted and color-coded by urgency.

    python tools/deadline_radar.py --practice        try it with sample deadlines
    python tools/deadline_radar.py                   your real deadlines (from my_config.json)
    python tools/deadline_radar.py --days 14         look further ahead
    python tools/deadline_radar.py --notify          also pop up a desktop notification
                                                     (byte.py can schedule this for 8am daily)

GET YOUR eLC CALENDAR LINK: eLC -> Calendar -> Subscribe -> copy the link, then
paste it in `python byte.py setup`. Treat it like a password: anyone with it can
see your calendar. It's saved only in my_config.json, which git ignores.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import sys
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from toolkit import STATE_DIR, config, theme  # noqa: E402
from toolkit.notify import notify  # noqa: E402
from toolkit.practice import write_practice_calendar  # noqa: E402
from toolkit.theme import esc, out, tag  # noqa: E402


# ---------------------------------------------------------------- reading .ics
def unfold(text: str) -> list[str]:
    """iCal wraps long lines; a line starting with a space continues the previous one."""
    lines: list[str] = []
    for raw in text.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        if raw[:1] in (" ", "\t") and lines:
            lines[-1] += raw[1:]
        elif raw:
            lines.append(raw)
    return lines


def unescape(value: str) -> str:
    return (value.replace("\\n", " ").replace("\\N", " ").replace("\\,", ",")
            .replace("\\;", ";").replace("\\\\", "\\").strip())


def parse_when(value: str, params: str) -> datetime | None:
    """iCal dates -> local time (naive). Handles ...Z (UTC), TZID=..., and all-day dates."""
    value = value.strip()
    try:
        if "VALUE=DATE" in params.upper() or len(value) == 8:
            return datetime.strptime(value[:8], "%Y%m%d").replace(hour=23, minute=59)
        if value.endswith("Z"):
            utc = datetime.strptime(value, "%Y%m%dT%H%M%SZ").replace(tzinfo=timezone.utc)
            return utc.astimezone().replace(tzinfo=None)
        local = datetime.strptime(value[:15], "%Y%m%dT%H%M%S")
        if "TZID=" in params.upper():
            tzid = params[params.upper().index("TZID=") + 5:].split(";")[0].strip('"')
            try:
                from zoneinfo import ZoneInfo

                return local.replace(tzinfo=ZoneInfo(tzid)).astimezone().replace(tzinfo=None)
            except Exception:
                pass  # unknown zone name: assume it's already local time
        return local
    except ValueError:
        return None


def parse_ics(text: str, source: str = "") -> list[dict]:
    events, current = [], None
    for line in unfold(text):
        head, _, value = line.partition(":")
        name, _, params = head.partition(";")
        name = name.upper()
        if name == "BEGIN" and value.upper() == "VEVENT":
            current = {}
        elif name == "END" and value.upper() == "VEVENT" and current is not None:
            if current.get("due"):
                events.append(current)
            current = None
        elif current is not None:
            if name == "SUMMARY":
                current["title"] = unescape(value)
            elif name == "LOCATION":
                current["course"] = unescape(value)
            elif name == "DTSTART":
                current["due"] = parse_when(value, params)
    for e in events:
        e.setdefault("title", "(untitled)")
        e.setdefault("course", source)
    return events


def read_feed(source: str) -> tuple[str, str]:
    """Returns (ics text, note). URLs are cached so the radar still works offline."""
    if not source.lower().startswith(("http://", "https://", "webcal://")):
        return Path(source).expanduser().read_text(encoding="utf-8", errors="replace"), ""
    url = "https://" + source[len("webcal://"):] if source.lower().startswith("webcal://") else source
    cache = STATE_DIR / "cache" / (hashlib.sha1(url.encode()).hexdigest()[:16] + ".ics")
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "ByteStudentToolkit/1.0"})
        with urllib.request.urlopen(req, timeout=15) as resp:
            text = resp.read().decode("utf-8", errors="replace")
        cache.parent.mkdir(parents=True, exist_ok=True)
        cache.write_text(text, encoding="utf-8")
        return text, ""
    except Exception as exc:
        if cache.exists():
            return cache.read_text(encoding="utf-8"), f"offline - using the copy saved earlier ({exc.__class__.__name__})"
        raise


def read_csv(path: Path) -> list[dict]:
    events = []
    with path.open(newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            due_text = (row.get("due") or "").strip()
            for fmt in ("%Y-%m-%d %H:%M", "%Y-%m-%d", "%m/%d/%Y %H:%M", "%m/%d/%Y"):
                try:
                    due = datetime.strptime(due_text, fmt)
                    if len(due_text) <= 10:
                        due = due.replace(hour=23, minute=59)
                    break
                except ValueError:
                    due = None
            if due:
                events.append({"title": (row.get("title") or "").strip() or "(untitled)",
                               "course": (row.get("course") or "").strip(), "due": due})
    return events


# ---------------------------------------------------------------- showing it
def countdown(delta: timedelta) -> str:
    hours = int(delta.total_seconds() // 3600)
    if hours < 1:
        return f"in {max(1, int(delta.total_seconds() // 60))} min"
    if hours < 24:
        return f"in {hours}h"
    return f"in {hours // 24}d {hours % 24}h"


def urgency(delta: timedelta) -> str:
    if delta < timedelta(hours=24):
        return tag("bad", "DUE SOON")
    if delta < timedelta(days=3):
        return tag("warn", "THIS WEEK")
    return tag("ok", "ON RADAR")


def gather(cfg: dict) -> tuple[list[dict], list[str]]:
    """STEP 2: INSPECT every source. Returns (events, problems)."""
    events, problems = [], []
    for i, feed in enumerate(cfg.get("calendar_feeds") or []):
        label = feed if not feed.lower().startswith(("http", "webcal")) else f"eLC feed #{i + 1}"
        try:
            text, note = read_feed(feed)
            events += parse_ics(text)
            if note:
                problems.append(f"{label}: {note}")
        except Exception as exc:
            problems.append(f"{label}: couldn't read it ({exc.__class__.__name__}). Check the link in my_config.json.")
    csv_path = cfg.get("deadlines_csv")
    if csv_path and Path(csv_path).exists():
        events += read_csv(Path(csv_path))
    return events, problems


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(description="See what's due soon.")
    ap.add_argument("--days", type=int, default=7, help="how many days ahead to look (default 7)")
    ap.add_argument("--notify", action="store_true", help="also show a desktop notification")
    ap.add_argument("--practice", action="store_true", help="use sample deadlines")
    args = ap.parse_args(argv)

    cfg = config.load(practice=args.practice)
    if args.practice:  # fresh sample calendar, always relative to right now
        write_practice_calendar(Path(cfg["calendar_feeds"][0]))
    theme.case_header(5, "Deadline Radar", f"Everything due in the next {args.days} days")

    # STEP 1: TRIGGER - you ran it, or the 8am schedule did
    if not cfg.get("calendar_feeds") and not (cfg.get("deadlines_csv") and Path(cfg["deadlines_csv"]).exists()):
        out("No calendars set up yet. Run [bold]python byte.py setup[/] and paste your eLC calendar link,")
        out("or try the demo: [bold]python tools/deadline_radar.py --practice[/]")
        return
    events, problems = gather(cfg)

    # STEP 3: DECIDE - only what's still ahead and inside the window
    now = datetime.now()
    window = [e for e in events if now <= e["due"] <= now + timedelta(days=args.days)]
    window.sort(key=lambda e: e["due"])

    # STEP 4: ACT - show it (and notify)
    for p in problems:
        out(f"{tag('warn', 'HEADS UP')} {esc(p)}")
    if not window:
        out(f"{tag('ok', 'ALL CLEAR')} Nothing due in the next {args.days} days. Enjoy it.")
    else:
        theme.table(
            ["", "Due", "When", "What", "Class"],
            [[urgency(e["due"] - now), e["due"].strftime("%a %b %d, %I:%M %p"), countdown(e["due"] - now),
              esc(e["title"]), esc(e.get("course", ""))] for e in window],
        )
    if args.notify:
        if window:
            nxt = window[0]
            msg = f"{len(window)} due in the next {args.days} days. Next: {nxt['title']} ({countdown(nxt['due'] - now)})"
        else:
            msg = f"Nothing due in the next {args.days} days."
        if not notify("Byte's Deadline Radar", msg):
            out("(No desktop notifications on this computer.)")

    # STEP 5: VERIFY - one-line summary
    soon = sum(1 for e in window if e["due"] - now < timedelta(hours=24))
    theme.case_closed(f"{len(window)} upcoming, {soon} due in the next 24 hours. Checked {len(events)} calendar items.")


if __name__ == "__main__":
    main()
