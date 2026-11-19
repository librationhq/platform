#!/usr/bin/env python3
"""road/codeowners.py: print the code-owner file from the wall rules of road/path_map.toml.

    codeowners.py [--map <path_map.toml>]     prints what `.github/CODEOWNERS` must hold, byte for byte

One line per rule of a class that needs the founder (road/tier.py's table), in the map's order, each owned by the
one team below. GitHub then asks that team for a review on a pull request that touches such a path, when the
branch rule "require review from code owners" is on.

A glob of the map is turned into GitHub's pattern form (the gitignore form): a rule fixed at the root gets a
leading `/`; `dir/**` becomes `/dir/`; a leading `**/` stays; a `**` that ends a name becomes `*`; `**X**` (X in
any segment) becomes `*X*`. A glob that cannot be carried (`?`, `[`, `!`, `#`, a blank, a `**` in the middle) is
refused: exit 2, nothing printed.

What the file cannot say, and what covers it: GitHub reads these patterns with exact letter case, the map reads
its wall rules in any case; `unseen()` names the changed paths that the map walls and no pattern here matches,
and road/check-fast fails on them.
Standard library only; runs on Python 3.12."""
import argparse, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import tier  # noqa: E402  (the map and which classes need the founder)

OWNER = "@librationhq/keepers"


def pattern(glob):
    if not glob or any(c in glob for c in "?[]!#\\ \t") or "***" in glob:
        raise ValueError(f"the code-owner file cannot carry the glob {glob!r}")
    if glob.startswith("**") and not glob.startswith("**/"):  # **X**: X anywhere in a path
        inner = glob[2:-2]
        if not glob.endswith("**") or len(glob) < 5 or "/" in inner or "*" in inner:
            raise ValueError(f"the code-owner file cannot carry the glob {glob!r}")
        return f"*{inner}*"
    head, body = ("**/", glob[3:]) if glob.startswith("**/") else ("/", glob)
    if body.endswith("/**"):
        body = body[:-2]
    elif body.endswith("**"):
        body = body[:-1]
    if "**" in body or not body:
        raise ValueError(f"the code-owner file cannot carry the glob {glob!r}")
    return head + body


def wall_rules(m):
    return [r for r in m["rules"] if "founder" in tier.NEEDS[r["class"]]]


def render(m):
    rules = wall_rules(m)
    width = max(len(pattern(r["glob"])) for r in rules)
    lines = ["# .github/CODEOWNERS: written by `python3 road/codeowners.py`; never edited by hand.",
             "# Every wall path of road/path_map.toml, owned by one team. road/check-fast fails when this file",
             "# is not what that program prints."]
    lines += [f"{pattern(r['glob']).ljust(width)} {OWNER}" for r in rules]
    return "\n".join(lines) + "\n"


def unseen(paths, m):
    """The paths the map walls that no pattern of the file matches: a wall rule matched them only by folding
    letter case. (Each pattern is one wall glob, so the file sees a path when a wall glob matches it exactly.)"""
    exact = [re.compile(r["re"].pattern, re.DOTALL) for r in wall_rules(m)]
    return [p for p in paths if "founder" in tier.NEEDS[tier.classify(p, m)[0]]
            and not any(rx.fullmatch(p) for rx in exact)]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--map")
    a = ap.parse_args(argv)
    try:
        sys.stdout.write(render(tier.load_map(a.map)))
    except ValueError as e:
        print(f"codeowners.py: {e}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
