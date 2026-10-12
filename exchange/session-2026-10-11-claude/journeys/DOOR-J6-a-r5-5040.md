*Saved verbatim by the orchestrating hand from door 5040's round-5 SubagentHandback message (DOOR-J6-a round 5: the ordinary door over J6's round 5, `7cd8223d3..a07e56a0b` on `claude/j6-recut-4956`; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 03:12 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5040, round 5: the ordinary door's re-read of J6 round 5 (`claude/j6-recut-4956`, `7cd8223d3..a07e56a0b`)

Worker 5040, report-only. I built none of J6. I made no edit, commit, push or fetch in W or any other repository, and ran no `gh`. Clock (`date`, IST): started Tue Oct 13 02:27:55, finished 03:11:07.

**Verdict: SAFE, no blocking finding.**
- `release.py` changes only in strings.
- `Holds.tsx` changes only the task row: its kicker sentence, its reason box and where its mark sits.
- Only `test_overlay_release` reads the refusal's text.
- My round-4 A1 and A3 are answered.
- I reproduced two of the five-round reds (σM and σT).
- All 11 modules pass with 0 failures, and vitest is 384 of 384.
- One P3 advisory, on J6-H10's recorded red.

## Opening (measured)

**W at 02:27:55 and at 03:10:45:**
- HEAD: `a07e56a0b4592b645a649045a499b2dd9d1fa9a6` both times.
- `git status --porcelain | wc -l`: `0` both times.
- `--ignored`: `!! web/node_modules/` only.

**The delta:**
- `git log 7cd8223d3..a07e56a0b`: 8 commits.
- The numstat matches the brief: CHECKER_CHANGES 63/0, test_overlay_release 90/2, release.py 14/8, Holds.test.tsx 69/2, Holds.tsx 24/5.

**The cut, as the commit times show:**
- The first five commits carry 2026-10-12 13:58:13 to 14:05:22.
- `869a3d5c2`, `0d7ac5c02` and `a07e56a0b` carry 2026-10-13 01:47:48 to 01:48:40.

**Containers.**
- `docker ps -a … | grep -c 5040` read `0` at the start and at the close.
- `test_stale_clock` leaked my own `spine-intake-test-pg-5040`. I removed it by name with `docker rm -f -v` (exit 0) and the count went back to `0`.

**Exports, under `<scratchpad>/5040/r5/`.**
- Made with `git archive a07e56a0b` excluding `:!sheets :!exchange/founder-lane :!exchange/sealed-lane :!*DOSSIER* :!crucible/ANSWERS* :!*.env :!.env`. The tar listing holds 0 walled names.
- Extracted three times: a pristine copy for the modules, a working copy for the sabotages, and an indexed copy.
- The indexed copy was `git init` plus `git add -A` in scratch, never committed. Its index holds 1768 files, the same as the archive, and 0 walled paths.
- The final `diff -r -q -x node_modules` between the working and pristine copies exited 0.
- All of `r5/` (exports, `node_modules`, scripts, logs) is deleted (`ls` → "No such file or directory").

**Walls.** I opened no walled path.

**Disclosure.** I ran two TSX sabotages the brief did not name (item 3). Each was restored and checked with `cmp` (exit 0).

## 1. The product delta, read whole

**`release.py` (14/8): only the strings change.**
- With every string literal and f-string blanked, the syntax tree at `7cd8223d3` and at the tip is identical (`True`). The f-string expressions are identical too (`True`).
- So no condition moves, and `ValueError` → `409` holds.
- The new refusal is five sentences: "A contact attempt is recorded here for two kinds of card." / "One is a card whose every report arrived by text." / "The other is a web report whose page never confirmed it showed a better door." / "This card is neither: it holds no report, holds one from another channel, or its page showed a better door." / "When a page showed a better door, that showing is the contact attempt, and no other is recorded."

**`Holds.tsx` (24/5): only the task row changes.**
- **The kicker, by kind:** `t.kind === 'handoff_unconfirmed'` gives "escalation · the handoff went unconfirmed past its clock". Every other kind keeps "escalation · the clock noticed silence".
- **The reason box, by kind:** for `handoff_unconfirmed` the `well` prop is "What you did after the handoff went unconfirmed, in your words". Every other kind keeps "What you did about the silence, in your words".
- **The mark** moved from directly under the kicker to after `.escmeta` and before the act, as in `OverlayRow`.
- **`.escwho` (`{t.kind}`)** is kept.
- Nothing else in the file changes. No line carrying ⚑ or ⌁ is added or removed (`grep -c` → 0).

**Who reads the refusal's text.** I grepped `packages/`, `tools/`, `evals/`, `verifier/` and `web/src/` for the old and new phrases, leaving out the act and the render route that write them.
- Only `test_overlay_release` reads them: W-I1 ("may still do so"), W-J6-1 ("minutes after this case opened"), W-J6-5 and W-J6-6 ("that showing is the contact attempt"), and W-J6-9 ("holds no report" / "another channel", with "only for" and "member surface" now absent).
- No journey or other witness reads them. The `test_journey_1_member_reports` hits are the unrelated phrase "only for a card that has one".

## 2. My A1 (`0d7ac5c02`): right now

The dated correction says only `61730e79e`'s "third pin" counts strings, and that `2ff3cdd56`'s counts re-pins. That matches the diffs:
- **Base case 1** reads: the base text, then round 1, then round 4 (`61730e79e`). So the new text is its third string.
- **Base case 2** reads: the base text, then round 1, round 3 and round 4 (`2ff3cdd56`). So the new text is its third re-pin and fourth string.

The correction points back to the round-4 bullet and leaves it unedited.

## 3. My A3 (`b21640f79`, J6-H10): the right witness, and it has a bite of its own

**What it pins.** Its fixture is a texted card at `engaged` (`sms_only`, `attempt_open`) with an open `handoff_unconfirmed` task. It asserts:
- two marks on the panel;
- `[1, 1]` marks per `.esc` row;
- the two kickers, in order, `['emergency overlay · the hold is live', 'escalation · the handoff went unconfirmed past its clock']`.

That is exactly the composition I asked for. It is green on the real code.

**The maker's recorded red is shared.** Removing the task row's mark also turns J6-H8 red, and the maker's own commit message says "with J6-H8 also red". So that red alone does not show what J6-H10 adds.

**I drove a sabotage only a composed panel can catch:** "one mark per panel", where the task row's mark is suppressed whenever an overlay row shows (a `quiet={overlayHolds}` prop).
- Only J6-H10 went red: `AssertionError: expected [ <p class="exportnote"></p> ] to have a length of 2 but got 1`, `Tests  1 failed | 43 passed (44)`.
- I restored the file (`cmp` exit 0).

**A blunter sabotage for contrast:** hiding the escalations card while an overlay row shows turned J6-H10 red together with seven incumbent cases, because the "full contract" fixture also composes the rows.

## 4. The three witnesses for 5041's A1 (`869a3d5c2`)

**The maker's reds, as recorded:**
- **σM** (the claim lateral reads `min`) → W-J6-16: `Lists differ: ['handoff_unconfirmed'] != []`.
- **σS2** (the re-open check counts only the owner's attempts) → W-J6-3's F6: `Lists differ: ['handoff_unconfirmed', 'handoff_unconfirmed'] != ['handoff_unconfirmed', 'handoff_unconfirmed', 'handoff_unconfirmed']`.
- **σT** (`{releasable && (renderedLate || !attemptOpen)`) → J6-H11: `expected 'emergency hold · blocks every termina…' to contain 'the deflection was rendered — a named…'`.

**Reproduced by me.** Each was applied alone, then restored and checked with `cmp` (exit 0):
- **σM:** W-J6-16 fails at `test_overlay_release.py:2142` with `AssertionError: Lists differ: ['handoff_unconfirmed'] != []`, `Ran 1 test in 146.438s` / `FAILED (failures=1)`.
- **σT:** J6-H11 fails with `AssertionError: expected 'emergency hold · blocks every termina…' to contain 'the deflection was rendered — a named…'`, `Tests  1 failed | 43 passed (44)`.

**Green on the real code:** all three witnesses pass in the module runs below (W-J6-16 and W-J6-3 in `test_overlay_release`, J6-H11 in vitest).

**From the ordinary vantage:**
- **W-J6-16:**
  - dean-rivera is deactivated by a direct UPDATE (a fixture), then the second fictional seat signs in and re-claims; the claim API answers 200 with `owner_handle` `fictional-second-seat`.
  - Two fixture checks hold the timing: the first claim is past 125 s and the re-claim is under 2 minutes.
  - The beat runs with no organ error and opens no task.
- **F6:** a named human answers the second task; then the second seat's attempt and one beat produce exactly three tasks. This holds the hand's ruling-189 reading for the re-arm.
- **J6-H11:** pins, positively, the unchanged rendered-row sentence at `contact_attempted` with no attempt, and checks that "after the attempt was recorded" is absent.

## 5. The record (`a07e56a0b`, with `0d7ac5c02`)

**Append-only.** `CHECKER_CHANGES.md` is 63/0, and nothing above the round-5 note is edited.

**Verdicts quoted.** Each of these finds exactly one match (`grep -c -F` → 1) in its saved report, and each report's last line matches:
- mine: "**Verdict: SAFE, no blocking finding.**" (last line `SAFE`);
- 5041's: "RULING 123: not engaged (measured)" (last line `SAFE`);
- 5042's: "**Verdict: REFUSED, on one sentence.**" (last line `REFUSED`).

**Reds.** Every red the note quotes matches its commit message.

**Counts, by my own AST walk** (same definitions as before):
- Test methods and helpers: 31/24 → **32/24**.
- Assertion calls in test methods: 283 → **296**.
- TSX statements: 110 → **120**; `it(` lines: 35 → **38**.
- No def removed.
- Python: W-J6-3 gains 5 calls; W-J6-5 and W-J6-6 each re-pin `'rendered deflection'` → `'that showing is the contact attempt'` (one out, one in); W-J6-9 gains 2; W-J6-16 adds 6.
- TSX: J6-H8's kicker re-pin is the 1 removal; the additions are 11.
- My lists equal the note's Python and TSX blocks line for line.

**The DRAFT sentences (R5-1 to R5-3)** are verbatim against the code:
- R5-1, the kicker (9 words);
- R5-2, the reason box (11);
- R5-3, the five refusal sentences (11 / 10 / 15 / 20 / 18).

**The cut** is recorded.

**Revert order.** The note's eight shas equal `git log --format=%h 7cd8223d3..a07e56a0b` newest first, and round 4 is deferred to its own note.

## 6. Modules and checks

Every module ran once, one per shell call, with `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5040`, from the pristine export unless marked "indexed copy". Times grew under the machine's load.

| Check | Result |
|---|---|
| `test_overlay_release` | `Ran 32 tests in 1013.271s` / `OK` |
| `test_governed_handoff` | `Ran 91 tests in 738.004s` / `OK` |
| `test_deflection_channel` | `Ran 12 tests in 40.356s` / `OK` |
| `test_stale_clock` | `Ran 21 tests in 41.017s` / `OK`; leaked container removed by name |
| `test_human_act_actor` | `Ran 10 tests in 57.426s` / `OK` |
| `test_journey_1_member_reports` | `Ran 1 test in 79.620s` / `OK` |
| `test_console` | `Ran 54 tests in 61.175s` / `OK` |
| `test_suite_integrity` | `Ran 6 tests in 128.140s` / `OK` |
| `test_fictional_register` (indexed copy) | `Ran 13 tests in 13.933s` / `OK` |
| `test_tenancy_guard` | `Ran 11 tests in 114.651s` / `OK` |
| `test_stranger` (indexed copy) | `Ran 34 tests in 6.047s` / `OK` |
| `npm ci`, then `npm test`, in the export's `web/` | exit 0; `Test Files  11 passed (11)`, `Tests  384 passed (384)`; H-2 and J6-H8 to J6-H11 each ✓ |
| `PYTHONDONTWRITEBYTECODE=1 python3 -P <export>/tools/archmap.py --check` | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0 |
| main's `non_fictional_pii` (byte-equal to the tip's `pii.py`), one `git diff --no-renames --text -U0 7cd8223d3..a07e56a0b -- <path>` per path | 5 paths, **260** added lines (CHECKER_CHANGES 63, test_overlay_release 90, release.py 14, Holds.test.tsx 69, Holds.tsx 24); per line `[]` and per file `[]` on every path |

## BLOCKING

**None.**

## Advisory

- **A1. J6-H10's recorded red does not show its own bite (records, P3).**
  - The red in the register and in `b21640f79` (task-row mark removed) is also refused by J6-H8, as the commit message says.
  - J6-H10's own signal is a composed-panel failure. Under my "one mark per panel" sabotage (item 3) it is the only case that goes red.
  - If the register should show that the witness bites on its own, that red is the one to carry.

## Could not verify

- **CI's interpreter.** CI pins Python 3.12; I ran 3.14.3 locally.
- **vitest in W.** I ran it in my export of the tip, not in W.
- **σS2** on F6 was not reproduced by me; that red is the maker's, as recorded.
- **Wording.** The judgment on the DRAFT sentences, including whether B1 is cured, is door 5042's under ruling 147.
- **Rendering.** Nothing was rendered in a browser.

SAFE
