# UGAHacks 12 — Automation Workshop Plan (Draft v3)

**Title:** *Case File: Automation — Build Your Student Toolkit with Byte*
**Length:** 30 min (≈20 min live demo + hands-on). Everyone has a laptop.
**Repo:** your GitHub, e.g. [github.com/Zayanh1/ugahacks12-automation-workshop](https://github.com/Zayanh1/ugahacks12-automation-workshop)

## The pitch
> "You'll leave with a toolkit that cleans your Downloads, sets up your class folders, tells you what's due on eLC this week, and gets your homework ready to submit, and it keeps running after today. You'll also learn how to build the next one yourself."

The learning goal stays the same: every tool follows the **5-step automation loop** (TRIGGER → INSPECT → DECIDE → ACT → VERIFY). What changes in this draft is that every demo script is something a student would actually reuse, not a toy.

---

## 1. Design principles for "keeps being useful"

1. **Solves a real student problem.** Each tool is built around a recurring chore: weekly, daily, every submission, or every semester.
2. **Personalize once.** A one-time setup asks for your name, classes and links, saves them to `my_config.json`, and every tool reads from that file.
3. **Runs without you.** One command schedules a tool (Task Scheduler on Windows, launchd on Mac), so it keeps working after the workshop.
4. **Safe on real files.** Preview is the default, nothing is ever deleted, every move is logged to `undo.json`, and `--undo` reverses the last run.
5. **Practice first, then for real.** The demo runs on a practice folder, then participants point it at their *real* Downloads in preview mode. Seeing their own mess sorted is the moment that sticks.

---

## 2. The Student Toolkit

| # | Tool | Student problem | How often they'd use it | Level |
|---|---|---|---|---|
| 1 | **Study Mode** | 6 tabs to open before studying, and you get distracted | daily | Shell |
| 2 | **Downloads Rescue** | Downloads holds 400 files like `syllabus (3).pdf` | weekly, or scheduled | Shell |
| 3 | **Semester Setup** | no folder structure for classes | each semester | Shell |
| 4 | **Class Sorter** | class files are scattered everywhere | weekly, or a live watcher | Python |
| 5 | **Deadline Radar** | missing what's due on eLC | daily at 8am, scheduled | Python |
| 6 | **Submit Ready** | the professor wants `Last_First_HW3.pdf`; a zip is too big or full of junk | every assignment (and Devpost) | Python |
| 7 | **Backup Vault** *(bonus)* | a laptop dies the week of finals | daily, scheduled | Python |

### Level 1: shell scripts (no install). Each comes as `.ps1` (Windows) and `.sh` (Mac)

The settings live in a clearly marked block at the top of each file. Editing that block is the first change participants make.

**1. Study Mode**
- Opens your study links (eLC, UGAMail, the class Discord/Notion, a focus playlist).
- Runs a Pomodoro timer: 25 minutes of focus, then the laptop says *"Break time, detective"* and shows a notification, then 5 minutes of break. It repeats N rounds.
- Options: `-Rounds 4`, `-Focus 50`.
- Uses `Start-Process` / SpeechSynthesizer on Windows and `open` / `say` / `osascript` on Mac.

**2. Downloads Rescue**
- Sorts `~/Downloads` into `Documents/ Images/ Screenshots/ Slides/ Code/ Archives/ Installers/ Other/`.
- **Preview by default.** It prints `[PLAN] syllabus (3).pdf → Documents/` for each file and finishes with a summary: *"412 files → 8 folders."*
- `-Apply` / `--apply` makes the moves and logs each one to `undo.json`. `-Undo` puts everything back.
- It flags old installers (`.exe`, `.dmg`, `.msi`, `.pkg`) as *"probably safe to delete"* but never deletes them.

**3. Semester Setup**
- Given your class list (`CSCI-1302 MATH-2250 ENGL-1102 …`), it creates:
  `~/Classes/Spring-2027/<COURSE>/{Lectures, Homework, Exams, Notes}`
- Running it again is safe: folders that already exist are skipped.
- The run takes seconds, and students use the folders every day after that.

### Level 2: Python tools (standard library only, same code on every OS)

**4. Class Sorter** *(builds on #3)*
- Moves files from Downloads (or any folder) into the right class folder by matching course codes and keywords in the file name:
  `csci1302_hw4.pdf`, `1302 Lecture 7.pptx`, `Lab3_writeup.docx` → `CSCI-1302/…`
- The keywords per class come from your config, for example `"CSCI-1302": ["1302", "lab", "java"]`.
- Subfolder rules: `hw`/`homework` → `Homework/`, `lecture`/`slides` → `Lectures/`, `exam`/`quiz`/`midterm` → `Exams/`.
- `--watch` mode: sorts files the moment they land in Downloads. This is how the Stakeout trigger from the earlier draft gets used.

**5. Deadline Radar**
- Reads your **eLC calendar feed**. eLC (Brightspace) lets you subscribe to your calendar as an iCal link. It also reads an optional `deadlines.csv` for things that aren't on eLC.
- Prints everything due in the next 7 days, sorted and color-coded: 🔴 under 24 hours, 🟡 under 3 days, 🟢 later.
- `--notify` shows a desktop notification ("3 things due this week. Next: CSCI 1302 HW4, tomorrow 11:59pm").
- Scheduled daily at 8am, this is the tool students will feel the most.
- Your feed link is private, like a password. It's stored only in your local `my_config.json`, which is git-ignored.
- A sample `.ics` file is included so the demo works for people who don't set up eLC yet.

**6. Submit Ready**
- `python submit_ready.py hw4.pdf --course CSCI-1302 --as HW4` → `Hoodani_Zayan_CSCI1302_HW4.pdf`. The naming pattern is set once in your config.
- `python submit_ready.py ./my_project --zip` → a clean zip that leaves out `node_modules`, `.git`, `__pycache__`, `.DS_Store` and `.env`, and warns when the zip goes over a size limit.
- Hackathon tie-in: *"Use this on Sunday to package your Devpost submission."*

**7. Backup Vault** *(bonus / side quest)*
- Zips `~/Classes` into your OneDrive, iCloud Drive or Google Drive folder (it detects which one you have) with a dated file name, and keeps the last 5 backups.

### Level 3: `byte.py`, the hub that makes it yours

```
python byte.py
 ███ CLASSIFIED MISSION ███   [ASCII Byte in a fedora]
 ? Choose your file:
   ▸ Setup        — tell Byte your name, classes, links (once)
     Toolkit      — run any of the 7 tools
     Schedule     — make a tool run automatically
     Case Builder — build your own automation
     Side Quests
```

- **Setup:** asks your name, your classes and their keywords, your study links, your eLC feed link (optional) and your cloud folder. Writes `my_config.json`, and every tool reads from it.
- **Schedule:** e.g. `Deadline Radar daily 8:00` or `Downloads Rescue Sundays 6pm`. It shows the exact command it will run (`schtasks` on Windows, a `launchd` file on Mac), asks before adding it, and `byte.py unschedule` removes it. This is how the toolkit keeps working after the workshop.
- **Case Builder:** for the chore that isn't covered. It walks through the 5 loop steps, you pick Python, PowerShell or Bash, and it writes `my_automation.py` (or `.ps1`/`.sh`) with preview, `--apply` and an undo log already built in. "Something else…" writes a filled-in AI prompt instead (§4).

---

## 3. Run of show (30 min)

| Time | Segment | What happens |
|---|---|---|
| 0:00–0:03 | **Hook** | "How many files are in your Downloads? Guess, then run this." A one-liner: `(Get-ChildItem ~/Downloads).Count` / `ls ~/Downloads \| wc -l`. People shout out numbers, and that's their first automation. QR code → repo. |
| 0:03–0:06 | **Study Mode** (shell) | Run it, and laptops open tabs and start talking. Edit the links block at the top so it opens *your* sites. |
| 0:06–0:10 | **Downloads Rescue** (shell) | Preview it on the practice folder, then on **your real Downloads** (still preview). `-Apply` if you're brave, and `-Undo` shows the safety net. |
| 0:10–0:11 | **The Loop** | One slide: how Downloads Rescue maps to TRIGGER → INSPECT → DECIDE → ACT → VERIFY. |
| 0:11–0:17 | **Level up to Python** | Semester Setup → Class Sorter (the two chained). Deadline Radar on the sample calendar, then show how to paste in your eLC feed. A quick Submit Ready rename. |
| 0:17–0:25 | **Make it yours** | `byte.py setup` (2 min) → schedule one tool (Deadline Radar 8am recommended) → Case Builder for anyone with their own idea. Presenter builds one idea from the room live. |
| 0:25–0:28 | **Side Quests** | Pick one: a new sort rule, Backup Vault, Class Sorter `--watch`, a custom Case Builder script. |
| 0:28–0:30 | **Case Closed** | "Your Deadline Radar runs tomorrow at 8am." AI prompt card. Use Submit Ready for Devpost on Sunday. |

The live demo runs ≈0:03–0:25. Participants who fall behind can still run everything later, because the README walks through each tool in 2 minutes.

---

## 4. AI prompt card (`AI_PROMPT.md`)
For chores the toolkit doesn't cover:
> Write a [Python/PowerShell/Bash] script that automates: **[task]**. Structure it as TRIGGER, INSPECT, DECIDE, ACT, VERIFY sections. Default to preview mode; only change files with `--apply`. Never delete files. Log every change so it can be undone. Explain each line in a comment.

**Lesson:** AI can write it, but you need to understand the loop to check it before you run it on your real files.

---

## 5. Repo layout

```
ugahacks12-automation-workshop/
├─ README.md               # UH12 banner; quickstart per OS; one section per tool
├─ byte.py                 # setup | toolkit | schedule | build | quests
├─ shell/
│  ├─ windows/  study_mode.ps1  downloads_rescue.ps1  semester_setup.ps1
│  └─ mac/      study_mode.sh   downloads_rescue.sh   semester_setup.sh
├─ tools/      class_sorter.py  deadline_radar.py  submit_ready.py  backup_vault.py
├─ toolkit/    theme.py  config.py  undo.py  schedule.py  notify.py  templates/
├─ practice/               # generated fake Downloads + sample eLC .ics (reset-able)
├─ CHALLENGES.md  AI_PROMPT.md  solutions/
├─ assets/brand/           # Byte, UH12 logo, palette (already copied in)
├─ my_config.example.json  # my_config.json itself is git-ignored
└─ .devcontainer/          # Codespaces fallback
```

The tools use only Python's standard library. `rich` and `questionary` make `byte.py` look nice, and there's a plain-text fallback if they aren't installed. Tested on Windows PowerShell 5.1, macOS zsh, and Python 3.9+.

---

## 6. Design system (official, from your brand zip)

| Name | Hex | Terminal / HTML use |
|---|---|---|
| Ink | `#0D1E2E` | dark panels, text on paper |
| Paper | `#F7F4E5` | panel backgrounds |
| Gold | `#F8C62C` | caution-tape banners, highlights |
| Brick | `#9B3D35` | 🔴 urgent, "CLASSIFIED" stamps |
| Board green | `#1E502A` | 🟢 success, "CASE CLOSED" |
| Tape teal | `#52959E` | info, prompts |
| Plum | `#732454` | key actions |
| Sepia | `#653215` | headings |

- **Fonts:** Drunken Hour for the logo and slide titles; Courier Prime for everything else.
- **Assets** in `assets/brand/`: the detective Byte, the wide logo, the palette sheet, and 6 generic Byte drawings (one per tool).
- **Motifs:** a "CASE 0X // UGAHACKS 12" header on every panel and slide, caution tape, and a "CASE CLOSED" stamp when a run succeeds.

---

## 7. Build order
1. `config.py`, `undo.py`, practice-folder generator, `theme.py`
2. Shell tools ×3 (Windows + Mac versions)
3. Python tools: Class Sorter → Deadline Radar → Submit Ready → Backup Vault
4. `byte.py`: setup, toolkit menu, schedule/unschedule
5. Case Builder + templates; tests confirming every generated script runs
6. README, CHALLENGES, AI_PROMPT, solutions, devcontainer
7. Timed dry run on Windows and Mac; restyle the Slides deck

## Still open
- Workshop date; repo name
- A Mac for testing (otherwise GitHub's automated tests can run on a Mac)
- Confirm the eLC calendar Subscribe option works for students on UGA's eLC. It's documented, but someone should click through it once with a real account.
