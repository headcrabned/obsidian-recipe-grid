# How to turn a recipe into recipe.json

Read by the agent before converting. `check.py` is the safety net, not the standard: a grid can pass and still lose something useful.

## Level of detail
A step has a short action (`do`) and an optional `cue`. Write a cue when a competent home cook could get the step wrong without it:
- **How to tell it is done:** "falling off the whisk in thick ribbons", "toothpick comes out clean but for a few moist crumbs".
- **Where to stop:** "just barely combined, some dry flour still showing".
- **What ruins it:** "do not over-mix", "keep covered or it forms a skin", "do not stir after this".
- **Technique that changes the result:** one at a time, in batches, undisturbed, stirring constantly, gently.
- **A state needed before the next step:** "ready when just turning opaque".

**Never fill gaps.** If the original gives no method, amount or time, the grid gives none either. Working out which of its bowls or pans is in use is fine; adding a step is not.

**Say which pan or bowl.** The cook does the first column side by side as prep, then works left to right, one box at a time. Whenever food goes into a bowl, pan, pot or dish it was not already in, and `equipment` lists another one that could be meant, name it in that box: "melt 2 Tbsp butter in large skillet", "whisk in medium bowl", "strain into small bowl". This matters most in the first column, where all those bowls and pans are out at once. Use the size or type that tells it apart ("pot" is not enough when there are two). Once the food is in it, later boxes need not repeat it. This is only for what holds the food while you work, including an appliance with its own container (blender, slow cooker). Never name utensils this way.

**Cooking is a step, not a name.** Prep that needs heat, a machine or a wait gets its own box: toasting and grinding cumin, melting butter, puréeing tomatoes, soaking beans overnight. Knife work and "room temp" stay in the ingredient's name.

If the original does not say what to melt or toast in, list "small pan or bowl" and name it.

**Heat the oven when it is needed.** `preheat` sits above its table, so the cook does it first. If the oven is not needed for more than about 40 minutes (a rise, a soak, a long boil), leave `preheat` out and put it in the cue of the step where it should be switched on: "now heat oven to 400°F".

**Say when, if early prep would spoil.** A first-column step that must wait, because it would burn, wilt or go cold while longer prep finishes, gets the original's timing in its cue: "when the squash is nearly done", "just before serving". Leave it out when waiting does no harm.

Leave out what the action already says ("stir until combined"), reasons, praise and brand advice. When unsure, keep it. List what you drop in `omitted` with a reason.

## Ingredients
- State needed before starting goes in the name: "eggs, room temp", "cold unsalted butter, cubed".
- Amounts inside a step go in braces, and so does the number of pieces: "form into {8} patties". An amount for each piece does not scale, so no braces: "spoon 1–2 Tbsp over each".
- A count that fits the pan or the hand ("sear 2 chops at a time") stays the same in a bigger batch: no braces.
- A second quantity in a name goes in braces so it scales too: "ketchup (or {3 Tbsp} tomato sauce)", "lemon zest (from {1} large lemon)".
- Weights, bricks, skewers and charcoal are equipment, not ingredients.
- Oil, butter or spray for a pan gets its own row, even if the original mentions it only in a step.
- **One row per use.** If the original lists an ingredient once and uses it in two places (or two tables), give each use its own row at the step where it goes in, showing its share and the total: `{"amt": "2 Tbsp (of 3 Tbsp)", "name": "sugar"}` in the dough and `{"amt": "1 Tbsp (of 3 Tbsp)", "name": "sugar"}` with the berries. Shares use the unit of the total, leave out grams, and add up to it: "the remaining sugar" is worked out. If the original does not say how much goes where, write "some (of 3 Tbsp)"; never invent a split. With no amount at all (salt, to taste), a plain row at each use. Never write "divided". Then the step itself need not repeat the amount.
- An ingredient the original already lists separately for each part (sugar for the cake, sugar for the icing) keeps its own amounts, without "(of …)".

## Tables
Use one table. Split only when it would need more than 7 step columns, and then at a natural pause (overnight rest, into the oven). Alternative methods get a table each: "Or: on the grill" in the title of the second. An optional side job (crispy skins, a garnish that needs its own pan) says "optional" in its box, and gets its own table if it is more than one box. A single first-column box may wait for something to its right if its cue says so ("once the scones are baked"); two or more boxes in a row that only start after a long step elsewhere get their own table, with `"split_because": "starts after the 30 min roast"` on it (not shown to the cook). First try combining consecutive actions on the same thing: "spread in pan, bake 60–65 min".

## Around the tables
- `warnings`: only what the cook must know before starting because the original is broken: it stops partway, a step it needs is missing, or it contradicts itself (42 oz of flour is not 5¼ cups). Say what is wrong; never repair it. Shown above everything. An odd or unused ingredient the grid already places is not a warning. Usually empty.
- `equipment`: groups "Bowls and pans", "Tools", "Other". Lowercase. Add a purpose in brackets only when it tells similar items apart, in words that make sense before reading the recipe: "medium bowl (for dry ingredients)", never "(baked)". Count bowls in use at the same time. Leave out measuring cups and spoons (code adds them), and knives and cutting boards.
- `my_notes`: only remarks that are obviously the owner's own experience or plan: "came out raw", "make 1.5x for my pans", shouted reminders. They sit at the very beginning or the very end of the note; "I used…" or "I recommend…" in the middle, inside the ingredients or steps, is the recipe's author speaking and goes in `notes` if it matters. If in doubt, leave it out; it is still in the original text. Say what a remark is about if the words alone do not: "(baking time) 12 min would be perfect". No links, no alternative names.
- `info`: only Servings, Prep, Active, Total and Calories. Prep, Active and Calories only if stated. Total may be a floor added up from stated times ("over 3 hr", "overnight + 3 hr"). No oven temperature or step times: they are in the grid.
- `notes`: storage, serving, variations. Shown after the tables.

## JSON format
```
{"title": str, "source": {"name": site or publisher, "url": only if the text or request gives the real page, never keep.google.com. If the link is lost, name the publisher if the text gives it, else leave source out},
 "info": [{"label": "Servings", "value": "8 scones"}, {"label": "Total", "value": "over 1 hr"}],
 "my_notes": [str], "warnings": [str], "equipment": {"Bowls and pans": [str], "Tools": [str], "Other": [str]}, "notes": [str],
 "omitted": [{"line": exact text from the recipe, "reason": str}],
 "tables": [{"title": str, "preheat": "heat oven to **350°F**" (optional), "split_because": str (optional), "root": NODE}]}
```
NODE is an ingredient `{"amt": "1½ cups (195 g)", "name": "all-purpose flour"}` or a step
`{"do": "fold in", "label": "Flour", "cue": "until a few streaks remain", "in": [NODE, ...]}`.
The first action is the innermost step and the finished dish is the root. A step's column is one past its deepest inner step.
Things done side by side are separate branches; late additions join at the step where they are added.
`label` is a one-word column header. Limits: `do` 48 characters, `cue` 60 plus 25 per extra ingredient row (110 at most), `name` 60.
Amounts use cup, Tbsp, tsp, oz, lb, g and ½ ¼ ⅓ style fractions. If a recipe is split, the later table takes `{"amt": "1 batch", "name": "dough"}`.
