*Saved verbatim by the orchestrating hand from door 5061's round-6 SubagentHandback message (DOOR-TERM1-b round 6: the ruling-64(b) bypass door over TERM-1's round 6, `a9e3f5363..ba3b9e7a7`; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 07:40 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

DOOR 5061, round 6: the ruling-64(b) bypass door over TERM-1's round-6 delta `a9e3f5363..ba3b9e7a7` on `claude/term1-correction-hold-5056` (sixteen commits). Report-only: I edited, committed, pushed and fetched nothing in W or in any repository, and ran no `gh`.

**Verdict: REFUSED.** A re-issue can name entirely different people from the correction it answers, and its sealed answer releases the original correction's hold anyway. I drove it end to end: a card closed over two people a sealed harm correction named, with neither confessed to nor reached (B1).
- Everything else the brief asked holds: the new route is in the census and gated, the re-issue's other bypass directions are refused by name, no assertion moved without being registered, and no bound file moved.

**State, measured (`date`, IST).**
- Opened 07:19:59 on 2026-10-13. Your message says the hand measured at 03:18; my clock read 07:19.
- W HEAD `ba3b9e7a7cb7bdc0190b532ac3b0aebe44970cc2`, porcelain 0 lines, containers matching 5061: 0, no leftover of mine.
- Closed 07:38:50: HEAD and porcelain unchanged, containers 0.
- The exports (including `web/node_modules`) are deleted. My driver, scripts and run captures remain under `<scratchpad>/5061/r6/` (`drv/test_d5061_r6.py`, `runs/`, `scripts/`).

**Method.**
- `git archive` of `ba3b9e7a7` and `a9e3f5363`, with `':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane'` plus `*DOSSIER*`, `crucible/ANSWERS*` and `.env` excluded. The walls were confirmed absent.
- Shortstat: `13 files changed, 1030 insertions(+), 45 deletions(-)`.
- Read whole: the maker's round-6 report, `RULINGS_2026-10-13.md` (259, 265, 267), item 42's addenda (batch lines 360–364, 380–384) and the round-6 register note.

## 1 — The route rule

**The census enumerates routes; it does not trust a decorator.**
- `test_console_route_guard` derives its subjects from the app's served route table and walks each route's FastAPI dependant tree for `require_operator`.
- My script over the same helpers printed: `console routes in the derived census: 52 | gated: 44`, with 8 named exemptions (44 + 8 = 52).
- `POST /api/console/notices/{notice_id}/last-inch/{hold}` is listed as **gated**, and so is `POST …/cards/{card_id}/corrections`.
- The module itself: `Ran 9 tests` / `OK`.

**Driven over HTTP** on `test_verification.RideBack`'s campus, seat `dean-rivera`:

| case | result |
|---|---|
| no session | **401** |
| a hold word outside the three (`unreached`) | **422** `literal_error` |
| a body field naming someone (`requested_by`) | **422** `extra_forbidden` |
| a blank reason | **422** "opening the last inch carries its reason…" |
| another tenant's notice | **404** "no such notice" |
| the guidance notice (not a confession) | **409** "…is not a harm correction's confession whose honest end is sealed" |
| a word nobody holds as (`no_last_inch`) | **409** "no person on this confession holds as 'no_last_inch'" |
| a lawful open | **200** `opened: 1`; the hold goes `never_sent` → `last_inch_open` |
| the same open a second time | **409** |

**The human-act census: lawful by its own definition, not a bypass.**
- The sealed row reads `('system_job', 'notify.restore_reach', 'never_sent', 'dean-rivera')`: the actor columns are the machine's, and the seat's name sits in the payload.
- The census refuses a missing or blank human on a literal "that exists to record A NAMED HUMAN'S act" (`HUMAN_ACT_LITERALS`).
- Its tooth two classifies every production site that seals a *human* actor.
- Its 4b holds that a producer which explicitly declares a machine "is the producer's own claim, and the chain records it FAITHFULLY".
- `restore_reach.opened` is a machine literal, and it is declared as the machine explicitly. No human-actor site was added: `test_human_act_actor` gives `Ran 10 tests` / `OK` with the counts pinned.
- The accountable human act stays the resolve (`restore_reach.resolved`, human).
- See A2 for what this leaves the census unable to see.

## 2 — The re-issue's bypass direction

**The maker's sabotage, re-driven.** I dropped `AND " + UNCONFESSABLE` from `_answers`. `TheSeatAnswersEveryHold.test_a_reissue_cannot_ANSWER_…` went **RED** with `200 != 409 : {"staged":true,"harm_correction":true,"issued_by":"dean-rivera"}`. Restored and checked with `cmp`.

**My drives, through the route:**

| shape | result |
|---|---|
| answering a confessable correction (a harm correction naming its notice) | **409** "…is not a sealed correction on this card that no confession can answer; a correction with a confessable path is answered by its confession, never by a re-issue"; nothing staged; the hold stands |
| a sealed correction on another card, same tenant | **409** (the same sentence); that card's hold stands |
| a quarantine row on another card | **409** "quarantine row … is not an unreconciled correction quarantined on this card" |
| another tenant's correction / quarantine row | **409** / **409** (the same two sentences) |
| a re-issue that is not a harm correction | **409** "a re-issue must itself be a harm correction naming its notice…" |
| a harm re-issue naming no notice | **422** at the route ("…corrects_notice_id is required when harmed_recipients is not empty") |
| `corrects_notice_id` naming another card's notice | **404**, the route's flat miss; nothing staged |
| the same row twice | first **200**; second **409** "record … is already answered by a re-issue on this card" (while still staged); third, after the fold, **409** again |
| **a re-issue naming OTHER people** | **admitted — B1** |

## 3 — The text-boundary fixture under the T-1 precedent

- **`test_console_text_boundary.py`:** the assertion multiset is 31 → 31, removed 0 and added 0, both from round 5 and from main.
  - Only `_correction()` changed: it gains a drafted notice, and the body gains `corrects_notice_id`.
  - Field validators run before the new `model_validator(mode="after")`, so every text probe is still refused for its own fault.
  - No tooth moved. The register's T-1 note (line 24) applies, and **no numbered entry is owed**.
- **`test_ac15_worst_night.py`:** 86 → 86, with one assertion replaced.
  - `self.assertTrue(named['harm_correction'])` became `self.assertTrue(issue_correction(self.conn, tenant_id=T1, card_id=self.stray, …, actor_ref=SEAT, harmed_recipients=[OKAFOR]))`.
  - It is quoted before and after in the round-6 note.
  - No tooth moved. With "not ours"'s read dropped, AC-15's BEFORE class still goes **RED** with three failures (`no lost obligation … sealed report.dispositioned`, `no false-green proof … terminal unsealed`, `200 != 409`). Restored and checked with `cmp`.
  - The step now stages, through the act, a shape the route refuses (A3).

## 4 — Rulings 64(b) and 89; ruling 123

**`test_terminal_correction_hold.py`:** 53 → 78, removed 0.

**`Holds.test.tsx`:** 108 → 115 by `expect(` chain.
- The net removals are three `queryAllByText('DRAFT, not locked')).toHaveLength(1)` and the face case's `mark.tagName 'P'` / `mark.className 'exportnote'`.
- The source carries four `toHaveLength(1)` lines (one inside the two-word loop, so five cases), now `toHaveLength(0)`. The new act's case adds one `toHaveLength(1)`.
- This matches the note's "five places", the face-case re-pin, and its five quoted titles. All of them sit in TERM-1's branch-new cases.
- From main: 73 → 115, removed 0. The only main line that differs is round 3's already-quoted title.

**Markers:** none (vitest `skip`/`only`/`todo`, `skip*`, `expectedFailure` all count 0). Every change carries a before/after in the round-6 note.

**RULING 123:**
- `git diff --name-only a9e3f5363..ba3b9e7a7` ∩ the 14 files bound in `tools/stranger_sources.json` = **∅**.
- The json is byte-identical (round 5 → 6 and main → 6, `git diff --quiet` exit 0).
- `check_source(root=<export>)` printed **PASS**: 14 files, `reviewed_base ac26388c7d8173a6d0942dbbfb351a58ace913b3`.
- **No re-binding is owed.**

## 5 — Modules on the pristine round-6 tip, each run once

| module | result |
|---|---|
| test_terminal_correction_hold | `Ran 11 tests in 65.398s` / `OK` |
| test_console_route_guard | `Ran 9 tests in 0.030s` / `OK` |
| test_human_act_actor | `Ran 10 tests in 20.260s` / `OK` |
| test_correction | `Ran 7 tests in 20.323s` / `OK` |
| test_confession | `Ran 53 tests in 27.958s` / `OK` |
| test_restore_reach | `Ran 16 tests in 24.657s` / `OK` |
| test_console | `Ran 54 tests in 25.614s` / `OK` |
| test_suite_integrity | `Ran 6 tests in 45.311s` / `OK` |
| test_fictional_register (indexed copy) | `Ran 13 tests in 13.679s` / `OK` |
| test_stranger (indexed copy) | `Ran 34 tests in 5.904s` / `OK` |

- **Indexed copy:** the export copied, then `git init` and `git add -A` in scratch. It indexes 1758 files: the tip's 1801 minus the 43 names under the walled paths, which were counted, not opened.
- **Web:** `npm --prefix <export>/web ci` printed "added 167 packages"; then `npm --prefix <export>/web test` gave `Test Files  11 passed (11)` / `Tests  383 passed (383)`. `node_modules` is removed with the export.
- **Person-data guard** (`packages.spine.pii.non_fictional_pii`) over `git diff --unified=0 a9e3f5363 ba3b9e7a7`: `added lines scanned: 1030 | lines with kinds: 0 | kinds: {} | whole-text kinds: []`.

## BLOCKING

**B1. A re-issue can name entirely different people from the correction it answers, and its sealed answer still releases the original's hold. A card then closes over people a sealed harm correction named, with none of them confessed to or reached.**

*The code.* `notify/correction.py::_answers` checks:
- that the answered record is on this card and unconfessable, or is an unreconciled quarantined correction;
- that it is not already answered;
- that the re-issue is itself a harm correction naming its notice.

It never compares the re-issue's `harmed_recipients` with the people the answered record names. The read then drops the original from `named`, or from the quarantine count, whenever any sealed `correction.issued` on the card carries `answers` pointing at it.

*Driven* (`drv/test_d5061_r6.py::test_B`, two shapes):
1. A legacy harm correction naming `rt-named-a` and `rt-named-b`, either sealed with no notice or quarantined by the fold (no `_actor`; its staged list is readable).
2. Holds before the re-issue: `[(…, 'awaiting_confession', 2)]` for the sealed shape, `[(None, 'correction_unreadable', 0)]` for the quarantined one.
3. A seat re-issues naming **only `rt-someone-else`**, answering the original: **200** `{'staged': True, 'harm_correction': True, …}`.
4. After the fold, the holds are only the re-issue's, `[(…, 'awaiting_confession', 1)]`. After its confession to `rt-someone-else` ends, reached, the holds are `[]`.
5. The organ beat resolved both cards: base `resolved`, and the only correction with an ended confession is `['rt-someone-else']`.

The maker's own witness, `test_a_SEAT_reissues_…`, re-issues with a fresh random member different from the original's, so it pins this behaviour as expected.

This is the TERM-1 harm, nothing closing over a known harm, reopened through the new performer.

*A cure, for the hand to dispatch:*
- in `_answers`, where the answered record's harmed list is readable (a sealed list with no notice, or a quarantined row's staged list), refuse a re-issue whose `harmed_recipients` does not cover it;
- make the read's exclusion require the same of the answering row (see A1);
- add a witness: a re-issue naming other people is refused 409 and the hold stands, and the maker's re-issue witness names the original's people.

A sealed list that is not a list cannot be compared, so the human's re-issue stands there.

## Advisory

- **A1. The read trusts any sealed `answers` key.** In `test_C`, a sealed `correction.issued` naming nobody, with a machine actor (`notify.doctor`) and `answers` pointing at an unconfessed harm correction, released that hold (`[(…, 'awaiting_confession', 1)]` → `[]`).
  - Only `issue_correction` writes `correction.issued` in production, and it refuses that shape. But the fold admits explicit machine actors (census 4b).
  - So the read should re-check that the answering row is a human-actored harm correction naming its notice, and covering the people (B1's cure). This is the same "compromised writer" boundary the confession already holds.
- **A2. The census cannot see a seat's decision sealed under the machine's actor.** `restore_reach.opened` is lawful under the census as written (section 1), but the seat's name rides in the payload, not the actor columns.
  - If the hand wants the chain's actor columns to show who chose to open, the shape is the seat as actor, with `restore_reach.opened` seated `MIXED` with its reason.
  - That would be a census change with its own witness and a numbered register entry. It is the hand's call; it is not owed.
- **A3. AC-15's human-terminal step now stages its correction through the act, not the route.** The shape it stages (a harm correction on a triage card naming no notice) is one the route now refuses. No tooth moved (the not-ours sabotage still turns BEFORE red), but that leg is no longer end to end through the console.
- **A4. The note's wording.** It calls `Holds.test.tsx` "new in this branch". The file is pre-existing on main; the cases it changed are the branch-new ones.
- **A5. Still standing:** the read-before-lock race (now also in the new act's read), AC15-1's over-strict invariants, `reach_unreadable` on an untied confession (named ceiling), and `LateDisposition.tsx:96`.

## Could not verify

- I did not drive the race inside the last-inch act.
- I did not establish whether a re-issue that narrows the original's people could ever be a lawful correction of a wrongly named list. If the hand rules that it can, B1's cure becomes "say so, sealed", not "refuse". That is the hand's reading to make.
- The indexed copy holds no walled file, so the fictional register scanned 1758 of the tip's 1801 files.
- `npm ci` reported 6 audit findings on the lockfile, which is unchanged this round (`git diff --quiet … web/package-lock.json` exit 0). Not judged; out of scope.
- Token cost was not measured.

**RULING 123:** the round's changed files ∩ the 14 bound files = ∅; `tools/stranger_sources.json` byte-identical; `check_source` PASS; no re-binding.

REFUSED
