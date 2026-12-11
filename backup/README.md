# backup/: scripts that copy the clinic computer's data to the backup drive

Who and when: Sorin (with Claude), 18–20 Nov 2026. Committed 9 Dec 2026 (S2 in `REPO-STATUS.md`); before that they were only on
the clinic Windows computer. They read the clinic folder and write only to the backup drive (`D:\Panthalassa Backup`); nothing here
changes data in the repository.

| File | What it is |
|---|---|
| `organize_backup.py` | Files every Panthalassa file from the clinic folder into the backup drive by category (`data\<system>\<test>\`, `code\`, `notes\`, `datasheets\`, …) and writes `MAP.csv` (original path → place on the backup). Incremental; `--dry` only prints |
| `descriptions.py` | Setup and settings per test folder, used by `organize_backup.py` to write each folder's `TEST_DESCRIPTION.txt` |
| `live_backup.sh`, `live_backup_top.sh` | Copy files changed since a date to the backup drive every few minutes while a test runs (robocopy, read-only on the source); `_top` copies only top-level files so they don't wait behind the raw I/Q folders |
| `dry.txt` | Output of a `--dry` run of `organize_backup.py` (18 Nov): file counts per backup folder |
| `organize_run.log`, `organize_run2.log` | One line per run of `organize_backup.py`: files, test folders, unplaced files |
| `live_backup_run.log`, `live_backup_top_run.log` | One line per pass of the live backup scripts, 18–20 Nov |

At the repository root, from the same work: `backup_to_usb.ps1` (copies all code and data to `<Drive>:\panthalassa`, data files
first; copies `racon_raw_9nov` whole if the drive has room, otherwise its `meta.json` and `NOTES.txt`), `FILE_LOCATIONS.html` (every data set: place on the clinic computer,
place on the backup drive, size, setup; written 30 Nov 2026), and `racon_raw_md5.csv`, `racon_raw_md5_D_copy.txt` (MD5 of every
file in `C:\racon_raw` against `racon_raw_9nov` and against the copy on the D: drive: all identical).

Raw data: these scripts hold none. The raw data they copy is on the clinic Windows computer (the clinic folder, which holds the raw racon recordings in `racon_raw_9nov` since the duplicate `C:\racon_raw` was deleted on 11 Dec 2026 after a SHA256 check of all 24 files on 10 Dec), on the 4 TB backup drive, and
on `D:\Panthalassa Backup`. On 9 Dec 2026 Sorin noted that the backup drive is behind: some recent runs are only on the clinic computer.
