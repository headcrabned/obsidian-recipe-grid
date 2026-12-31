# Recipe grids for Obsidian

A [Claude Code](https://code.claude.com) skill that turns a recipe into an Obsidian note you can cook from at a glance. Each ingredient is a row, and each box to the right is a step that spans everything it combines. **It's laid out to be readable on a phone held sideways as well as on a desktop.**

![Lemon blueberry loaf as a grid in Obsidian](docs/loaf.png)

**The format is Michael Chu's**, from [Cooking for Engineers](https://www.cookingforengineers.com/), where recipes have been drawn this way for years. This project is an independent tribute that brings the idea to Obsidian. It isn't affiliated with the site and contains none of its recipes or code.

## What you get

- **The whole recipe in one view.** Read the first column as prep, then work left to right.
- **Fits a sideways phone.** Grids are kept to seven steps across, with tighter spacing and smaller type on small screens, so you can cook from the phone on your counter.
- **½×, 1×, 2× and 3× buttons** that scale every amount, including those inside steps. Pan sizes, times and temperatures stay put. No plugin needed.
- **The cues that matter**, such as "just until no dry streaks remain", in smaller type under each step.
- **Equipment**, listed for a single batch.
- **The original recipe**, word for word, at the bottom and linked to its source.
- **Two checks.** Code compares amounts, times and ingredients with the original, then a second Claude pass cooks through the grid looking for mistakes. If problems remain, no note is written. It can still get things wrong, which is why the original stays in the note.

At the width of a phone held sideways:

<img src="docs/phone.png" width="600" alt="Tomato focaccia grid at the width of a phone held sideways">

## Install

You need Claude Code, Python 3.9 or later, and Obsidian.

```
git clone https://github.com/headcrabned/obsidian-recipe-grid ~/.claude/skills/obsidian-recipe-grid
```

Close Obsidian, then run this with your own vault and the folder you want recipes in:

```
python3 ~/.claude/skills/obsidian-recipe-grid/scripts/install.py ~/path/to/vault "Recipes"
```

That installs one CSS snippet, turns it on and remembers the folder. If you skip this step, Claude asks for your vault and folder the first time you convert something. To do it by hand, copy `assets/recipe-grid.css` into `.obsidian/snippets/` in your vault and enable it under Settings > Appearance > CSS snippets. Each device needs the snippet, so set up your phone too.

### On your phone (Android, iPhone, iPad)

If you use Obsidian Sync with **Themes and snippets** and **Appearance** turned on, the snippet should arrive by itself. Check that `recipe-grid` is on under Settings > Appearance > CSS snippets.

Otherwise, the easiest way is the community plugin [CSS Editor](https://github.com/Zachatoo/obsidian-css-editor), because phones usually hide the `.obsidian` folder:

1. On your phone, open [recipe-grid.css](https://raw.githubusercontent.com/headcrabned/obsidian-recipe-grid/main/assets/recipe-grid.css) and copy all of it.
2. In Obsidian, go to Settings > Community plugins > Browse, then install and enable **CSS Editor**.
3. Open the command palette, run **CSS Editor: Create CSS snippet**, and name it `recipe-grid`.
4. Paste the CSS into the file that opens.
5. Under Settings > Appearance > CSS snippets, make sure `recipe-grid` is on.

**Android without a plugin:** use a file manager that can show hidden files. Put `recipe-grid.css` in `.obsidian/snippets/` inside your vault, creating `snippets` if it's missing. Then go to Settings > Appearance > CSS snippets, tap **Reload snippets** and turn it on. The iPhone's Files app doesn't show `.obsidian`, so use the plugin there.

## Use

Ask Claude Code, for example:

> Save this to Obsidian: https://example.com/banana-bread

You can also paste a recipe, or point it at a note you already have. Your original note is only read, never changed.

It works without a chat too:

```
python3 ~/.claude/skills/obsidian-recipe-grid/scripts/convert.py "https://example.com/banana-bread"
```

A recipe takes about 15 to 60 seconds and counts toward your Claude usage.

### Browser button (Linux)

Some sites block downloads. The button reads the page you have open instead:

```
python3 ~/.claude/skills/obsidian-recipe-grid/scripts/install_button.py
```

Open the page it names and drag the button to your bookmarks bar. Tested with Firefox.

How it works:

1. The button is a bookmark holding a little JavaScript ([`bookmarklet.js`](scripts/bookmarklet.js)). Pressed on a recipe page, it reads the page's recipe data, or else the text you selected or the visible text.
2. It opens a `recipe:` link with that text inside. Your browser asks once per site before allowing this.
3. The installer registered `recipe:` links to [`button.py`](scripts/button.py) on your computer, which runs the same converter as the skill. The text goes to Claude and nowhere else.
4. A small terminal window shows each stage and what the checks found, then a notification says where things ended up. Closing the window cancels the conversion.

New notes land in the folder you gave `install.py`. If you change that folder, run `install_button.py` again.

## Good to know

- Tested on Linux, with Obsidian on the desktop. The phone layout has only been checked at phone size on a desktop.
- The buttons don't remember their setting: a note opens at 1×.
- Recipes on the web belong to their authors. Notes keep the source link and full text for your own use, so think before publishing them.
- The recipes in `examples/` were written for this project's tests and haven't been kitchen-tested.

## Development

`python3 tests/run.py` runs the quick tests. `python3 tests/test_review.py` checks the reviewer and calls Claude. The rules Claude follows are in [`references/guide.md`](references/guide.md).

## License

[MIT](LICENSE). The license covers this code, not the recipes you convert.
