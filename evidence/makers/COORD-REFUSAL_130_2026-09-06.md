# COORD — PR #130 refused: the doors README's "How to read one" paragraph

**Verdict from the fifth records door: DO NOT LAND. One ground.**

## The ground as the door stated it

The maker cured exactly the two phrases #129b named and left the rest of the
same paragraph stale, **replacing a count with a universal**:

| claim in the paragraph | measured 2026-09-06, population = 24 |
|---|---|
| "the case-insensitive form matches **every file** in the directory" | matches **22 of 24** — misses `arch-cold-exam-codex-run1.md`, `arch-cold-exam-codex-run2.md`, **both added by this landing** |
| "`grep -n 'verdict'` misses **four**" | misses **six** |
| "`grep -n 'VERDICT'` misses exactly **two**" | misses **ten** |
| "**Both cold exams** render no verdict of their own" | there are **four** cold exams — the file's own table says so twelve lines below |

Door's cure shape, verbatim: *"re-measure the whole paragraph against the
24-file population, or scope it with a date the way the section below it was
scoped. Do not replace a count with a universal — a universal is a count over
the whole population."*

## Root cause — why this file broke #129b and #130 in the same place

`main`'s copy of the paragraph says "matches all fourteen" and "over all
fourteen". The maker, curing the two named phrases, turned that stale count
into the word **every** rather than re-measure it. The universal was the
*evasion* of a count, and it is a count.

It went stale unnoticed because **the window did not touch this paragraph** —
true when this was written, and no longer: the cure below put it in the window,
and later rounds added cuts for the criterion's classification and the verdict
vocabulary. A banner door flagged this sentence for still saying otherwise.
`free-tree-window-arch.sh` regenerates only the "Counted here" section and
stops at `b = s.index("**A split that sums is not a check.**")`. Every cure to
"How to read one" has therefore been a hand edit re-applied from memory after
each restore-to-clean-main — which is exactly the failure the whole
harness-agnostic landing exists to end: **state carried in an agent's memory
instead of in an artifact.**

## Second ground, found by me before a door

The banner claims the window *"re-measures and re-classifies
`evidence/doors/README.md` **whole**"*. False. It re-measures one section.

## What the cure grew into

Driving the paragraph turned up five more instances of the same failure in the
same file, none of them the ground the door named:

- the lead-in said **four kinds** where the table has five;
- the records-doors bullet enumerated `records-door-115.md … -118.md` while
  119, 120 and 121 existed;
- the cold-exams bullet named two of four;
- `**five of these six**` read as though six were the population today;
- `Fourteen lines against the fourteen rows above` paired a line count with a
  per-file table the window had already replaced with a per-kind one.

**Every one of them counts a directory that grows, and every one had been
re-typed by a hand after a restore.** So the cure is not six corrected numbers.
It is that the window now writes all six places, deriving each count from the
table it just measured and cross-checking that table against the files on disk;
the verdict recipe states no population count at all.

## Cures

1. **Window splice for item 1**, anchored on `main`'s text (both anchors
   verified unique in `git show main:evidence/doors/README.md`). The paragraph
   is rewritten to state no population count at all: it gives the recipe, the
   one stable single-file reason for case-insensitivity, the law *read what it
   returns, do not count what it misses*, and the command for a reader to
   derive the miss lists against today's directory. The refusal history is
   kept without a count of drafts and without restating any miss count.
2. **Banner sentence** corrected: the window re-measures that file's counts
   against the directory; it never rewrote it "whole".
3. **The unaccounted guard read `*.md` only** — so `prove-pause-resume.sh`, the
   script that proves this landing's entire claim, was invisible to it and would
   have stayed in the campaign's scratch directory while the evidence it produces
   landed without it. The guard now reads every file and exempts machinery by
   name. The script and `cold-agent-brief.md` land in `evidence/briefs/`.
4. **The window died at its own last line**, every round: its pre-gate
   `session.py verify` read-back correctly fails one check (dirty tree against a
   state file that declares `in_flight = "none"`), and under `set -e` that
   truthful non-zero exit killed the run before the READY line ever printed. A
   report step must not be able to fail the run.

## Claims verified by me, not relayed

- `records-door-115.md:3` writes `**Verdict: SAFE.**`; it is in *both*
  case-sensitive miss lists, so "neither case-sensitive form returns it" holds.
- `cold-exam-run1.md:110` is `> **VERDICT: \`BANNER REFUSED\`**` — a blockquote
  quoting another door, which is why it matches the uppercase form.
- Both splice anchors occur exactly once in `main`'s copy.
