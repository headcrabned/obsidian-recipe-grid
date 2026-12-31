#!/usr/bin/env python3
"""Set up the browser button on Linux: recipe: links go to button.py, and button.html holds the bookmark to drag.
usage: install_button.py [FOLDER]      (where new recipes land; default: the folder saved by install.py)"""
import html, re, subprocess, sys
from pathlib import Path
from urllib.parse import quote
import settings
HERE = Path(__file__).resolve().parent

def bookmark():
    js = re.sub(r"^\s*//.*$", "", (HERE / "bookmarklet.js").read_text(encoding="utf-8"), flags=re.M)
    return "javascript:" + quote(re.sub(r"\n\s*", " ", js).strip(), safe="(){}[];:,.=>!?&|+*/'$@ ")

def main(folder):
    folder = Path(folder).expanduser().resolve()
    if not folder.is_dir(): sys.exit(f"{folder} is not a folder")
    arg = lambda s: '"' + re.sub(r'(["`$\\])', r"\\\1", str(s)).replace("\\", "\\\\").replace("%", "%%") + '"'
    apps = Path.home() / ".local/share/applications"; apps.mkdir(parents=True, exist_ok=True)
    (apps / "obsidian-recipe-grid.desktop").write_text(f"""[Desktop Entry]
Type=Application
Name=Recipe grid for Obsidian
Exec={arg(sys.executable)} {arg(HERE / 'button.py')} {arg(folder)} %u
MimeType=x-scheme-handler/recipe;
NoDisplay=true
Terminal=false
""", encoding="utf-8")
    subprocess.run(["update-desktop-database", str(apps)], check=True)
    subprocess.run(["xdg-mime", "default", "obsidian-recipe-grid.desktop", "x-scheme-handler/recipe"], check=True)
    settings.DATA.mkdir(parents=True, exist_ok=True)
    page = settings.DATA / "button.html"
    page.write_text(f"""<!DOCTYPE html><meta charset="utf-8"><title>Recipe button</title>
<body style="font:18px/1.5 sans-serif;max-width:34em;margin:3em auto;padding:0 1em">
<h1>Recipe button</h1><p>Drag this to the bookmarks bar (Ctrl+Shift+B shows it):</p>
<p><a style="padding:.5em 1em;border:2px solid;border-radius:.5em" href="{html.escape(bookmark())}">Recipe</a></p>
<p>Press it on a recipe page. The first time on each site, Firefox asks whether to open the link; tick "Always allow".</p>
""", encoding="utf-8")
    print(f"recipes go to {folder}\nnow open {page} and drag the button to the bookmarks bar")

if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) == 2 else settings.folder()
    if len(sys.argv) > 2 or not target: sys.exit(__doc__)
    main(target)
