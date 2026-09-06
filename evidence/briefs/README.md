# `evidence/briefs/` — what each agent was told, and what staged each landing

## What these files are

Two kinds, and they are different in nature.

**Prompts (27 `.md`).** The exact text an agent was dispatched with. A campaign
where nothing checks itself needs two of these per arc: one for the **maker**
(`arc-*-dispatch-prompt.md`, 11 files) telling it what to build and what it may
not touch, and one for the **door** (`door-*-prompt.md`, 16 files) telling a
different agent what to verify and by what rubric. They are kept because a door's
verdict is only readable against the brief it was given — a `SAFE` means "safe on
these items", and this is where the items are.

**Windows (13 `.sh`, 6 `.py`).** The scripts that staged a landing. A
`free-tree-window-*.sh` opens the narrow window in which the repository tree is
touched: it copies staged files in, refuses on collision, and gets out. A
`window-*-edits.py` applies the record edits for that landing. They are the
mechanical half of the ceremony — the part that must not be improvised.

## How to read one

- **A prompt:** read the refusals first. Every brief names what the agent may not
  do; those clauses are where the campaign's law actually lives, and each one is
  usually the scar of a landing that went wrong without it.
- **A window script:** read the guards, not the copies. The interesting code is
  the collision check and the binding assertions, not the `cp`.
- **Worker ids:** `grep -oh 'SPINE_TEST_WORKER[= ]*[0-9]\{3\}' * | grep -o '[0-9]\{3\}' |
  sort -un` over this directory. It returns `257 259 260 263 264 265`, which is the
  driver behind `../NEXT_FREE.md` and why the next free id there is 266. **Use
  `[0-9]\{3\}`, not `[0-9]*`:** the latter matches zero digits, so a bare
  `SPINE_TEST_WORKER` — this bullet contains two — can register as a hit. Whether it
  does depends on the grep: GNU emits the zero-length match, BSD does not, so the
  same command answers differently on different machines. **No count of those hits is
  given here, because this paragraph is inside the population it would count** — an
  earlier draft stated one, taken from a door's report rather than re-derived, and it
  was already stale by the time it was written. Every agent touching the database
  needs its own id; two sharing one destroy each other's container mid-run.
  Re-derive from here rather than trusting the ledger file.

## What a reader may conclude — and may not

**May:** that this is what the agent was told, before it began. That a rubric in a
door brief is the standard that door's verdict was measured against.

**May not:** that a brief is correct. Several briefs in this directory contain
errors that their agents caught — one named a newline guard that could not detect
a newline; one told an agent a worker id was free when the next brief in the same
arc had already spent it. The briefs are kept **unedited**, errors included,
because a brief silently corrected after the fact makes its door's report
unreadable.

**Nor that a window script will run today.** These scripts hardcode absolute
paths, several of them to directories that no longer exist. They are the record of
what was run, not a tool you can invoke. Read, do not execute.

## Counted here, with the definitions

**46 files.** *Definition: every file in this directory except this README.*

| kind | count |
|---|---|
| maker dispatch prompts (`arc-*-dispatch-prompt.md`) | 11 |
| door prompts (`door-*-prompt.md`) | 16 |
| tree-window scripts (`free-tree-window-*.sh`) | 13 |
| record-edit scripts (`window-*-edits.py`, `window-manifest-rows.py`) | 5 |
| one-off driver (`drive_d02_claims.py`) | 1 |

**11 + 16 + 13 + 5 + 1 = 46.**

**Two files that lived here in the working directory are not here**, and the
reason is recorded so nobody looks for them:

- `door-manifest-rows-report.md` — a *door report* misfiled among the briefs. It
  is byte-identical to `../doors/door-manifest-rows-report.md` and lands once,
  there.
- an earlier `free-tree-window-letter-records.sh` — superseded. It pointed at a
  session scratchpad that has since been wiped, and its only unique content is a
  collision guard covering 2 of 32 paths. That defect and the cured replacement
  are quoted verbatim, with the drivers, in
  `../doors/banner-door-letter-records.md` §L9. The cured script is the one in
  this directory.
