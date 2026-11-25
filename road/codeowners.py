#!/usr/bin/env python3
"""road/codeowners.py: print the code-owner file from the rules of road/path_map.toml that ask for the founder.

    codeowners.py [--map <path_map.toml>]     prints what `.github/CODEOWNERS` must hold, byte for byte

One line per rule of a class whose row in road/tier.py's table names `founder` (his own paths, the law, and the
files that say who must approve), in the map's order, each owned by the one team below. GitHub then asks that team
for a review on a pull request that touches such a path, when the branch rule "require review from code owners" is
on. A class that asks for an approver's status instead (`approval`: the other checks, his words as implemented, the
floors' probes) has no line of an owner here: road.yml's `approval` job asks for it, from the tier's own reading
(#959). Where the map hands over a name inside a folder of his (`road/suite.py` inside `road/`), a line with that
pattern and NO owner follows the folder's: GitHub's file reads the last matching line, and an owner-less line as
"nobody owns this". (That reading of GitHub's is its documentation's; road/test_checks.py can test git's matcher of
each pattern and the last-match rule, not GitHub itself.)

A glob of the map is turned into GitHub's pattern form (the gitignore form): a rule fixed at the root gets a
leading `/`; `dir/**` becomes `/dir/`; a leading `**/` stays; a `**` that ends a name becomes `*`; `**X**` (X in
any segment) becomes `*X*`. A glob that cannot be carried (`?`, `[`, `!`, `#`, a blank, a `**` in the middle) is
refused: exit 2, nothing printed.

What the file cannot say, and what covers it: GitHub reads these patterns with exact letter case, the map reads
its wall rules in any case and Unicode form, at every level of a path (road/tier.py's `fold`); `unseen()` names
the changed paths on which a wall that asks for the founder stands at a name no pattern here sees (a twin of such
a file, of a folder that holds one, or a folder on the way spelled so), and road/check-fast fails on them. A twin
of a path that asks for an approval needs no pattern: `road` asks for it by the tier, which reads every form.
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


def carved(m):
    """The rules handed over by name inside a folder that is his (`road/suite.py`, `road/runner/**` inside `road/**`):
    the map gives them first, so they are not his; the code-owner file must say so after the folder's line."""
    folders = [r["glob"][:-2] for r in wall_rules(m) if r["glob"].endswith("/**") and "*" not in r["glob"][:-3]]
    return [r for r in m["rules"] if "founder" not in tier.NEEDS[r["class"]] and any(r["glob"].startswith(f) for f in folders)]


def render(m):
    """In GitHub's code-owner file the LAST matching line decides, and a line with a pattern and no owner leaves its
    paths to nobody. So: a line for each rule that asks for the founder, in the map's order; then, for each name the
    map hands over inside a folder of his, a line with no owner (and, for a file's name, its folder form owned again:
    what lies under a handed-over name is his); then again every line of his that can match inside those names (one
    that is not fixed at the root, or that lies under a carved name), so that the carving takes nothing of his."""
    rules, carve = wall_rules(m), carved(m)
    owned = lambda glob: f"{pattern(glob)} {OWNER}"  # noqa: E731
    body = [owned(r["glob"]) for r in rules]
    for r in carve:
        body.append(pattern(r["glob"]))
        if "*" not in r["glob"]:
            body.append(f"{pattern(r['glob'])}/ {OWNER}")
    prefixes = tuple(pattern(r["glob"]) for r in carve)
    body += [owned(r["glob"]) for r in rules
             if not pattern(r["glob"]).startswith("/") or pattern(r["glob"]).startswith(prefixes)]
    width = max(len(line.split()[0]) for line in body)
    lines = ["# .github/CODEOWNERS: written by `python3 road/codeowners.py`; never edited by hand.",
             "# Every path that asks for the founder (road/path_map.toml, road/tier.py), owned by one team. A line with",
             "# no owner is a name the map hands over inside a folder of his: the last matching line decides.",
             "# road/check-fast fails when this file is not what that program prints."]
    lines += [line.split()[0].ljust(width) + f" {OWNER}" if len(line.split()) > 1 else line for line in body]
    return "\n".join(lines) + "\n"


def unseen(paths, m):
    """The paths on which a wall that asks for the founder stands at a name the file cannot see. (1) The tier asks
    the founder for the path and no such glob matches it exactly (each pattern is one such glob, read in exact
    letter case; a folder's pattern sees no file in that folder's place). (2) A node of the path (a folder on the
    way, or the path itself), read through `tier.fold` (letter case and Unicode form), is named by such a rule, or
    is a folder that holds such a rule's paths, and is not spelled as that rule spells it. So whenever the tier
    names the founder, the file asks him or road/check-fast fails. A path that asks only for an approval is not
    the file's to see: `road` holds it (#959)."""
    walls = wall_rules(m)
    exact = {id(r): re.compile(r["re"].pattern, re.DOTALL) for r in walls}
    folders = [(f, x) for f, x, r in tier._folders(m) if "founder" in tier.NEEDS[r["class"]]]
    out = []
    for p in paths:
        if "founder" in tier.measure(p, m)[2] and not any(x.fullmatch(p) for x in exact.values()):
            out.append(p)
            continue
        segs = (tier._norm(p) or p).split("/")
        folded = [tier.fold(s) for s in segs]
        for i in range(1, len(segs) + 1):
            raw, name = "/".join(segs[:i]), "/".join(folded[:i])
            r = next((r for r in walls if r["re"].fullmatch(name)), None)
            if (r and not exact[id(r)].fullmatch(raw)) or any(f.fullmatch(name) and not x.fullmatch(raw) for f, x in folders):
                out.append(p)
                break
    return out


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
