# SCOPE — investigator 4830: the doors' "later" — advisories and could-not-verify that nobody owns

Read `COMMON.md` (beside this file) whole first; it binds you.

## What you hold
Every door and maker report since the governed handoff landed carries `## Advisory` and `## Could not verify` sections. The hand adjudicated many of them as "a later unit", "owed", "the digest", "the next records part", "his weekly list", "named among the ceilings" — and some were never adjudicated. The founder asks which of those quietly became permanent.

**The corpus:** the report folders under `P/doors/` and `P/makers/` (a folder holds `REPORT.md` and sometimes `REPORT-*.md`, `*-RECHECK*.md`, `ERRATA-*-RECHECK-REPORT.md`) — `ls -d P/doors/*/ P/makers/*/` — and the flat `*.md` reports of 2026-09-29 and later (use `git -C "<C>" log --since=2026-09-29 --name-only --format= -- exchange/session-prepared-2026-09-25/doors exchange/session-prepared-2026-09-25/makers | sort -u` to bound them). **The adjudication record:** `C/exchange/PRESUMED_RULINGS.md` PR-152…PR-191 (each adjudicates a wave of hand-backs), `C/exchange/DOCKET-2026-09-26.md`, and the THIRD STOP's §C in `C/exchange/HANDOFF-2026-10-01-usage-limit-stop.md`. **The register of instrument ceilings:** `origin/main:exchange/CHECKER_CHANGES.md` and the drafts quoted in makers' reports.

## Part 1 — advisories with a deferred or missing disposition
Extract every advisory (and every BLOCKING finding's "owed later" tail) and classify its disposition from the adjudication record: `cured` (name the commit or the cure in flight) · `owned` (a named unit or landing will carry it — name it and check that unit's plan or the THIRD STOP actually lists it) · `deferred-unowned` (said "later / a later unit / owed" with no unit that lists it) · `to-the-founder` (digest / weekly list / batch — and is it actually in `QUESTIONS-RESERVED-2026-10-01.md` or a digest under `C/exchange/digests/`?) · `never adjudicated`. **One row per advisory whose disposition is `deferred-unowned`, `never adjudicated`, or `to-the-founder` but not actually reserved anywhere.** Id form: `door 4806 A1`, `maker 4823 U2`. Do not list cured or properly owned advisories; give their counts only.

## Part 2 — the could-not-verify classes
Group every "Could not verify" bullet across the corpus into CLASSES (expect at least: CI's Python 3.12 against the image's 3.14; Linux / CI's OpenSSL; a real browser, phone or assistive technology; the full oracle not run; shard wall times against the 1,800-second cap; real providers / real authorities; concurrency reasoned but not driven; timing races not measured for rate; "by reading only"; effort setting not observable; tokens spent not measured). For each class: how many reports carry it (state your counting command), the earliest and latest report, the exact wording of two examples, **what would make it verifiable** (the instrument, run or environment), and **who owns that today** (a ruling, a unit, a line in the activation sheet) or NO OWNER. One row per class in the common table.

## Part 3 — unwitnessed hunks the doors named
Every hunk a door or maker showed survives a sabotage with all witnesses green ("uncaught", "survives", "no witness", "U1…U4", "own1…own4", "d1…d5", "σT", "σH"): the file and behaviour, what could silently regress, and whether a witness unit owns it. One row each.

Depth guide: the Advisory and Could-not-verify sections are regular — extract them by heading (`awk '/^## Advisory/,/^## Could not verify/'` and the next heading) rather than reading every report whole; read whole only where a disposition is unclear.
