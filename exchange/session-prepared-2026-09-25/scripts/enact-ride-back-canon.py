#!/usr/bin/env python3
"""Enact the three canon texts for a reporter's No (the founder's rulings 134, 135; ruling 95).

PREPARED 2026-09-30 by the accountable hand; NOT RUN on any integrated tree until the founder
has ratified the three texts by their digests. Usage:
    enact-ride-back-canon.py <ARCHITECTURE.md> <founder-texts dir> [--check]
It replaces exactly three lines of canon, each asserted byte-for-byte before it is replaced,
with the three prepared texts, each asserted by its sha256. `--check` writes nothing."""
import hashlib, pathlib, sys

arch = pathlib.Path(sys.argv[1]); texts = pathlib.Path(sys.argv[2]); check = "--check" in sys.argv
WANT = {  # file -> (sha256 of the text he ratifies, 1-based line it replaces, that line's exact bytes)
    "s57.txt": ("4d08a920f33091e3ab10098a4f798888e4a13f303d3aed652f4c95086bf3d6c7", 964,
                "confirmed · unobtainable — cures BP-6) · **retention.\\*** (`shredded` ·"),
    "cell.txt": ("938582d2d8d96051af4eea76f8f1bc4c84a90945133e587574e998318171181c", 1045,
                 "class_selected · ride_back_sent · sample_sent · confirmed · unobtainable ·"),
    "s59.txt": ("d55cece161d6810e6cf8331e0a2ca3d6e433eb5a9a8db42f2d6b89f52e446fe0", 1516,
                "`closed_unverified`."),
}
lines = arch.read_text(encoding="utf-8").split("\n")
new = {}
for name, (sha, lineno, old) in WANT.items():
    raw = (texts / name).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == sha, f"{name}: digest differs from the ratified one"
    assert lines[lineno - 1] == old, f"canon line {lineno} is not the line the text replaces: {lines[lineno - 1]!r}"
    new[lineno] = raw.decode("utf-8").rstrip("\n")
for lineno in sorted(new, reverse=True):  # bottom-up, so earlier line numbers stay true
    lines[lineno - 1:lineno] = new[lineno].split("\n")
out = "\n".join(lines)
print("three lines asserted; three texts asserted by digest;",
      "would write" if check else "writing", len(out.encode()), "bytes")
if not check:
    arch.write_text(out, encoding="utf-8")
