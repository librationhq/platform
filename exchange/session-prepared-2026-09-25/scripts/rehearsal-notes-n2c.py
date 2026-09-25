#!/usr/bin/env python3
"""Append one dated correction after each of the three N2b wire notes in REHEARSAL.md (door 4464 A4). Blocks untouched."""
import sys, pathlib
p = pathlib.Path(sys.argv[1]); lines = p.read_text(encoding="utf-8").split("\n")
idx = [i for i, l in enumerate(lines) if l.startswith("> *Dated note, 2026-09-24 (N2b, ruling 71)")]
assert len(idx) == 3, idx
CORR = ("> *Correction, later on 2026-09-24 (N2c; door 4464 A4): with N2c the seam refusal comes BEFORE the fence, so a "
        "refused block leaves the notice `approved` and its item `pending` — nothing is left `dispatching` and the "
        "`resume_send` sentence above no longer applies. With `wire = \"fake\"` added, the frozen leg prints exactly the "
        "documented refusal and the lifted leg sends.*")
for i in sorted(idx, reverse=True):
    assert lines[i+1] == "", (i, lines[i+1])
    lines[i+1:i+1] = ["", CORR]
p.write_text("\n".join(lines), encoding="utf-8")
print("appended 3 corrections")
