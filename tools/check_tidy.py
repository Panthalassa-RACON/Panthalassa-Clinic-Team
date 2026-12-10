"""Check that folders are tidy enough for a person or an agent to use. Reads only; changes nothing.

    python tools/check_tidy.py                      whole repository
    python tools/check_tidy.py radar_test vco       only these folders

Written 9 Dec 2026 (Sofia, with Claude) for design/tidy_up_round_1_sorin.md. Uses only Python and git. It cannot tell whether a
README is right, only that it exists and that the files it names are there.
"""
import collections
import fnmatch
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NO_README_NEEDED = {"docs", "site", "tools", "review", ".github", "presentations", "animations"}
EMPTY_BLOB = "e69de29bb2d1d6434b8b29ae775ad8c2e48c5391"
LOOSE_LIMIT = 40          # a folder with more loose files than this must name each of them in its README (patterns count)


def tracked():
    out = subprocess.run(["git", "ls-files", "-s", "-z"], cwd=ROOT, capture_output=True, check=True).stdout.decode("utf-8")
    files = {}
    for rec in filter(None, out.split("\0")):
        meta, name = rec.split("\t", 1)
        if (ROOT / name).exists():
            files[name] = meta.split()[1]
    return files


def patterns(text):
    """File names and patterns written in backticks in a README."""
    return [t.strip() for t in re.findall(r"`([^`\n]+)`", text)]


def main():
    only = [a.rstrip("/\\") for a in sys.argv[1:]]
    files = {f: h for f, h in tracked().items() if not f.startswith("docs/")}
    mine = [f for f in files if not only or f.split("/")[0] in only]
    bad = collections.defaultdict(list)

    for d in sorted({f.split("/")[0] for f in mine if "/" in f} - NO_README_NEEDED):
        readme = ROOT / d / "README.md"
        if not readme.exists():
            subs = {f.split("/")[1] if f.count("/") > 1 else "" for f in mine if f.startswith(d + "/")}
            if "" in subs or any(not (ROOT / d / s / "README.md").exists() for s in subs):
                bad["no README.md"].append(d + "/")
            continue
        text = readme.read_text(encoding="utf-8")
        if not re.search(r"\b20\d\d\b", text):
            bad["README.md gives no date"].append(d + "/")
        if "raw data" not in text.lower():
            bad["README.md does not say where raw data is"].append(d + "/")
        loose = [f.split("/", 1)[1] for f in mine if f.startswith(d + "/") and f.count("/") == 1 and not f.endswith("README.md")]
        if len(loose) > LOOSE_LIMIT:
            pats = [q for q in patterns(text) if q.strip("*") not in ("", ".py", ".csv", ".png")]
            bad["loose file not named in its README.md"] += [f"{d}/{f}" for f in loose if not any(fnmatch.fnmatch(f, q) for q in pats)]

    for f in mine:
        if re.search(r"(^|/)(GOOD|BAD|COMPARISON)_", f):
            bad["bare GOOD_/BAD_/COMPARISON_ name"].append(f)
        if " " in f:
            bad["space in the name"].append(f)
        if files[f] == EMPTY_BLOB and not f.endswith(("__init__.py", ".gitkeep")):
            bad["empty file"].append(f)
        if f.split("/")[0] in ("data", "measurements"):
            bad["folder to dissolve into the part folders"].append(f)

    same = collections.defaultdict(list)
    for f, h in files.items():
        if h != EMPTY_BLOB and (ROOT / f).stat().st_size > 50_000:
            same[h].append(f)
    bad["same file twice"] += [" = ".join(v) for v in same.values() if len(v) > 1 and set(v) & set(mine)]

    if not only:
        for name, path in json.loads((ROOT / "site" / "images.json").read_text(encoding="utf-8")).items():
            if path not in files:
                bad["site/images.json points at a missing file"].append(f"{name} -> {path}")

    total = sum(map(len, bad.values()))
    for what, where in bad.items():
        if where:
            print(f"\n{what}: {len(where)}")
            print("\n".join("   " + w for w in where[:12]) + (f"\n   ... and {len(where) - 12} more" if len(where) > 12 else ""))
    print(f"\n{total} to fix" if total else "Tidy.")
    sys.exit(1 if total else 0)


if __name__ == "__main__":
    main()
