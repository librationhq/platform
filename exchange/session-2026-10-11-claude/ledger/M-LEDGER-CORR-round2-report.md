*Saved verbatim by the orchestrating hand from worker 5004's round-2 SubagentHandback message (M-LEDGER-CORR on door 5014's advisories; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 17:11 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

MAKER 5004, round 2: ledger corrections on door 5014's advisories

I made one new commit on `claude/ledger-corr-5004`. All 13 changed rows keep their state, all four runs are green, and 0 containers are left. Not pushed, no fetch, tree clean.

Clock (`date`): 17:04:59 to 17:10:01 IST, 2026-10-11. I read door 5014's report whole (132 lines).

**Commit:** `770145133b56bb9f80e53156e684434baceec73e`
- Parent: `428a583ed`. Base: main `a2eed0dfb`.
- Trailers, as read back by `git log -1 --format='%(trailers)'`:
  - `Claude-Session: local_a946506c-a00e-4098-95fa-6fb3f4402040`
  - `Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>`
  - `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`
- `git status --porcelain | wc -l` → `0`.

**numstat:**
- Against `428a583ed`: `13 13 exchange/CAPABILITY_LEDGER.md`. This is the 11 passages rewritten plus 2 new rows.
- Against main: `13 13 exchange/CAPABILITY_LEDGER.md`.
- The file has 337 lines. Its sha256 (first 16 hex) is `53804ec569466c5d` (main `e8deb960ce026f76`, round 1 `290f909d9ca2c592`).

**How the file was built.** I rebuilt every passage from main's ledger (`cmp` confirmed the scratch copy equals `git show a2eed0dfb:exchange/CAPABILITY_LEDGER.md`). A script then compared main with the result, row by row:
- 13 rows changed;
- cells 0, 1 and 3–7 are byte-identical;
- the new capability cell starts with main's cell + `. `;
- every state is unchanged: AMBER→AMBER on AC-1, AC-3, AC-4, AC-6, AC-7, AC-14, AC-15 and J-1.distress; RED→RED on G-A3, G-A4-b, G-A4-c, G-A6-b and G-A7-c.

The counts block is unchanged, and test_capability_ledger is green.

## What changed, by advisory

**A1 (the word "sentence").** I scanned every passage for "sentence". It appears four times, and each time it refers to the row's own sentences, never to the passage itself:
- AC-1 "the second and third sentences are stale";
- AC-7 "the second sentence overstates twice" and "sentence length";
- AC-15 "the figures in the second sentence".

No ledger change was needed. The round-2 commit message says "passage".

**A2 (digests).** I re-measured the reports with `shasum -a 256` in the hand's worktree: `9efbb2921a45bd2c` (4961), `2aaa83547963c6e1` (4962), `d6ed93e584f6cb4c` (4964). All three match the door's. Each citation now reads `…md:<line>, sha256 <16 hex>)`.

**A3.** No change, as instructed.

**A4.** Each new statement was checked against main's bytes first:
- **AC-14, full paths.** The passage now names `packages/spine/tests/corpus/tripwire_lanes.json` and `packages/spine/tests/corpus/t2_tripwire_lanes.json`; `git ls-files | grep tripwire_lanes.json` lists exactly those two.
- **AC-4, page recorded at a seam.** C-W15 asserts `(episode['page_id'], episode['page_status']), (pages[0]['page_id'], 'recorded_seam')` at test_governed_handoff.py lines 3787 and 3800. Its docstring at :3776 reads "the episode (`recorded_seam`)". C-W2 at :3473 allows `('unconfigured_contact', 'recorded_seam')`.
- **AC-1, "two scenarios".**
  - The D-7 walk is `LivingLoop._to_the_gate` (test_living_loop.py:2515).
  - The reopened-card test calls it at :2757, and its verifier runs at :2912 (`events = self._skeptic(card, ca_path)`).
  - Journey 5 binds `_to_the_gate = loop.LivingLoop._to_the_gate` (:126), calls it at :167, asserts `("resolved", "verified_resolved", "protect_complete")` at :201, and runs `_skeptic` at :225.
- **AC-1, red then green.**
  - `git log -1 86b09e261` → `86b09e261 2026-09-30 03:38:29 +0530 test: the reporter is asked … red on the integrated tip`.
  - `git log -1 09d7fd5a2` → `09d7fd5a2 2026-09-30 08:27:57 +0530 feat: the ask`. Its message reads: "Witnesses turned: test_verification.RideBack, all 23 (FAILED (failures=23) at 923b9b40; OK here, Ran 23 tests in 142.598s)".
  - Both are ancestors of main, and 86b09e261 precedes 09d7fd5a2. I did not run E1 at either commit; "turned green" is that commit message's own record.

**A5:**
- **The ladder rows.** G-A4-b (:166) and J-1.distress (:227) carry AC-4's ladder passage byte for byte, under the same mark (4961:101). Only each row's opening clause is adapted to that row's own words. G-A4-b also says that the ruling-72 cadence and SEC-5's limit are not established (4961's could-not-establish on `max_starts`), and why it stays RED. I added that RED reason to G-A4-b as well because it would otherwise have the same contradiction the door named for G-A4-c and G-A7-c. That one addition goes beyond the letter of your instruction.
- **G-A4-c and G-A7-c** each say why the row stays RED: "its mechanism column reads `—`, and a state move is ruling 125's own landing on landed evidence, not a correction".
- **G-A4-c** also names 0127's first line, "PR89 corrected source draft, NOT APPLIED", as a stale drafting note. Checked:
  - `sed -n 1p db/migrations/0127_governed_emergency_handoff.sql` → `-- PR89 corrected source draft, NOT APPLIED: emergency-handoff/v1 fictional Cut B.`
  - `db_util.py:29` → `MIGRATIONS = sorted((REPO / "db" / "migrations").glob("[0-9]*.sql"))`. `infra/migrate.py:135` and `db/apply_harness.py:65` also glob every `*.sql`.

**A6 and A7** are the hand's at landing.

## Every row changed: before and after
In each row, after = before + `. ` + the passage quoted.

### AC-1
**Before:** The whole loop reaches `resolved` and `protect_complete`, judged by the shipped verifier in a separate process. One scenario runs once today. β (ruling 76's entrance opener with the ride-back) is not walked. There is no real understanding pass and no real wire

**Passage:** Corrected 2026-10-11 (the hand's, ruling 199 — investigator 4961, exchange/session-2026-10-11-claude/floors-INV-4961-AC1-4.md:33, sha256 9efbb2921a45bd2c): the second and third sentences are stale. Two scenarios reach `resolved` through the published verifier in its own process. One is the loop-ends test's walk (`LivingLoop._to_the_gate`), which ends by operator attestation and which the reopened-card test (`test_living_loop.py:2757`, its verifier at :2912) and journey 5 (`test_journey_5_verifier_establishes.py:167`, `resolved` at :201) reuse. The other is E1 (`test_verification.py::RideBack::test_E1_the_REPORTER_is_ASKED_and_a_YES_ends_the_card_through_the_VERIFIER`), which walks β by the reporter ride-back, texted on one channel, as an isolated witness (G-LS-1); E1 entered red at `86b09e261` and turned green with the same day's build commit `09d7fd5a2` (the ask). Neither is repeated (G-A1-a). The state does not move and the witness column is not changed

### AC-3
**Before:** Delivery states never coerce upward: the lawful-move trigger (0089) and the honesty ceiling, with the wire sealed on every move. The schema admits an email row at `gateway_accepted` (docket A3)

**Passage:** Corrected 2026-10-11 (the hand's, ruling 199 — investigator 4961, exchange/session-2026-10-11-claude/floors-INV-4961-AC1-4.md:65, sha256 9efbb2921a45bd2c): the row names neither witness DL1 landed (`a2eed0dfb`, pull request 323): `test_delivery_receipt_matrix.py::DeliveryReceiptMatrix::test_every_ordered_state_pair_per_channel_at_the_store`, the exhaustive pair matrix per channel, and `test_delivery_receipt_matrix.py::DeliveryReceiptMatrix::test_1000_seeded_sequences_per_channel_through_the_receipt_writer`, 1,000 seeded sequences per channel; the first moves rows at the store through the product's one mover, the second runs the send path over a seeded fake wire with receipts entering `record_dlr` as a library call. The twelve named conditions stay empty until he publishes them (ruling 149; G-A3). The state does not move and the witness column is not changed

### AC-4
**Before:** Emergency redirect, the sealed web deflection, and the hold until a named human confirms the handoff. The retry ladder is owed. SEC-5 is open (`damper.py:34`)

**Passage:** Corrected 2026-10-11 (the hand's, ruling 199 — investigator 4961, exchange/session-2026-10-11-claude/floors-INV-4961-AC1-4.md:101, sha256 9efbb2921a45bd2c): 'The retry ladder is owed' is stale. With migration 0127 and the governed-handoff performer (`1de4e4b80`), a two-contact ladder advances through the worker's beat to `ladder_exhausted`, the episode turns manual, and a manual episode's page to the on-call contact is recorded at a seam (`page_status` `recorded_seam`), not delivered, with no calendar window, on the governed-handoff fake (`test_governed_handoff.py`, C-W2 and C-W15). The state does not move and the witness column is not changed

### AC-6
**Before:** The eval harness's golden set in CI: 179 of 824 cases authored (13 corpus files and 1 golden). The last graded run is the one evals/records/the-47-split-2026-08-28.json records (its ran_at, cases_run and passed are the record's, not restated here). The grading law's standing is G-A6-a

**Passage:** Corrected 2026-10-11 (the hand's, ruling 199 — investigator 4962, exchange/session-2026-10-11-claude/floors-INV-4962-AC5-8.md:43, sha256 2aaa83547963c6e1): '179 of 824' counts every case the harness loads. The harness counts against the 824 only the cases whose primary stratum is ratified (`corpus_harness.py` `countable()` and `coverage()`; the derived strata and the AC-14 cross-references are uncounted), and `test_corpus.py` asserts that count against its pin `AUTHORED_AGAINST_824` and prints it as `authored (countable)`. The figure is the pin's, not restated here. The state does not move

### AC-7
**Before:** Accessibility by task completion. The automated layer exists: axe on every surface, and the CDC readability floor on the templates. Ten console acts have an API route and no screen. No assistive-technology run has been made

**Passage:** Corrected 2026-10-11 (the hand's, ruling 199 — investigator 4962, exchange/session-2026-10-11-claude/floors-INV-4962-AC5-8.md:58, sha256 2aaa83547963c6e1): the second sentence overstates twice. Axe runs in jsdom over the routes the web router declares and the console's degraded state (`web/src/a11y.test.tsx`), where layout-dependent rules return incomplete; the server-rendered pages (`GET /n/{token}`, `GET /stop-email/{token}`) are not scanned. The readability guard measures reading grade and sentence length over `web/src` only; the templates were measured once, in that module's header comment, and nothing guards them; CDC ≥ 90 is not automated and is owed to a human pass (`test_readability_floor.py`'s header, limit 3). The state does not move

### AC-14
**Before:** The emergency floor without the model: the tripwire covers 2 of 12 lanes (English and Spanish), 28 of 2,400 utterances. `reassess_notice` has no production caller

**Passage:** Corrected 2026-10-11 (the hand's, ruling 199 — investigator 4964, exchange/session-2026-10-11-claude/floors-INV-4964-AC13-16.md:36, sha256 d6ed93e584f6cb4c): '28 of 2,400 utterances' counts cases that are not of the floor's shape. The floor's 2,400 are 12 lanes of 200, each 100 positives and 100 hard negatives (the sealed column of `exchange/MERGED_FLOORS_PROPOSAL.md`'s AC-14 row). The cases in `packages/spine/tests/corpus/tripwire_lanes.json` and `packages/spine/tests/corpus/t2_tripwire_lanes.json` are all positives: those tagged `ac14.lexicon_positive` are the lexicon's hits, and every other is marked `tripwire: false`, which the files' own note calls an emergency the lexicon misses; none is a hard negative, and none is tagged obfuscated or literal-trigger benign. The state does not move

### AC-15
**Before:** The worst-night composition trace. The reopen performer and the H-5 co-gate exist (the explorer gives 7144 · 29492 · 45, 0 never fired). Merge, retention, restore and the exit ceremony do not

**Passage:** Corrected 2026-10-11 (the hand's, ruling 199 — investigator 4964, exchange/session-2026-10-11-claude/floors-INV-4964-AC13-16.md:48, sha256 d6ed93e584f6cb4c): the explorer's figures in the second sentence are stale since `9a6a6dafa` (the NO edge), which added an action and its transitions; the current figures are the generated table's (`packages/spine/statespec/TRANSITIONS.generated.md`, kept current by `test_statespec.py`'s `test_table_current`), not restated here. The state does not move

### G-A3
**Before:** Per channel, a generator over the 0089 edge list: every ordered pair, 1,000 seeded sequences, and the 12 named conditions

**Passage:** Corrected 2026-10-11 (the hand's, ruling 199 — investigator 4961, exchange/session-2026-10-11-claude/floors-INV-4961-AC1-4.md:67, sha256 9efbb2921a45bd2c): the first two legs landed with DL1 (`a2eed0dfb`, pull request 323): every ordered pair and 1,000 seeded sequences per channel (`test_delivery_receipt_matrix`). What this row still owes is the 12 named conditions, which he publishes (ruling 149); the model holds them empty (`delivery_receipt_model.py`'s `NAMED_CONDITIONS`). The row stays RED, as DL1's own record keeps it (evidence/makers/dl1-delivery-matrix-2026-10-01/INTEGRATION.md)

### G-A4-b (new this round)
**Before:** The retry ladder on a provisional cadence (ruling 72), and SEC-5's handoff-issuance limit

**Passage:** Corrected 2026-10-11 (the hand's, ruling 199 — investigator 4961, exchange/session-2026-10-11-claude/floors-INV-4961-AC1-4.md:101, sha256 9efbb2921a45bd2c): the retry ladder this row names as owed is built. With migration 0127 and the governed-handoff performer (`1de4e4b80`), a two-contact ladder advances through the worker's beat to `ladder_exhausted`, the episode turns manual, and a manual episode's page to the on-call contact is recorded at a seam (`page_status` `recorded_seam`), not delivered, with no calendar window, on the governed-handoff fake (`test_governed_handoff.py`, C-W2 and C-W15). Whether its cadence is ruling 72's provisional setting, and SEC-5's handoff-issuance limit, are not established here (4961 could not establish whether `max_starts` is that limit). The row stays RED: its mechanism column reads `—`, and a state move is ruling 125's own landing on landed evidence, not a correction

The ruling-72 sentence rests on one check: `git grep -n -i -E 'ruling 72\b|ruling-72' -- packages db` printed nothing, so no code ties the ladder to ruling 72.

### G-A4-c
**Before:** The `emergency_handoff` standing-artifact class (a migration)

**Passage:** Corrected 2026-10-11 (the hand's, ruling 199 — investigator 4961, exchange/session-2026-10-11-claude/floors-INV-4961-AC1-4.md:102, sha256 9efbb2921a45bd2c): the class this row names is on main: migration 0127 (`0127_governed_emergency_handoff.sql`, entered at `78f86039e`) creates `spine.emergency_handoff_artifacts` with its settings, heads and revocations, and `test_governed_handoff.py` drives its producer on the handoff fake. The migration's first line, 'PR89 corrected source draft, NOT APPLIED', is a stale drafting note: `db_util.py:29` applies every `[0-9]*.sql` in order. The row stays RED although the class is on main because its mechanism column reads `—`, and a state move is ruling 125's own landing on landed evidence, not a correction

### G-A6-b
**Before:** Author the remaining 645 cases (824 − 179) under the sealed allocation, in the fictional register

**Passage:** Corrected 2026-10-11 (the hand's, ruling 199 — investigator 4962, exchange/session-2026-10-11-claude/floors-INV-4962-AC5-8.md:43, sha256 2aaa83547963c6e1): '645 (824 − 179)' subtracts every loaded case. The remainder the harness keeps is 824 less the countable cases whose primary stratum is ratified, asserted in `test_corpus.py` from its pin `AUTHORED_AGAINST_824` and printed as `REMAINING OF 824`; the figure is the harness's, not restated here. The row stays RED

### G-A7-c
**Before:** The 50-row WCAG matrix document

**Passage:** Corrected 2026-10-11 (the hand's, ruling 199 — investigator 4962, exchange/session-2026-10-11-claude/floors-INV-4962-AC5-8.md:58, sha256 2aaa83547963c6e1): the document is on main since `ccebbdf52`: `design/ACCESSIBILITY_MATRIX.md` maps the 50 WCAG 2.1 criteria and marks every one NOT VERIFIED, and its own line 13 says it does not change this row. The row stays RED although the document is on main because its mechanism column reads `—`, and a state move is ruling 125's own landing on landed evidence, not a correction

### J-1.distress (new this round; AMBER)
**Before:** Failure path, distress (J1). Built: the tripwire (English and Spanish), the standing 911 line, the web deflection seal and the handoff hold. Missing: the retry ladder, the SMS deflection seal, ten lanes and SEC-5 — so an SMS tripwire card keeps `engaged` and can reach no terminal by any lawful path (the journeys map's "SMS: dead end"); door 4550 read, and did not drive, that the session-less render route, keyed by a `report_id` the open queue serves, could advance one and seal a false `surface: member_web` deflection. M-4's rehearsal walks the built half from real reports: English on the web through the seal, the hold's refusal of a terminal and the handoff; Spanish by SMS to the reply's redirect

**Passage:** Corrected 2026-10-11 (the hand's, ruling 199 — investigator 4961, exchange/session-2026-10-11-claude/floors-INV-4961-AC1-4.md:101, sha256 9efbb2921a45bd2c): 'the retry ladder' in the Missing list is stale. With migration 0127 and the governed-handoff performer (`1de4e4b80`), a two-contact ladder advances through the worker's beat to `ladder_exhausted`, the episode turns manual, and a manual episode's page to the on-call contact is recorded at a seam (`page_status` `recorded_seam`), not delivered, with no calendar window, on the governed-handoff fake (`test_governed_handoff.py`, C-W2 and C-W15). The state does not move and the witness column is not changed

I touched nothing else in this row. Its "SMS: dead end" clause and its other Missing items are outside this correction.

## Verifications reused from round 1
The round-1 checks still cover these passages, whose content did not change this round apart from the sha256 in each citation:
- AC-3, AC-6, AC-7 and AC-15;
- G-A3, G-A6-b and G-A7-c;
- AC-14's counts;
- G-A4-c's tables.

## Person-data scan over the added lines
I ran `packages.spine.pii.non_fictional_pii` and `addresses_a_person` over the 13 added (`+`) lines of `git diff -U0 a2eed0dfb`.
- `non_fictional_pii` finds kinds on 0 lines.
- `addresses_a_person` finds 1 line: J-1.distress, class dialling-URI shape (`SMS:`). The trigger is main's own pre-existing words, the journeys map's "SMS: dead end". Main's J-1.distress row trips the same shape check on its own (`True`).
- Over the 13 passages alone: 0 shape hits and 0 non-fictional kinds.

## Runs (each once, unpiped, SPINE_TEST_WORKER=5004, PYTHONPATH = the worktree)
| Run | Result |
|---|---|
| `python3 -P -m unittest packages.spine.tests.test_capability_ledger` | `Ran 3 tests in 0.668s` / `OK` / `exit=0` |
| `… packages.spine.tests.test_suite_integrity` | `Ran 6 tests in 39.739s` / `OK` / `exit=0` (one StarletteDeprecationWarning line) |
| `… packages.spine.tests.test_fictional_register` | `Ran 13 tests in 12.361s` / `OK` / `exit=0` |
| `python3 -P <wt>/tools/archmap.py --check` | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` / `exit=0` |
| `git commit -F <scratch>/5004/commit-msg-2.txt` | `[claude/ledger-corr-5004 77014513] ledger: round 2 of the marked corrections, on door 5014's advisories (ruling 199)` / `1 file changed, 13 insertions(+), 13 deletions(-)` |
| `docker ps -a --filter name=5004 --format '{{.Names}}'` | no names, `docker-exit=0` → **0 containers** |

## Not done, and why
- **No push and no pull request,** as the brief says.
- **I did not run E1** at `86b09e261` or at `09d7fd5a2`, nor any witness module. They are outside my allowed runs, so "turned green" is `09d7fd5a2`'s own commit message.
- **The citations still point at files on no ref** (door A2). They resolve, and the digests can be checked, only if the three reports land byte for byte with or before the ledger.
- **Local Python is 3.14,** not CI's 3.12.

Scratch files, all in `/private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad/5004/`: `correct2.py`, `commit-msg-2.txt`, `round2.diff`.

## Revert
- This round only: `git -C /Users/deepankerseth/Work/.libration-platform-worktrees/ledger-corr-5004 revert --no-edit 770145133b56bb9f80e53156e684434baceec73e`
- Both rounds: then also revert `428a583ed9b6369f14a2719ccdd8458207907aa9`.

770145133b56bb9f80e53156e684434baceec73e
