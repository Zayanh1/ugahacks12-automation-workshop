"""
The UGAHacks 12 look, in your terminal.

Uses the `rich` library for color when it's installed and falls back to plain
text when it isn't, so every tool still works if `pip install` failed.
"""
from __future__ import annotations

import os
import re
import sys

# Scheduled tasks run with no console (pythonw), so give print() somewhere to go.
if sys.stdout is None:
    sys.stdout = open(os.devnull, "w")
if sys.stderr is None:
    sys.stderr = open(os.devnull, "w")
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

# Official UGAHacks 12 palette (from the brand kit)
PALETTE = {
    "ink": "#0D1E2E",
    "paper": "#F7F4E5",
    "gold": "#F8C62C",
    "brick": "#9B3D35",
    "green": "#1E502A",
    "teal": "#52959E",
    "plum": "#732454",
    "sepia": "#653215",
}

# Badges use a brand background + light/dark text so they read on light AND dark terminals.
STYLES = {
    "tape": f"bold {PALETTE['ink']} on {PALETTE['gold']}",
    "ok": f"bold {PALETTE['paper']} on {PALETTE['green']}",
    "warn": f"bold {PALETTE['ink']} on {PALETTE['gold']}",
    "bad": f"bold {PALETTE['paper']} on {PALETTE['brick']}",
    "info": f"bold {PALETTE['paper']} on {PALETTE['teal']}",
    "plan": f"bold {PALETTE['paper']} on {PALETTE['plum']}",
    "hat": f"bold {PALETTE['sepia']}",
    "accent": f"bold {PALETTE['teal']}",
}

try:
    from rich.console import Console
    from rich.markup import escape as _rich_escape
    from rich.table import Table
    from rich.theme import Theme

    console = Console(theme=Theme(STYLES), highlight=False)
    HAS_RICH = True
except Exception:  # rich not installed -> plain text
    console = None
    HAS_RICH = False

_MARKUP = re.compile(r"\[/?(?:" + "|".join(STYLES) + r"|bold|dim|italic)?\]")


def esc(text) -> str:
    """Make file names safe to print inside markup (names can contain [brackets])."""
    text = str(text)
    return _rich_escape(text) if HAS_RICH else text


def out(text: str = "") -> None:
    if HAS_RICH:
        console.print(text)
    else:
        print(_MARKUP.sub("", text).replace("\\[", "["))


def tag(kind: str, text: str) -> str:
    """A colored badge, e.g. tag('ok', 'DONE')."""
    return f"[{kind}] {text} [/]"


BYTE = r"""
         ___________
      __|___________|__
     '-----------------'
      /\   ^     ^   /\
     /  |  o     o  |  \
     \  |    (_)    |  /
      \  \  '---'  /  /
       '-.\_______/.-'
"""


def tape(text: str = "CLASSIFIED MISSION") -> None:
    line = ("  " + text + "  ///") * 4
    out(f"[tape]{line[:78]}[/]")


def banner(title: str, subtitle: str = "") -> None:
    tape()
    for i, row in enumerate(BYTE.strip("\n").splitlines()):
        style = "hat" if i < 3 else "bold"
        out(f"[{style}]{esc(row)}[/]")
    out(f"  [accent]UGAHACKS 12 // {title}[/]")
    if subtitle:
        out(f"  {subtitle}")
    tape()
    out()


def case_header(number: int, title: str, blurb: str = "") -> None:
    out()
    out(f"[tape] CASE {number:02d} // UGAHACKS 12 [/] [bold]{esc(title)}[/]")
    if blurb:
        out(f"[dim]{esc(blurb)}[/]")
    out()


def case_closed(summary: str) -> None:
    out()
    out(f"{tag('ok', 'CASE CLOSED')} {summary}")


def preview_notice(flag: str = "--apply") -> None:
    out()
    out(f"{tag('plan', 'PREVIEW ONLY')} Nothing changed. Run again with [bold]{flag}[/] to do it for real.")


def table(headers: list[str], rows: list[list[str]]) -> None:
    """Print a table. Cells may contain markup."""
    if HAS_RICH:
        t = Table(header_style="accent", border_style="dim", show_lines=False)
        for h in headers:
            t.add_column(h)
        for r in rows:
            t.add_row(*r)
        console.print(t)
        return
    plain = [[_MARKUP.sub("", c) for c in r] for r in rows]
    widths = [max([len(h)] + [len(r[i]) for r in plain]) for i, h in enumerate(headers)]
    print("  ".join(h.ljust(w) for h, w in zip(headers, widths)))
    print("  ".join("-" * w for w in widths))
    for r in plain:
        print("  ".join(c.ljust(w) for c, w in zip(r, widths)))


# ---- questions (questionary if installed, plain input() otherwise) ----------
try:
    import questionary

    HAS_Q = sys.stdin is not None and sys.stdin.isatty()
except Exception:
    HAS_Q = False


def ask(question: str, default: str = "") -> str:
    if HAS_Q:
        answer = questionary.text(question, default=default).ask()
        if answer is None:
            raise KeyboardInterrupt
        return answer.strip()
    hint = f" [{default}]" if default else ""
    answer = input(f"? {question}{hint}: ").strip()
    return answer or default


def confirm(question: str, default: bool = True) -> bool:
    if HAS_Q:
        answer = questionary.confirm(question, default=default).ask()
        if answer is None:
            raise KeyboardInterrupt
        return answer
    hint = "Y/n" if default else "y/N"
    answer = input(f"? {question} ({hint}): ").strip().lower()
    return default if not answer else answer.startswith("y")


def choose(question: str, choices: list[str]) -> str:
    if HAS_Q:
        answer = questionary.select(question, choices=choices).ask()
        if answer is None:
            raise KeyboardInterrupt
        return answer
    print(f"? {question}")
    for i, c in enumerate(choices, 1):
        print(f"   {i}. {c}")
    while True:
        pick = input("  Number: ").strip()
        if pick.isdigit() and 1 <= int(pick) <= len(choices):
            return choices[int(pick) - 1]
        print("  Type one of the numbers above.")
