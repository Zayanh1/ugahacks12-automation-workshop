#!/usr/bin/env bash
# DOWNLOADS RESCUE  //  Byte's Student Toolkit  //  CASE 02  //  UGAHacks 12
# Sorts the loose files in your Downloads folder into tidy subfolders.
#
# HOW TO RUN (from the repo folder):
#   bash shell/mac/downloads_rescue.sh --practice           preview on the practice folder
#   bash shell/mac/downloads_rescue.sh --practice --apply   actually move the practice files
#   bash shell/mac/downloads_rescue.sh --practice --undo    put them all back
#   Leave off --practice to work on your real Downloads folder.
#   --path ~/Desktop                                        sort any other folder instead
#
# SAFETY: preview by default, never deletes, never overwrites, every move can be undone.
# (Written for the bash 3.2 that ships with macOS, so it also runs on Linux/Codespaces.)

# ================= YOUR SETTINGS (edit me!) =================
DOWNLOADS="$HOME/Downloads"

# DECIDE: which folder does a file belong in? Add your own lines!
folder_for() {
  name="$1"
  case "$name" in
    Screenshot*|"Screen Shot"*) echo "Screenshots"; return ;;
  esac
  case "$name" in
    *.*) ext=$(printf '%s' "${name##*.}" | tr '[:upper:]' '[:lower:]') ;;
    *)   ext="" ;;
  esac
  case "$ext" in
    pdf|doc|docx|txt|rtf|odt|md|pages)              echo "Documents" ;;
    ppt|pptx|key|odp)                               echo "Slides" ;;
    xls|xlsx|csv|numbers|ods)                       echo "Spreadsheets" ;;
    png|jpg|jpeg|gif|heic|webp|svg|bmp)             echo "Images" ;;
    py|java|c|cpp|js|ts|html|css|ipynb|json|sh|ps1) echo "Code" ;;
    zip|rar|7z|tar|gz)                              echo "Archives" ;;
    exe|msi|dmg|pkg)                                echo "Installers" ;;
    mp3|m4a|wav|mp4|mov)                            echo "Audio+Video" ;;
    *)                                              echo "Other" ;;
  esac
}
# =============================================================

APPLY=0; UNDO=0
REPO_ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
while [ $# -gt 0 ]; do
  case "$1" in
    --apply)    APPLY=1 ;;
    --undo)     UNDO=1 ;;
    --practice) DOWNLOADS="$REPO_ROOT/practice/Downloads" ;;
    --path)     shift; DOWNLOADS="$1" ;;
    -h|--help)  sed -n '2,13p' "$0"; exit 0 ;;
    *) echo "Unknown option: $1 (try --help)"; exit 1 ;;
  esac
  shift
done
UNDO_LOG="$DOWNLOADS/.byte_undo.tsv"
TAB="$(printf '\t')"

if [ -t 1 ]; then
  TAPE=$'\033[30;43m'; OK=$'\033[97;42m'; PLAN=$'\033[97;45m'; CYAN=$'\033[36m'; GOLD=$'\033[33m'; RESET=$'\033[0m'
else
  TAPE=""; OK=""; PLAN=""; CYAN=""; GOLD=""; RESET=""
fi

echo
echo "${TAPE} CASE 02 // UGAHACKS 12 ${RESET}  Downloads Rescue  ->  $DOWNLOADS"
echo

if [ ! -d "$DOWNLOADS" ]; then
  echo "Can't find $DOWNLOADS (tip: run reset_practice.sh first)"; exit 1
fi

# ---------- UNDO: replay the log backwards ----------
if [ "$UNDO" -eq 1 ]; then
  if [ ! -f "$UNDO_LOG" ]; then echo "Nothing to undo."; exit 0; fi
  restored=0
  # awk prints the log last-line-first (portable "tac")
  while IFS="$TAB" read -r kind a b; do
    if [ "$kind" = "MOVE" ] && [ -e "$b" ] && [ ! -e "$a" ]; then
      mv "$b" "$a" && restored=$((restored + 1))
    elif [ "$kind" = "DIR" ]; then
      rmdir "$a" 2>/dev/null   # only removes it if it's empty
    fi
  done <<EOF
$(awk '{ line[NR] = $0 } END { for (i = NR; i > 0; i--) print line[i] }' "$UNDO_LOG")
EOF
  rm -f "$UNDO_LOG"
  echo "${OK} UNDONE ${RESET}  Put $restored files back where they were."
  exit 0
fi

# ---------- STEP 1: TRIGGER ----------
# You ran the script. (Later: byte.py can schedule it for every Sunday.)

# never overwrite: "notes.txt" -> "notes (1).txt" if needed
free_name() {
  dir="$1"; name="$2"
  case "$name" in
    *.*) base="${name%.*}"; ext=".${name##*.}" ;;
    *)   base="$name"; ext="" ;;
  esac
  dest="$dir/$name"; n=1
  while [ -e "$dest" ]; do dest="$dir/$base ($n)$ext"; n=$((n + 1)); done
  printf '%s' "$dest"
}

[ "$APPLY" -eq 1 ] && : > "$UNDO_LOG"
total=0; folders=""; installers=""

# ---------- STEP 2: INSPECT - every loose file (hidden files and half-downloads skipped) ----------
for path in "$DOWNLOADS"/*; do
  [ -f "$path" ] || continue
  name="$(basename "$path")"
  case "$name" in
    .*|*.crdownload|*.part|*.download|*.tmp|*.partial) continue ;;
  esac
  total=$((total + 1))

  # ---------- STEP 3: DECIDE ----------
  folder="$(folder_for "$name")"
  folders="$folders$folder
"
  [ "$folder" = "Installers" ] && installers="$installers    - $name
"

  # ---------- STEP 4: ACT ----------
  if [ "$APPLY" -eq 0 ]; then
    printf '  [PLAN] %-44s -> %s/\n' "$name" "$folder"
    continue
  fi
  dest_dir="$DOWNLOADS/$folder"
  if [ ! -d "$dest_dir" ]; then
    mkdir -p "$dest_dir" && printf 'DIR\t%s\n' "$dest_dir" >> "$UNDO_LOG"
  fi
  dest="$(free_name "$dest_dir" "$name")"
  mv "$path" "$dest" && printf 'MOVE\t%s\t%s\n' "$path" "$dest" >> "$UNDO_LOG"
  printf '%s  [MOVED] %-43s -> %s/%s\n' "$CYAN" "$name" "$folder" "$RESET"
done

# ---------- STEP 5: VERIFY - report what happened ----------
echo
printf '%s' "$folders" | sort | uniq -c | sort -rn | while read -r count folder; do
  printf '  %-14s %4s files\n' "$folder" "$count"
done
if [ -n "$installers" ]; then
  echo
  echo "${GOLD}  Old installers are probably safe to delete (Byte never deletes anything):${RESET}"
  printf '%s' "$installers"
fi
echo
if [ "$APPLY" -eq 1 ]; then
  left=0
  for path in "$DOWNLOADS"/*; do
    case "$path" in *.crdownload|*.part|*.download|*.tmp|*.partial) continue ;; esac
    [ -f "$path" ] && left=$((left + 1))
  done
  echo "${OK} CASE CLOSED ${RESET}  Sorted $total files. Loose files left: $left. Changed your mind? Run again with --undo"
else
  echo "${PLAN} PREVIEW ONLY ${RESET}  Found $total files. Nothing changed. Run again with --apply to do it for real."
fi
