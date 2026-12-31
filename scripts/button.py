#!/usr/bin/env python3
"""Runs when the browser button opens a recipe: link. Converts the page in a small terminal window that shows each stage,
or quietly if no terminal is found, and reports by desktop notification.
usage: button.py FOLDER 'recipe:...'      The link holds {"url", "text"} as JSON, or just a page address.
Any web page can open such a link, so nothing in it is trusted."""
import json, os, queue, re, shutil, subprocess, sys, tempfile, threading, time
from pathlib import Path
from urllib.parse import unquote
import settings
from convert import STAGE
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

def plain(s):
    """Page text can reach the window: without control characters it cannot send the terminal commands."""
    return "".join(c for c in s if c == "\n" or c.isprintable())

TERMINALS = (("xdg-terminal-exec",), ("konsole", "-e"), ("gnome-terminal", "--"), ("xfce4-terminal", "--disable-server", "--title=Recipe grid", "-x"),
             ("kitty",), ("alacritty", "-e"), ("x-terminal-emulator", "-e"), ("xterm", "-e"))
def open_window(cmd):
    for name, *flags in TERMINALS:
        if exe := shutil.which(name):
            return subprocess.Popen([exe, *flags, *cmd], start_new_session=True, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

def claim(job):
    """The job, for whoever asks first: a window that opens late must not convert the page again."""
    try: os.rename(job / "job.json", job / "taken.json")
    except OSError: return None
    return json.loads((job / "taken.json").read_text(encoding="utf-8"))

def follow(cmd, window):
    """Run the converter. In a window, show each stage with a running clock."""
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, encoding="utf-8")
    lines = queue.Queue(); err = []; stage, since = "Starting", time.time()
    def read():
        for l in p.stderr: lines.put(l)
        lines.put(None)
    threading.Thread(target=read, daemon=True).start()
    show = lambda end: print(f"\r\033[K{stage} … {time.time() - since:.0f} s", end=end, flush=True) if window else None
    while True:
        try: l = lines.get(timeout=1)
        except queue.Empty: show(""); continue
        if l is None: break
        if not l.startswith(STAGE): err.append(l); continue
        text = plain(l[len(STAGE):].rstrip("\n"))
        if text.startswith("  - "):
            if stage: show("\n")
            stage = ""
            if window: print(text, flush=True)
        else:
            if stage: show("\n")
            stage, since = text, time.time(); show("")
    if stage: show("\n")
    out = p.stdout.read(); return p.wait(), out, "".join(err)

def work(job, window):
    j = claim(job)
    if not j: return 0
    url, page = j["url"], job / "page.txt"
    if window: print(f"Converting {plain(url)}\nClosing this window cancels it.\n", flush=True)
    else: notify("Converting recipe", "This takes about a minute.")
    cmd = [sys.executable, str(HERE / "convert.py"), url, "--out", j["folder"], "--progress"] + (["--text", str(page)] if page.exists() else [])
    try: code, out, err = follow(cmd, window)
    finally: shutil.rmtree(job, ignore_errors=True)
    settings.DATA.mkdir(parents=True, exist_ok=True)
    with (settings.DATA / "button.log").open("a", encoding="utf-8") as f: f.write(f"{time.strftime('%F %T')} exit {code} {url}\n{out}{err}\n")
    title, body = message(code, out, err); notify(title, body)
    if window:
        print(f"\n{title}: {plain(body)}\n")
        if code: input("Press Enter to close.")
        else: print("This window closes in 10 seconds."); time.sleep(10)
    return code

def main(folder, link):
    try: url, text = parse(link)
    except ValueError as e: notify("Recipe not saved", str(e)); return 1
    job = Path(tempfile.mkdtemp(prefix="recipe-grid-"))
    if text: (job / "page.txt").write_text(text, encoding="utf-8")
    (job / "job.json").write_text(json.dumps({"url": url, "folder": folder}), encoding="utf-8")
    if open_window([sys.executable, str(HERE / "button.py"), "--window", str(job)]):
        for _ in range(50):
            time.sleep(0.1)
            if not (job / "job.json").exists(): return 0  # the window has it
    return work(job, False)

if __name__ == "__main__":
    if len(sys.argv) != 3: sys.exit(__doc__)
    sys.exit(work(Path(sys.argv[2]), True) if sys.argv[1] == "--window" else main(*sys.argv[1:]))
