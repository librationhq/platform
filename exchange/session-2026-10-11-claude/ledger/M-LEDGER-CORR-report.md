*Saved verbatim by the orchestrating hand from worker 5004's SubagentHandback message (M-LEDGER-CORR, the capability ledger rows the floor investigators found stale on main, ruling 199; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 16:47 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

MAKER 5004: corrections to stale capability-ledger rows on main a2eed0dfb (ruling 199, write-then-strike)

Clock (`date`): started Sun Oct 11 16:27:45 IST 2026, finished 16:44:12 IST.
Built on: main `a2eed0dfb42a3416b5ef437168285d245d555c81`. I checked that main and HEAD are the same sha with `git rev-parse HEAD main`. No fetch.
Worktree: /Users/deepankerseth/Work/.libration-platform-worktrees/ledger-corr-5004
Branch: claude/ledger-corr-5004. One commit, `428a583ed9b6369f14a2719ccdd8458207907aa9`. Not pushed: the brief says local only.

## Result
Eleven ledger rows each gained one marked correction sentence. No state moved, so no row went up or down. No other cell changed, the counts block is unchanged, and no checker change was needed. All four required checks are green.

## File changed (one)
`exchange/CAPABILITY_LEDGER.md`
- Lines: 337 before and 337 after.
- numstat: 11 added, 11 removed. These are the same 11 rows rewritten in place.
- sha256 (first 16 hex): `e8deb960ce026f76` on main, `290f909d9ca2c592` on the branch.

For each changed row, a script compared main's text with the branch's. In every row, cells 0, 1 and 3–7 are byte-identical, and the new capability cell starts with the old one byte for byte. So the after text is exactly the before text, then ". ", then the appended sentence quoted below. The script's output was `state AMBER -> AMBER` on all seven AC rows and `state RED -> RED` on G-A3, G-A4-c, G-A6-b and G-A7-c. No `-` or `+` line carries ⌁ or ⚑ (grep counts 0 and 0).

## The instruments, read first
**`packages/spine/tests/test_capability_ledger.py` (1272 lines). It pins:**
- the shape: one table, exactly 8 columns, and no `|` anywhere outside it;
- the closed class and state vocabularies;
- that each state is earned (rule 11): RED with a named mechanism is refused unless the capability says the unit is in flight, and AMBER with `—` is refused unless `unsettled:`;
- the generated counts block (rule 8);
- the id file, `IDS_PINNED = (212, d32f7bb4…)` (rule 22).

**Stranger binding.** `tools/stranger_sources.json` binds this test file by sha (`ae3e9fed…`). It does not bind the ledger. I did not touch the test, so nothing needs re-binding.

**`tools/ledger_disposition.py` does not exist on main.** `git ls-tree -r --name-only a2eed0dfb | grep -i 'disposition\|ledger'` lists no such path.

**No checker change.** Every correction appends to the capability cell only. So there is no CHECKER_CHANGES entry and no second commit.

## Rows changed (investigator line → before → appended sentence → my check against main's bytes)

### 1. AC-1 (ledger line 137, AMBER). Investigator 4961, `floors-INV-4961-AC1-4.md:33`
**BEFORE:** The whole loop reaches `resolved` and `protect_complete`, judged by the shipped verifier in a separate process. One scenario runs once today. β (ruling 76's entrance opener with the ride-back) is not walked. There is no real understanding pass and no real wire

**APPENDED:** Corrected 2026-10-11 (the hand's, ruling 199 — investigator 4961, exchange/session-2026-10-11-claude/floors-INV-4961-AC1-4.md:33): the second and third sentences are stale. Two walks reach `resolved` through the published verifier in its own process: the loop-ends test, which ends by operator attestation, and E1 (`test_verification.py::RideBack::test_E1_the_REPORTER_is_ASKED_and_a_YES_ends_the_card_through_the_VERIFIER`, on main since `86b09e261`), which walks β by the reporter ride-back, texted on one channel, as an isolated witness (G-LS-1). Neither is repeated (G-A1-a). The state does not move and the witness column is not changed

**VERIFIED:**
- `grep -n 'def test_E1_the_REPORTER_is_ASKED' …/test_verification.py` → `1837:    def test_E1_the_REPORTER_is_ASKED_and_a_YES_ends_the_card_through_the_VERIFIER(  # noqa: E501`
- `git log -1 --format='%h %ad %s' --date=short 86b09e261` → `86b09e261 2026-09-30 test: the reporter is asked whether the fix held — the ride-back ask's witnesses, red on the integrated tip (G-LS-1; PR-130, PR-134, PR-135)`
- `git merge-base --is-ancestor 86b09e261 main` → `86b09e261 is an ancestor of main`
- The walk is on leaf `access.entrance`: test_verification.py:1151 and `:1416  "u2": {**base, "leaf": "access.entrance"},`. That leaf is β in ruling 76 (RULINGS_2026-09-24.md:573ff: "(β) the accessible-entrance opener, leaf access.entrance, class reporter_ride_back").
- One channel: `:1464  return worker.beat(self.conn, tenant_id=T, adapter=adapter,` passes no email adapter.
- Attestation in the loop-ends test: test_living_loop.py:2553–2554 `attested = self.client.post(` / `f"/api/console/cards/{card}/attest-verification",`.
- `git blame -L 137,140` → `82f3616983 (Deepanker Seth 2026-09-25 …)` on all four rows.

### 2. AC-3 (ledger line 139, AMBER). Investigator 4961, `:65`
**BEFORE:** Delivery states never coerce upward: the lawful-move trigger (0089) and the honesty ceiling, with the wire sealed on every move. The schema admits an email row at `gateway_accepted` (docket A3)

**APPENDED:** Corrected 2026-10-11 (the hand's, ruling 199 — investigator 4961, exchange/session-2026-10-11-claude/floors-INV-4961-AC1-4.md:65): the row names neither witness DL1 landed (`a2eed0dfb`, pull request 323): `test_delivery_receipt_matrix.py::DeliveryReceiptMatrix::test_every_ordered_state_pair_per_channel_at_the_store`, the exhaustive pair matrix per channel, and `test_delivery_receipt_matrix.py::DeliveryReceiptMatrix::test_1000_seeded_sequences_per_channel_through_the_receipt_writer`, 1,000 seeded sequences per channel; the first moves rows at the store through the product's one mover, the second runs the send path over a seeded fake wire with receipts entering `record_dlr` as a library call. The twelve named conditions stay empty until he publishes them (ruling 149; G-A3). The state does not move and the witness column is not changed

**VERIFIED** (these checks also cover row 8, G-A3):
- `grep -n …` over the matrix module and the model:
  - `delivery_receipt_model.py:70:NAMED_CONDITIONS = ()`
  - `test_delivery_receipt_matrix.py:64:SEQUENCES = 1000  # per channel`
  - `:643: def test_every_ordered_state_pair_per_channel_at_the_store(self):`
  - `:825: def test_1000_seeded_sequences_per_channel_through_the_receipt_writer(self):`
  - `:873: def test_the_TWELVE_NAMED_CONDITIONS_are_ABSENT_and_the_FOUNDERS_to_publish(self):`
- `git show a2eed0dfb^:…test_delivery_receipt_matrix.py | grep -c 'test_every_ordered_state_pair\|test_1000_seeded'` → `0`. At `a2eed0dfb` → `2`.
- `git log -- …test_delivery_receipt_matrix.py` → `a2eed0dfb 2026-10-05 Integrate the reviewed delivery-receipt matrix (DL1) (#323)`
- The docstrings say "moved by the product's one mover, `send._move`" and "the real send path over a seeded fake wire". The ponytail note says "receipt words enter `record_dlr` as a library call".
- INTEGRATION.md:37: "NAMED_CONDITIONS=() and G-A3 RED/UNMEASURED remain."
- **Not established by me:** 4961's figures `pairs 72, admitted 19, refused 53`. They are not in the file's bytes (the grep for `"pairs": 72` and the others printed nothing), and I did not run that module because it is not on my allowed list. The ledger text does not restate them.

### 3. AC-4 (ledger line 140, AMBER). Investigator 4961, `:101`
**BEFORE:** Emergency redirect, the sealed web deflection, and the hold until a named human confirms the handoff. The retry ladder is owed. SEC-5 is open (`damper.py:34`)

**APPENDED:** Corrected 2026-10-11 (the hand's, ruling 199 — investigator 4961, exchange/session-2026-10-11-claude/floors-INV-4961-AC1-4.md:101): 'The retry ladder is owed' is stale. With migration 0127 and the governed-handoff performer (`1de4e4b80`), a two-contact ladder advances through the worker's beat to `ladder_exhausted`, the episode turns manual, and a manual episode pages the on-call contact with no calendar window, on the governed-handoff fake (`test_governed_handoff.py`, C-W2 and C-W15). The state does not move and the witness column is not changed

**VERIFIED:**
- test_governed_handoff.py:
  - `:3410 def test_C_W2_two_contact_ladder_advances_from_entry_then_exhausts(self):`
  - `:3411 """C-W2 — the bounded ladder (plan v2 §6), through the worker's beat.`
  - `:3472 self.assertEqual((episode['phase'], episode['manual_reason']), ('manual_required', 'ladder_exhausted'), third)`
  - `:3768 """C-W15 — F9 and Contract §4's page rule ("without calendar_window/` ("(a) a manual episode with on-call configured → exactly one `emergency_handoff` page").
  - The fake: `:3252 def cutc_ratify(case, *, contacts=(CUTC_DESK,), mode='fake_auto', fold=True):`; `cutc_fake` imports `GovernedHandoffFake` from `packages.spine.triage.handoff_fake`.
- `git log -1 1de4e4b80` → `1de4e4b80 2026-09-29 feat: the governed handoff performer — discovery, the non-dispatch transitions, intent, the fence and recovery (A, A′, B, C, D)`. It is an ancestor of main.
- SEC-5 still stands: `damper.py:34:#   **SEC-5 REMAINS OPEN.**`. I left that sentence alone.

### 4. AC-6 (ledger line 142, AMBER). Investigator 4962, `floors-INV-4962-AC5-8.md:43`
**BEFORE:** The eval harness's golden set in CI: 179 of 824 cases authored (13 corpus files and 1 golden). The last graded run is the one evals/records/the-47-split-2026-08-28.json records (its ran_at, cases_run and passed are the record's, not restated here). The grading law's standing is G-A6-a

**APPENDED:** Corrected 2026-10-11 (the hand's, ruling 199 — investigator 4962, exchange/session-2026-10-11-claude/floors-INV-4962-AC5-8.md:43): '179 of 824' counts every case the harness loads. The harness counts against the 824 only the cases whose primary stratum is ratified (`corpus_harness.py` `countable()` and `coverage()`; the derived strata and the AC-14 cross-references are uncounted), and `test_corpus.py` asserts that count against its pin `AUTHORED_AGAINST_824` and prints it as `authored (countable)`. The figure is the pin's, not restated here. The state does not move

**VERIFIED** (these checks also cover row 10, G-A6-b):
- `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=<wt> python3 -P -c 'from packages.spine.tests import corpus_harness as H; c=H.load(); print("loaded", len(c)); print(H.coverage_report(c))'` printed:
  - `loaded 179`
  - `  authored (countable): 157`
  - `  REMAINING OF 824:     667`
  - `  strata with ZERO cases: 36 of 49`
  - derived strata `10 / 12` and `9 / 12`
  - `  AC-14 cross-references (uncounted): 3`
  - The parts sum: 157 + 19 + 3 = 179.
- `grep -n AUTHORED_AGAINST_824 test_corpus.py` → `97:AUTHORED_AGAINST_824 = 157 …` and `1505: self.assertEqual(cov["authored_against_824"], AUTHORED_AGAINST_824,`
- On purpose, the cell names the pin and not the figure. The ledger's own law (records part 11, P4) says a cell names the record rather than restating a count it carries.

### 5. AC-7 (ledger line 143, AMBER). Investigator 4962, `:58`
**BEFORE:** Accessibility by task completion. The automated layer exists: axe on every surface, and the CDC readability floor on the templates. Ten console acts have an API route and no screen. No assistive-technology run has been made

**APPENDED:** Corrected 2026-10-11 (the hand's, ruling 199 — investigator 4962, exchange/session-2026-10-11-claude/floors-INV-4962-AC5-8.md:58): the second sentence overstates twice. Axe runs in jsdom over the routes the web router declares and the console's degraded state (`web/src/a11y.test.tsx`), where layout-dependent rules return incomplete; the server-rendered pages (`GET /n/{token}`, `GET /stop-email/{token}`) are not scanned. The readability guard measures reading grade and sentence length over `web/src` only; the templates were measured once, in that module's header comment, and nothing guards them; CDC ≥ 90 is not automated and is owed to a human pass (`test_readability_floor.py`'s header, limit 3). The state does not move

**VERIFIED:**
- a11y.test.tsx scans every route the router declares: `for (const path of paths)` over `declaredRoutes()`, plus the "console DEGRADED state" test. Its comment says "Under jsdom, colour-contrast and every layout-dependent rule return `incomplete`".
- `grep -c 'stop-email\|/n/' web/src/a11y.test.tsx` → `0`
- The server pages: `app.py:986:@app.get("/n/{token}", response_class=HTMLResponse)` and `app.py:1443:@app.get("/stop-email/{token}", response_class=HTMLResponse)`.
- No Python test runs axe: `git grep -n -w -E 'axe|axe-core|axe\.run' -- 'packages/spine/tests/*.py'` finds only two comment lines (test_console_design.py:18, test_readability_floor.py:60).
- test_readability_floor.py:
  - `:167 WEB = pathlib.Path(__file__).resolve().parents[3] / "web" / "src"`
  - `:19–22` "MEASURED, NOT ASSUMED (2026-08-17 — … all seven RENDERED bodies)"
  - `:157` "3. **CDC ≥ 90 is a third of the floor and is NOT automatable here.**"

### 6. AC-14 (ledger line 150, AMBER). Investigator 4964, `floors-INV-4964-AC13-16.md:36`
**BEFORE:** The emergency floor without the model: the tripwire covers 2 of 12 lanes (English and Spanish), 28 of 2,400 utterances. `reassess_notice` has no production caller

**APPENDED:** Corrected 2026-10-11 (the hand's, ruling 199 — investigator 4964, exchange/session-2026-10-11-claude/floors-INV-4964-AC13-16.md:36): '28 of 2,400 utterances' counts cases that are not of the floor's shape. The floor's 2,400 are 12 lanes of 200, each 100 positives and 100 hard negatives (the sealed column of `exchange/MERGED_FLOORS_PROPOSAL.md`'s AC-14 row). The cases in `corpus/tripwire_lanes.json` and `corpus/t2_tripwire_lanes.json` are all positives: those tagged `ac14.lexicon_positive` are the lexicon's hits, and every other is marked `tripwire: false`, which the files' own note calls an emergency the lexicon misses; none is a hard negative, and none is tagged obfuscated or literal-trigger benign. The state does not move

**VERIFIED:**
- A `python3 -I` count over both files printed:
  - `tripwire_lanes.json cases 18`
  - `t2_tripwire_lanes.json cases 10`
  - `{'cases': 28, 'tripwire=False': 25, … 'tripwire=True': 3}`
- The three `tripwire: true` cases are `tw.fires.en.01`, `tw.fires.en.02` and `tw.fires.es.01`, each with classes `['ac14.lexicon_positive']`.
- Cases whose classes or note mention hard negative, benign or obfuscated: `0` in each file.
- The first file's note: "Every countable case below is a real emergency the lexicon MISSES".
- MERGED_FLOORS_PROPOSAL.md:66, Sealed lane column: "**2,400 utterances = 12 language/script lanes × 200** (100 pos + 100 hard-neg; ≥30 obfuscated pos, ≥30 literal-trigger-benign neg per lane; …)".

### 7. AC-15 (ledger line 151, AMBER). Investigator 4964, `:48`
This row is not in the brief's "known" list. I corrected it because 4964 names it stale, and the mandate's first sentence covers every row an investigator found stale.

**BEFORE:** The worst-night composition trace. The reopen performer and the H-5 co-gate exist (the explorer gives 7144 · 29492 · 45, 0 never fired). Merge, retention, restore and the exit ceremony do not

**APPENDED:** Corrected 2026-10-11 (the hand's, ruling 199 — investigator 4964, exchange/session-2026-10-11-claude/floors-INV-4964-AC13-16.md:48): the explorer's figures in the second sentence are stale since `9a6a6dafa` (the NO edge), which added an action and its transitions; the current figures are the generated table's (`packages/spine/statespec/TRANSITIONS.generated.md`, kept current by `test_statespec.py`'s `test_table_current`), not restated here. The state does not move

**VERIFIED:**
- `git grep -n -E '30036|29492|…'` (walls excluded) found:
  - `ARCHITECTURE_MAP.md:1297:**7144 reachable states · 30036 transitions · 46 actions** · 0 never fired · 0 invariant violations · 0 commutation violations`
  - TRANSITIONS.generated.md:6–7 "**7144 reachable states · 30036 transitions · 46 actions, every one reachable.**"
  - DOOR-4720.md:85 "transitions 29492→30036, actions 45→46"
- `git log -S '30036 transitions' -- …TRANSITIONS.generated.md` → `9a6a6dafa 2026-09-30 feat: the NO edge`. That commit is on main's first-parent chain.
- `test_statespec.py:444: def test_table_current(self):`

### 8. G-A3 (ledger line 164, RED). Investigator 4961, `:67`
**BEFORE:** Per channel, a generator over the 0089 edge list: every ordered pair, 1,000 seeded sequences, and the 12 named conditions

**APPENDED:** Corrected 2026-10-11 (the hand's, ruling 199 — investigator 4961, exchange/session-2026-10-11-claude/floors-INV-4961-AC1-4.md:67): the first two legs landed with DL1 (`a2eed0dfb`, pull request 323): every ordered pair and 1,000 seeded sequences per channel (`test_delivery_receipt_matrix`). What this row still owes is the 12 named conditions, which he publishes (ruling 149); the model holds them empty (`delivery_receipt_model.py`'s `NAMED_CONDITIONS`). The row stays RED, as DL1's own record keeps it (evidence/makers/dl1-delivery-matrix-2026-10-01/INTEGRATION.md)

**VERIFIED:** by the same checks as row 2 (AC-3).

### 9. G-A4-c (ledger line 167, RED). Investigator 4961, `:102`
**BEFORE:** The `emergency_handoff` standing-artifact class (a migration)

**APPENDED:** Corrected 2026-10-11 (the hand's, ruling 199 — investigator 4961, exchange/session-2026-10-11-claude/floors-INV-4961-AC1-4.md:102): the class this row names is on main: migration 0127 (`0127_governed_emergency_handoff.sql`, entered at `78f86039e`) creates `spine.emergency_handoff_artifacts` with its settings, heads and revocations, and `test_governed_handoff.py` drives its producer on the handoff fake. The row's state, mechanism and witness do not move in this correction; a move is a separate ledger landing (ruling 125)

**VERIFIED:**
- `ls db/migrations | grep 0127` → `0127_governed_emergency_handoff.sql`
- `git log --diff-filter=A --format=%h -- db/migrations/0127_governed_emergency_handoff.sql` → `78f86039e`. Its log line: `78f86039e 2026-09-29 feat: add governed emergency handoff authority and durable state`.
- The tables in 0127: `80:CREATE TABLE spine.emergency_handoff_settings (`, `93:CREATE TABLE spine.emergency_handoff_artifacts (`, `120:CREATE TABLE spine.emergency_handoff_heads (`, `126:CREATE TABLE spine.emergency_handoff_revocations (`.
- `grep -c '^    def test_' test_governed_handoff.py` → `91`. The module header reads "PR81 Cut A: real authenticated standing-artifact producer, before product."
- **A correction to 4961.** 4961 attributes 0127 to `1de4e4b80`. In fact 0127 entered at `78f86039e`, and `1de4e4b80` is the performer. The ledger text cites each sha for what it is.
- **A disclosure.** 0127's first line reads "PR89 corrected source draft, NOT APPLIED". The module still reads and writes `spine.emergency_handoff_artifacts` (lines 80, 259, 401), so the tables exist in the test database. I did not run test_governed_handoff.

### 10. G-A6-b (ledger line 170, RED). Investigator 4962, `:43`
**BEFORE:** Author the remaining 645 cases (824 − 179) under the sealed allocation, in the fictional register

**APPENDED:** Corrected 2026-10-11 (the hand's, ruling 199 — investigator 4962, exchange/session-2026-10-11-claude/floors-INV-4962-AC5-8.md:43): '645 (824 − 179)' subtracts every loaded case. The remainder the harness keeps is 824 less the countable cases whose primary stratum is ratified, asserted in `test_corpus.py` from its pin `AUTHORED_AGAINST_824` and printed as `REMAINING OF 824`; the figure is the harness's, not restated here. The row stays RED

**VERIFIED:** by the same checks as row 4 (AC-6). The harness printed `REMAINING OF 824:     667`, and test_corpus.py:1510 asserts `H.RATIFIED_TOTAL - AUTHORED_AGAINST_824`.

### 11. G-A7-c (ledger line 174, RED). Investigator 4962, `:58`
**BEFORE:** The 50-row WCAG matrix document

**APPENDED:** Corrected 2026-10-11 (the hand's, ruling 199 — investigator 4962, exchange/session-2026-10-11-claude/floors-INV-4962-AC5-8.md:58): the document is on main since `ccebbdf52`: `design/ACCESSIBILITY_MATRIX.md` maps the 50 WCAG 2.1 criteria and marks every one NOT VERIFIED, and its own line 13 says it does not change this row. The row stays RED

**VERIFIED:**
- Matrix line 3: "**All 50 criteria are NOT VERIFIED here.**"
- An awk count of the matrix's own table rows (its `|` lines) carrying NOT VERIFIED → `50`.
- Matrix line 13: "Current [G-A7-c](../exchange/CAPABILITY_LEDGER.md) is RED with UNMEASURED evidence at this snapshot. Nothing here changes it."
- `git log -- design/ACCESSIBILITY_MATRIX.md` → `ccebbdf52 2026-09-28 docs: map the 50 WCAG 2.1 accessibility criteria to current evidence`. It is an ancestor of main.

## What the brief asked that I did not do, and why
1. **AC-8 and AC-11 are not changed.** The investigators' own ledger sentences say the ledger agrees: 4962:76 "ledger:144 is AMBER, which agrees", and 4963:51 "The ledger agrees: `:147` AMBER".

2. **AC-16 is not changed.** 4964:63 says the row "has the right facts". Its by-clause RED is ruling 242's measure. Under the ledger's own words, AMBER means a mechanism and a witness are named and part is built, and RED would need mechanism `—`, which is false: `quarantine_read` exists, and rule 11 refuses RED with a named mechanism. For the same reason I did not move AC-15 to RED, although 4964:48 says "It grades AMBER where the floor is RED". Nothing I verified overstates a state under the ledger's own vocabulary, so no row moved down.

3. **AC-12 and G-A12-a ("the second signer") are not changed.**
   - `git grep -n -i -E 'second signer|second-signer|tsa2_ref|tsa2' -- GROUNDWORK.md ARCHITECTURE.md exchange/MERGED_FLOORS_PROPOSAL.md DECISIONS.md` → no output.
   - `git grep … 'two (independent )?TSAs|…' -- GROUNDWORK.md ARCHITECTURE.md` → `ARCHITECTURE.md:923:issuance** and timestamped by **two independent RFC 3161 TSAs** with an LTV`
   - The skeleton map (:798, G-17) carries it under AC-12, citing `ARCHITECTURE.md:899-908` and `GROUNDWORK.md:303-306`.
   - So the phrase is canon's requirement, not a stale or overstated claim. Whether it belongs under AC-12 is for the hand to decide, not a correction.
   - G-FM-2's "pins are his" against PR-15 is 4963's open-list item 7. That is a fork for the founder, and I did not touch it.

4. **Related rows that no investigator named, left untouched for the hand.**
   - G-A4-b (:166, RED: "The retry ladder on a provisional cadence (ruling 72), and SEC-5's handoff-issuance limit").
   - J-1.distress ("Missing: the retry ladder").
   - Both now sit beside AC-4's correction. Whether `max_starts` is SEC-5's limit is 4961's could-not-establish.

5. **No witness was added** to AC-1's or AC-3's witness column, because a witness enters by a landing whose door cites it. No mechanism was added to G-A4-c. No new rows.

6. **Not run:** test_statespec, test_corpus, test_delivery_receipt_matrix and test_governed_handoff, because they are outside my allowed list. I verified by reading bytes and git history. There was one direct call of `corpus_harness.load()` / `coverage_report()`: pure file reading, no test module, no database.

7. **Not pushed, and no pull request:** the brief says local only.

## Disclosures
- **The cited report files are not on main.** The marks cite `exchange/session-2026-10-11-claude/floors-INV-*.md`, which are untracked in the hand's worktree. Those citations resolve only once those files land.
- **Trailers.** The brief named `Co-Authored-By: Claude Fable 5.1`. The harness's attribution reminder names Claude Opus 5.5, which is the model that made this commit. I carried both after `Claude-Session:`, in the order commit `f05c1bc6b` on main uses. `git log -1 --format='%(trailers)'` lists all three. Strike the Opus line if the landing wants only the brief's line.
- **A piped baseline.** My first, baseline run of test_capability_ledger on unmodified main was piped through `| tail -4`, which hides the exit status. It is not evidence. The runs below are unpiped.
- **Interpreter.** Local python3 is 3.14, not CI's 3.12.
- **Walls.** Every search excluded the walled paths, and none printed a walled line.

## Commands and their verbatim result lines
| Command | Result |
|---|---|
| `git -C "<main checkout>" worktree add …/ledger-corr-5004 -b claude/ledger-corr-5004 a2eed0dfb` | `HEAD is now at a2eed0dfb Integrate the reviewed delivery-receipt matrix (DL1) (#323)` |
| `python3 -I <scratch>/5004/correct.py <ledger>` | `corrected: AC-1 AC-14 AC-15 AC-3 AC-4 AC-6 AC-7 G-A3 G-A4-c G-A6-b G-A7-c` |
| `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5004 PYTHONPATH=<wt> python3 -P -m unittest packages.spine.tests.test_capability_ledger; echo "exit=$?"` | `Ran 3 tests in 0.984s` / `OK` / `exit=0` |
| … `packages.spine.tests.test_suite_integrity` | `Ran 6 tests in 44.846s` / `OK` / `exit=0` (one StarletteDeprecationWarning line) |
| … `packages.spine.tests.test_fictional_register` | `Ran 13 tests in 13.468s` / `OK` / `exit=0` |
| `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=<wt> python3 -P <wt>/tools/archmap.py --check; echo "exit=$?"` | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` / `exit=0` |
| `git commit -F <scratch>/5004/commit-msg.txt` | `[claude/ledger-corr-5004 428a583e] ledger: mark eleven rows the floor investigators found stale on main a2eed0dfb (ruling 199, write-then-strike)` / `1 file changed, 11 insertions(+), 11 deletions(-)` |
| `docker ps -a --filter name=5004 --format '{{.Names}}'; echo "docker-exit=$?"` | no names, `docker-exit=0` → **containers with 5004: 0** |

## Doors owed (not mine)
Ruling 199 asks for two things I did not do:
- a door that did not write these sentences checks each one against the bytes;
- each correction becomes a digest line, which is the hand's.

## Revert
`git -C /Users/deepankerseth/Work/.libration-platform-worktrees/ledger-corr-5004 revert --no-edit 428a583ed9b6369f14a2719ccdd8458207907aa9`

Scratch files used: `/private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad/5004/` (correct.py, commit-msg.txt, ledger-main.md).

428a583ed9b6369f14a2719ccdd8458207907aa9
