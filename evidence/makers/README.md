# `evidence/makers/` — what the hands that built things wrote while building them

## What these files are

A **door** is an agent that verifies work it did not do; its reports are in
`../doors/`. A **maker** is the agent that did the work. This directory holds
what the makers wrote *as they went* — not a summary composed afterwards, which
is a different and much less useful document.

A maker's report is kept for three reasons, and only the third is obvious:

1. **It carries the reasoning behind a choice**, which the code cannot. Why a
   check is shaped this way, what was tried first and abandoned, which of two
   correct designs was taken and on what ground.
2. **It carries the maker's own errors, in the maker's own words.** Every report
   here has a section where its author says what it got wrong before it got it
   right. That is the part a later hand needs most and the part no other record
   holds — a door reports what it caught, never what the maker caught first.
3. It is evidence that the work was done the way the record says.

## The standing rule these reports exist under

**Nothing checks itself.** A maker's report is a *claim*, not a verification. It
is written by the party with the strongest interest in the work being sound. Read
it for reasoning and for the accounting of errors; do not read it as a check. The
check for any artifact named here is in `../doors/`, written by an agent that
built none of it — and where an artifact has no door report, it has not been
independently checked, and you should treat it accordingly.

## What is here

One file per artifact built, named for the artifact. `ARCH_FINDINGS_MINE.md` is
the exception: it is not a report on one artifact but the assembling hand's list
of defects it found in its own work before any door read it, kept because the
difference between what a maker catches and what a door has to catch for it is
the only honest measure of how much the doors are doing.

To see what is here now, and how many, run `ls` — this file deliberately carries
no count, because a directory that grows makes a stated count a lie in a document
nobody reopens.

## Two reports are missing from here on purpose

**`pii-pin-report.md` and its door, `code-door-pii-pin.md`, are not in this
repository, and the reason is their own subject.** They document the narrow pin
the founder ruled on 2026-09-05 that admits one commit-trailer address under
`evidence/` and nothing else. To document it they quote its mutation fixtures —
addresses at `realuniversity.edu`, `example.app` and `anthropic.com`, chosen
precisely so the guard would fire on them. Landing the reports here puts those
addresses under `evidence/`, and the guard does exactly what it was built to do:

```
python3 -m unittest packages.spine.tests.test_fictional_register
FAILED (failures=1)
  these files carry an EMAIL ADDRESS outside the fictional register — the repo
  is T0 and NO real person-data may appear in it, in a fixture least of all.
```

Three cures were available and two are closed. **Widening the pin** is closed: he
ruled the narrowest of three cures on this question and refused two wider ones the
same day. **Editing the reports** is closed: a record altered to make a test green
stops being a record, which is why the campaign annotates a door's mistake beside
it rather than correcting the text. **Withholding them** is what happened, and it
is a real cost — the pin is the one change in these landings that touches a
guard the founder wired himself, and its construction is the thing a later hand
would most want to read.

They are on disk at `~/Work/libration-campaign/build/`, outside version control,
which is the condition this whole migration exists to end. **The question is his,
and it is carried as `founder_open` id `pii-report-gap`** — which
`session.py status` prints under WAITS ON THE FOUNDER, **not** on the docket,
whose nineteen items are work rather than questions and name neither.
