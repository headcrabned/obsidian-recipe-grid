#!/usr/bin/env python3
"""Runs when the browser button opens a recipe: link. Converts the page, reports by desktop notification.
usage: button.py FOLDER 'recipe:...'      The link holds {"url", "text"} as JSON, or just a page address.
Any web page can open such a link, so nothing in it is trusted."""
import json, re, subprocess, sys, tempfile, time
from pathlib import Path
from urllib.parse import unquote
import settings
HERE = Path(__file__).resolve().parent

def parse(link):
    """(url, text or None). Raises ValueError for anything but an http(s) page."""
    body = unquote(link.removeprefix("recipe:"))
    d = json.loads(body) if body.startswith("{") else {"url": body}
    url, text = d.get("url"), d.get("text")
    if not isinstance(url, str) or not re.fullmatch(r"https?://[^\s\"'<>\\]+", url): raise ValueError("not a web page address")
    if text is not None and not isinstance(text, str): raise ValueError("unreadable page text")
    return url, text

def message(code, out, err):
    """(title, body) for the notification."""
    last = (out.strip() or err.strip() or "no output").splitlines()
    if code == 0: return "Recipe saved", Path(re.sub(r"^wrote (.*) after \d+ fix.*$", r"\1", last[-1])).stem
    if code == 3: return "Not a recipe", last[-1].removeprefix("NOT A RECIPE: ") + ". Nothing was saved."
    if code == 2: return "Recipe not saved: checks failed", "\n".join(last[:3])
    line = (err.strip() or out.strip() or "no output").splitlines()[-1]
    if line.startswith("already converted: "): return "Already in your recipes", Path(line[19:]).stem
    return "Recipe not saved", line

def notify(title, body):
    esc = body[:300].replace("&", "&amp;").replace("<", "&lt;")
    subprocess.run(["notify-send", "-a", "Recipe grid", "-i", "accessories-text-editor", "--", title, esc])

def main(folder, link):
    try: url, text = parse(link)
    except ValueError as e: notify("Recipe not saved", str(e)); return 1
    notify("Converting recipe", "This takes about a minute.")
    with tempfile.TemporaryDirectory() as d:
        cmd = [sys.executable, str(HERE / "convert.py"), url, "--out", folder]
        if text: (Path(d) / "page.txt").write_text(text, encoding="utf-8"); cmd += ["--text", str(Path(d) / "page.txt")]
        r = subprocess.run(cmd, capture_output=True, encoding="utf-8")
    settings.DATA.mkdir(parents=True, exist_ok=True)
    with (settings.DATA / "button.log").open("a", encoding="utf-8") as f: f.write(f"{time.strftime('%F %T')} exit {r.returncode} {url}\n{r.stdout}{r.stderr}\n")
    notify(*message(r.returncode, r.stdout, r.stderr)); return r.returncode

if __name__ == "__main__":
    if len(sys.argv) != 3: sys.exit(__doc__)
    sys.exit(main(*sys.argv[1:]))
