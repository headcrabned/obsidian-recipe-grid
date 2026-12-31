import sys
from fractions import Fraction as F
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from to_obsidian import scaled
CASES = [("1 can (13 oz)",2,"2 cans (13 oz)"),("1 (14-ounce) can",3,"3 (14-ounce) cans"),("1 cup (200 g)",F(1,2),"½ cup (100 g)"),
 ("1 1/2 cups",3,"4½ cups"),("⅔ cup",2,"1⅓ cups"),("1-2 cloves",2,"2-4 cloves"),("4-ounce piece",2,"4-ounce piece"),("2 large",F(1,2),"1 large"),
 ("1 in. piece",2,"1 in. piece"),("pinch",3,"pinch"),("1 batch",2,"1 batch"),("¼ cup (50 g)",F(1,2),"2 Tbsp (25 g)"),("⅓ cup (67 g)",F(1,2),"2 Tbsp + 2 tsp (34 g)"),("2¼ cups (281 g)",F(1,2),"1 cup + 2 Tbsp (140 g)"),("¾ cup",F(1,2),"6 Tbsp")]
from to_obsidian import measures, mixed
assert mixed("2 and ½ cups") == "2½ cups" and mixed("1 and 1/2 tsp") == "1½ tsp" and mixed("salt and 2 eggs") == "salt and 2 eggs"
assert measures({"tables": [{"root": {"do": "x", "in": [{"amt": "2¼ cups", "name": "flour"}, {"amt": "⅔ cup", "name": "milk"}]}}]}) == ["1 cup", "⅓ cup", "¼ cup"]
assert mixed("1⁄2 cup, 1 1⁄2 cups, 1 1/2 tsp, 1-1/2 cups") == "½ cup, 1½ cups, 1½ tsp, 1½ cups" and mixed("5/8/21, http://a.b/1/2") == "5/8/21, http://a.b/1/2"
assert measures({"tables": [{"root": {"do": "x", "in": [{"amt": "about 2 Tbsp", "name": "juice"}]}}]}) == ["1 Tbsp"]
assert measures({"tables": [{"root": {"do": "x", "in": [{"amt": "¾–1 cup", "name": "honey"}, {"amt": "1", "name": "stock ({4 tsp} paste)"}]}}]}) == ["1 cup", "½ cup", "¼ cup", "1 tsp"]
assert mixed("1 ½ cups, 4 ½-inch-thick chops, .5tsp salt") == "1½ cups, 4 ½-inch-thick chops, ½tsp salt"
from to_obsidian import rich
assert "2 sticks" in rich("butter ({1} stick)")
CASES += [("¼ cup (4 Tbsp)",F(1,2),"2 Tbsp"),("1 quart",2,"2 quarts"),("2 packs",F(1,2),"1 pack"),("2 pinches",F(1,2),"1 pinch"),("1 leaf",2,"2 leaves"),("¾–1 cup",F(1,2),"6–8 Tbsp"),("1–2 cups",2,"2–4 cups"),("2 scoops",F(1,2),"1 scoop"),("1 bar",2,"2 bars"),("1 head",2,"2 heads"),(mixed("1⁄2 cup"),2,"1 cup"),("1 bunch",2,"2 bunches"),("1 handful",3,"3 handfuls"),("1 tsp (of 2 tsp)",2,"2 tsp (of 4 tsp)"),("1 can (of 2 cans)",2,"2 cans (of 4 cans)"),("1 can (of 2 cans)",F(1,2),"½ can (of 1 can)"),("¼ cup (of 1 cup)",F(1,2),"2 Tbsp (of ½ cup)"),("some (of 3 Tbsp)",2,"some (of 6 Tbsp)"),("1 tsp per 100 ml",2,"1 tsp per 100 ml"),("up to 30%",2,"up to 30%"),(mixed(".5"),2,"1"),(mixed(". 75"),2,"1½"),(mixed(".5 oz"),F(1,2),"¼ oz"),
          ("1½–2-inch",2,"1½–2-inch"),("8 oz (2 sticks; 225 g)",F(1,2),"4 oz (1 stick; 112 g)"),("2 (14-ounce) cans",F(1,2),"1 (14-ounce) can")]
assert mixed("add sugar. 5 eggs, 1.5 oz, v.5") == "add sugar. 5 eggs, 1.5 oz, v.5"
bad = [(t,k,scaled(t,F(k)),w) for t,k,w in CASES if scaled(t,F(k)) != w]
print(bad or f"{len(CASES)} scaling cases pass")
raise SystemExit(bool(bad))
