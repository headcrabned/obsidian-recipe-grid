#!/usr/bin/env python3
"""All quick tests side by side, no Claude needed. Exit 1 if any fails."""
import subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
runs = [subprocess.Popen([sys.executable, str(HERE / f"test_{t}.py")]) for t in ("check", "scale", "walk", "button", "install")]
sys.exit(max([abs(p.wait()) for p in runs]) and 1)
