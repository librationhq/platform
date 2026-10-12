*Saved verbatim by the orchestrating hand from worker 5040's SubagentHandback message (DOOR-J6-a round 2, the ordinary door over J6's round 2; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 20:27 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5040: ordinary door over J6 round 2 (`claude/j6-held-card-4956`, `4d211a9fa..685fe4f51`)

Worker 5040, report-only. I built none of J6. I made no edit in W or in any repository: no commit, push, fetch, gate or pull request. Clock (`date`, IST): started Sun Oct 11 19:34:35, finished 20:24:30.

## Opening (measured)

**W at the start and at the end.**
- HEAD: `685fe4f511c837b094027984d91cdd570e670a27` both times.
- `git status --porcelain | wc -l`: `0` both times.
- `--ignored` lists three `__pycache__` folders: `packages/`, `packages/spine/` and `packages/spine/statespec/`.
  - Every `.pyc` in them has mtime 19:05:53, which is before I started. They were unchanged at the end. They are not mine; whose they are is not established.
  - All my Python runs set `PYTHONDONTWRITEBYTECODE=1`.

**Containers.** `docker ps -a --format '{{.Names}}' | grep -c 5040` printed `0` at the start, `0` after each module and `0` at the end. I did not run `test_stale_clock`.

**Exports.**
- `git archive` of `685fe4f51` (plus a pristine second copy, used for restores) and of `df4ffa791`, under `/private/tmp/claude-501/5040/`.
- Pathspecs excluded: `:!sheets :!exchange/founder-lane :!exchange/sealed-lane :!*DOSSIER* :!crucible/ANSWERS* :!*.env :!.env`.
- Walled names in each tar listing: `0`.
- After every sabotage I restored the file from the pristine copy and ran `cmp` (exit 0 every time). The final `diff -r -q -x node_modules pristine tip` exited 0.
- The whole scratch directory and my scripts are deleted (`ls` → "No such file or directory").

**My slips, disclosed.**
1. One read-only dry-run began `cd <my scratch dir> 2>/dev/null;`. That is a `cd` in a command chain. It read only my pristine export and wrote nothing.
2. A script of mine loaded the export's `pii.py` without `PYTHONDONTWRITEBYTECODE`. It wrote one `.pyc` into my tip export (not W). The tree compare caught it and I removed it before the final compare.
3. **vitest ran in my export, not in W.** The brief names `npm --prefix W/web ci`. I ran the same two commands against the export's `web/` instead, so nothing was written in W. Before installing, `diff -r export/web W/web` exited 0.
4. One check (`grep … | head`) hid grep's exit status. I re-ran it unpiped: count `0`, exit 1.
5. While locating I4b I printed two lines of the test file to my own terminal. They hold the I4/I4b real-shaped phone fixtures (`test_overlay_release.py:941`, `:967`). The class is a phone-shaped test fixture; the values are not reproduced here.

Interpreters: Python 3.14.3, node v26.0.0, npm 11.12.1.

## 1. Commits and numstat

- `git log --oneline 4d211a9fa..685fe4f51` lists 9 commits (`rev-list --count` → `9`): `685fe4f51`, `7ae38f5c7`, `cc9616ce6`, `f21bc7030`, `281ee11f7`, `99c29e0ab`, `52d6000f7`, `1dc1f35f7`, `fcf24f829`.
- `git diff --numstat 4d211a9fa..685fe4f51` matches the report on all nine rows:
  - CHECKER_CHANGES 197/0
  - PROVISIONAL_SETTINGS 2/0
  - holds.py 31/2
  - escalation.py 15/1
  - test_overlay_release 369/2
  - handoff.py 6/1
  - release.py 17/8
  - Holds.test.tsx 61/3
  - Holds.tsx 29/7
- No other file, no walled path, no migration and no sealed file is in the delta.
- Whole unit `df4ffa791..685fe4f51`: 11 files; added lines sum to 1520; test_overlay_release is 684/0.
- No added or removed line carries ⚑ or ⌁ (`grep -c` → 0).

## 2. Each cure, read in the code, and its red re-driven

**Green control:** `test_overlay_release` on W ran all 24 tests (item 6). W-J6-1 to W-J6-10 are green. The only failure is W-I1's I4b.

Every sabotage below was applied alone in the tip export and exited 1:

| Cure (advisory it answers) | What I read | My sabotage | Witness | Measured red |
|---|---|---|---|---|
| Dead hold refused before a time is promised (4992 A2) | `release.py:226` state check now precedes the age check at `:232-238` | age block moved back above `state = row[0]` | W-J6-4 | `:1344 AssertionError: "'none'" not found in 'the page has not confirmed the guidance … from 2026-10-11 14:21:08 UTC, 2 minutes after the card was created'`, 20.166s |
| One-card read counts the seal as a render (4992 A1, 4993 A4) | `release.py:174-176` `literal IN ('redirect.contact_attempted','redirect.deflection_sealed') AND surface='member_web'`; the payload carries `surface: member_web` (`app.py` render route) | literal back to `= 'redirect.contact_attempted'` | W-J6-5, W-J6-6 | W-J6-5 `:1394 Tuples differ: (True, True) != (False, True)`; W-J6-6 `:1447 200 != 409`; `Ran 2 tests in 19.304s FAILED (failures=2)` |
| Pass 1c counts the seal (same) | `handoff.py:915-916` | clause back to `s.literal='redirect.contact_attempted')`, SQL balanced | W-J6-6 | `:1443 {…'phase': 'manual_required'…} is not None : a sealed card was paged as never rendered`, 21.885s |
| No starvation past the batch of 20 (4993 A1) | — | pass 1c's own `NOT EXISTS emergency_handoffs` dropped (passes 1 and 1b untouched) | W-J6-7 | `:1493` (S2) `Items in the second set but not the first:`; S1 (the oldest 20) held; 19.234s |
| An attempt after the claim restarts the two minutes (4993 A1) | — | `HANDOFF_ATTEMPTS_PER_RUNG = 0` | W-J6-8 | `:1539 Lists differ: ['handoff_unconfirmed'] != []`, 138.717s |
| Report-less, operator_console and campus_email cards (4993 A1) | — | pass 1c's `member_web` EXISTS dropped | W-J6-9 C1 | `:1571 Items in the first set but not the second:`, 18.519s |
| (same) | — | `web_unrendered`'s `member_web` EXISTS dropped | W-J6-9 C2 | `:1577 200 != 409 : report-less: {…"overlay":"contact_attempted"…}`, 19.485s |
| A resolved task is not re-opened (4993 A5) | `escalation.py:361-369` | the NOT EXISTS removed | W-J6-3 F4 | `:1306 Lists differ: ['handoff_unconfirmed', 'handoff_unconfirmed'] != ['handoff_unconfirmed']`, 140.734s |
| (same, my own sabotage, for F5's signal) | — | NOT EXISTS keyed on the claim alone (`t.opened_at >= k.at`) | W-J6-3 F5 | `:1313 Lists differ: ['handoff_unconfirmed'] != ['handoff_unconfirmed', 'handoff_unconfirmed']`, 169.096s |
| The engaged sentence by channel (4992 A3, 4993 A7) | `holds.py:366` `unrendered_web=web is not None`; `Holds.tsx:453-459` | Python: `unrendered_web=not texted` | W-J6-9 | `:1581 True is not False : report-less`, 24.534s |
| (same, TSX side) | — | `: unrendered` → `: true` | J6-H4 | `expected 'emergency hold · blocks every termina…' to contain 'No attempt can be recorded here for t…'`; `Tests 1 failed \| 37 passed (38)` |
| Minutes served by the holds read (4992 A5) | `holds.py:291` `unrendered_minutes: int = UNRENDERED_MINUTES`; Holds.tsx renders `${minutes}` | Python: `= 3` | W-J6-1 | `:1148 3 != 2 : <card id>`, 24.425s |
| (same, TSX side) | — | `${minutes}` → literal `2` | J6-H5 | `expected '…' to contain 'after 7 minutes a named human may rec…'`; 1 failed, 37 passed (38) |
| Attempt before any beat, held as a ceiling (4992 A7) | — | pass 1's `_UNDISCOVERED` loop deleted | W-J6-10 | `:1616 Tuples differ: (None, None, None, None) != ('manual_required', 'no_compatible_predecessor', 'discovery_only', None)`, 24.124s |
| Four base legs say "young" by name (4993 A2) | `_young` | `UNRENDERED_MINUTES = 0` | W1, W2, W-I1 | `False is not true : the web control is past UNRENDERED_MINUTES: pass 1c may take it`; `… b_mixed is past …: pass 1c may take it`; `… b mixed is past UNRENDERED_MINUTES`; `Ran 3 tests in 50.944s FAILED (failures=3)` |

**The hard-coded 2 is gone from Holds.tsx.**
- `grep -n -E "2 minutes|after 2|\b2\b"` on W's `Holds.tsx` finds no minutes literal (the only hits are unrelated: "2 AM", "W-2", "DON'T 2", and similar).
- At round 1, `4d211a9fa:web/src/console/Holds.tsx:439` read `'The page has not confirmed the guidance; after 2 minutes a '`.

## 3. vitest

- `npm ci`, then `npm test` (`vitest run --reporter=verbose`), in the export's `web/`: exit 0.
- Summary lines: `Test Files  11 passed (11)` and `Tests  378 passed (378)`.
- J6-H1 to J6-H5 are each ✓, and so are both base cases whose fixtures gain `unrendered_web: true`: "an ENGAGED overlay says why there is no act, and offers none" and "an ENGAGED overlay says the row will OFFER ITS ACT — never that it clears".
- Expectations unchanged: my TSX statement diff from round 1 to the tip shows 0 removed and 9 added (all in H3, H4 and H5).

## 4. The entry-32 addendum

**Verdicts quoted verbatim.** Each `grep -c -F` printed 1:
- 4992's "**The maker's claim holds:** …"; `**None.**` at line 176; last line `SAFE`.
- 4993's "**Removed:** none.", "**Weakened by bytes:** none." and the full "**Silently changed in meaning: yes.** …" sentence; last line `SAFE`.
- 4993's A2 sentence and its drive-(f) sentence.

**The count, by my own AST walk.**
- Definition: a `def` directly in the module or directly in a module-level class; nested defs are not counted. A name beginning `test` is a test method; any other def is a helper. An assertion is an `ast.Call` whose function, a `Name` or an `Attribute`, is named `assert…` or `fail…`, found by `ast.walk`.
- Results:
  - base: 14 test methods / 13 helpers
  - round 1: 17 / 19
  - tip: **24 / 22**
- Assertion calls inside test methods: 137 → 178 → 241. These match the addendum.
- TSX, by door 4993's rule: 80 statements at the base, 97 at the tip; `it(` lines 27 → 32. These match.

**The verbatim lists.** I compared the addendum's lists by multiset against my own output: round-1 Python 46 lines, round-2 Python 64 lines, TSX 21 lines. All equal; no line is missing or extra.

**The trigger.** The `created_at` trigger is named as "a separate schema act with its own unit and its own door". Present.

## 5. Pre-M5a cards

**At the tip.** W-J6-6 (green on W) witnesses all three halves: no episode, the attempt refused 409 (`rendered deflection`), and the holds read giving `(attempt_open, rendered_after_attempt) = (False, False)`.

**On main (`a2eed0dfb`), by reading:**
- `release.py` has only `confirm_handoff`. Its update requires `overlay = 'contact_attempted'` and it refuses `engaged`.
- `handoff.py` nominates only `_UNDISCOVERED` (overlay `contact_attempted`) and `_SMS_ONLY_ENGAGED`. There is no pass 1c.
- EM-1's `bb9a99dfe` is not an ancestor of main (exit 1), so main has no recorded-attempt act at all.

**At EM-1's base `df4ffa791`.** The act refuses any card that is not wholly texted (`release.py:157`).

**The render route.** When the surface re-confirms on a sealed `engaged` card, it stages no second seal, moves the card to `contact_attempted` and stages the contact (`app.py`: "a card sealed before M5a sits at `engaged` … no backfill").

**The rest of the clock.** The unit's escalation diff is pure additions (the constants, the new arm, one key in the return value), so no other clock moves.

**So the maker's sentence holds for both main and EM-1's base.**

**Seeded or fixture cards.**
- Nothing seeds such a card. The only inserts into the staged-event table in `db/migrations` are inside 0127's function bodies; `db/apply_harness.py` stages only `understand.pipeline_degraded`; `tools/` has none.
- The only product writer of the seal is the render route, which since M5a seals and advances the card in one transaction.
- Pre-M5a-shaped cards exist only as per-test fixtures:
  - W-J6-6;
  - `test_deflection_channel`'s `_old_seal`, used in `test_old_web_seal_engaged_refuses_sms_sibling_and_web_recovers` (a web+SMS card at `engaged`) and in `test_legacy_false_sms_seals_remain_untouched` (SMS cards).
- **No seeded card on the fictional campus is pre-M5a.**

## 6. Module runs (on W, `SPINE_TEST_WORKER=5040`, one per call)

| Module | Result |
|---|---|
| `test_overlay_release` | `Ran 24 tests in 337.216s` / `FAILED (failures=1)`: only W-I1, `AssertionError: 409 != 422 : I4b` at `:967` |
| `test_deflection_channel` | `Ran 12 tests in 25.445s` / `OK` |
| `test_journey_1_member_reports` | `Ran 1 test in 28.608s` / `OK` |
| `test_console_panel_sentences` | `Ran 16 tests in 0.110s` / `OK` |
| `test_tenancy_guard` | `Ran 11 tests in 22.465s` / `OK` |
| `test_suite_integrity` | `Ran 6 tests in 42.282s` / `OK` |
| `test_fictional_register` | `Ran 13 tests in 12.654s` / `OK` |
| `test_governed_handoff` | `Ran 91 tests in 970.968s` / `OK` |
| `tools/archmap.py --check` | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0 |

**The I4b failure: the expected one, and older than J6.**
- W-I1 alone on the `df4ffa791` export: `Ran 1 test in 19.289s` / `FAILED`, the same `409 != 422 : I4b` (base `:936`).
- It cannot be "pre-existing on main": W-I1 does not exist on main, because EM-1 is not there.
- What main changes: main's guard (`a2eed0dfb:packages/spine/pii.py`) classifies the I4b fixture `['phone']`; the tip's guard gives `[]`. That is the PII-1 ceiling named at `:873`.

**Person-data.** I ran main's `non_fictional_pii` over every added line of `git diff -U0 4d211a9fa..685fe4f51`. It scanned 727 lines in 9 files, which equals the numstat's added total. Per-line hits `[]`, per-file hits `[]`.

## BLOCKING

**None.**

## Advisory

- **A1. A comment still says Holds.tsx reads the minutes "as words" (§3.15).**
  - `release.py:144` still names `web/src/console/Holds.tsx` as a reader of `UNRENDERED_MINUTES`, "as words".
  - Since `cc9616ce6` the page renders the served value, and PS-104's dated correction says so. The operative text was cured; the sentence announcing it was not.
- **A2. Two refusal sentences stay false for some cards, and are left to the design door.**
  - The reworded 409 at `release.py:219-225` ("… this card holds no report, or its page confirmed the guidance …") is still false for a card holding an `operator_console` or `campus_email` report. That card holds a report and has no page; this is the second half of 4992's A3.
  - The new row sentence "No attempt can be recorded here for this channel." (`Holds.tsx:459`) also renders for a pre-M5a sealed web card. There the channel is web, and the true reason is that the page confirmed the guidance.
  - W-J6-9 asserts only that the 409 names no moment. The addendum already sends "the act's two 409 sentences" to the ruling-147 design door. These are wording findings for that door.
- **A3. After the cure, this clock's answer silences it, and that is a reading the record does not show the hand chose.**
  - After a named human answers `handoff_unconfirmed`, the arm opens nothing more for that episode until a new human-recorded attempt or a re-claim (`escalation.py:361-369`), however long the hold stays live.
  - The code's own comment says the page lane pages open tasks after hours, so an episode that is answered and then goes silent is not paged again by this clock.
  - Door 4993's A5 said the old re-opening "matches how the engine's other arms behave". I did not re-read the other arms' predicates.
  - The other direction: once the rung is spent, each further attempt re-opens a task on the very next sweep, with no two-minute grace. F5 asserts exactly that.
  - Not blocking: the hold stays live and listed, each answer is a named human's sealed reason, and F4 and F5 each go red under a sabotage.
  - Commit `281ee11f7` cites only door 4993's A5. Whether this is the intended reading of ruling 189's "3 attempts before next rung" is the hand's to say.
- **A4. The addendum adds 24 heading-shaped lines to the register.**
  - Its verbatim lists put `## ADDED …` and `## CHANGED …` lines inside fenced blocks: `grep -c '^## '` on the register goes from 25 at round 1 to 49 at the tip.
  - Markdown renders them as code, and no code parses the register (the only reference is the docstring at `exchange/enacting-2026-09-24/apply_drafts.py:199`).
  - Whoever numbers "32 (provisional)" at integration should not count `^## ` lines.

## Could not verify

- **CI's interpreter.** CI pins Python 3.12; all my runs used 3.14.3. CI's node version is unknown to me.
- **vitest in W itself.** It ran in a byte-identical export of W's `web/`, not in W.
- **Live databases.** Whether any non-test database holds pre-M5a-shaped cards; I read only the tree.
- **The after-hours page** for an open `handoff_unconfirmed` task was not driven.
- **Advisories outside this round, not re-examined:** 4992 A4 and A8 (A8 is named in the addendum); 4993 A6 (recorded in the addendum as a reading), A8 (the claimed-only scope), A9 and A10.
- **Modules I did not run:** `test_stale_clock`, `test_console_holds`, `test_console_design`, `test_living_loop`, `test_journey_2_operator_accepts`, `test_human_act_actor`.
- **The maker's commit-message timings** are the maker's own runs. My times differ.
- **Whose the three ignored `__pycache__` folders in W are** (mtime 19:05:53).
- **The ruling-147 design judgment** is not mine to give.

SAFE
