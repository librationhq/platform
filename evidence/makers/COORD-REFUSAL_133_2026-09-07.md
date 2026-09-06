# COORD — PR #133 refused: who wrote the files in `evidence/doors/`

Gate GREEN, CI **9 of 9** including the oracle, banner doored five times, every
records check clean — and one ground, which is the fourth instance of the same
mistake in the same file.

## The ground

`evidence/doors/README.md` line 7 read *"the files here are what the doors
wrote."* Three of the twenty-nine files begin

    <!-- the coordinator's record, not the door's own file -->

and say in their own second paragraph that the door reported by message, that
quoted passages are its words, and that everything else is the coordinator's
summary. **The coordinator is the hand that makes the landings.** So under a
paragraph whose whole job is to establish that nothing here checks itself, three
files were the maker's prose, undisclosed.

## Why it happened, which is the part worth keeping

At `574902c` the sentence read *"these **fourteen** files are what the doors
wrote"* — a count, and true of those fourteen. This landing adds fifteen files,
three of them relayed. The window replaced the stale count with a
population-scoped phrase **as a hardcoded string**:

```python
s = s.replace(old_prose, "called a *door*, and the files here are what the doors wrote.")
```

Every other count in that file is derived from the directory and cross-checked
against it. The one sentence that was typed is the one that went false. That is
the file's own rule, at the line the same landing wrote: **a universal is a count
over the whole population** — and the cure for a stale count is never a phrase
that quantifies over everything instead.

## The cure

The window now derives the split from each file's first line and writes it:

> Of the files here, **26 were written by the door itself**; **3 are the
> coordinator's record of a door that reported by message rather than by writing a
> file** — `arch-door-pair-and-handoff`, `arch-door-round-trip`,
> `banner-door-evidence-cures`. … **The coordinator is the hand that makes the
> landings**, so those three are not independent bytes and should be read as
> relayed testimony. This split is derived by the window from each file's first
> line, not asserted here.

Driven on the produced tree: population 29, relayed 3, door-written 26.

## Two flags, also cured

- **The vocabulary recipe under-reported its own list.** The file offers
  `grep -ohE '[*][*][A-Z][A-Z ]{2,}[*][*]'` as showing "the words actually in use",
  but `PASS` occurs **70** times and `FLAGGED` **34**, and neither is ever bolded
  — 0 of 70 and 0 of 34. Both are named in the sentence above the recipe. The
  file now says the recipe finds only the bolded form, names those two as the
  words it misses, and says how to widen it.
- **`prove-pause-resume.sh` printed `FAILED` and exited 0.** A proof that cannot
  fail its caller is not a proof. It now exits 1.

## Not cured, and why

The door drove the two flags this landing carries knowingly — the loose pronoun
and the "outside the repository" appositive — and agreed both are prose rather
than false measurements. They are recorded in
`COORD-BANNER_DOORED_2026-09-07.md`. Curing the first would change the banner and
require a sixth dooring, and chasing a true-but-loose sentence is the over-reach
that cost this landing four earlier rounds.
