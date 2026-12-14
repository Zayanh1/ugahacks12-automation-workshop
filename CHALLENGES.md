# Side Quests

Pick one. Stuck? Peek at [solutions/SOLUTIONS.md](solutions/SOLUTIONS.md).

## Quick (2 minutes)
1. **Your links.** Open `study_mode.ps1` / `study_mode.sh` and change the links at the top to the sites *you* open every day. Run it again.
2. **A new rule.** In `downloads_rescue`, make `.heic` iPhone photos go to a new `iPhone Photos` folder instead of `Images`.
3. **A new class.** Add a class to `my_config.json` (or rerun `python byte.py setup`) with a keyword your professor always uses in file names.

## Medium (5 minutes)
4. **Resumes.** Make Downloads Rescue send anything with `resume` or `cv` in the name to a `Career` folder. *(Hint: it has to be checked before the extension rules.)*
5. **Not on eLC.** Create a `deadlines.csv` for club meetings or internship deadlines and point `"deadlines_csv"` at it in `my_config.json`.
6. **Schedule it.** `python byte.py schedule` → Deadline Radar every morning. Then find it in Task Scheduler (Windows) or `~/Library/LaunchAgents` (Mac).

## Detective level
7. **Live stakeout.** Run `python tools/class_sorter.py --watch --apply --practice`, then copy a file named `csci1302_hw9.pdf` into `practice/Downloads`. It should disappear into the right folder within a few seconds.
8. **Your own automation.** `python byte.py build`, then open the script it wrote and change STEP 3 by hand. Run the preview, then `--apply`.
9. **To-do list.** Make Deadline Radar also write the week's deadlines to `todo.md` as a checklist (`- [ ] HW4 (Tue 11:59 PM)`).
10. **Use it this weekend.** Run Submit Ready on your hackathon project before you upload to Devpost.
