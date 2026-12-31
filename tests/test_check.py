"""Each planted error must be caught; the untouched example recipes must pass."""
import copy, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from check import check
from to_obsidian import note
from clean import clean, tokens
LOAF, BREAD, ICE = ALL = ("Lemon Blueberry Loaf", "Overnight Tomato Focaccia", "Rosemary Honey Ice Cream")
load = lambda n: (json.loads((ROOT / f"examples/{n}.json").read_text(encoding="utf-8")), (ROOT / f"examples/{n}.md").read_text(encoding="utf-8"))
def find(n, label, up=None):
    """(step whose action starts with label, its parent)"""
    if n.get("do", "").startswith(label): return n, up
    for c in n.get("in", []):
        if r := find(c, label, n): return r
def text(r): return json.dumps(r, ensure_ascii=False)
def planted(old, new, expect):
    r = json.loads(text(rec).replace(old, new, 1))
    assert text(r) != text(rec), old
    assert any(expect in b for b in check(r, txt)), (old, check(r, txt))
for n in ALL:
    r, t = load(n); assert check(r, t) == [], (n, check(r, t))
    md = note(r, t)
    assert md.split("\n# Original recipe", 1)[1].split("\n", 1)[1] == clean(t) + "\n" and tokens(clean(t)) == tokens(t), "original words changed"
    for block in md.split('<div class="rg">')[1:]: assert "\n\n" not in block.split("</div>\n\n")[0]
    assert md.count("<form") <= 1 and md.count('<div class="rg">') == 1

rec, txt = load(LOAF)
planted('"1½ tsp"', '"7 tsp"', "not in the original")
planted(', {"amt": "¼ tsp", "name": "kosher salt"}', '', "not in the grid")
planted('unsalted butter, softened', 'unsalted butter', "room temp")
planted('fold in gently', 'fold in {1} cup very gently with the biggest spatula you own', "over 48")
planted('fold in gently', 'fold in 1 cup gently', "braces")
planted('"¾ cup (of 1 cup)"', '"½ cup (of 1 cup)"', "do not add up")
planted('"name": "sugar"}', '"name": "sugar, divided"}', "its own row")
planted(', {"amt": "¼ cup (of 1 cup)", "name": "sugar"}', '', "one row only")
planted('"¾ cup (of 1 cup)"', '"some (of 7 cups)"', "not in the original")
planted('"name": "sugar"}', '"name": "sugar or 3 Tbsp honey"}', "in braces")
planted('"amt": "3 Tbsp"', '"amt": "three Tbsp"', "as a figure")
r = copy.deepcopy(rec); r["tables"][0]["root"] = {"do": "stir", "in": [r["tables"][0]["root"]]}
assert any("8 step columns" in b for b in check(r, txt))
r = copy.deepcopy(rec); r["equipment"]["Tools"] = ["whisk"]
assert any("missing: toothpick" in b for b in check(r, txt))
r = copy.deepcopy(rec); syrup, brush = find(r["tables"][0]["root"], "warm in small")
brush["in"][brush["in"].index(syrup)] = {"amt": "1 batch", "name": "syrup"}
r["tables"].insert(0, {"title": "Syrup", "root": syrup})
assert any("use one table" in b for b in check(r, txt))
r["tables"][1]["split_because"] = "starts after the bake"; assert not any("use one table" in b for b in check(r, txt))
r["tables"][0]["title"] = "Glaze"; assert any("earlier table" in b for b in check(r, txt))
rec, txt = load(ICE)
planted("do not let it boil", "", "boil")
from check import MAKES, PIECE, scales, value
assert PIECE.search("spoon 1–2 Tbsp over each") and not PIECE.search("cook 3 min per side") and MAKES.search("form into 8 patties") and not MAKES.search("shape into {} patties")
r = copy.deepcopy(load(LOAF)[0]); r["warnings"] = ["It stops partway."]; r["my_notes"] = ["mine"]; assert "stops partway.\n\n> [!note]" in note(r, "x")
from check import scales, value
assert value("2–3 Tbsp") == ([6, 9], "tsp") and value("1 cup + 2 Tbsp") == ([54], "tsp") and value("a pinch") is None
for ok in ("2¼ cups (281 g)", "⅔ cup", "1–2 cloves", "2 (14-ounce) cans", "about 2 Tbsp", "1 Tbsp (of 3 Tbsp)", "pinch", "to taste", "3 lb", "1 batch", "225 g", "2 large", "1 bunch", "1 leaf"): assert scales(ok) is None, (ok, scales(ok))
for no in ("1⁄2 cup", "2 inch piece", "zest of 2", "4 10 oz steaks", "juice from 1 lemon"): assert scales(no), no
from check import measure, shares
assert measure("¼ cup") == measure("4 Tbsp") and measure("some") is None and measure("2-3 Tbsp") is None
assert shares([("t", "1 Tbsp", "¼ cup", "olive oil"), ("t", "3 Tbsp", "¼ cup", "oil, olive")])[0] == []   # different units
assert shares([("t", "some", "2 tsp", "salt flakes"), ("t", "1 tsp", "2 tsp", "salt flakes")])[0] == []       # unstated split is allowed
rec, txt = load(BREAD); r = copy.deepcopy(rec); r.pop("my_notes")
assert any("my_notes" in b for b in check(r, txt))
r = copy.deepcopy(load(LOAF)[0]); r["source"] = {"name": "Google Keep note"}
r["info"] = [{"label": "Simmer", "value": "10 min"}, {"label": "Oven", "value": "350°F"}, {"label": "Yield", "value": "8"}, {"label": "Total", "value": "2 hr"}]
top = note(r, "x").split("---")[1].strip().splitlines()
assert top == ["cssclasses: [recipe-grid]", 'servings: "8"', 'total time: "2 hr"'], top
assert "tags: [recipe]" in note(r, "x", tag="recipe") and note(r, "x").endswith("# Original recipe\nx\n")
print("checks: 3 recipes pass, planted errors caught, original wording preserved")
