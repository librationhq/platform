"""The scripted move of #502's slice two: every phone value the tree's check (`test_dialable_fictional_numbers`)
flags is rewritten to the dialable fictional form that check suggests, and nothing else is.

Run from the repository root, on the commit that adds this file:

    python3 -B tools/move_dialable_numbers.py

It rewrites files in place and prints what it moved. Run on that commit, it produces the next commit byte for byte.

WHAT IT MOVES, FILE BY FILE. Its work list is the check's own `violations()` over the tracked tree, so the move and
the law cannot disagree about what a value is. In each file the check flags, every spelling the check flagged as a
value is replaced by `suggestion()` (the same last four digits; the number's own area code when it is admitted, else
201), wherever that exact spelling appears in the file as a phone number: in the value itself, and also in words and
comments of the same file, so that a needle and the message that holds it stay one number. A spelling the check did
not flag in that file is left as it is.

WHAT IT LEAVES. Two files whose point is the spellings themselves (`SPELLING_TESTS`) are rebuilt at run time by
hand in their own commit. Everything the check exempts is untouched, by construction: it is never in the work list.

It refuses to write anything if, in one file, two different numbers (different last seven digits) would land on one
target.
"""
import collections
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from packages.spine.tests.test_dialable_fictional_numbers import (  # noqa: E402
    REPO, _hits, suggestion, tracked, violations)

SPELLING_TESTS = ("packages/spine/tests/test_sms_adapter.py", "packages/spine/tests/test_pii.py")


def plan():
    flagged = collections.defaultdict(set)
    for path, _line, hit in violations(REPO, tracked()):
        if path not in SPELLING_TESTS:
            flagged[path].add(hit)
    return flagged


def main():
    flagged = plan()
    targets = {}
    for path, spellings in sorted(flagged.items()):
        landing = collections.defaultdict(set)
        for spelling in spellings:
            landing[suggestion(spelling)].add(re.sub(r"\D", "", spelling)[-7:])
        clashes = {t: s for t, s in landing.items() if len(s) > 1}
        if clashes:
            raise SystemExit(f"{path}: two different numbers would land on one target: {clashes}")
        targets[path] = {spelling: suggestion(spelling) for spelling in spellings}
    moved = collections.Counter()
    for path, mapping in sorted(targets.items()):
        full = os.path.join(REPO, path)
        text = open(full, encoding="utf-8").read()
        out, last = [], 0
        for at, hit in _hits(text):
            if hit in mapping:
                out.append(text[last:at])
                out.append(mapping[hit])
                last = at + len(hit)
                moved[path] += 1
        out.append(text[last:])
        with open(full, "w", encoding="utf-8", newline="") as f:
            f.write("".join(out))
    for path in sorted(moved):
        print(f"{path}: {moved[path]} occurrence(s) of {len(targets[path])} number(s)")
    print(f"{sum(moved.values())} occurrences in {len(moved)} files")


if __name__ == "__main__":
    main()
