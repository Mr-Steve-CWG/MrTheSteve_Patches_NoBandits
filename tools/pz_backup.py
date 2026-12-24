"""Back up Project Zomboid saves to another drive after each session.

Copies only: the originals are never moved or changed.

Steam launch options (Project Zomboid > Properties):
    "C:\\Python314\\pythonw.exe" "C:\\Users\\steve\\dev\\MrTheSteve_Patches_NoBandits\\tools\\pz_backup.py" "D:\\PZBackups" %command%

Manual run (no game launch):
    python pz_backup.py D:\\PZBackups
"""
import ctypes
import logging
import os
import subprocess
import sys
import time
import zipfile
from datetime import datetime
from pathlib import Path

SAVES = Path.home() / "Zomboid" / "Saves"
LOG = Path.home() / "Zomboid" / "pz_backup.log"
KEEP = 10  # backups kept per save
GAME_EXE = "ProjectZomboid64.exe"


def game_running():
    if os.name != "nt":
        return False
    out = subprocess.run(
        ["tasklist", "/FI", f"IMAGENAME eq {GAME_EXE}", "/NH"],
        capture_output=True, text=True, errors="replace",
        creationflags=subprocess.CREATE_NO_WINDOW,
    ).stdout
    return GAME_EXE.lower() in out.lower()


def newest_mtime(folder):
    return max((p.stat().st_mtime for p in folder.rglob("*") if p.is_file()), default=0)


def backup_save(save, dest):
    """Zip one save if it changed since its last backup."""
    target = dest / save.parent.name / save.name
    target.mkdir(parents=True, exist_ok=True)
    old = sorted(target.glob("*.zip"))
    changed = newest_mtime(save)
    # Each zip's mtime is stamped with the save's mtime at backup time.
    if not changed or (old and changed <= old[-1].stat().st_mtime + 2):
        return

    final = target / f"{datetime.now():%Y-%m-%d_%H-%M-%S}.zip"
    partial = final.with_suffix(".partial")
    with zipfile.ZipFile(partial, "w", zipfile.ZIP_DEFLATED, compresslevel=1) as z:
        for f in save.rglob("*"):
            if f.is_file():
                z.write(f, f.relative_to(save.parent))
    os.utime(partial, (changed, changed))
    partial.replace(final)
    logging.info("Backed up %s -> %s", save.name, final)

    # Prune only after the new backup is safely written.
    for stale in sorted(target.glob("*.zip"))[:-KEEP]:
        stale.unlink()


def backup_all(dest):
    if not SAVES.is_dir():
        raise FileNotFoundError(f"Save folder not found: {SAVES}")
    for save in SAVES.glob("*/*"):
        if save.is_dir():
            backup_save(save, dest)


def main():
    if len(sys.argv) < 2:
        sys.exit("Usage: pz_backup.py <backup folder> [game command...]")
    dest, command = Path(sys.argv[1]), sys.argv[2:]
    LOG.parent.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(filename=LOG, level=logging.INFO,
                        format="%(asctime)s %(message)s")

    if command:
        subprocess.call(command)
        time.sleep(10)  # the launcher can exit before the game process shows up
        while game_running():
            time.sleep(5)
    elif game_running():
        sys.exit("Project Zomboid is running; quit it first.")

    try:
        backup_all(dest)
    except Exception as e:
        logging.exception("Backup failed")
        if os.name == "nt":
            ctypes.windll.user32.MessageBoxW(
                None, f"PZ save backup failed:\n{e}\n\nSee {LOG}", "PZ Backup", 0x30)
        sys.exit(1)


if __name__ == "__main__":
    main()
