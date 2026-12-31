"""Live test (calls Claude 6 times, about a minute): the reviewer must catch planted cooking errors that check.py cannot see."""
import sys
from concurrent.futures import ThreadPoolExecutor
from test_check import BREAD, ICE, LOAF, find, load
from convert import GUIDE, SAFE, problems, review
G = GUIDE.read_text(encoding="utf-8")
def step(rec, label): return find(rec["tables"][0]["root"], label)[0]
def move(rec, name, src, dst):
    s, d = step(rec, src), step(rec, dst)
    x = next(i for i in s["in"] if name in i.get("name", "")); s["in"].remove(x); d["in"].append(x)
boiled, t1 = load(ICE); move(boiled, "bourbon", "off heat", "bring to a bare simmer")   # bourbon simmered with the cream
early, t2 = load(ICE); step(early, "whisk in medium bowl")["cue"] = "until smooth"        # yolks would sit through a 1-hour steep
bowl, t3 = load(LOAF); step(bowl, "toss in small bowl")["do"] = "toss"                    # which bowl?
cases = [("bourbon simmered", boiled, t1, True), ("yolks started too early", early, t2, True), ("bowl not named", bowl, t3, True)]
cases += [(f"sound {n}", *load(n), False) for n in (LOAF, BREAD, ICE)]
def run(case):
    name, rec, txt, want = case
    v = review(rec, G, f"{SAFE}\n<<<RECIPE\n{txt}\nRECIPE>>>\n", "sonnet")
    return name, want, len(problems(rec, txt)), v["problems"] + v["unnamed"]
failed = 0
for name, want, hard, v in ThreadPoolExecutor(6).map(run, cases):
    ok = bool(v) == want; failed += not ok
    print("PASS" if ok else "FAIL", name, "| code checks:", hard, "| reviewer:", v)
sys.exit(bool(failed))
