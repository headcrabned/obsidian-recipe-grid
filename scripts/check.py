#!/usr/bin/env python3
"""Hard checks on recipe.json against the original text. Prints one fixable problem per line; exit 1 if any.
usage: check.py recipe.json original.md"""
import difflib, json, re, sys
from pathlib import Path
import to_obsidian as ob
MAX_COLS, MAX_STEP, MAX_NAME = 7, 48, 60
CUE = re.compile(r"\b(?:until|do not over|don't over|just barely)\b[^.;,\n()]{4,90}|\b(?:toothpick|skewer)\b[^.;,\n()]{5,90}"
                 r"|\b(?:do not|don't|don’t|never|avoid|make sure(?: to)?|be sure to|should (?:be|look|feel))\b[^.;,\n()]{4,90}", re.I)
TOOLS = "skillet saucepan bowl mixer blender whisk spatula sieve strainer colander foil toothpick skewer parchment rack sheet grater thermometer pan pot pastry-cutter".split()
WARM = re.compile(r"room[ -]temp|softened", re.I)
UNIT = r"(?:cups?|tbsps?|tablespoons?|tsps?|teaspoons?|oz|ounces?|lbs?|pounds?|g|grams?|kg|ml|cloves?|cans?|sticks?|pinch)\b"
STOP = set("cup cups tbsp tablespoon tablespoons tsp teaspoon teaspoons ounce ounces pound pounds gram grams large medium small fresh about more chopped sliced diced peeled into plus divided optional softened room temperature with from".split())

PIECE = re.compile(r"\beach\b|\bapiece\b|\bper\b(?! side)|\bscoop\b.*\b(?:balls?|mounds?|cookies?|portions?)\b|\b(?:mounds?|balls?)\b.*\bscoop\b", re.I)
MAKES = re.compile(r"\b(?:make|form|divide|shape|roll)\b[^.]*\d+\s+(?:\w+\s+)?(?:balls?|patties|cookies|muffins|portions|pizzas|meatballs|burgers|buns)\b", re.I)
COUNT = re.compile(rf"\((?:about |from |~)?(?:{ob.NUM.pattern})(?:\s?[–-]\s?(?:{ob.NUM.pattern}))?\s+(?:large|medium|small|bags?|packages?|bunch(?:es)?)\b", re.I)
OF = re.compile(r"^(.*?)\s*\(of ([^()]*)\)\s*$")
SMALL = {"tsp": 1, "tbsp": 3, "cup": 48, "cups": 48}
def measure(s):
    """'2 Tbsp' -> (6, 'tsp'), so shares in different spoons can be added. None for 'some' or a range."""
    m = re.match(rf"\s*({ob.NUM.pattern})(?!\s*[–-]\s*\d)\s*([a-z]*)", s, re.I)
    if not m: return None
    u = m[2].lower()
    return (ob.parse(m[1]) * SMALL[u], "tsp") if u in SMALL else (ob.parse(m[1]), u.rstrip("s"))

PART = re.compile(rf"({ob.NUM.pattern})(?:\s*(?:[–-]|to)\s*({ob.NUM.pattern}))?\s*(cups?|tbsps?|tsps?|[a-z]*)", re.I)
def value(s):
    """An amount as numbers and a unit: '2–3 Tbsp' -> ([6, 9], 'tsp'), '1 cup + 2 Tbsp' -> ([54], 'tsp'). None if it is not number + unit."""
    got = []
    for part in re.sub(r"\([^)]*\)", " ", s).split(" + "):
        m = PART.match(re.sub(r"^\s*(?:about|scant|heaping|~)\s*", "", part, flags=re.I).strip())
        if not m: return None
        u = m[3].lower().replace("leaves", "leaf"); k = SMALL.get(u) or SMALL.get(u.rstrip("s"))
        got.append(([ob.parse(x) * (k or 1) for x in (m[1], m[2]) if x], "tsp" if k else re.sub(r"(?<=[xh])es$|s$", "", u)))
    if len(got) > 1 and (len({u for _, u in got}) > 1 or any(len(q) > 1 for q, _ in got)): return None
    return ([sum(q[0] for q, _ in got)] if len(got) > 1 else got[0][0]), got[0][1]

def scales(amt):
    """Does the text shown at 1/2x, 2x and 3x really hold that many times the amount? Returns the first that does not."""
    if not re.search(rf"[\d{ob.V}⁄]", re.sub(r"\([^)]*\)", "", amt)) or re.search(r"\bbatch|%|\bper\b", amt): return None
    bare = re.sub(r"\([^)]*\)", " ", amt)
    if re.search(rf"[\d{ob.V}]\s+(?:{ob.NUM.pattern})", bare): return "it has two numbers side by side"
    v = value(amt)
    if not v or "⁄" in amt: return "it does not start with a number and a unit"
    for _, k in ob.SCALES:
        w = value(ob.scaled(amt, k))
        if not w or w[1] != v[1] or len(w[0]) != len(v[0]) or any(abs(a - b * k) > max(b * k / 50, ob.F(1, 100) if v[1] not in ("g", "ml") else ob.F(1, 2)) for a, b in zip(w[0], v[0])):
            return f"at {ob.show(k)}x it shows {ob.scaled(amt, k)!r}"
    return None

def shares(uses):
    """uses: [(where, share, total, name)] for rows like '1 tsp (of 2 tsp) salt'. Returns problems, and shares proved by adding up."""
    bad, proved, groups = [], set(), []
    for u in uses:
        g = next((g for g in groups if g[0][2] == u[2] and words(g[0][3]) & words(u[3])), None)
        g.append(u) if g else groups.append([u])
    for g in groups:
        total, got = measure(g[0][2]), [measure(u[1]) for u in g]
        label = f"'(of {g[0][2]}) {g[0][3]}'"
        if len(g) == 1: bad.append(f"{g[0][0]}: {label} is on one row only: give every use its own row, or drop '(of …)' if there is just one")
        if total and all(got) and len({u for _, u in got + [total]}) == 1 and len(g) > 1:
            if sum(q for q, _ in got) == total[0]: proved |= {id(u) for u in g}
            else: bad.append(f"{g[0][0]}: the shares of {label} do not add up to the total: {', '.join(u[1] for u in g)}")
    return bad, proved

def nums(s): return {ob.parse(m[0]) for m in ob.NUM.finditer(s)}
SPELLED = "one two three four five six seven eight nine ten eleven twelve".split()
def spelled(s): return {q for w, q in (("whole", ob.F(1)), ("half", ob.F(1, 2)), ("quarter", ob.F(1, 4))) if re.search(rf"\b{w}\b", s, re.I)} | {ob.F(i) for i, w in enumerate(SPELLED, 1) if re.search(rf"\b{w}\b", s, re.I)}
def words(s): return {w.rstrip("s") for w in re.findall(r"[^\W\d_]{4,}", s.lower()) if w not in STOP}

def join(tables):
    """Step columns if every table were joined into the last one; None if there is only one."""
    if len(tables) < 2: return None
    done, used = {}, set()
    def sub(n):
        if ob.rr.is_leaf(n):
            if "batch" in n.get("amt", ""):
                for title, root in done.items():
                    if words(n["name"]) & words(title) or n["name"].lower() in title.lower(): used.add(title); return root
            return n
        return {**n, "in": [sub(c) for c in n["in"]]}
    for t in tables: done[t["title"]] = root = sub(t["root"])
    if len(used) < len(tables) - 1: return None  # not parts of one dish
    return ob.rr.Layout(root).cols - 1

def check(rec, original):
    rec = ob.mixed(rec)
    bad, leaves, titles, said, uses = [], [], [], [], []
    text = re.sub(r"\]\([^)]*\)|https?://\S+", " ", ob.mixed(ob.clean(original)))
    known = nums(re.sub(r"^\s*(?:[*-]\s+)?\d{1,2}[.)]\s+(?=\D)", "", text, flags=re.M)) | spelled(text)  # "7. Bake" is a step number, not an amount
    def walk(n, where):
        if ob.rr.is_leaf(n):
            amt, name = n.get("amt", ""), n["name"]
            if len(re.sub(r"[{}]", "", name)) > MAX_NAME: bad.append(f"{where}: ingredient name over {MAX_NAME} characters: {name!r}")
            if re.search(r"\bbatch", amt):
                if not any(words(name) & words(t) or name.lower() in t.lower() for t in titles):
                    bad.append(f"{where}: '{amt} {name}' does not name an earlier table")
                return
            leaves.append(f"{amt} {name}")
            if why := scales(amt): bad.append(f"{where}: amount {amt!r} for {name!r} cannot be scaled safely, {why}: write it as number, unit, then anything else in brackets, like '1 (2-inch) piece'")
            if re.search(r"\bdivided\b", name, re.I): bad.append(f"{where}: {name!r}: give each use its own row, '1 tsp (of 2 tsp)', instead of 'divided'")
            if re.search(rf"(?:\d|[{ob.V}])\s*(?:cups?|tbsps?|tsps?)\b", re.sub(r"\{[^}]*\}", "", name), re.I): bad.append(f"{where}: put the quantity in the name in braces so it scales: {name!r}")
            if re.match(r"\s*(?:half|quarter|one|two|three|four|five|six|a dozen)\b(?!-)", amt or name, re.I): bad.append(f"{where}: write the number as a figure in 'amt' so it scales ('½', not 'half'): {(amt + ' ' + name).strip()!r}")
            if COUNT.search(name): bad.append(f"{where}: put the count in the name in braces so it scales: {name!r}")
            if m := OF.match(amt):
                uses.append((where, m[1], m[2], name)); amt = m[2]  # the share is checked below: it may be worked out ("the remaining sugar")
            for q in nums(amt + " " + name) - known: bad.append(f"{where}: {ob.show(q)} in '{amt} {name}' is not in the original")
            return
        do = n["do"]
        if len(re.sub(r"[{}*]", "", do)) > MAX_STEP: bad.append(f"{where}: step over {MAX_STEP} characters, shorten or move detail to the note: {do!r}")
        cue, rows = n.get("cue", ""), ob.rr.Layout(n).nrows
        said.append(do + " " + cue)
        room = min(110, 60 + 25 * (rows - 1))
        if len(cue) > room: bad.append(f"{where}: cue over {room} characters for a box {rows} rows tall: {cue!r}")
        for q in nums(do + " " + cue) - known: bad.append(f"{where}: {ob.show(q)} in step {do!r} is not in the original")
        for part in re.split(r"[;,]\s", do) + re.split(r"[;,]\s", cue):
            if re.search(r"\{[^}]*\}", part) and PIECE.search(part): bad.append(f"{where}: an amount for each piece stays the same in a bigger batch, so no braces: {part!r}")
            elif MAKES.search(re.sub(r"\{[^}]*\}", "", part)): bad.append(f"{where}: put the number of pieces in braces so it scales: {part!r}")
        loose = " ".join(x for x in re.split(r"[;,]\s", do) + re.split(r"[;,]\s", cue) if not PIECE.search(x))
        if re.search(rf"(?:\d|[{ob.V}])\s*{UNIT}", re.sub(r"\{[^}]*\}", "", loose), re.I): bad.append(f"{where}: put the quantity in braces so it scales: {do!r}")
        for c in n["in"]: walk(c, where)
    for t in rec["tables"]:
        w = f"table '{t['title']}'"
        walk(t["root"], w)
        cols = ob.rr.Layout(t["root"]).cols - 1
        if cols > MAX_COLS: bad.append(f"{w}: {cols} step columns, maximum {MAX_COLS}: split at a component or a pause (rest, chill, oven)")
        for q in nums(t.get("preheat", "")) - known: bad.append(f"{w}: {ob.show(q)} in the preheat is not in the original")
        titles.append(t["title"])
        said.append(t.get("preheat", ""))
    wrong, proved = shares(uses); bad += wrong
    for u in uses:
        if id(u) not in proved:
            for q in nums(u[1]) - known: bad.append(f"{u[0]}: share {ob.show(q)} in '{u[1]} (of {u[2]}) {u[3]}' is not in the original; write 'some' if it does not say")
    skipped = " ".join(o["line"] for o in rec.get("omitted", []) if o.get("reason")); skipped += " " + " ".join(ob.mixed(o["line"]) for o in rec.get("omitted", []) if o.get("reason"))
    for line in text.splitlines():
        l = re.sub(r"^[\s>*\-▢•]+", "", line)
        if len(l) > 110 or not re.match(rf"(?:{ob.NUM.pattern})\s*(?:\(|{UNIT}|[a-z])", l, re.I) or re.match(r"\d+\.\s", l): continue
        if l.strip() in skipped or re.fullmatch(r"(?:\d+\s*(?:hours?|hrs?|minutes?|mins?)\.?\s*)+", l.strip(), re.I): continue  # "1 hr 10 mins" on its own line
        q, ws = ob.parse(ob.NUM.match(l)[0]), words(l)
        same = lambda x: words(x) & ws or any(difflib.get_close_matches(w, words(x), 1, 0.85) for w in ws)  # a corrected typo is fine
        hits = [x for x in leaves if q in nums(x) and same(x)]
        if hits and WARM.search(l) and not any(WARM.search(x) for x in hits):
            bad.append(f"say 'room temp' in the ingredient column for: {l.strip()!r}")
        if ws and not hits:
            bad.append(f"ingredient line not in the grid (add it, or list it in 'omitted' with a reason): {l.strip()!r}")
    extra = " ".join(rec.get("notes", []) + rec.get("my_notes", []) + rec.get("warnings", []))
    said.append(extra)
    for q in nums(extra) - known: bad.append(f"{ob.show(q)} in the notes is not in the original")
    kit = " ".join(x for v in rec.get("equipment", {}).values() for x in v).lower()
    if not kit: bad.append("no equipment list")
    for tool in TOOLS:
        w = tool.replace("-", " ")
        if re.search(rf"\b{w}s?\b", " ".join(said).lower()) and not re.search(rf"\b{w}s?\b", kit): bad.append(f"equipment list is missing: {w}")
    for m in re.finditer(r"^\W*notes?:(.*)$", text, re.I | re.M):  # whose remark it is (my_notes or notes) is the reviewer's call
        w = words(m[1])
        if not rec.get("my_notes") and len(w & words(" ".join(said + leaves))) <= len(w) / 2 and m[1].strip() not in skipped:
            bad.append(f"the original has a 'Note:' line: put it in 'my_notes' if it is the user's own remark, else in 'notes': {m[0].strip()[:120]!r}")
    joined = join(rec["tables"])
    if joined and joined <= MAX_COLS and not any(t.get("split_because") for t in rec["tables"][1:]): bad.append(f"use one table: joined, these need only {joined} step columns (or, if a later table can only start after a long wait or is optional, say so in its 'split_because')")
    told = words(" ".join(said + leaves))
    for m in CUE.finditer(re.sub(r"[*_]", "", text)):
        w = words(m[0]) - {"until"}
        heat = {q for q in nums(m[0]) if q >= 90}  # "registers 100 to 110°F" is covered by any step that gives those degrees
        if heat and heat <= nums(" ".join(said)): continue
        if w and len(w & told) < len(w) / 2 and m[0].strip() not in skipped:
            bad.append(f"cue not in the grid (add it as a step's 'cue', or list it in 'omitted' if a cook would do it anyway): {m[0].strip()!r}")
    return bad

if __name__ == "__main__":
    if len(sys.argv) != 3: sys.exit(__doc__)
    bad = check(json.loads(Path(sys.argv[1]).read_text(encoding="utf-8")), Path(sys.argv[2]).read_text(encoding="utf-8"))
    print("\n".join(bad) or "ok"); sys.exit(bool(bad))
