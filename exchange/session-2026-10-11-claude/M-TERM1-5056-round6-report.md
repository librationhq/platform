*Saved verbatim by the orchestrating hand from maker 5056's round-6 SubagentHandback message (M-TERM-1 round 6 on `claude/term1-correction-hold-5056`, `a9e3f5363..ba3b9e7a7`: item 42's performers under ruling 265, the fourth shape closed, ruling 267's lock applied; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 03:18 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

MAKER 5056, TERM-1 round 6: item 42 is built as the hand decided it under ruling 265, the fourth shape is closed, and ruling 267's lock is applied. Every run at the tip `ba3b9e7a7` is green. Committed on my branch only: nothing pushed, no fetch, no `gh`. Worker 5056 on every run.

## State, measured
- **Start, `date` 02:23:24 IST, 2026-10-13.** W HEAD `a9e3f53636f3c0815b9ae0a668d24699b189927f`, porcelain 0, containers matching 5056: 0, `.pyc` 0.
- I read `exchange/RULINGS_2026-10-13.md` whole (rulings 259–270), and item 42 with its two addenda (`FOUNDER-BATCH-2026-10-11.md` lines 291–294, 360–364, 380–384).
- **Close, 03:17:41.**
  - HEAD `ba3b9e7a7cb7bdc0190b532ac3b0aebe44970cc2`, porcelain 0, `.pyc` 0.
  - `test_console_holds` left `spine-intake-test-pg-5056`; I removed it by name with `docker rm -f -v`, which printed the name. Recount: 0.

## Which words had a performer on `a9e3f5363` (read, then driven by the witnesses)
- **Already had one:**
  - `correction_not_sealed` and `reopen_not_sealed`: the fold.
  - `awaiting_confession` naming its notice: the confession.
  - `last_inch_open`: the escalations resolve.
  - `unreached`: the sweep, then that resolve.
  - `returns_to_triage`: the organ.
- **Had none:**
  - `never_sent`, `no_last_inch` and `reach_unreadable` — the sweep never tasks those people;
  - `correction_unreadable` — no confession can be authorized against a quarantined correction or one whose harmed field is not a list;
  - the fourth shape, a sealed harm correction naming no notice.

## What I built, item by item (commits in order; red, then green)
1. **Ruling 267, the lock.**
   - `a74588899` re-pins the vitest. Red: each of six cases failed with `expected [ <p class="exportnote"></p> ] to have a length of +0 but got 1` (`Tests 6 failed`).
   - `f66166eba` removes the mark from the three seated lines. Green: `Tests 40 passed (40)`.
   - `141a2f65c` adds a dated section "TERM-1's three seated lines, ruling 267" to `exchange/SHEET-DRAFTS.md`. The file is new in this branch. The hand's untracked copy (sections 1–2, 02:19 IST) is named in it, so the landing keeps one file with sections in date order.
2. **The fourth shape** (option (1), as corrected at 07:21).
   - `2ceda343e` changes fixtures first; they are green before and after. `test_console_text_boundary`'s `_correction()` gains a drafted notice, and AC-15's stray card now stages its correction through `issue_correction`.
   - `fa79d1d62` is the witness. Red: `200 != 422 : {"staged":true,"harm_correction":true,"issued_by":"dean-rivera"}`.
   - `a73fd5788` is the cure: `CorrectionIn` gains a model validator that refuses 422, by name — "a harm correction names the notice whose guidance harmed these people: corrects_notice_id is required when harmed_recipients is not empty". Green: `Ran 1 test in 25.104s` / `OK`.
3. **The performer for `never_sent`, `no_last_inch` and a tied `reach_unreadable`.**
   - `3f144fcc6` is the witness. Red: for `never_sent` and `no_last_inch`, `404 != 200 : {"detail":"Not Found"}`; for `reach_unreadable`, `Lists differ: [(…, 'reach_unreadable', 0)] != [(…, 'reach_unreadable', 1)]`; and all three cards stayed `'active'` (`failures=4`).
   - `59ba3f4f6` is the cure:
     - `POST /api/console/notices/{notice_id}/last-inch/{hold}`, behind `require_operator`; the body is a reason only.
     - It calls `correction.py::open_last_inch_for_hold`, which opens one task per person through the new `restore_reach.py::open_task_on_request`.
     - Each task is sealed `restore_reach.opened`, with the hold word, `requested_by` and `request_reason`.
     - The seat then walks each person through the existing escalations resolve.
     - The reach read was refactored into `_unreached_members`. A tied `reach_unreadable` now holds each person its correction names.
   - Green: `Ran 1 test in 23.159s` / `OK`. The fictional seat opens, resolves, the hold clears, and the organ closes all three cards.
   - `cf1ccfccf` is the vitest for the console act. Red: `Tests 2 failed | 41 passed`.
   - `4aaced412` is the console act itself: a `ReleaseAct` row per hold in the correction card, carrying the DRAFT mark once. Green: `Tests 43 passed`.
4. **The performer for `correction_unreadable` and the legacy fourth shape: re-issue.**
   - `22437f6fb` is the witness. Red: `422 != 200 : {"detail":[{"type":"extra_forbidden",…}]}` for each of the three shapes, and the cards stayed `'active'` (`failures=4`).
   - `c2caa9775` is the cure:
     - `issue_correction` gains `answers_correction_event_id` / `answers_quarantine_id`.
     - The re-issue must itself be a harm correction naming its notice.
     - It may answer only an unconfessable correction (the new `UNCONFESSABLE` test) or an unreconciled quarantined row, on this card, and not one already answered.
     - It seals `answers: {hold, …}`. The read lets the answered hold go, and only that hold. The route answers `AnswerRefused` with 409.
   - Green: `Ran 1 test in 31.439s` / `OK`.
   - `c33ddaedd` is the bypass witness: a re-issue answering a confessable correction is refused 409, nothing is staged, and the hold stands. It was written after the cure, so its red comes from a sabotage applied to `correction.py` from a scratch copy and restored (`cmp` 0): `200 != 409 : {"staged":true,"harm_correction":true,"issued_by":"dean-rivera"}`.
5. **Docstrings** (`a3d6e5cef`, words only).
   - `RETURN_HOLDS` now names each word's performer.
   - `_terminal` and the witness module record ceilings (2) and (4), and round 5's triage-side consequence, as **cured**.
   - **Still without a performer:** `reach_unreadable` on an untied confession, or on one whose correction's own list is unreadable. No production path writes either. It is named as a ceiling, and its cure is a unit of its own.
6. **Map:** `65456f406` regenerates it (495 → 500 public symbols, 63 → 64 routes).
7. **The round-6 note** in the register: `ba3b9e7a7`.
   - It cites rulings 259, 265 and 267 and names item 42's decision as the hand's.
   - It lists every red and every changed assertion, before and after: the six vitest re-pins and five titles, AC-15's stray-card assertion, and the pre-existing `test_console_text_boundary` fixture. That last one is recorded under the register's T-1 precedent (a fixture that moves no teeth); if door 5061 reads it otherwise, the hand numbers it.
   - It names the doors owed and the revert order.

## DRAFT sentences added (ruling 259, class 3; for next week's frames; words counted by hand)
- well: "Why you will walk to these people, in your words" (10)
- label: "Hold to open the last inch" (6)
- lead: "Opens one task for each person this confession never reached." (10)
- meta: "the tasks keep your name and your sentence" (8)
- small: "opened" (1), rendering as "opened by ‹seat› · reason required · sealed"
- sign-in act: "open the last inch" (4), inside the house line "Asking is free; acting signs your name. Sign in to open the last inch."
- route refusal, with no screen today: "opening the last inch carries its reason — why this seat takes these people on" (14)

## Runs at the tip `ba3b9e7a7`, each once
The brief's list:

| module | result |
|---|---|
| test_terminal_correction_hold | `Ran 11 tests in 88.020s` / `OK` |
| test_console | `Ran 54 tests in 19.386s` / `OK` |
| test_tenancy_guard | `Ran 11 tests in 21.223s` / `OK` |
| test_journey_1_member_reports | `Ran 1 test in 25.621s` / `OK` |
| test_journey_3_recipient_guided | `Ran 1 test in 32.680s` / `OK` |
| test_suite_integrity | `Ran 6 tests in 43.340s` / `OK` |
| test_fictional_register | `Ran 13 tests in 16.730s` / `OK` |

Beyond the brief's list — each covers code or a fixture this round changed:

| module | result |
|---|---|
| test_ac15_worst_night | `Ran 3 tests in 90.818s` / `OK` (48 named assertions: 27 measured, 21 not-applicable) |
| test_console_text_boundary | `Ran 8 tests in 42.122s` / `OK` |
| test_terminal_organ | `Ran 28 tests in 77.561s` / `OK` |
| test_correction | `Ran 7 tests in 63.633s` / `OK` |
| test_confession | `Ran 53 tests in 103.755s` / `OK` |
| test_restore_reach | `Ran 16 tests in 135.518s` / `OK` |
| test_human_act_actor | `Ran 10 tests in 115.258s` / `OK` (no new `"human"` mention) |
| test_console_route_guard | `Ran 9 tests in 0.111s` / `OK` |
| test_reason_visible | `Ran 22 tests in 191.197s` / `OK` |
| test_readability_floor | `Ran 4 tests in 0.047s` / `OK` |
| test_console_design | `Ran 20 tests in 0.335s` / `OK` |
| test_console_lexicon | `Ran 17 tests in 0.610s` / `OK` |
| test_console_panel_sentences | `Ran 16 tests in 0.232s` / `OK` |
| test_console_holds | `Ran 25 tests in 122.093s` / `OK` |

- `npm --prefix W/web test`: `Test Files  11 passed (11)` / `Tests  383 passed (383)`. `tsc --noEmit`: exit 0.
- `PYTHONDONTWRITEBYTECODE=1 python3 -P tools/archmap.py --check`: `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`.
- Person-data guard over `a9e3f5363..HEAD`: `added lines scanned: 1030 | lines with kinds: 0 | whole-text kinds: []`.

## Files (round-6 numstat; sha256 first 16; lines at the tip)
| file | numstat | sha256/16 | lines |
|---|---|---|---|
| packages/spine/notify/correction.py | +300 −15 | c162c82ae43a799e | 789 |
| packages/spine/tests/test_terminal_correction_hold.py | +315 −0 | de2867fa645ff025 | 914 |
| packages/spine/api/console_api.py | +89 −3 | f5503c84c6a412c9 | 3729 |
| web/src/console/Holds.test.tsx | +75 −13 | 7512e751fe09ead7 | 735 |
| packages/spine/notify/restore_reach.py | +65 −0 | b3e8d0ba30a5f515 | 1043 |
| exchange/CHECKER_CHANGES.md | +61 −0 | 06467b8be99493b1 | 879 |
| web/src/console/Holds.tsx | +45 −4 | f7943f827448d18a | 859 |
| exchange/SHEET-DRAFTS.md | +23 −0 | 4d90ae0acb152040 | 23 |
| packages/spine/worker.py | +22 −0 | da39bb0a6889fbcd | 2574 |
| packages/spine/tests/test_ac15_worst_night.py | +13 −7 | 0623a60fd08ebc1f | 1518 |
| packages/spine/tests/test_console_text_boundary.py | +9 −0 | b27952503a65ba07 | 508 |
| ARCHITECTURE_MAP.md | +8 −2 | 6871b9dae538ee87 | 1626 |
| packages/spine/triage/ratify.py | +5 −1 | 7a1f73a20ac1078c | 473 |

## What I did not do, and why
- **`test_notice_templates` not run:** the new acts touch no notice template.
- **No new event literal:** minting vocabulary is the founder's act. The performers reuse `restore_reach.opened` / `resolved` and `correction.issued`.
- **No new `"human"` actor mention,** so the human-act census is unmoved. The opening seal stays the machine's and carries the seat in its payload; the person-facing act is the seat's resolve.
- **No web form for the re-issue.** The corrections act has never had one, so the re-issue is an act at the API only, behind the same guard.
- **`reach_unreadable` on an untied confession, or one with an unreadable list, still has no performer.** It is named as a ceiling, and no production path writes it.
- **No clock or page (D-031).**
- **`LateDisposition.tsx:96` left alone** (pinned strings).
- **The read-before-lock race left alone.** It is unchanged and now also sits in the new act's read.

## Slips and notes, disclosed
- **The bypass witness (`c33ddaedd`) was written after its cure.** Its red is by sabotage only.
- **Two sabotages and one equivalence check edited files in W itself,** each restored byte-equal from a scratch copy.
- **The commits in this round end with the harness's current trailers** (`Co-Authored-By` plus `Claude-Session: https://claude.ai/code/session_01Chhd87…`), where rounds 1–5 used `Claude-Session: libration-phase-1-784211`. The landing commit's trailers are the hand's to set.
- No `cd` in a chain, no `&`, no shell variable named `path`, nothing written outside W and my scratchpad, no walled path opened, no other worker's container touched, fictional seats only.

## Doors owed
Door 5060 (ordinary), door 5061 (64(b): the route rule, the re-issue's bypass direction, and the text-boundary fixture), and door 5084 (ruling 147's design door: the lock, and the new act's DRAFT words and face).

## Revert, newest first
Round 6's code; the records `141a2f65c` and `ba3b9e7a7` stay, append-only:

`git -C /Users/deepankerseth/Work/.libration-platform-worktrees/term1-correction-hold-5056 revert --no-edit 65456f406 a3d6e5cef 4aaced412 cf1ccfccf c33ddaedd c2caa9775 22437f6fb 59ba3f4f6 3f144fcc6 a73fd5788 fa79d1d62 2ceda343e f66166eba a74588899`

**Tip (local, not pushed):** `claude/term1-correction-hold-5056` at `ba3b9e7a7cb7bdc0190b532ac3b0aebe44970cc2`.

Captures are in `<scratchpad>/5056/`: `r6-*-red.txt`, `r6-*-green.txt`, `r6-b2-sab.txt`, `r6m-*.txt` and `r6-npm-test.txt`.
