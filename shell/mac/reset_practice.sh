#!/usr/bin/env bash
# Rebuild the practice Downloads folder so you can try the tools again.
# Only touches the repo's practice/ folder - never your real files.
#   bash shell/mac/reset_practice.sh
# (python3 byte.py reset does the same thing, plus the Python tools' practice files)
REPO_ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
rm -rf "$REPO_ROOT/practice/Downloads" "$REPO_ROOT/practice/Classes"
mkdir -p "$REPO_ROOT/practice"
cp -R "$REPO_ROOT/practice_seed/Downloads" "$REPO_ROOT/practice/Downloads"
echo "Practice Downloads folder is fresh: $REPO_ROOT/practice/Downloads"
