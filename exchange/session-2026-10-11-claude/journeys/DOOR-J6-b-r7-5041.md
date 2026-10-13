*Saved verbatim by the orchestrating hand from door 5041's round-7 SubagentHandback message (DOOR-J6-b round 7: rulings 64(b)/89/235 and 123 over J6's `dc0adf8ee..96c551829`; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 21:40 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5041: ruling-64(b), 89, 235 and 123 re-read of J6 round 7 (`claude/j6-recut3-4956`, `dc0adf8ee..96c551829`)

Worker 5041. I built none of this and worked report-only. I made no edit, commit, push or fetch in H, W or any repository and used no `gh`. I wrote only under `<scratchpad>/5041/r7/`, now deleted.

## Opening (measured)

- **Clock** (`date`): opened Tue Oct 13 21:30:52 IST 2026, closed 21:39:29 IST.
- **W** (`j6-recut2-4956`, branch `claude/j6-recut3-4956`): HEAD `96c5518296a07546927ff3a469517e323ac5f622` at the opening and at the close.
  - `git status --porcelain | wc -l` gave 0 both times; the only ignored path is `!! web/node_modules/`.
  - `git log dc0adf8ee..96c551829` lists **51** commits.
  - The numstat over the delta has 11 files and matches the maker's round-8 table, row for row.
- **Load** (`sysctl vm.loadavg`, 1/5/15 min):
  - at the opening `{ 30.40 17.30 11.18 }`;
  - after the reading phase `{ 20.58 17.61 12.03 }`;
  - at the close `{ 16.26 17.48 14.08 }`.
- **Export**:
  - `git archive 96c551829 -- . ':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane' ':!*DOSSIER*' ':!crucible/ANSWERS*' ':!*.env' ':!.env'`.
  - A grep for walled paths in the tar listing counted **0**. **No walled path was opened.**
  - All 1768 archived files were byte-equal to the export before deletion; the one sabotaged file was restored and `cmp`-equal to `git show 96c551829:…`.
- **Containers named 5041**: 0 at the opening and at the close; I started none.
- **Read**: the maker's round-7 and round-8 reports; EM-1's round-5 report; door 5042's round-7 verdict line (`SAFE`); my round-6 report; ruling 267 at `exchange/RULINGS_2026-10-13.md:27` (cited by path; his words are not carried here).
- **Slip, disclosed**: my first `test_stranger` call exited 2 before any test ran (`can't open file …/r7/scripts/run.py`), because I had not written the runner in r7. I wrote it and re-ran; that is the one run reported below.

## 1. Nothing weakened across the replay

- **Python.** The eight J6 files below are **byte-identical at `76468cbbe` (round 6, signed), `12496217a` (round 7) and `96c551829`** (blob ids compared): `triage/release.py`, `triage/handoff.py`, `console/holds.py`, `escalation.py`, `api/console_api.py`, `tests/test_overlay_release.py`, `PROVISIONAL_SETTINGS.md`, `ARCHITECTURE_MAP.md`.
  - **So every Python assertion of J6's is byte-identical to round 6's**: 33 test methods, 24 helpers, 309 calls.
  - Only `Holds.tsx`, `Holds.test.tsx` and the register differ.
- **TSX statements** (door 4993's rule):

| rev | `expect(` statements | `it(` lines |
|---|---|---|
| `a947eb415` (round 6's base) | 84 | 27 |
| `76468cbbe` (round 6) | 122 | 38 |
| `fcbbc7b9f` (EM-1) | 85 | 27 |
| `12496217a` (round 7) | 126 | 39 |
| `dc0adf8ee` (EM-1, the base) | 93 | 30 |
| `96c551829` (tip) | 134 | 42 |

  - **J6's additions over its base**: round 6's additions are all present at the tip (0 missing). The tip adds 3 more: J6-H10's re-pinned `toHaveLength(1)` and `.toEqual([0, 1])`, plus one more kicker `toEqual` (J6-H12's, alongside J6-H10's).
  - **What J6 removes from its base** is the same two statements in both rounds: the round-1 base-case re-pins `'has not been rendered to the person yet'` and `'this row will offer its act once the member surface ' + 'records the attempt'`. They were registered in round 1.
  - **Tip vs round 7**: 0 lost; 8 gained, exactly EM-1's round-5 `SEATED` pins (W-1 to W-8).
  - **Per case, J6 against round 6**: of J6's 11 round-6 cases, 10 are byte-identical in body. J6-H10 is retitled and re-pinned, and J6-H12 is new.
  - **EM-1 intact**: H-1, H-2, S-1, S-2 and S-3 are present at the tip and byte-identical in body to `dc0adf8ee`'s, and the `SEATED` table is byte-identical (`True` each). 42 `it(` lines = EM-1's 30 + J6's 12.
- **J6-H10's re-pin `[1, 1]`/2 marks → `[0, 1]`/1 mark.**
  - **Mandated by ruling 267**: the texted row's only words, W-1 to W-8, are seated, so that row carries no mark.
  - **It loses nothing it should keep**:
    - J6-H10 still asserts both kickers and the task row's mark, and now also that the texted row is unmarked.
    - The two-unlocked-rows composition it used to hold (`[1, 1]`, 2 marks, both kickers) moved whole to **J6-H12** on a web card at `engaged` with the attempt open, where it still applies.
    - The round-6 bite ("the task row's mark suppressed whenever an overlay row shows") is still caught: J6-H12 reds on `[1, 0]` (the maker's measured red), and J6-H10 would read `[0, 0]`.

## 2. The mark condition

- From round 6 to the tip, the only code lines changed in `Holds.tsx` are the mark's: `{(attemptable || renderedLate || !releasable) && (` → `const showsUnlockedJ6Words = !smsOnly && (attemptOpen || renderedLate || !releasable)` and `{showsUnlockedJ6Words && (`. Every other changed line is a comment.
- The act's gate `{attemptable && (seat` and `const attemptable = smsOnly || attemptOpen` are present and unchanged in both (`grep -c` 1 and 1).
- **It is a narrowing of where the mark shows, exactly on wholly texted cards, and not of any check.** No refusal, act gate or read moved.
- **Driven**: I dropped `!smsOnly` from the condition in my export. Holds web tests: `Tests  2 failed | 46 passed (48)`. **H-1 and J6-H10** failed; **H-2 stayed green**. Restored, `cmp` 0. (See A1.)

## 3. Ruling 123

- **J6 carries no re-binding.** `git diff --name-only dc0adf8ee 96c551829` names 11 files; their intersection with the 14 bound files of `tools/stranger_sources.json` is `[]`.
- **EM-1's re-binding is byte-identical to `dc0adf8ee`'s.** `git diff --quiet dc0adf8ee 96c551829` exits 0 for both `tools/stranger_sources.json` and `packages/spine/tests/test_journey_1_member_reports.py`. Journey 1's sha256 at the tip is `c3284e34e4405d06e98701c2e05bb7c777dca72264ff696a9fa5b25bf2e25105`.
- **`check_source()`** on an indexed copy (`git init` and `git add -A` in my scratch, 1768 = 1768 files, no commit): **PASS**, 14 files bound, `reviewed_base` `ac26388c`, `required_ids` 6.
- **SEALED** (12 paths, parsed from the tip's `tools/session.py`) ∩ the delta: `[]`.

RULING 123: not engaged (measured)

## 4. Runs (one per call, `SPINE_TEST_WORKER=5041`; I read the load before each, and above 10 I waited a bounded minute)

| run | 1-min load before → at start | result |
|---|---|---|
| `test_overlay_release` | 20.58 after the reading phase | **not run.** As the brief allows and on the hand's word, I left it to door 5040's round 7 and the maker's round-7 run (`Ran 33 tests in 1112.819s` OK, on byte-identical Python) |
| `test_stranger` (indexed copy) | 16.90 → 17.01 | `Ran 34 tests in 7.108s` / `OK` |
| `test_console_panel_sentences` | 18.09 → 16.87 | `Ran 16 tests in 0.123s` / `OK` |
| `npm --prefix web test` (my export, after `npm ci` exit 0) | 18.32 → 17.62 | `Test Files  11 passed (11)` / `Tests  388 passed (388)` |
| person-data guard (the tip's `pii.py`, byte-equal to main `659efeedd`'s) over `dc0adf8ee..96c551829` | — | **2374** added lines in 11 files, per line `[]`, per file `[]` |

## BLOCKING

**None.**
- J6's Python is byte-identical to round 6's (eight files), and no assertion was lost.
- In TSX, J6-H10's re-pin is the one ruling 267 mandates, its old composition is carried whole by J6-H12, and EM-1's H-1, H-2, S-1 to S-3 and `SEATED` are intact byte for byte.
- The mark condition narrows only where the mark shows.
- Ruling 123 is not engaged and SEALED is untouched.

## Advisory

- **A1. The `!smsOnly` term is held at `engaged` only.**
  - Dropping `!smsOnly` reds H-1 and J6-H10 but **not H-2**. EM-1's `TEXTED` fixture (`{ ...holds(...), sms_only: true }`) omits `attempt_open`. The read serves it true for every texted card (`attempt_open = texted or …`), so with the term dropped, a texted card at `contact_attempted`, in the shape the read actually serves, would carry the mark, and nothing would red.
  - The maker's line "Dropping `!smsOnly` fails H-1, H-2 and J6-H10" does not match my run: H-1 and J6-H10 fail, H-2 does not.
  - A cure is one assertion: `toHaveLength(0)` on a texted `contact_attempted` fixture with `attempt_open: true`.
  - The real code is correct. The fixture belongs to EM-1's case, so the cure is the orchestrator's to place.

## Could not verify

- **`test_overlay_release` was not run by me** (the load rule and the hand's word). Its result here is the maker's round-7 run, on Python files byte-identical to this tip's.
- I did not re-drive the maker's per-term bites for `attemptOpen`, `renderedLate` and `!releasable`; only the `!smsOnly` drop was driven.
- I have no CI (Python 3.12) evidence.
- The mark's design questions belong to door 5042 (`SAFE` on round 7), and I did not judge them.

SAFE
