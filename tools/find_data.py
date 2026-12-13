"""Find data files by what they hold. Every word must appear somewhere in the file's row of DATA_INDEX.csv (path, part, what, setup, columns).

    python tools/find_data.py phase detector lookup          # current data only
    python tools/find_data.py vco freq vt --all              # also superseded, history and do-not-use files
    python tools/find_data.py racon delay_us --columns       # show the columns too
    python tools/find_data.py --parts                        # how many files each part has

From Python: from find_data import find; rows = find("vco", "vt")
"""
import csv, sys
from collections import Counter
from itertools import groupby
from pathlib import Path

INDEX = Path(__file__).resolve().parent.parent / "DATA_INDEX.csv"


def find(*words, every=False):
    """Rows of DATA_INDEX.csv (as dicts) that contain every word."""
    rows = csv.DictReader(open(INDEX, encoding="utf8", newline=""))
    return [r for r in rows if (every or r["use"] == "current") and all(w.lower() in " ".join(r.values()).lower() for w in words)]


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf8")
    flags, words = {a for a in sys.argv[1:] if a.startswith("--")}, [a for a in sys.argv[1:] if not a.startswith("--")]
    if "--parts" in flags:
        for part, n in sorted(Counter(r["part"] for r in find(every=True)).items()): print(f"{n:5d}  {part}")
        sys.exit()
    if not words: sys.exit(__doc__)
    hits = find(*words, every="--all" in flags)
    key = lambda r: (r["what"], r["use"], r["file"].rpartition("/")[0])
    for _, same in groupby(hits, key):
        r, *more = same
        size = r["rows"] + " rows" if r["rows"] else f"{int(r['bytes']):,} bytes" if r["bytes"].isdigit() else r["bytes"]
        print(f"{r['file']}" + (f"   (+ {len(more)} more like it in this folder)" if more else ""))
        print(f"    [{', '.join(x for x in (r['use'], r['where'], r['date'], size) if x)}] {r['what']}\n    setup: {r['setup']}")
        if "--columns" in flags: print(f"    columns: {r['columns']}")
    hidden = len(find(*words, every=True)) - len(hits)
    print(f"{len(hits)} files" + (f"; {hidden} more are superseded, history or not to be used (--all shows them)" if hidden else ""))
