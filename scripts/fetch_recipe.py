#!/usr/bin/env python3
"""Fetch a recipe page and print the recipe content as plain text for reading.

usage: fetch_recipe.py URL

Strategy, in order:
  1. schema.org Recipe JSON-LD (most mainstream recipe sites) -> ingredients + steps
  2. <script type="text/markdown"> blocks (some hand-built sites embed the recipe this way)
  3. fallback: visible page text with scripts/styles/nav stripped
Standard library only.
"""
import json, re, sys, urllib.request
from html.parser import HTMLParser


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) recipe-fetch"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode(r.headers.get_content_charset() or "utf-8", "replace")


def find_recipes(node):
    if isinstance(node, list):
        for x in node:
            yield from find_recipes(x)
    elif isinstance(node, dict):
        t = node.get("@type")
        if t == "Recipe" or (isinstance(t, list) and "Recipe" in t):
            yield node
        for v in node.values():
            if isinstance(v, (dict, list)):
                yield from find_recipes(v)


def steps(instr):
    if isinstance(instr, str):
        return [s for s in re.split(r"\n+", instr) if s.strip()]
    out = []
    for i in instr or []:
        if isinstance(i, str):
            out.append(i)
        elif i.get("@type") == "HowToSection":
            out.append(f"[{i.get('name', '')}]")
            out.extend(steps(i.get("itemListElement")))
        else:
            out.append(i.get("text") or i.get("name") or "")
    return out


class Text(HTMLParser):
    SKIP = {"script", "style", "nav", "header", "footer", "noscript", "svg"}

    def __init__(self):
        super().__init__()
        self.skip = 0
        self.buf = []

    def handle_starttag(self, tag, attrs):
        if tag in self.SKIP:
            self.skip += 1
        if tag in {"p", "li", "br", "h1", "h2", "h3", "tr", "div"}:
            self.buf.append("\n")

    def handle_endtag(self, tag):
        if tag in self.SKIP and self.skip:
            self.skip -= 1

    def handle_data(self, d):
        if not self.skip:
            self.buf.append(d)


def main(url):
    page = fetch(url)
    for m in re.finditer(r'<script[^>]+application/ld\+json[^>]*>(.*?)</script>', page, re.S | re.I):
        try:
            data = json.loads(m.group(1))
        except ValueError:
            continue
        for r in find_recipes(data):
            print(f"# {r.get('name')}\nyield: {r.get('recipeYield')}  prep: {r.get('prepTime')}  cook: {r.get('cookTime')}  total: {r.get('totalTime')}\n")
            print("## Ingredients")
            for i in r.get("recipeIngredient", []):
                print(f"- {i}")
            print("\n## Steps")
            for n, s in enumerate(steps(r.get("recipeInstructions")), 1):
                print(f"{n}. {s}")
            return
    m = re.search(r'<script[^>]+type="text/markdown"[^>]*>(.*?)</script>', page, re.S | re.I)
    if m:
        print(m.group(1).strip())
        return
    p = Text()
    p.feed(page)
    text = re.sub(r"\n\s*\n+", "\n\n", "".join(p.buf)).strip()
    print(text)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
