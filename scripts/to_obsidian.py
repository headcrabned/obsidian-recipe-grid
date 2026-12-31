#!/usr/bin/env python3
"""recipe.json + original note text -> Obsidian note.
usage: to_obsidian.py recipe.json original.md out.md
Needs recipe-grid.css as a vault snippet (install.py); without it the note still shows 1x amounts.
"""
import argparse, html, json, re
from fractions import Fraction as F
from pathlib import Path
import layout as rr
from clean import clean

VULG = {"½":F(1,2),"⅓":F(1,3),"⅔":F(2,3),"¼":F(1,4),"¾":F(3,4),"⅛":F(1,8),"⅜":F(3,8),"⅝":F(5,8),"⅞":F(7,8)}
INV = {v:k for k, v in VULG.items()}
V = "".join(VULG)
NUM = re.compile(rf"\d+ \d+/\d+|\d+/\d+|\d*[{V}]|\d+(?:\.\d+)?")
UNITS = "cup|can|clove|package|stick|slice|piece|bunch|handful|sprig|scoop|bar|head|stalk|pinch|chimney|fillet|strip|pint|quart|pack"
SCALES = (("qh", F(1,2)), ("q1", F(1)), ("q2", F(2)), ("q3", F(3)))

def parse(s):
    if s[-1] in VULG:
        return (int(s[:-1]) if s[:-1] else 0) + VULG[s[-1]]
    return sum(F(x) for x in s.split())

def show(q):
    whole, part = divmod(q, 1)
    if not part: return str(whole)
    if part in INV: return (str(whole) if whole else "") + INV[part]
    return f"{float(q):.2f}".rstrip("0").rstrip(".") if q >= 1 or q.denominator > 16 else str(q)

SIZE = re.compile(r"\s?-?\s?(?:inch|in\.|cm)|-(?:ounce|oz|pound|lb|gram|g)\b", re.I)
PACK = re.compile(r"\b(can|package|jar|tin|bag|box)(?:e?s)?\b")

CUP = re.compile(rf"({NUM.pattern})\s+cups?\b", re.I)

CUPS_RANGE = re.compile(rf"({NUM.pattern})\s?[–-]\s?({NUM.pattern})\s+cups?\b", re.I)
def spoon_range(m):
    """'⅜–½ cup' -> '6–8 Tbsp', when either end has no cup measure."""
    a, b = parse(m[1]), parse(m[2])
    if all(q % 1 in (0, F(1,4), F(1,3), F(1,2), F(2,3), F(3,4)) for q in (a, b)) or (a * 16) % 1 or (b * 16) % 1: return m[0]
    return f"{a * 16}–{b * 16} Tbsp"

def spoons(m):
    """No 1/8 or 1/6 cup measure: '⅛ cup' -> '2 Tbsp', '1⅛ cups' -> '1 cup + 2 Tbsp'."""
    q = parse(m[1]); whole, part = divmod(q, 1)
    if part in (0, F(1,4), F(1,3), F(1,2), F(2,3), F(3,4)): return m[0]
    tbsp, rest = divmod(part * 16, 1)
    out = [f"{whole} cup{'s' if whole > 1 else ''}"] if whole else []
    if tbsp: out.append(f"{tbsp} Tbsp")
    if rest: out.append(f"{show(rest * 3)} tsp")
    return " + ".join(out)

def scaled(text, k):
    """Scale quantities but not sizes: '1 (14-ounce) can' -> '2 (14-ounce) cans'."""
    if re.search(r"\bbatch", text): return text  # the component's own table is already scaled
    if re.search(r"%|\bper\b", text): return text  # a ratio stays the same: "1 tsp per 100 ml", "up to 30%"
    pack = PACK.search(text)
    first = None
    def up(m):
        nonlocal first
        in_paren = text.count("(", 0, m.start()) > text.count(")", 0, m.start())
        share = text[text.rfind("(", 0, m.start()) + 1:].startswith("of ")  # "1 can (of 2 cans)": the total scales too
        if SIZE.match(re.sub(rf"^\s?[–-]\s?(?:{NUM.pattern})", "", text[m.end():])) or (pack and in_paren and not share):
            return m[0]
        q = parse(m[0]) * k
        first = q if first is None else first
        if re.match(r"\s?(?:g|ml)\b", text[m.end():], re.I) and q >= 5: q = F(round(q))
        return show(q)
    out = NUM.sub(up, text)
    if first is None: return out
    def unit(m):
        before = NUM.findall(re.sub(r"\([^)]*\)", "", m.string[:m.start()]))  # "4 oz (1 stick; 112 g)"
        return m[1] + (("es" if m[1] in ("box", "bunch", "pinch") else "s") if (parse(before[-1]) if before else first) > 1 else "")
    out = re.sub(rf"(?<!-)\b({UNITS}|jar|tin|bag|box)(?:e?s)?\b", unit, out)
    out = re.sub(r"\blea(?:f|ves)\b", lambda m: "leaves" if first > 1 else "leaf", out)
    out = CUPS_RANGE.sub(spoon_range, out) if CUPS_RANGE.search(out) else CUP.sub(spoons, out)
    return re.sub(r"^(.+?) \(\1\)$", r"\1", out)  # "2 Tbsp (2 Tbsp)"

def qty(text):
    if all(scaled(text, k) == text for _, k in SCALES): return html.escape(text)
    return "".join(f'<span class="{c}"' + ("" if c == "q1" else ' style="display:none"') +
                   f'>{html.escape(text if k == 1 else scaled(text, k))}</span>' for c, k in SCALES)

def rich(s):
    """{…} marks a quantity in prose that must scale; ** marks a highlight."""
    s = re.sub(rf"\{{({NUM.pattern})\}}(\s+(?:{UNITS}|bag|jar|box)(?:e?s)?)\b", r"{\1\2}", s)  # "{1} stick": the unit needs its plural too
    s = "".join(qty(p[1:-1]) if p.startswith("{") else html.escape(p, quote=False) for p in re.split(r"(\{[^}]*\})", s))
    return re.sub(r"\*\*(.+?)\*\*", r'<span class="hot">\1</span>', s)

def leaves(n):
    return [n] if rr.is_leaf(n) else [x for c in n["in"] for x in leaves(c)]

def steps(n):
    return [] if rr.is_leaf(n) else [n] + [x for c in n["in"] for x in steps(c)]

CUPS = [F(1), F(1,2), F(1,3), F(1,4)]
SPOONS = [F(1), F(1,2), F(1,4), F(1,8)]

def measures(rec):
    """Cups and spoons needed at 1x, worked out from the amounts."""
    need = {"cup": set(), "Tbsp": set(), "tsp": set()}
    texts = [l.get("amt", "") for t in rec["tables"] for l in leaves(t["root"])]
    texts += re.findall(r"\{([^}]*)\}", " ".join(st["do"] + st.get("cue", "") for t in rec["tables"] for st in steps(t["root"])))
    texts += [x for t in rec["tables"] for l in leaves(t["root"]) for x in re.findall(r"\{([^}]*)\}", l["name"])]
    both = []  # a range needs the spoons for either end
    for text in texts:
        m = re.match(rf"(?:about |scant |heaping |~)?\s*({NUM.pattern})(?:\s?[–-]\s?({NUM.pattern}))?\s*(cup|tbsp|tsp)", text, re.I)
        if m: both += [f"{q} {m[3]}" for q in (m[1], m[2]) if q]
    for text in both:
        m = re.match(rf"({NUM.pattern})\s*(cup|tbsp|tsp)", text, re.I)
        q, unit = parse(m[1]), {"cup": "cup", "tbsp": "Tbsp", "tsp": "tsp"}[m[2].lower()]
        if unit == "Tbsp" and q % 1:  # no common half tablespoon: measure the rest in teaspoons
            if q >= 1: need["Tbsp"].add(F(1))
            q, unit = (q % 1) * 3, "tsp"
        if q >= 1: need[unit].add(F(1)); q %= 1
        for size in (CUPS if unit == "cup" else SPOONS if unit == "tsp" else [F(1)]):
            if q and (q % size == 0 or (q > size and (q - size) in CUPS + SPOONS)):
                need[unit].add(size); q = q % size if q % size == 0 else q - size
    return [f"{show(q)} {u}" for u in need for q in sorted(need[u], reverse=True)]

BREAKS = {w.replace("-", ""): w.replace("-", "&shy;") for w in """manufac-turer instruc-tions refrig-erate refrig-erator occasion-ally thor-oughly temper-ature
caramel-ized trans-lucent incorpo-rated immer-sion cinna-mon continu-ously consis-tency thermom-eter ingre-dients combi-nation blan-ket remain-ing sepa-rately imme-diately vegeta-bles""".split()}
LONG = re.compile("|".join(BREAKS), re.I)
def step(n):
    """Action, then an optional quieter cue: how to tell it is done, or what to avoid. Long words may break, so columns can be narrow."""
    soft = lambda s: LONG.sub(lambda m: m[0][:(i := BREAKS[m[0].lower()].index("&"))] + "&shy;" + m[0][i:], rich(s))
    return soft(n["do"]) + (f'<span class="cue">{soft(n["cue"])}</span>' if n.get("cue") else "")

def table(t):
    lay = rr.Layout(t["root"])
    for i, h in enumerate(t.get("headers", []), 1): lay.headers[i] = h
    full = ' class="full"' if lay.cols > 7 else ""
    o = [f'<div class="rg-wrap"><table{full}>']  # 7 step columns: smaller type on a phone
    if t.get("preheat"): o.append(f'<tr><td class="pre" colspan="{lay.cols}">{rich(t["preheat"][0].upper() + t["preheat"][1:])}</td></tr>')
    o.append("<tr>" + "".join(f"<th>{html.escape(h)}</th>" for h in ["Ingredient"] + [lay.headers.get(i, "") for i in range(1, lay.cols)]) + "</tr>")
    for r in range(lay.nrows):
        row = []
        for c in sorted((c for c in lay.cells if c["row"] == r), key=lambda c: c["col"]):
            sp = f' rowspan="{c["rs"]}" colspan="{c["cs"]}"'
            if c["kind"] == "ing":
                amt, of = re.fullmatch(r"(.*?)(\s*\(of [^()]*\))?", c["data"].get("amt", "")).groups()  # "2 Tbsp (of 3 Tbsp)": the total is quieter
                share = f' <span class="nm">{qty(of.strip())}</span>' if of else ""
                row.append(f'<td class="ing"><strong>{qty(amt)}</strong>{share} <span class="nm">{rich(c["data"]["name"])}</span></td>')
            else:
                row.append(f'<td class="{c["kind"]}"{sp}>{step(c["data"]) if c["data"] else ""}</td>')
        o.append("<tr>" + "".join(row) + "</tr>")
    return "\n".join(o + ["</table></div>"])

def scaler(gid):
    return '<form class="scale">Scale' + "".join(
        f'<label><input type="radio" name="{gid}" value="{v}"{" checked" if v == "x1" else ""}>{l}</label>'
        for v, l in (("half","½×"),("x1","1×"),("x2","2×"),("x3","3×"))) + "</form>"

def mixed(n):
    """'2 and ½ cups' -> '2½ cups', everywhere in the recipe."""
    if isinstance(n, str) and "://" not in n:  # "1⁄2" and "1 1/2" -> "½", "1½": other slashes do not scale
        n = re.sub(r"(?<![\d/⁄])(?:(\d+)[ -])?(\d)[/⁄](\d)(?![\d/⁄])", lambda m: (m[1] or "") + INV[F(int(m[2]), int(m[3]))] if int(m[3]) and F(int(m[2]), int(m[3])) in INV else m[0].replace("⁄", "/"), n)
    if isinstance(n, str):  # ".5 lime" and ". 5 lime" -> "½ lime"
        n = re.sub(r"(?:(?<=^)|(?<=[\s(*–-]))\.\s?(\d+)(?![\d.])", lambda m: INV.get(F("0." + m[1]), "0." + m[1]), n, flags=re.M)
        n = re.sub(rf"(?<![\d/])(\d+) ([{V}])(?!\s?-?(?:inch|in\b))", r"\1\2", n)  # "1 ½ cups" is one number; "4 ½-inch chops" is two
        return re.sub(rf"\b(\d+) and (\d/\d|[{V}])", lambda m: m[1] + show(parse(m[2])), n)
    if isinstance(n, list): return [mixed(x) for x in n]
    if isinstance(n, dict): return {k: v if k == "omitted" else mixed(v) for k, v in n.items()}
    return n

FACTS = {"servings": "servings", "serves": "servings", "yield": "servings", "makes": "servings", "prep": "prep time", "prep time": "prep time",
         "active": "active time", "active time": "active time", "hands on": "active time", "total": "total time", "total time": "total time",
         "calories": "calories"}
LOST = re.compile(r"google|\bkeep\b|unknown|vault|personal|^$", re.I)

def facts(rec):
    """Properties worth the space. Oven temperature and step times are already in the grid."""
    got = {}
    for i in rec.get("info", []):
        k = FACTS.get(re.sub(r"[^a-z]+", " ", i["label"].lower()).strip())
        if k: got.setdefault(k, str(i["value"]))
    return [(k, got[k]) for k in ("servings", "prep time", "active time", "total time", "calories") if k in got]

def note(rec, original, tag=None):
    """No spare blank lines: they push the grid down in edit mode. HTML needs one after it."""
    rr.validate(rec)
    rec = mixed(rec)
    src = rec.get("source") or {}
    url, name = src.get("url"), src.get("name") or ""
    if not url and (LOST.search(name) or name.lower() == rec["title"].lower()): name = ""  # nothing useful to say
    gid = "scale-" + re.sub(r"\W+", "-", rec["title"].lower())
    o = ["---", "cssclasses: [recipe-grid]"]
    o += [f"{k}: {json.dumps(v, ensure_ascii=False)}" for k, v in ([("source", url or name)] if url or name else []) + facts(rec)]
    if tag: o.append(f"tags: [{tag}]")
    o.append("---")
    if rec.get("warnings"): o += ["> [!warning] Before you start"] + [f"> - {x}" for x in rec["warnings"]] + ([""] if rec.get("my_notes") else [])  # without the blank line Obsidian joins the two boxes
    if rec.get("my_notes"): o += ["> [!note] My notes"] + [f"> - {x}" for x in rec["my_notes"]]
    kit = {k: v for k, v in {**rec.get("equipment", {}), "Measures": measures(rec)}.items() if v}
    cell = lambda v: "<br>".join("• " + x.replace("|", "/") for x in v)
    o += ["## Equipment", "| " + " | ".join(kit) + " |", "|" + " --- |" * len(kit), "| " + " | ".join(map(cell, kit.values())) + " |"]
    # One HTML block for the scaler and every table: Obsidian loads and unloads whole blocks,
    # so the buttons and the amounts can never get out of step.
    grids = []
    for t in rec["tables"]:
        if len(rec["tables"]) > 1: grids.append(f"<h2>{html.escape(t['title'])}</h2>")
        grids.append(table(t))
    if 'class="q2"' in "".join(grids): grids.insert(0, scaler(gid))
    o += ["## Recipe", '<div class="rg">', *grids, "</div>", ""]
    if rec.get("notes"): o += ["## Notes"] + [f"- {x}" for x in rec["notes"]] + [""]
    link = f"[{name or url}]({url})" if url else name
    o += ["---", "# Original recipe" + (f": {link}" if link else ""), clean(original)]  # layout only, words untouched
    return "\n".join(o) + "\n"

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("json"); ap.add_argument("original"); ap.add_argument("out")
    a = ap.parse_args()
    Path(a.out).write_text(note(json.loads(Path(a.json).read_text(encoding="utf-8")), Path(a.original).read_text(encoding="utf-8")), encoding="utf-8")
