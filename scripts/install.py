#!/usr/bin/env python3
"""Install or update the recipe-grid CSS snippet in an Obsidian vault, switch it on, and remember where new recipes go.
usage: install.py /path/to/vault [RECIPE_FOLDER]      (RECIPE_FOLDER: inside the vault, default "Recipes", made if missing)
Close Obsidian first, or it may undo the switch.
By hand: copy assets/recipe-grid.css to <vault>/.obsidian/snippets/, then enable it under
Settings > Appearance > CSS snippets."""
import json, shutil, sys
from pathlib import Path
import settings

def snippet(vault):
    conf = Path(vault) / ".obsidian"
    if not conf.is_dir():
        sys.exit(f"{conf} not found: open the vault in Obsidian once first")
    (conf / "snippets").mkdir(exist_ok=True)
    shutil.copy(Path(__file__).resolve().parent.parent / "assets/recipe-grid.css", conf / "snippets")
    f = conf / "appearance.json"
    look = json.loads(f.read_text(encoding="utf-8")) if f.exists() and f.read_text(encoding="utf-8").strip() else {}
    on = look.setdefault("enabledCssSnippets", [])
    if "recipe-grid" not in on:
        on.append("recipe-grid")
        f.write_text(json.dumps(look, indent=2), encoding="utf-8")
    print(f"recipe-grid.css installed and enabled in {conf}")

def main(vault, recipes="Recipes"):
    vault = Path(vault).expanduser().resolve()
    folder = (vault / recipes).resolve()
    if folder != vault and vault not in folder.parents: sys.exit(f"{folder} is not inside {vault}")
    snippet(vault)
    folder.mkdir(parents=True, exist_ok=True)
    settings.save(folder)
    print(f"new recipes go to {folder}")

if __name__ == "__main__":
    if len(sys.argv) not in (2, 3): sys.exit(__doc__)
    main(*sys.argv[1:])
