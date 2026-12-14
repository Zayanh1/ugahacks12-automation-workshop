#!/usr/bin/env python3
"""
BACKUP VAULT  //  Byte's Student Toolkit  //  CASE 07  //  UGAHacks 12

Zips your Classes folder into your cloud drive (OneDrive, iCloud Drive or Google
Drive, whichever you have), so a dead laptop during finals isn't a disaster.
Keeps the newest few backups and removes older *Byte backups only*.

    python tools/backup_vault.py --practice      try it with practice folders
    python tools/backup_vault.py                 back up your real Classes folder
    python tools/backup_vault.py --list          see your backups
    (byte.py can schedule this every night)
"""
from __future__ import annotations

import argparse
import os
import sys
import zipfile
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from toolkit import config, theme  # noqa: E402
from toolkit.files import human_size, is_skippable  # noqa: E402
from toolkit.theme import esc, out, tag  # noqa: E402

PREFIX = "Classes_"  # only files named like this are ever cleaned up


def cloud_candidates() -> list[Path]:
    home = Path.home()
    found = []
    for var in ("OneDrive", "OneDriveConsumer", "OneDriveCommercial"):
        if os.environ.get(var):
            found.append(Path(os.environ[var]))
    found += sorted(home.glob("OneDrive*"))
    found += [home / "Library" / "Mobile Documents" / "com~apple~CloudDocs"]  # iCloud Drive
    cloud_storage = home / "Library" / "CloudStorage"
    if cloud_storage.exists():
        found += sorted(cloud_storage.glob("OneDrive*"))
        found += [p / "My Drive" for p in sorted(cloud_storage.glob("GoogleDrive*"))]
    found += [home / "Google Drive" / "My Drive", home / "Google Drive", Path("G:/My Drive")]
    return found


def detect_cloud() -> Path | None:
    for p in cloud_candidates():
        if p.is_dir():
            return p
    return None


def backups_in(vault: Path) -> list[Path]:
    return sorted(vault.glob(f"{PREFIX}*.zip"))


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(description="Back up your Classes folder to the cloud.")
    ap.add_argument("--practice", action="store_true")
    ap.add_argument("--list", action="store_true", help="list existing backups")
    args = ap.parse_args(argv)

    cfg = config.load(practice=args.practice)
    target_root = cfg["backup_to"] or detect_cloud()
    theme.case_header(7, "Backup Vault", f"{cfg['classes_root']}  ->  {target_root or '(no cloud drive found)'}")
    if not target_root:
        out("No OneDrive / iCloud Drive / Google Drive folder found on this computer.")
        out('Set "backup_to" in my_config.json to any folder (a USB drive works too).')
        sys.exit(1)
    vault = Path(target_root) / "Byte Backups"

    if args.list:
        for b in backups_in(vault):
            out(f"  {esc(b.name)}   {human_size(b.stat().st_size)}")
        return

    # STEP 1: TRIGGER - you ran it, or the nightly schedule did
    # STEP 2: INSPECT - is there anything to back up?
    source = cfg["classes_root"]
    if not source.is_dir():
        out(f"{tag('bad', 'MISSING')} {esc(source)} doesn't exist yet. Run Semester Setup first.")
        sys.exit(1)

    # STEP 3: DECIDE - a dated name, so every backup is kept separately
    vault.mkdir(parents=True, exist_ok=True)
    dest = vault / f"{PREFIX}{datetime.now():%Y-%m-%d_%H%M%S}.zip"

    # STEP 4: ACT - zip it
    count = 0
    with zipfile.ZipFile(dest, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(source.rglob("*")):
            if f.is_dir():
                z.write(f, Path(source.name) / f.relative_to(source))  # keeps empty folders too
            elif not is_skippable(f):
                z.write(f, Path(source.name) / f.relative_to(source))
                count += 1
    out(f"{tag('ok', 'SAVED')} {esc(dest.name)}  ({count} files, {human_size(dest.stat().st_size)})")

    old = backups_in(vault)[: -cfg["keep_backups"]] if cfg["keep_backups"] > 0 else []
    for b in old:
        b.unlink()
        out(f"{tag('info', 'TIDIED')} removed old backup {esc(b.name)}")

    # STEP 5: VERIFY - can we open the new zip?
    with zipfile.ZipFile(dest) as z:
        bad = z.testzip()
    if bad:
        out(f"{tag('bad', 'CHECK')} {esc(bad)} looks damaged in the zip - try again.")
        sys.exit(1)
    theme.case_closed(f"Backup verified. {len(backups_in(vault))} backups in {esc(vault)}")


if __name__ == "__main__":
    main()
