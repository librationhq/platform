#!/usr/bin/env python3
"""road/codeowners.py: print the code-owner file from the rules of road/path_map.toml that ask for the founder.

    codeowners.py [--map <path_map.toml>]     prints what `.github/CODEOWNERS` must hold, byte for byte

One line per rule of a class whose row in road/tier.py's table names `founder` (his own paths, the law, and the
files that say who must approve), in the map's order, each owned by the one team below. GitHub then asks that team
for a review on a pull request that touches such a path, when the branch rule "require review from code owners" is
on. A class that asks for an approver's status instead (`approval`: the other checks, his words as implemented, the
floors' probes) has no line here: road.yml's `approval` job asks for it, from the tier's own reading (#959). Every
line has the same owner, so any line that matches a path owns it: no line ever has no owner.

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
    """The rules the map names on a line of their own inside a folder rule that asks for him (today `road/runner/**`
    inside `road/**`). Every one of them asks for him too: no name is handed over inside a folder of his (#959,
    the second attack). The code-owner file needs nothing for them; tests generate names inside them."""
    folders = [r["glob"][:-2] for r in wall_rules(m) if r["glob"].endswith("/**") and "*" not in r["glob"][:-3]]
    return [r for r in m["rules"]
            if r["glob"].endswith("/**") and any(r["glob"] != f + "**" and r["glob"].startswith(f) for f in folders)]


def render(m):
    rules = wall_rules(m)
    width = max(len(pattern(r["glob"])) for r in rules)
    lines = ["# .github/CODEOWNERS: written by `python3 road/codeowners.py`; never edited by hand.",
             "# Every path that asks for the founder (road/path_map.toml, road/tier.py), owned by one team.",
             "# road/check-fast fails when this file is not what that program prints."]
    lines += [f"{pattern(r['glob']).ljust(width)} {OWNER}" for r in rules]
    return "\n".join(lines) + "\n"


def unseen(paths, m):
    """The paths on which a wall that asks for the founder stands at a name the file cannot see. (1) The tier asks
    the founder for the path and no such glob matches it exactly (each pattern is one such glob, read in exact
    letter case; a folder's pattern sees no file in that folder's place). (2) A node of the path (a folder on the
    way, or the path itself), read through `tier.fold` (letter case and Unicode form), is named by such a rule, or
    is a folder that holds such a rule's paths, and is not spelled as that rule spells it.
    THE INVARIANT IT KEEPS: whenever the tier names the founder for a changed path, the file as GitHub reads it owns
    that path (every line has the same owner, so any matching line owns it), or this names the path, and then
    `decide.py plan` (road.yml's tier job) and road/check-fast fail. road/test_checks.py holds it over generated
    names. A path that asks only for an approval is not the file's to see: `road` holds it (#959)."""
    walls = wall_rules(m)
    exact = {id(r): re.compile(r["re"].pattern, re.DOTALL) for r in walls}
    folders = [(f, x) for f, x, r in tier._folders(m) if "founder" in tier.NEEDS[r["class"]]]
    out = []
    for p in paths:
        if "founder" in tier.measure(p, m)[2] and not any(x.fullmatch(p) for x in exact.values()):
            out.append(p)
            continue
        norm = tier._norm(p) or p
        segs = norm.split("/")
        folded = [tier.fold(s) for s in segs]
        norm_folded = tier._folded_norm(norm)
        candidates = [("/".join(segs[:i]), "/".join(folded[:i])) for i in range(1, len(segs) + 1)]
        if tuple(folded) != norm_folded:
            candidates += [(norm, "/".join(norm_folded[:i])) for i in range(1, len(norm_folded) + 1)]
        for raw, name in candidates:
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
