# The AI prompt card

The toolkit doesn't cover every chore. For the rest, have an AI write the script, using this prompt so you get something safe and readable.
(`python byte.py build` → *Something else* fills this in for you.)

```
Write a [Python / PowerShell / Bash] script that automates this: [describe the chore in one sentence].

Requirements:
- Organize it in 5 clearly labeled sections: STEP 1 TRIGGER, STEP 2 INSPECT,
  STEP 3 DECIDE, STEP 4 ACT, STEP 5 VERIFY.
- By default it only PREVIEWS (prints what it would do). It only changes files
  when run with --apply.
- It must never delete files, and never overwrite a file (add " (1)" instead).
- It may only touch files inside: [folder]
- Log every change to an undo file and support --undo.
- Put the settings I might change (folders, rules) at the top.
- Explain each line with a short comment for a beginner.
```

## Before you run what it gives you
1. **Find the 5 steps.** If you can't tell where it DECIDES and where it ACTS, ask it to explain.
2. **Check the folder.** Make sure it only touches the folder you gave it.
3. **Look for deletes.** Search for `delete`, `remove`, `rm`, `Remove-Item` or `unlink`.
4. **Preview first.** Run it without `--apply` and read every line it prints.
5. **Try it on a copy.** Use the practice folder before your real files.

The AI writes the code, but you're the one who checks it.
