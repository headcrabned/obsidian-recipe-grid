"""Where new notes go, and where working files are kept. Nothing is stored inside the skill's own folder."""
import json, os
from pathlib import Path
CONFIG = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config") / "obsidian-recipe-grid/config.json"
DATA = Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local/share") / "obsidian-recipe-grid"

def folder():
    """The recipe folder saved by install.py, or None."""
    try: return json.loads(CONFIG.read_text(encoding="utf-8")).get("folder")
    except (OSError, ValueError): return None

def save(path):
    CONFIG.parent.mkdir(parents=True, exist_ok=True)
    CONFIG.write_text(json.dumps({"folder": str(path)}, ensure_ascii=False, indent=1), encoding="utf-8")
