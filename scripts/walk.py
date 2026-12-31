#!/usr/bin/env python3
"""Read a grid the way a cook does: first-column prep side by side, then left to right, one box at a time.
usage: walk.py recipe.json...      Shows only what the grid says, so gaps stand out."""
import json, re, sys
from pathlib import Path
import to_obsidian as ob

def boxes(rec):
    """Every step box in reading order: {id, table, col, do, cue, gets}. 'gets' is what the box touches on its left."""
    out = []
    for t in rec["tables"]:
        cells = [c for c in ob.rr.Layout(t["root"]).cells if c["data"] and c["kind"] != "ing"]
        ids = {}
        for c in sorted(cells, key=lambda c: (c["col"], c["row"])):
            n = c["data"]; ids[id(n)] = len(out) + 1
            gets = [f"{x.get('amt', '')} {x['name']}".strip() if ob.rr.is_leaf(x) else f"result of box {ids[id(x)]}" for x in n["in"]]
            out.append({"id": len(out) + 1, "table": t["title"], "col": c["col"], "do": n["do"], "cue": n.get("cue", ""), "gets": gets})
    return out

def walk(rec):
    plain = lambda s: re.sub(r"[{}*]", "", s)
    o = ["Laid out before starting: " + "; ".join(x for v in rec.get("equipment", {}).values() for x in v)]
    for t in rec["tables"]:
        o.append(f"\nTABLE {t['title']}" + (f" ({plain(t['preheat'])})" if t.get("preheat") else ""))
        mine = [b for b in boxes(rec) if b["table"] == t["title"]]
        for i, b in enumerate(mine):
                if i == 0: o.append("First column, all started side by side:")
                elif b["col"] > 1 and mine[i - 1]["col"] == 1: o.append("Then left to right:")
                o.append(f"[{b['id']}] {plain(b['do'])}" + (f" ({plain(b['cue'])})" if b["cue"] else "") + "\n     with: " + "; ".join(b["gets"]))
    return "\n".join(o)

KINDS = {"oven": r"sheet|loaf|muffin|baking|casserole|\bdish|tin\b|roasting|oven pan|pie", "bowl": r"bowl", "cooker": r"instant pot|cooker",
         "stove": r"skillet|saucepan|\bpans?\b|\bpots?\b|dutch oven|braiser|wok|griddle"}
def kind(item):
    """What an item could be mistaken for. 'small saucepan or bowl' is both; its purpose in brackets does not count."""
    name = re.sub(r"\(.*", "", item.lower())
    if re.search(r"serving|platter|plate|\bliners?\b|\bracks?\b|\blids?$", name) and not re.search(r"\bwith\b", name): return set()  # nobody cooks in these
    got = {k for k, rx in KINDS.items() if re.search(rx, name)}
    if "cooker" in got: return {"cooker"}
    return got - {"stove"} if "oven" in got and not re.search(r"skillet|saucepan|\bpot|braiser|dutch", name) else got
def terms(s): return {w.rstrip("s") for w in re.findall(r"[a-z]+|\d+", s.lower())} - set("a an the in into to for same of on over".split())

def unnamed(rec, seen):
    """Boxes where food enters a bowl or pan the box does not identify, though another could be meant.
    seen: the walker's [{"box": 1, "vessel": item from the equipment list or null, "words": what the box calls it or null}]."""
    kit = [x for v in rec.get("equipment", {}).values() for x in v if kind(x)]
    by = {s["box"]: s for s in seen if isinstance(s, dict) and isinstance(s.get("box"), int)}
    bad, used, now, done = [], set(), None, set()
    for b in boxes(rec):
        if b["table"] != now: now, done = b["table"], set(used)  # "1 batch dough" may still sit in an earlier table's bowl
        s = by.get(b["id"], {}); v = s.get("vessel")
        if v not in kit: continue
        used.add(v)
        before = [by.get(int(m[1]), {}).get("vessel") for g in b["gets"] if (m := re.fullmatch(r"result of box (\d+)", g))]
        if any("batch" in g for g in b["gets"]): before += done
        others = [x for x in kit if x != v and kind(x) & kind(v)]
        if v in before or not others: continue
        text, said = terms(b["do"] + " " + b["cue"]), terms(s.get("words") or "")
        size = lambda x: terms(re.sub(r"\(.*", "", x))
        clear = said and said <= text and said & terms(v) and not any(said <= terms(x) and size(x) != size(v) for x in others)
        if not clear: bad.append(f"box {b['id']} {b['do']!r} in table {b['table']!r}: say which one, it is the {v} (also laid out: {', '.join(others)})")
    return bad

if __name__ == "__main__":
    for f in map(Path, sys.argv[1:]):
        print(f"\n######## {f.stem}")
        print(walk(json.loads(f.read_text(encoding="utf-8"))))
