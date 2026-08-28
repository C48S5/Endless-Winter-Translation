"""One-off MTL artifact cleanup across all chapters.

Replaces direct Chinese-calque phrasings that survived translation.
Populate REPLACEMENTS as calques are caught in review.
"""
from pathlib import Path
import glob

REPLACEMENTS = [
    # ("Chapter_0001.md", "original calque", "clean English"),
]

def main():
    if not REPLACEMENTS:
        print("No replacements registered. Populate REPLACEMENTS as MTL calques are caught in review.")
        return
    total = 0
    files_changed = set()
    for fn_pat, old, new in REPLACEMENTS:
        for fn in glob.glob(fn_pat):
            p = Path(fn)
            text = p.read_text(encoding="utf-8")
            if old in text:
                p.write_text(text.replace(old, new), encoding="utf-8")
                total += 1
                files_changed.add(fn)
                print(f"  [ok] {fn}: 1 fix")
            else:
                print(f"  [skip] {fn}: source string not found")
    print(f"\nTotal: {total} MTL artifacts cleaned across {len(files_changed)} files.")

if __name__ == "__main__":
    main()
