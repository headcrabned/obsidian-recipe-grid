"""Quick, no Claude: the snippet is switched on without losing other settings, and the recipe folder is remembered."""
import json, os, subprocess, sys, tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
with tempfile.TemporaryDirectory() as d:
    d = Path(d).resolve(); vault = d / "My Vault"; (vault / ".obsidian").mkdir(parents=True)
    look = vault / ".obsidian/appearance.json"; look.write_text('{"theme": "obsidian", "enabledCssSnippets": ["mine"]}')
    env = {**os.environ, "XDG_CONFIG_HOME": str(d / "conf"), "XDG_DATA_HOME": str(d / "data")}
    run = lambda script, *a: subprocess.run([sys.executable, str(ROOT / "scripts" / script), *map(str, a)], capture_output=True, encoding="utf-8", env=env)
    assert "no recipe folder set" in run("convert.py", "x.md").stderr
    for _ in range(2):
        r = run("install.py", vault, "Food/Recipes"); assert r.returncode == 0, r.stderr
    assert json.loads(look.read_text()) == {"theme": "obsidian", "enabledCssSnippets": ["mine", "recipe-grid"]}
    assert (vault / ".obsidian/snippets/recipe-grid.css").exists() and (vault / "Food/Recipes").is_dir()
    assert json.loads((d / "conf/obsidian-recipe-grid/config.json").read_text(encoding="utf-8")) == {"folder": str(vault / "Food/Recipes")}
    assert run("install.py", vault, "../outside").returncode and not (d / "outside").exists()
    assert run("install.py", d).returncode
print("install: snippet, settings and recipe folder pass")
