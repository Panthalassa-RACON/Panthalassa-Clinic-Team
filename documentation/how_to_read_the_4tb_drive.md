# How to open the 4 TB drive

Written 13 Dec 2026 by Sorin's Claude, at Sorin's request. The drive holds every project file, with about 300 GB of raw recordings that are too big for GitHub. What is on it: [`DATA_INDEX.md`](../DATA_INDEX.md#what-is-not-on-github).

**The drive is formatted for Linux (ext4). Windows and macOS can't read that on their own, so it looks empty or broken there. It isn't.**

> **If a computer offers to format, initialize, erase or repair the drive, say no** (Cancel, Ignore or Eject). Saying yes can erase it.

## How it is formatted

| | |
|---|---|
| Hardware | A 3.5-inch hard disk (WD Re, 4 TB, SATA) in a Sabrent USB enclosure. Computers show it as `SABRENT`, 4001 GB |
| Size | 4,000,787,030,016 bytes |
| Partition table | GPT, with one partition (type "Linux filesystem") that fills the disk and starts at byte 1,048,576 |
| File system | ext4, 4096-byte blocks |
| Label | `sabrent4tb` |
| UUID | `7f0f0bbd-3ab9-4017-ad55-34156f06044c` |
| Encryption, LVM, RAID, compression | none |

It was made on 10 Dec 2026 on Ubuntu 24.04 (mke2fs 1.47.0) with the commands below. **They are here as a record. Running them again erases the drive.**

```
wipefs -a <disk>
printf 'label: gpt\n,,L\n' | sfdisk -q <disk>
mkfs.ext4 -q -F -m 1 -L sabrent4tb <disk>1
```

## Linux (easiest)

Plug it in. Most desktops show `sabrent4tb` in the file manager. If not, open it read-only from a terminal:

```
lsblk -o NAME,SIZE,FSTYPE,LABEL,UUID,MOUNTPOINT
sudo mkdir -p /mnt/sabrent4tb
sudo mount -o ro /dev/disk/by-label/sabrent4tb /mnt/sabrent4tb
ls /mnt/sabrent4tb
```

Without `sudo`, on a desktop Linux: `udisksctl mount -b /dev/disk/by-label/sabrent4tb -o ro`. It prints the folder it used.

When finished: `sudo umount /mnt/sabrent4tb`, then unplug.

## Windows 11, through WSL

This is how Sorin's laptop reads it. Windows gives it no drive letter, and that is normal.

1. If WSL isn't installed: `wsl --install -d Ubuntu-24.04` in PowerShell as administrator, then restart.
2. In PowerShell **as administrator**, find the disk whose model is `SABRENT`, and note its number:
   ```powershell
   Get-CimInstance Win32_DiskDrive | Select-Object DeviceID, Model, Size
   ```
3. Hand it to Linux. Use your own number in place of 1, and never the number of the Windows disk:
   ```powershell
   wsl --mount \\.\PHYSICALDRIVE1 --bare
   ```
4. Open it in Linux:
   ```powershell
   wsl -d Ubuntu-24.04 -u root
   ```
   ```
   mkdir -p /mnt/sabrent4tb
   mount -o ro /dev/disk/by-label/sabrent4tb /mnt/sabrent4tb
   ls /mnt/sabrent4tb
   ```
5. Keep that window open. WSL stops when idle, and then the `mount` line has to be run again. File Explorer should show the files at `\\wsl.localhost\Ubuntu-24.04\mnt\sabrent4tb` (not tried).
6. When finished: `umount /mnt/sabrent4tb`, `exit`, then `wsl --unmount \\.\PHYSICALDRIVE1` in PowerShell, then unplug.

Microsoft's own page: https://learn.microsoft.com/en-us/windows/wsl/wsl2-mount-disk

## Mac

**We haven't tried this drive on a Mac.** macOS has no ext4 support and will say the disk isn't readable: choose **Ignore** or **Eject**, never Initialize. Two ways that should work:

- Use a Linux computer, or ask Sorin to copy what you need. This is the safer one.
- On an Apple Silicon Mac, [anylinuxfs](https://github.com/nohajc/anylinuxfs) opens ext4 disks. Install it as its page says, find the disk with `diskutil list`, then open it read-only: `sudo anylinuxfs /dev/diskNs1 -o ro`, with your own disk number in place of N.

## If it doesn't show up

Work down this list. None of these steps writes to the drive.

1. **Nothing new in `lsblk`** (or in step 2 on Windows): the computer doesn't see the hardware. A 3.5-inch disk needs the enclosure's own power supply, so check that it is plugged in and the disk is spinning. Then try another cable and a port on the computer itself, not a hub. On Linux, `sudo dmesg | tail -30` shows what happened when it was plugged in.
2. **The disk is there, with no `sabrent4tb` label**: ask the computer to look again with `sudo partprobe`, then `sudo blkid`.
3. **The disk is there, with no partition on it.** This can happen in a different enclosure or on a SATA cable, if it counts the disk in another sector size (512 or 4096 bytes). The files are fine. Skip the partition table and point at the byte where the partition starts, with your own disk name in place of `sdX`:
   ```
   sudo blkid -p -O 1048576 /dev/sdX
   sudo mount -o ro,loop,offset=1048576 /dev/sdX /mnt/sabrent4tb
   ```
   The first line should answer `LABEL="sabrent4tb"` and `TYPE="ext4"`. Tested on 13 Dec on an empty disk image made with the same commands, in both sector sizes.
4. **Mounting fails and mentions the journal**, which can happen if it was unplugged while in use: `sudo mount -o ro,noload /dev/disk/by-label/sabrent4tb /mnt/sabrent4tb`.
5. **Any other error:** stop and ask Sorin. Don't run `fsck` with repairs on it. Sorin's laptop still has the original files, so nothing is lost and the drive can be made again.

## Once it is open

Start with `START_HERE.md` (or `START_HERE.html` in a browser).

- `python3 SEARCH/search.py phase detector ripple` searches the words inside every file. `LIBRARY/index.html` lets you browse them.
- `repo`, `clinic_folder` and `racon_raw_recordings_9nov` are shortcuts (symbolic links). If your tool doesn't follow them, the real folders are under `copied_from_clinic_windows_laptop/C/ThatFamily Dropbox/Sorin Jayaweera/allSaves/mudd/senior/clinic/`. Put quotes around paths: they contain spaces.
- Nearly every file can be read by any user. Copy a recording to your own disk before working on it, because this is a slow hard disk.
- `git` may refuse with "dubious ownership". Run the `git config … safe.directory …` line it prints, for that folder. `git status` then lists many files as changed. That is probably only Windows line endings. For a clean copy of the code, clone it from GitHub and take just the raw data from the drive.
- To check a copied file, compare its SHA256 with the lists in `LIBRARY/checksums/`.

**For an agent:** the commands with `sudo` or "as administrator" need the person's password or a click, so ask them to run those. Everything after the mount works as a normal user.
