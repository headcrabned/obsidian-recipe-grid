#!/usr/bin/env python3
"""Free, instant test for "is this a recipe at all?", run before any Claude call.
usage: looks.py FILE...   (prints the number of measured amounts in each)"""
import re, sys
from pathlib import Path
NUM = r"(?:\d+(?:[.,/]\d+)?|[½⅓⅔¼¾⅛⅜⅝⅞]|\b(?:an?|one|two|three|four|half))"
UNIT = (r"(?:cups?|tbsps?|tbs|tablespoons?|tsps?|teaspoons?|oz|ounces?|lbs?|pounds?|g|gr|grams?|kg|ml|cl|dl|millilit(?:er|re)s?|lit(?:er|re)s?|quarts?|pints?"
        r"|shots?|jiggers?|parts?|dash(?:es)?|splash(?:es)?|drops?|pinch(?:es)?|handfuls?|cloves?|cans?|sticks?|sprigs?|slices?|scoops?|bunch(?:es)?|barspoons?)")
# lower-case only after a bare number: "5G" and "4 G" are phones, "5 g" is salt
AMOUNT = re.compile(rf"{NUM}[\s-]*(?:fl\.?\s*)?(?:{UNIT}|T|Tb|C)\b\.?(?!\s*(?:of the|in the))", re.M)
LOOSE = re.compile(rf"{NUM}[\s-]*(?:Cups?|CUPS?|Tbsps?|TBSP|Tablespoons?|Tsps?|TSP|Teaspoons?|Oz|OZ|Ounces?|Lbs?|LBS?|Pounds?|Grams?|ML|mL|Shots?|Parts?|Dash(?:es)?|Cans?|Cloves?)\b")

def amounts(text):
    """Distinct measured amounts: '2 cups', '1.5 oz', 'a dash'. Links are ignored."""
    text = re.sub(r"https?://\S+", " ", text)
    return {m[0].lower() for rx in (AMOUNT, LOOSE) for m in rx.finditer(text)}

def looks_like_recipe(text):
    """Only the clear misses fail here. Anything doubtful goes on to Claude, which can also say no."""
    return len(amounts(text)) >= 2

if __name__ == "__main__":
    for f in sys.argv[1:]: print(len(amounts(Path(f).read_text(encoding="utf-8"))), f)
