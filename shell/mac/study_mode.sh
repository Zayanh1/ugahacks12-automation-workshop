#!/usr/bin/env bash
# STUDY MODE  //  Byte's Student Toolkit  //  CASE 01  //  UGAHacks 12
# Opens everything you need to study, then runs a focus timer (Pomodoro)
# that tells you out loud when to take a break.
#
# HOW TO RUN (from the repo folder):
#   bash shell/mac/study_mode.sh
#   bash shell/mac/study_mode.sh --demo                       15-second rounds, for showing it off
#   bash shell/mac/study_mode.sh --rounds 2 --focus 50 --break 10
#   bash shell/mac/study_mode.sh --no-links                   just the timer
# Stop any time with Ctrl+C.

# ================= YOUR SETTINGS (edit me!) =================
STUDY_LINKS="
https://uga.view.usg.edu
https://outlook.office.com/mail/
https://ugahacks.com
"
# ^ one link per line: add Notion, a class Discord, a lo-fi playlist...
VOICE=1   # set to 0 for a silent library session
# =============================================================

ROUNDS=4; FOCUS_SECS=$((25 * 60)); BREAK_SECS=$((5 * 60)); LINKS=1
while [ $# -gt 0 ]; do
  case "$1" in
    --rounds)   shift; ROUNDS="$1" ;;
    --focus)    shift; FOCUS_SECS=$(($1 * 60)) ;;
    --break)    shift; BREAK_SECS=$(($1 * 60)) ;;
    --demo)     ROUNDS=1; FOCUS_SECS=15; BREAK_SECS=6 ;;
    --no-links) LINKS=0 ;;
    -h|--help)  sed -n '2,11p' "$0"; exit 0 ;;
    *) echo "Unknown option: $1 (try --help)"; exit 1 ;;
  esac
  shift
done

if [ -t 1 ]; then TAPE=$'\033[30;43m'; OK=$'\033[97;42m'; GOLD=$'\033[33m'; CYAN=$'\033[36m'; RESET=$'\033[0m'; fi

say_it() {
  echo "${GOLD}  Byte: $1${RESET}"
  if [ "$VOICE" -eq 1 ] && command -v say >/dev/null 2>&1; then say "$1"; fi
}

notify() {
  if command -v osascript >/dev/null 2>&1; then
    osascript -e "display notification \"$2\" with title \"$1\"" >/dev/null 2>&1
  elif command -v notify-send >/dev/null 2>&1; then
    notify-send "$1" "$2"
  fi
}

open_link() {
  if command -v open >/dev/null 2>&1; then open "$1"
  elif command -v xdg-open >/dev/null 2>&1; then xdg-open "$1" >/dev/null 2>&1
  else echo "    (open this yourself: $1)"; fi
}

countdown() {   # countdown LABEL SECONDS  -> a live progress bar
  label="$1"; total="$2"; left="$2"
  while [ "$left" -gt 0 ]; do
    done_blocks=$(( 30 * (total - left) / total ))
    bar="$(printf '%*s' "$done_blocks" '' | tr ' ' '#')$(printf '%*s' $((30 - done_blocks)) '' | tr ' ' '.')"
    printf '\r  %-22s [%s] %02d:%02d left ' "$label" "$bar" $((left / 60)) $((left % 60))
    sleep 1
    left=$((left - 1))
  done
  printf '\r  %-22s [%s] done!          \n' "$label" "$(printf '%*s' 30 '' | tr ' ' '#')"
}

echo
echo "${TAPE} CASE 01 // UGAHACKS 12 ${RESET}  Study Mode: $ROUNDS rounds"
echo

# STEP 1: TRIGGER - you ran it (or byte.py scheduled it before your study block)
# STEP 2: INSPECT - your list of study links (top of this file)
# STEP 3: DECIDE  - open them all, then alternate focus and break
# STEP 4: ACT
if [ "$LINKS" -eq 1 ]; then
  for url in $STUDY_LINKS; do
    open_link "$url"
    echo "${CYAN}  [OPENED] $url${RESET}"
  done
fi
say_it "Study mode on. Good luck, detective."

round=1
while [ "$round" -le "$ROUNDS" ]; do
  countdown "FOCUS round $round/$ROUNDS" "$FOCUS_SECS"
  if [ "$round" -lt "$ROUNDS" ]; then
    notify "Byte says: break time" "Round $round done. Stand up, drink water."
    say_it "Break time. Round $round of $ROUNDS is done."
    countdown "BREAK" "$BREAK_SECS"
    say_it "Back to work. Round $((round + 1)) starts now."
  fi
  round=$((round + 1))
done

# STEP 5: VERIFY - tell you it's over
notify "Byte says: case closed" "$ROUNDS focus rounds done."
say_it "Study session complete. Case closed."
echo
echo "${OK} CASE CLOSED ${RESET}  $ROUNDS focus rounds done."
