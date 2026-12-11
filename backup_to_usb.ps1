# Copy all Panthalassa code and data to <Drive>:\panthalassa, data files first. Incremental: re-run any time; it never deletes on the backup.
#   powershell -File backup_to_usb.ps1 -Drive F
# racon_raw_9nov (276 GB raw racon recordings; C:\racon_raw, its duplicate, was deleted 11 Dec 2026) is copied whole if the drive has room, otherwise only meta.json and NOTES.txt.
param([Parameter(Mandatory)][string]$Drive)
$Src = 'C:\ThatFamily Dropbox\Sorin Jayaweera\allSaves\mudd\senior\clinic'
$Dst = "$($Drive.TrimEnd(':\'))`:\panthalassa"
$Log = "$Dst\backup_log.txt"
New-Item -ItemType Directory -Force $Dst | Out-Null
$o = '/E', '/R:2', '/W:2', '/FFT', '/NP', '/NDL', '/NFL', '/XD', 'racon_raw_9nov', "/LOG+:$Log"
robocopy $Src "$Dst\clinic" *.csv *.npy *.npz *.json *.c64 *.log *.s1p *.s2p *.mat *.txt *.md *.html @o | Out-Null
robocopy $Src "$Dst\clinic" @o | Out-Null
$raw = (Get-ChildItem "$Src\racon_raw_9nov" -Recurse -File | Measure-Object Length -Sum).Sum
$free = (Get-Volume -DriveLetter $Drive[0]).SizeRemaining
if ($free -gt $raw + 20GB) { robocopy "$Src\racon_raw_9nov" "$Dst\clinic\racon_raw_9nov" @o | Out-Null } else { robocopy "$Src\racon_raw_9nov" "$Dst\clinic\racon_raw_9nov" meta.json NOTES.txt @o | Out-Null }
Copy-Item "$Src\claude\FILE_LOCATIONS.html" $Dst -Force
"done $(Get-Date -Format 'yyyy-MM-dd HH:mm')" | Add-Content $Log
