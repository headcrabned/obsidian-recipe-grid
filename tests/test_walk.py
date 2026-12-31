"""Quick, no Claude: a box must say which bowl or pan when another could be meant."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from walk import kind, unnamed, walk
A = lambda n: {"amt": "1 cup", "name": n}
def rec(first, second="whisk in medium bowl", kit=("large skillet", "medium saucepan (for sauce)", "medium bowl", "large bowl")):
    return {"equipment": {"Bowls and pans": list(kit), "Tools": ["whisk"]},
            "tables": [{"title": "T", "root": {"do": "stir in", "in": [{"do": first, "in": [A("oil")]}, {"do": second, "in": [A("flour")]}]}}]}
def bad(r, *seen): return unnamed(r, [dict(box=i, vessel=v, words=w) for i, (v, w) in enumerate(seen, 1)])
S, B = ("large skillet", "large skillet"), ("medium bowl", "medium bowl")
assert bad(rec("heat in large skillet"), S, B, ("large skillet", None)) == []            # food stays where it was: no need to repeat
assert "large skillet" in bad(rec("heat"), ("large skillet", None), B, (None, None))[0]
assert len(bad(rec("heat"), S, B, (None, None))) == 1                                    # claimed words that are not in the box
assert len(bad(rec("heat in pan"), ("large skillet", "pan"), B, (None, None))) == 1      # "pan" does not tell them apart
assert bad(rec("heat in skillet"), ("large skillet", "skillet"), B, (None, None)) == []
assert bad(rec("heat", kit=("large skillet", "medium bowl")), ("large skillet", None), B, (None, None)) == []  # only one it could be
assert len(bad(rec("heat in large skillet"), S, B, ("medium saucepan (for sauce)", None))) == 1   # moved to another pan
assert kind("small saucepan or microwave-safe bowl") == {"stove", "bowl"} and kind("large skillet (filling and baking)") == {"stove"}
assert kind("Instant Pot") == {"cooker"} and kind("whisk") == set() and kind("9-inch pie dish") == {"oven"}
assert kind("baking sheet liner") == set() == kind("wire rack") and kind("medium skillet with lid") == {"stove"} and kind("roasting pan with rack") == {"oven"}
t = walk(rec("heat")); assert t.index("side by side") < t.index("[1] heat") < t.index("Then left to right") < t.index("[3] stir in")
print("walk: naming rule and reading order pass")
