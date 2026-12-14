# Side Quest solutions

## 2. `.heic` → its own folder
**PowerShell** (`shell/windows/downloads_rescue.ps1`, settings block): remove `".heic"` from `"Images"` and add a line:
```powershell
    "iPhone Photos" = @(".heic")
```
**Bash** (`shell/mac/downloads_rescue.sh`, inside `folder_for`): add above the `png|jpg...` line:
```bash
    heic)                                           echo "iPhone Photos" ;;
```

## 4. Resumes → Career (name rules beat extension rules)
**PowerShell**, in `Get-Folder`, right under the Screenshot check:
```powershell
    if ($file.Name -match "resume|cv") { return "Career" }
```
**Bash**, in `folder_for`, add to the first `case`:
```bash
    *[Rr]esume*|*[Cc][Vv]*) echo "Career"; return ;;
```
Order matters: these checks run first, so `resume_final.pdf` goes to Career, not Documents.

## 5. deadlines.csv
```csv
course,title,due
Career,Google internship application,2027-02-20 23:59
Club,ACM meeting,2027-02-10 18:00
```
Then in `my_config.json`: `"deadlines_csv": "C:/Users/you/Documents/deadlines.csv"` (Mac: `"~/Documents/deadlines.csv"`).

## 9. Deadline Radar → todo.md
In `tools/deadline_radar.py`, at the end of `main()` (before STEP 5):
```python
    todo = Path.home() / "Desktop" / "todo.md"
    lines = ["# This week\n"] + [f"- [ ] {e['title']} ({e['due']:%a %I:%M %p})" for e in window]
    todo.write_text("\n".join(lines) + "\n", encoding="utf-8")
    out(f"Wrote {todo}")
```
