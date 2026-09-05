# `evidence/doors/` — the independent verifications

## What these files are

Nothing in this campaign checks itself. Every artifact is made by one agent and
verified by a **different** agent that made none of it. That second agent is
called a *door*, and these fourteen files are what the doors wrote.

A door is dispatched with a brief (its brief is in `../briefs/`), given only the
landing and the repository, and told to drive every claim against the tree rather
than believe the document. It returns a report in a fixed shape: the claims it
was asked to check, one at a time, each with the command it ran and the output it
got, then a verdict.

Four kinds are here:

- **records doors** (`records-door-115.md` … `-118.md`,
  `freeze-remainder-records-door-114.md`) — check a landing against the pull
  request it opened: every added line, every count, every cited path.
- **banner doors** (`banner-door-*.md`, `freeze-remainder-banner-door-report.md`)
  — check only the `fix_plan.md` banner: does every sentence in it survive being
  driven against the repository? A banner door refuses sentences, not landings.
- **code doors** (`freeze-remainder-door-report.md`, `-round2.md`,
  `door-manifest-rows-report.md`) — check the code a landing changed.
- **cold exams** (`cold-exam-run1.md`, `-run2.md`) — an agent given nothing but the
  boot command and the file it names, asked to answer a fixed set of questions and
  say which it cannot. These are how the boot package was tested on minds with no
  history.

## How to read one

1. **Find the verdict.** `grep -n 'VERDICT' <file>`. The vocabulary is
   `SAFE` / `DO NOT LAND` / `BANNER REFUSED` for the landing-level call, and per
   item `VERIFIED`, `REFUTED`, `FLAGGED`, `CONFIRMED`, `COULD NOT VERIFY`,
   `NOT ANSWERABLE`.
2. **Read the refutations first.** A door's value is in what it refused, not what
   it passed. `grep -n 'REFUTED\|COULD NOT VERIFY\|NOT ANSWERABLE' <file>`.
3. **Follow the drivers.** Each item names the command that produced its answer.
   Re-run it against the tree; that is the point of the format.

## What a reader may conclude — and may not

**May:** that on the date of the report, that agent ran those commands against
that tree and got that output. That a `REFUTED` item is a claim the campaign made
and a door knocked down — several of this campaign's corrections exist only
because a door refused a sentence.

**May not:** that `SAFE` means correct. A door verifies the items in its brief; a
defect nobody thought to ask about passes untouched, and the reports say so in
their own words. **Nor that a door's finding is final** — a finding that collides
with a founder ruling is a fork for the founder, never a fix by the door, and
some items here were later overruled. The `COULD NOT VERIFY` and `NOT ANSWERABLE`
lines are load-bearing: they mark where the record genuinely stops.

**Nor that a door's hedge is a conclusion.** These reports distinguish
"consistent with" from "caused by" deliberately. Carry the hedge verbatim if you
quote one; this campaign has already lost a fact to a hedge that did not survive
two relays.

## Counted here, with the definitions

**14 files.** *Definition: every file in this directory except this README; one
file per door run.*

| kind | count | files |
|---|---|---|
| records doors | 5 | `freeze-remainder-records-door-114`, `records-door-115` … `records-door-118` |
| banner doors | 4 | `banner-door-handoff`, `banner-door-handoff-cure`, `banner-door-letter-records`, `freeze-remainder-banner-door-report` |
| code doors | 3 | `freeze-remainder-door-report`, `freeze-remainder-door-report-round2`, `door-manifest-rows-report` |
| cold exams | 2 | `cold-exam-run1`, `cold-exam-run2` |

**5 + 4 + 3 + 2 = 14.**

This directory does **not** hold a door for every landing. Where a landing has no
door report here, that is a gap in the record, not a verdict.
