#!/usr/bin/env bash
# SEMESTER SETUP  //  Byte's Student Toolkit  //  CASE 03  //  UGAHacks 12
# Makes a folder for every class, each with Lectures / Homework / Exams / Notes.
#
# HOW TO RUN (from the repo folder):
#   bash shell/mac/semester_setup.sh
#   bash shell/mac/semester_setup.sh CSCI-1302 MATH-2250     use these classes instead of the list below
#   bash shell/mac/semester_setup.sh --practice              build it inside the practice folder
# Safe to run again: folders that already exist are left alone. Nothing is deleted.

# ================= YOUR SETTINGS (edit me!) =================
MY_CLASSES="CSCI-1302 MATH-2250 ENGL-1102"
CLASSES_ROOT="$HOME/Classes"
SUBFOLDERS="Lectures Homework Exams Notes"
# =============================================================

REPO_ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
CUSTOM=""; OPEN=1; SEMESTER=""
while [ $# -gt 0 ]; do
  case "$1" in
    --practice) CLASSES_ROOT="$REPO_ROOT/practice/Classes" ;;
    --semester) shift; SEMESTER="$1" ;;
    --no-open)  OPEN=0 ;;
    -h|--help)  sed -n '2,9p' "$0"; exit 0 ;;
    -*) echo "Unknown option: $1 (try --help)"; exit 1 ;;
    *)  CUSTOM="$CUSTOM $1" ;;
  esac
  shift
done
[ -n "$CUSTOM" ] && MY_CLASSES="$CUSTOM"

# Work out the semester from today's date: Jan-May Spring, Jun-Jul Summer, Aug-Dec Fall
if [ -z "$SEMESTER" ]; then
  month=$(date +%m); month=${month#0}
  if [ "$month" -le 5 ]; then season=Spring; elif [ "$month" -le 7 ]; then season=Summer; else season=Fall; fi
  SEMESTER="$season-$(date +%Y)"
fi
SEMESTER_DIR="$CLASSES_ROOT/$SEMESTER"

if [ -t 1 ]; then TAPE=$'\033[30;43m'; OK=$'\033[97;42m'; CYAN=$'\033[36m'; RESET=$'\033[0m'; fi
echo
echo "${TAPE} CASE 03 // UGAHACKS 12 ${RESET}  Semester Setup  ->  $SEMESTER_DIR"
echo

# STEP 1: TRIGGER - run once at the start of each semester
# STEP 2: INSPECT - which class folders already exist?
# STEP 3: DECIDE  - every class needs every subfolder
# STEP 4: ACT     - create only what's missing
made=0; existing=0
for class in $MY_CLASSES; do
  for sub in $SUBFOLDERS; do
    dir="$SEMESTER_DIR/$class/$sub"
    if [ -d "$dir" ]; then
      existing=$((existing + 1))
    else
      mkdir -p "$dir" && made=$((made + 1))
    fi
  done
  echo "${CYAN}  [OK] $class/  ($SUBFOLDERS)${RESET}"
done

# STEP 5: VERIFY
echo
echo "${OK} CASE CLOSED ${RESET}  $made new folders, $existing already there."
if [ "$OPEN" -eq 1 ] && command -v open >/dev/null 2>&1; then open "$SEMESTER_DIR"; fi
