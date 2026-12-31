"""Quick, no Claude: links, the recipe test, notification wording."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from urllib.parse import quote
from button import message, parse
from convert import page_title
from looks import looks_like_recipe
link = lambda d: "recipe:" + quote(json.dumps(d), safe="")
assert parse(link({"url": "https://a.com/x?y=1%202", "text": "1 cup é"})) == ("https://a.com/x?y=1%202", "1 cup é")
assert parse("recipe:https%3A%2F%2Fa.com%2Fx") == ("https://a.com/x", None)
for bad in ("recipe:file:///etc/passwd", "recipe:--out", "recipe:{", link({"url": "javascript:1"}), link({"url": 'https://a.com/"\nx'}), link({"url": "https://a.com", "text": [1]}), link({})):
    try: parse(bad)
    except ValueError: continue
    raise AssertionError(bad)
for t in ("1 cup flour, 2 eggs, 1 tsp salt", "1.5 oz gin\n0.5 oz lemon", "2 shots espresso, 100ml milk", "200 g rice, a pinch of salt", "½ cup milk\n1 T butter"): assert looks_like_recipe(t), t
for t in ("Our new 5G phone has 2 cameras", "Top 10 news. 3 people hurt.", "Best cup of the year, by two teams", "https://a.com/2-cups-1-oz"): assert not looks_like_recipe(t), t
assert message(0, "wrote /v/Recipes/Miso Soup.md after 1 fix round(s)\n", "") == ("Recipe saved", "Miso Soup")
assert message(3, "NOT A RECIPE: a news article\n", "") == ("Not a recipe", "a news article. Nothing was saved.")
assert message(1, "", "Traceback\nalready converted: /v/Miso Soup.md\n")[0] == "Already in your recipes"
for a, b in (("# Moist Banana Bread Recipe\nx", "Moist Banana Bread"), ("# Mac &amp; Cheese (with Video)\n", "Mac & Cheese"), ("# Recipe\n", "Recipe"), ("# None\n", None), ("Bread\n", None)): assert page_title(a) == b, (a, page_title(a))
import tempfile
from button import claim, plain
assert plain("a\x1b]0;x\x07b\r\x9bc\nd é½") == "a]0;xbc\nd é½"
with tempfile.TemporaryDirectory() as d:
    d = Path(d); (d / "job.json").write_text("{}"); assert claim(d) == {} and claim(d) is None  # only one of window and fallback converts
print("button: links, recipe test, titles and messages pass")
