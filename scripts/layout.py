"""Places a recipe tree on a grid, in the style of Cooking for Engineers. The JSON format is in references/guide.md."""
import re, sys


def is_leaf(n):
    return "in" not in n


class Layout:
    """Places a merge tree on a grid.

    Leaves (ingredients) sit in column 0, one per row. A step node sits in column
    level(node) = 1 + max(level of its step children), spanning every ingredient row
    beneath it. Gaps between where an input ends and where its parent step begins are
    filled with 'blank' cells so the row visually runs into the merge box.
    """

    def __init__(self, root):
        self.cells = []  # dicts: row, col, rowspan, colspan, kind, data
        self.nrows = 0
        self.headers = {}  # col -> label
        self.depth = self.place(root)[0]
        self.cols = self.depth + 1

    def level(self, n):
        if is_leaf(n):
            return 0
        return 1 + max((self.level(c) for c in n["in"] if not is_leaf(c)), default=0)

    def place(self, n):
        """Returns (level, first_row, last_row)."""
        if is_leaf(n):
            r = self.nrows
            self.nrows += 1
            self.cells.append(dict(row=r, col=0, rs=1, cs=1, kind="ing", data=n))
            return 0, r, r
        lvl = self.level(n)
        # Deepest sub-steps first: rows then read top-to-bottom in the order things
        # get used, whatever order the JSON lists them in. sorted() is stable.
        kids = sorted(n["in"], key=lambda c: -self.level(c))
        spans = [self.place(c) for c in kids]
        first = min(s[1] for s in spans)
        last = max(s[2] for s in spans)
        self.cells.append(dict(row=first, col=lvl, rs=last - first + 1, cs=1, kind="step", data=n))
        self.headers.setdefault(lvl, n.get("label") or header_from(n["do"]))
        for c, (clvl, cfirst, clast) in zip(kids, spans):
            gap = lvl - clvl - 1
            if gap > 0:
                self.cells.append(dict(row=cfirst, col=clvl + 1, rs=clast - cfirst + 1,
                                       cs=gap, kind="blank", data=None))
        return lvl, first, last


def header_from(do):
    words = re.sub(r"[+*]", "", do).replace(",", " ").split()
    for w in words:
        if len(w) > 2 and w.lower() not in {"the", "and", "with", "into", "then"}:
            return w.capitalize()
    return words[0].capitalize() if words else ""


def validate(rec):
    def walk(n, path):
        if is_leaf(n):
            if "name" not in n:
                sys.exit(f"{path}: ingredient needs 'name'")
            return
        if "do" not in n or not n["in"]:
            sys.exit(f"{path}: step needs 'do' and a non-empty 'in'")
        for i, c in enumerate(n["in"]):
            walk(c, f"{path}.in[{i}]")
    for i, t in enumerate(rec["tables"]):
        walk(t["root"], f"tables[{i}].root")
