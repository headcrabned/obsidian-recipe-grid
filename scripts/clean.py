#!/usr/bin/env python3
"""Tidy Google Keep import leftovers in a recipe note. Layout only: never rewords.
usage: clean.py note.md            print the cleaned note
       clean.py --audit FOLDER     dry run: confirm no words are lost in any note"""
import re, sys
from pathlib import Path

STAMP = re.compile(r"^\s*Created: \d{4}-\d\d-\d\d [\d:.]+\s+Updated: \d{4}-\d\d-\d\d [\d:.]+\s*$")
KEEP = re.compile(r"^\s*(?:\[?https://keep\.google\.com/#NOTE/\S+?\]?(?:\(https://keep\.google\.com/\S+\))?)\s*$")
HEAD = re.compile(r"^\*\s+(ingredients|directions|instructions|method|preparation)\s*:?\s*$", re.I)
NUMBER = re.compile(r"^\s*\*\s+(\d{1,2})\.\s*$")
BULLET = re.compile(r"^(\s*)\*\s+(.*)$")

def clean(md):
    lines = md.splitlines()
    if not any(STAMP.match(l) or KEEP.match(l) for l in lines):
        return md.strip()  # not a Keep import: leave it alone
    out, number = [], None
    for l in lines:
        if STAMP.match(l) or KEEP.match(l): continue
        if l.startswith("*") and HEAD.match(l):
            out += ["", "### " + HEAD.match(l)[1].capitalize(), ""]; number = None; continue
        if NUMBER.match(l): number = NUMBER.match(l)[1]; continue
        if re.match(r"^\s*\*\s*$", l): continue  # empty bullet
        m = BULLET.match(l)
        if m:
            text = re.sub(r"^▢\s*", "", m[2]).rstrip()
            mark = f"{number}." if number else "*"
            number = None
            l = f"{m[1]}{mark} {text}"
        out.append(l.rstrip())
    return re.sub(r"\n{3,}", "\n\n", "\n".join(out)).strip()

def tokens(md):
    kept = [l for l in md.splitlines() if not STAMP.match(l) and not KEEP.match(l)]
    return re.findall(r"\w+", "\n".join(kept).lower())

if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--audit":
        n = touched = 0; bad = []
        for p in Path(sys.argv[2]).rglob("*.md"):
            t = p.read_text(encoding="utf-8", errors="replace"); c = clean(t); n += 1
            touched += c != t.strip()
            if tokens(t) != tokens(c): bad.append(p.name)
        print(f"{n} notes, {touched} would be tidied, {len(bad)} with changed words", *bad[:8], sep="\n  ")
        sys.exit(bool(bad))
    if len(sys.argv) != 2: sys.exit(__doc__)
    print(clean(Path(sys.argv[1]).read_text(encoding="utf-8")))
