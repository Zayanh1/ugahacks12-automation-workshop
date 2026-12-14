<p align="center">
  <img src="assets/brand/uh12-logo-wide.png" alt="UGAHacks 12" width="560">
</p>

<h1 align="center">Case File: Automation</h1>
<p align="center"><b>Byte's Student Toolkit</b> · a UGAHacks 12 workshop<br>
7 automations that actually help with school, and how to build your own.</p>
<p align="center"><a href="https://ugahacks12-automation-workshop.vercel.app"><b>Follow along on the interactive walkthrough →</b></a></p>

---

## What you get

| # | Tool | What it does for you | Run it |
|---|---|---|---|
| 01 | **Study Mode** | Opens eLC, UGAMail and your study links, then runs a focus timer that tells you (out loud) when to take a break | daily |
| 02 | **Downloads Rescue** | Sorts your messy Downloads folder into Documents / Images / Screenshots / Slides / Installers... | weekly |
| 03 | **Semester Setup** | Makes `Classes/Spring-2027/CSCI-1302/{Lectures,Homework,Exams,Notes}` for every class | each semester |
| 04 | **Class Sorter** | Moves `csci1302_hw4.pdf` into the right class + subfolder automatically | weekly, or live |
| 05 | **Deadline Radar** | Reads your eLC calendar, shows what's due this week, color-coded, with an 8am notification | daily |
| 06 | **Submit Ready** | Renames to your professor's format (`Dawg_Byte_CSCI1302_HW4.pdf`) and zips projects *without* `node_modules`, `.git` or your `.env` | every assignment |
| 07 | **Backup Vault** | Backs up your Classes folder to OneDrive / iCloud / Google Drive | nightly |

Plus the **Case Builder**, which asks you a few questions and writes your own automation script in Python, PowerShell or Bash.

### The safety rules (every tool, every time)
1. **Preview first.** Tools that move files only *show* what they would do until you add `--apply` (`-Apply` in PowerShell).
2. **Never deletes. Never overwrites.** A name clash becomes `notes (1).txt`.
3. **Undo.** Every move is logged; `--undo` (`-Undo`) puts it all back.
4. **Practice folder.** Add `--practice` (`-Practice`) to try anything on fake files first.

---

## Quick start

**1. Get the code**: click the green **Code** button above → **Download ZIP** and unzip it, or:
```
git clone https://github.com/Zayanh1/ugahacks12-automation-workshop.git
cd ugahacks12-automation-workshop
```

**2. Try a shell tool (nothing to install)**

| | Windows (PowerShell) | Mac (Terminal) |
|---|---|---|
| Study Mode demo | `powershell -ExecutionPolicy Bypass -File shell\windows\study_mode.ps1 -Demo` | `bash shell/mac/study_mode.sh --demo` |
| Downloads Rescue (practice) | `powershell -ExecutionPolicy Bypass -File shell\windows\downloads_rescue.ps1 -Practice` | `bash shell/mac/downloads_rescue.sh --practice` |
| ...on your real Downloads | `powershell -ExecutionPolicy Bypass -File shell\windows\downloads_rescue.ps1` | `bash shell/mac/downloads_rescue.sh` |

> `-ExecutionPolicy Bypass` lets PowerShell run this one script. It doesn't change any setting on your computer.
> The practice folder appears the first time you run `python byte.py`, or run `shell\windows\reset_practice.ps1` / `bash shell/mac/reset_practice.sh`.

**3. Open the full toolkit (Python 3.9+)**
```
pip install -r requirements.txt      # optional: adds colors + arrow-key menus
python byte.py                       # Mac: python3 byte.py
```
Then pick **Setup** (tell Byte your name, classes and eLC link once), then **Toolkit**, **Schedule** or **Case Builder**.

<details>
<summary><b>Don't have Python?</b></summary>

- **Windows:** install from [python.org](https://www.python.org/downloads/) and tick **"Add python.exe to PATH"**, or run `winget install Python.Python.3.12`.
- **Mac:** run `python3 --version` in Terminal. If it offers to install the command line tools, say yes.
- **Any laptop / Chromebook:** on this repo's GitHub page click **Code → Codespaces → Create codespace**. Everything is preinstalled, in your browser.
</details>

---

## Every tool, in one line each

```bash
python tools/class_sorter.py --practice            # preview   (add --apply, then --undo)
python tools/class_sorter.py --watch --apply       # sort new downloads as they arrive
python tools/deadline_radar.py --practice          # sample deadlines
python tools/deadline_radar.py --days 14 --notify  # your real eLC deadlines, 2 weeks out
python tools/submit_ready.py hw4.pdf --course CSCI-1302 --as HW4
python tools/submit_ready.py ./my_hack --as Devpost --max-mb 35
python tools/backup_vault.py                       # zip Classes/ into your cloud drive
python byte.py build                               # Case Builder
python byte.py schedule                            # make any of this run on its own
```

### Connect your eLC calendar (for Deadline Radar)
In eLC open **Calendar → Subscribe**, choose *All Calendars*, and copy the link. Paste it when `python byte.py setup` asks.
**Treat that link like a password.** Anyone with it can read your calendar. It's stored only in `my_config.json`, which is git-ignored and never uploaded.
Things that aren't on eLC (internship deadlines, club stuff) can go in a CSV: `course,title,due` with `due` like `2027-02-07 23:59`, then set `"deadlines_csv"` in `my_config.json`.

### Make it run by itself
`python byte.py schedule` adds a tool to **Task Scheduler** (Windows) or **launchd** (Mac). It shows you the exact command and asks before adding anything. `python byte.py unschedule` removes it.
Recommended: **Deadline Radar every morning at 8:00**.

---

## How every automation works

Every script in this repo is labeled with the same five steps:

```
STEP 1  TRIGGER   when does it run?       you, a schedule, or a new file appearing
STEP 2  INSPECT   what's there now?       list the files / read the calendar
STEP 3  DECIDE    what should happen?     your rules: ".pdf -> Documents"
STEP 4  ACT       do it (carefully)       move, copy, rename, notify (only with --apply)
STEP 5  VERIFY    did it work?            counts, a summary, an undo log
```

Open `shell/windows/downloads_rescue.ps1` and `shell/mac/downloads_rescue.sh` side by side: different languages, same five steps.

**What next?** Try the [Side Quests](CHALLENGES.md). To ask an AI for an automation, use the [AI prompt card](AI_PROMPT.md).

---

## Repo map
```
byte.py                 the menu: setup, toolkit, schedule, case builder
shell/windows/          PowerShell tools  (Study Mode, Downloads Rescue, Semester Setup)
shell/mac/              the same tools for Mac / Linux (bash)
tools/                  Python tools      (Class Sorter, Deadline Radar, Submit Ready, Backup Vault)
toolkit/                shared code + the Case Builder's templates
practice_seed/          the fake files the practice folder is built from
my_automations/         scripts YOU build with the Case Builder
tests/                  python -m unittest discover tests
```

## Troubleshooting
- **"running scripts is disabled on this system"**: use the `powershell -ExecutionPolicy Bypass -File ...` form shown above.
- **`python` not found on Mac**: use `python3`.
- **A Mac schedule can't see Downloads**: System Settings → Privacy & Security → Files and Folders (or Full Disk Access) → allow `python3` / `bash`.
- **Messed up the practice folder?** `python byte.py reset`

<p align="center"><img src="assets/brand/byte-detective.png" alt="Byte the detective" width="120"><br>
<i>Made for UGAHacks 12 · Case closed.</i></p>
