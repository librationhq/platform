#!/usr/bin/env python3
"""Insert three dated notes before REHEARSAL.md's hand-run `class Wire:` blocks (door 4457 A3).
Anchors: every `class Wire:` line; each must sit inside a ```bash fence found within 12 lines above. Blocks untouched."""
import sys, pathlib
p = pathlib.Path(sys.argv[1]); lines = p.read_text(encoding="utf-8").split("\n")
wires = [i for i, l in enumerate(lines) if l.startswith("class Wire:")]
assert len(wires) == 3, wires
fences = []
for i in wires:
    f = next(j for j in range(i, max(i-40, 0), -1) if lines[j].strip() == "```bash")
    assert not any("⌁" in l or "⚑" in l for l in lines[f-1:i+2]), f
    fences.append(f)
NOTE = ("> *Dated note, 2026-09-24 (N2b, ruling 71): every seam now declares `wire`. Add `wire = \"fake\"` inside the "
        "`class Wire:` below before running this block, or `run_send` refuses the seam by name; a refused notice is left "
        "`dispatching` with its rows `queued`, and `resume_send` drives them. The block itself is kept as measured.*")
for f in sorted(fences, reverse=True):
    lines[f:f] = [NOTE, ""]
p.write_text("\n".join(lines), encoding="utf-8")
print("inserted 3 notes before fences at lines", [f+1 for f in sorted(fences)])
