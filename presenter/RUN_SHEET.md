# Run sheet (presenter only)

Exact commands, in order. The full rationale is in [WORKSHOP_PLAN.md](WORKSHOP_PLAN.md).
Font size up, terminal on the left, Explorer/Finder showing `practice/Downloads` on the right.

## Before the room fills (T-15 min)
```powershell
python byte.py reset
python -m unittest discover tests      # everything green?
```
- QR code to the repo on screen. Wi-Fi password on the board.
- Test the speakers: `...\study_mode.ps1 -Demo` (the voice is the hook).

## 0:00 Hook: "How many files are in your Downloads?"
Have them guess, then run it. This one line is their first automation:
```powershell
(Get-ChildItem ~/Downloads).Count
```
```bash
ls ~/Downloads | wc -l
```
Write the 3 biggest numbers on the board.

## 0:03 Study Mode (Level 1, shell)
```powershell
powershell -ExecutionPolicy Bypass -File shell\windows\study_mode.ps1 -Demo
```
```bash
bash shell/mac/study_mode.sh --demo
```
Open the file and point at the **YOUR SETTINGS** block: "Change these links to yours. That's your first edit."

## 0:06 Downloads Rescue (Level 1, shell)
```powershell
powershell -ExecutionPolicy Bypass -File shell\windows\downloads_rescue.ps1 -Practice
powershell -ExecutionPolicy Bypass -File shell\windows\downloads_rescue.ps1 -Practice -Apply
powershell -ExecutionPolicy Bypass -File shell\windows\downloads_rescue.ps1 -Practice -Undo
powershell -ExecutionPolicy Bypass -File shell\windows\downloads_rescue.ps1          # REAL Downloads, preview only
```
Say: "Preview → Apply → Undo. Every tool works like that." Then have them preview their **real** Downloads.

## 0:10 The Loop (1 slide)
Put `downloads_rescue.ps1` and `downloads_rescue.sh` side by side and point at the STEP 1–5 comments.

## 0:11 Level up to Python
```powershell
powershell -ExecutionPolicy Bypass -File shell\windows\semester_setup.ps1 -Practice
python tools/class_sorter.py --practice
python tools/class_sorter.py --practice --apply
python tools/deadline_radar.py --practice
python tools/submit_ready.py --practice
```
Talking points:
- Class Sorter: "Semester Setup made the folders; Class Sorter fills them. Two automations chained."
- Deadline Radar: "This is sample data. Yours comes from eLC → Calendar → Subscribe."
- Submit Ready: "node_modules and your .env API key stayed out of the zip. Use this on Devpost Sunday."

## 0:17 Make it yours
```powershell
python byte.py
```
→ **Setup** (2 min, everyone) → **Schedule** → Deadline Radar 08:00.
Then **Case Builder**: take one idea from the board and build it live (Python, rules `.pdf -> PDFs`, `resume -> Career`). Then open the generated file and edit one rule **by hand**.
> **Teaching moment built into the practice files:** the preview sends `resume_final_FINAL.pdf` to **PDFs**, not Career, because the `.pdf` rule is checked first. Ask the room why. Swap the two rules in STEP 3, rerun, and now it lands in Career. "First match wins" is the whole idea of DECIDE.

## 0:25 Side Quests
`python byte.py quests`. Fast people help their neighbors.

## 0:28 Case closed
- "Your Deadline Radar runs tomorrow at 8am."
- AI prompt card (`AI_PROMPT.md`): "AI can write it, but you're the one who checks it."
- Repo link stays up.

## If something breaks
| Problem | Fix |
|---|---|
| "running scripts is disabled" | use the `powershell -ExecutionPolicy Bypass -File` form |
| `python` not found (Mac) | `python3` |
| No Python at all | GitHub → Code → Codespaces |
| Practice folder is a mess | `python byte.py reset` |
| Projector demo went wrong | `-Undo` / `--undo` is a feature, so show it off |
