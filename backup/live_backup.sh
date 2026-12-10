#!/bin/bash
# Copy a folder's files changed since a date to the backup drive every few minutes while a test runs (Sorin, 18 Nov: back up as you go).
# Read-only on the source: robocopy only reads, so the running test keeps writing undisturbed. A file busy at that moment is
# simply caught on the next pass. Usage: bash live_backup.sh <source dir> <dest dir> <YYYYMMDD since> <minutes> <stop file>
export MSYS_NO_PATHCONV=1   # keep Git Bash from turning robocopy's /switches into paths
SRC=$(cygpath -w "$1"); DST=$2; SINCE=$3; MIN=${4:-10}; STOP=$5
mkdir -p "$DST"; W=$(cygpath -w "$DST")
while true; do
  robocopy "$SRC" "$W" /E /XO /MAXAGE:$SINCE /R:1 /W:1 /NP /NDL /NFL /XD __pycache__ "/LOG+:$W\\live_backup_log.txt" > /dev/null
  r=$?; echo "$(date '+%H:%M:%S') pass done, robocopy exit $r (0 = nothing new, 1 = copied, 8 or more = failures)"
  [ -n "$STOP" ] && [ -f "$STOP" ] && { echo "stop file found: last pass done"; break; }
  sleep $((MIN * 60))
done
