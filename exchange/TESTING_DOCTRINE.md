# THE TESTING DOCTRINE — ruling 99 of 2026-09-24 (append-only; the hand's transcription of the founder's program, his rules verbatim)

*Written 2026-09-24 by the accountable hand under ruling 99 (`exchange/RULINGS_2026-09-24.md`), before any test is touched. The three rules in §4 are the founder's words. Everything else is the hand's method for carrying them out, written so that any reader can re-derive every verdict. This file grows by dated appends; nothing in it is deleted. The one-line pointer to it in `AGENTS.md` and `CLAUDE.md` is the founder's act on the sealed set (`exchange/enacting-testing-doctrine-2026-09-24/`).*

## 1. Signal — the definition, before any test is touched

A test **T** covers a set of product code **C(T)**: the functions and modules T imports and calls, and the writes and reads it asserts on. A **sabotage σ** of C(T) is a minimal, named, one-hunk change to product bytes — an inverted condition, a removed guard, a wrong constant, a skipped write, a swallowed error, a dropped lock — kept as a diff in evidence.

**T has SIGNAL if and only if**

- **(S1)** some sabotage σ of C(T) turns T red, and
- **(S2)** no end-to-end test already refuses that σ: running the end-to-end set **E\*** (§2) on σ leaves every end-to-end test green.

If (S1) holds but every σ that reddens T also reddens some end-to-end test E, T is **REDUNDANT with E**. If no sabotage of C(T) reddens T, T **asserts nothing about the product** (it decorates).

## 2. End-to-end tests — what counts

An end-to-end test drives a feature through its public entry — the console API, the worker's beat, the stranger's CLI — to a **verifiable, repeatable artifact**: the export a stranger verifies with the published verifier is the model; a sealed proof, a stored record read back through its own reader, or a refusal returned at the boundary also count. The set **E\*** is named, not assumed: the inventory of ruling 99's program lists it by module and test name, and the list grows only by a dated append here.

## 3. Dispositions, and the method that produces them (re-derivable)

For every test T, in this order, with every step's evidence kept:

1. **Name C(T)** — the product modules and functions T exercises (from its imports and calls; the coverage map the investigators build).
2. **Enumerate sabotages σ₁…σₖ** of C(T): at least one per assertion class T makes; each a one-hunk diff, named, in evidence.
3. **Run T on each σ.** Record red or green, with the run line.
4. **For each σ that reddened T, run E\* on σ.** Record which end-to-end tests redden, with their run lines.
5. **Disposition by the table:**

| Finding | Disposition |
|---|---|
| Some σ reddens T and no E reddens on it | **KEEP** — T is the only witness of that failure |
| Every σ that reddens T also reddens some E | **FOLD** into E (T's distinct assertions, if any, move into E as a named witness; then T is deleted) — or **DELETE**, naming E |
| No σ of C(T) reddens T, or C(T) no longer exists | **DELETE** (asserts nothing about the product) |
| T is in the carve-out (§5) | **KEEP**, whatever the table says |

6. **Every verdict cites** σ's diff, T's run line, and the end-to-end run lines. Nothing is deleted on opinion; a disposition without its evidence is not a disposition.

## 4. The rules for every future agent — the founder's words

> - Enumerate the ways a thing can fail before writing it; then write the code; then the witness that bites — red first, then green.
> - End-to-end tests are the primary verdict on whether a feature works. Every end-to-end run ends in a verifiable, repeatable artifact — the export a stranger can verify with our published verifier is the model.
> - A test that exercises a part in isolation exists only as the named witness of a written failure mode, written before the code. No test is written after the fact to decorate finished code.

These bind every maker, door, investigator and witness from 2026-09-24; every agent definition carries them; every brief cites this file.

## 5. Carve-outs — never deleted (the founder's list)

- The guards that are themselves the law: the person-data scanner (`packages/spine/tests/test_fictional_register.py`), the seal and pin tests (`test_section22_seal.py`, `evals/check_pins.py` and its witnesses), the mirror test (`test_door_files.py`), the drift and Card guards (`evals/run_evals.py`'s rows).
- Any test that witnesses a **security refusal** or a **privacy boundary**.
- Any test that is the **only witness of a ratified floor** (`exchange/MERGED_FLOORS_PROPOSAL.md`).

The inventory names each carved-out test by module and name; a test joins the carve-out by a dated append here, never silently.

## 6. Deletions are checker changes (ruling 64 · ruling 89 · ruling 99)

- Makers delete **in batches on branches**; one batch is one landing.
- Each batch gets **one ordinary door** and **one door charged only with the bypass question** ("enumerate every check before and after; does any weaken, skip or acquire a bypass?"), a **register entry** in `exchange/CHECKER_CHANGES.md`, a **revert path** (`git revert` of the batch, restoring every deleted test), and **a line in the founder's digest**.
- **The oracle stays green throughout.** No batch lands on a red oracle, and no batch lands while a previous batch's revert is in question.
- **Runtime and flake rate, by definition:** runtime = the wall-clock of each oracle shard's `spine-statespec` row, mean and max over the last ten CI runs on `main`; flake rate = the number of runs in which a shard failed and a re-run of the same bytes passed, divided by the number of runs, over the same window. Measured before the first batch and after each batch; reported in the batch's landing body and the digest with the window named.

## 7. The program's steps

1. This file (done at its first commit).
2. The inventory (an investigator): every test module, its tests, its runtime, the code it covers, its shard; the end-to-end set E\* named; the carve-out list named by test; the baseline runtime and flake rate; the fan-out partition and the sabotage method per group.
3. The fan-out: investigators in parallel, one owner per module group, each returning per-test dispositions with the evidence of §3.
4. The batches: makers delete or fold per the dispositions; two doors each; register; revert; digest; the oracle green; the measures after each.
5. The founder's act: the pointer line in `AGENTS.md` and `CLAUDE.md` (his commit on the sealed set).

## 8. Dated appends

### 8.1 · 2026-09-24 20:32 IST — the inventory (investigator 4507) and what it changes here
- **The inventory:** `exchange/investigations/testing-inventory-INV-4507.md` (landed with the seventh records landing; the hand's scratchpad copy until then). At its tree (main `cc207fd5`): 122 Python test modules, 2,464 tests (the loader's count), all green locally in 2,117 s serial one module per process; 94 modules build PostgreSQL; no test reaches the network; 10 vitest files, 281 tests; 945 distinct product functions traced.
- **The end-to-end set E\* is named** by the inventory's §3, by the letter of §2 above: 171 tests in 25 modules (106 of them refusals at the console boundary). The inventory notes that the published verifier never sees a console-served export; closing that gap is a product unit, not a test. E\* grows only by a dated append here.
- **The carve-out list is named** by the inventory's §4: 658 tests firm, 346 candidate (candidates are decided by the group's investigator, by the rule of §5 above, and named in its report); AC-9 and AC-13 have no witness at all (a finding for the founder's digest); every single-witness floor leg is carved.
- **§6's runtime definition is amended to what the record can measure.** The spine-statespec row's own wall-clock is not in the CI record on a green run (the runner prints it only in the failure tail; stdout is block-buffered under Actions). Runtime is therefore measured as the per-shard **"Run the oracle" step duration** (and the job duration) from the jobs API, mean and max over the ten most recent completed runs on main, the run ids named. **Baseline (the inventory's §5, window ending at run 35997344679):** step mean per shard 611.6 / 661.2 / 524.1 / 543.5 / 548.1 / 569.0 s; max 663 / 733 / 606 / 645 / 615 / 696 s. **Flake rate by the letter: 0/10** (no run in the window was re-run); **4 of the 10 runs had a red shard** (three on shard 6 with the template race T-1 has since cured; one on shard 2), said plainly so the zero is not read as stability. After each deletion batch both are re-measured on the same definitions.
- **The fan-out (the inventory's §6):** eleven groups, ownership by product function (one σ per owned function at least), the method one recipe re-runnable by a stranger (the tracer `per_test.py` in the report's appendix; sabotage classes a–e; the reverse coverage map decides which modules run; fixture-red is not signal; no σ touches a sealed path even uncommitted). The orchestrator splits G1 and G2 by sub-package for wall time and dispatches in two waves of at most six concurrent groups (the runner's memory cap). **The orchestrator's ruling on G7 (oracle + tooling), asked by the inventory's §4a:** the group proceeds under the method; every test that witnesses a law guard is KEEP by §5 whatever the table says; sabotages of `evals/check_landing.py`, `evals/check_record.py`, `tools/door.py`, `tools/mirror_check.py` and `tools/session.py` are allowed only in the group's scratch worktree and never land; the 22 functions in sealed files get no σ.

### 8.2 · 2026-09-24 20:39 IST — clarifications after records door 4515's A5 (the hand settles what is ordinary; two readings of his words go to him)
- **FOLD or DELETE (§3 row 2):** FOLD when T makes an assertion that no end-to-end test makes about the same σ (that assertion moves into the named E as a witness, then T is deleted); DELETE when every assertion T makes is already made by the named E. The batch names E either way.
- **"Assertion class" (§3 step 2):** the distinct kinds of claim a test makes about the product — a returned value or state read back; a refusal and its class; an ordering or count; a side effect that did or did not happen (a write, a send, a seal). One σ per class present in T, at least.
- **§5's parentheticals are examples, not the whole list:** the rule is the definition ("the guards that are themselves the law; any test that witnesses a security refusal or a privacy boundary; any test that is the only witness of a ratified floor"); `test_pii.py`, `test_check_landing.py`, `test_suite_integrity.py` and their kin are carved out by it. The inventory's §4 names the list by test; a group's investigator confirms it.
- **Flake rate (§6):** a shard failure that was never re-run is counted and named separately as an *unresolved red*, so the rate's zero cannot be read as stability (the inventory's §5b did this already).
- **Two readings of his words, for him (the digest of 2026-09-25):** (a) ruling 99 item 2 asks, for every deletion, "the name of the end-to-end test that catches what it caught"; §3 row 3 deletes a test that catches nothing and names no E — the hand reads the rule as satisfied vacuously and says so, and will name "nothing caught" in every such disposition until he rules; (b) §2 admits a record read back through its own reader and a refusal at the boundary as end-to-end artifacts beside his model, "the export a stranger can verify with our published verifier" — a wider E\* makes more tests REDUNDANT; the hand keeps §2 as written (the inventory's E\* of 171 tests rests on it) and asks him whether E\* should be narrowed to the export alone.

### 8.3 · 2026-09-24 20:54 IST — the conservative reading, until he rules (records door 4515's second re-check, A2)
- §8.2's reading (a) acted before his word: it said such dispositions would name "nothing caught" and proceed. Under SR-7's practice the conservative reading comes first. Until he rules on the digest's question, a test that no sabotage of its covered code reddens (§3 row 3) is recorded **UNDECIDED (catches nothing; awaits his word)** and lands in no deletion batch. Dispositions may say "nothing caught"; batches may not act on it.

### 8.4 · 2026-09-24 22:19 IST — the carve-out list: two corrections from G0's investigator (4516), ruled by the orchestrator
- `test_living_loop.LivingLoop.test_a_MALFORMED_MODEL_SHAPE_is_REFUSED_not_unpacked` — the inventory listed it FIRM under "injection/typed edge"; the investigator reads what it refuses as "a malformed *configuration value* on its way into an immutable row, an integrity guard, not a security refusal or privacy boundary" and leaves the question to the orchestrator. **Ruled: it stays carved out.** A refusal of malformed input at the model boundary before it is unpacked is validation at a trust boundary, which ruling 99 names among what lean never removes; the list reads §5's "security refusal" to include it. Its disposition is KEEP by the table regardless.
- `test_walk_join.JoinSeam.test_ONE_CARD_walks_INTAKE_to_UNSENT_and_is_PROVABLE` — a candidate the inventory's name rule missed: "its last leg witnesses a proof-tamper refusal (§5 bullet 2; `test_proof_export` and `test_proof_verify` are carved module-wide for the same leg)". **Ruled: added to the carve-out list** by this append. KEEP by the table regardless.
- G0's result as a whole: 16 of 16 tests KEEP, each the only witness of some failure no end-to-end test refuses; E\* 171/171 green before and after; nothing for a batch to remove.

### 8.5 · 2026-09-25 01:43 IST — the founder rules the two readings (ruling 110 of 2026-09-25; supersedes §8.3's hold)
- **E\* stands as §2 wrote it** (reading (b) of §8.2 is settled: not narrowed to the export alone); the inventory's 171 tests rest on it unchanged.
- **§3 row 3 is decided:** a test that no sabotage reddens is DELETE, and its disposition names **"nothing caught"** in place of an end-to-end test — his words, as offered and selected: "a test that catches nothing may be deleted with 'nothing caught' named in place of an end-to-end test." §8.3's conservative hold (KEEP-pending) is lifted from this line; dispositions already written as KEEP-pending under §8.3 are re-read as DELETE with "nothing caught" named, by the group's investigator, before any batch.
- **Beauty (ruling 112):** no design source of truth is named yet; a carve-out for a surface rests on the accessibility and readability floors and the privacy boundaries, never on appearance.
- The whole ruling, verbatim: `exchange/RULINGS_2026-09-25.md` §110 and §112.

### 8.6 · 2026-09-25 02:42 IST — a guard's can-it-fail control is part of the guard (the hand's ruling under ruling 100; PR-17)
- G8's investigator (4521) found nine guard tests, and W-1b's scanner control, that no sabotage of the product reddens: each plants its probe in memory to prove that a text guard the group KEEPS can fail (the inventory's §7c-2). By ruling 110's letter they are DELETE with "nothing caught" named. The hand rules otherwise, as engineering inside the promises (ruling 100: "which tests live or die"), recorded as presumed ruling PR-17: **a can-it-fail control of a guard is the guard's own witness that it bites, and lives or dies with the guard it certifies** — the same rule the measuring system's own instruments follow (the ledger's test and the map's drift test each carry in-module self-checks for the same reason). Such a control is named KEEP (carve-out: §5's "the guards that are themselves the law", the control being the proof the law has teeth), and its disposition says which guard it certifies.
- What ruling 110 still deletes in G8 by the letter: a test that pins a constant defined in the test module itself (P22, P24, P50), a test that asserts a sentence in its own module's header (P58), and a test whose assertion the product satisfies on every path since D-078 (V044) — five tests, "nothing caught" named, into the one deletion batch that follows the fan-out (one maker, two doors, one register entry, for every group at once — leaner than a batch per group).
- The two `a11y` tests that record what the harness cannot measure (V013, V014: AC-7's owed reflow and screen-reader legs, the only in-code record of that debt) are KEEP by the hand's reading, named as a disclosure pin until the debt is paid; P26 goes to G6's ledger.

### 8.7 · 2026-09-25 03:06 IST — E\* gains one test by this dated append (door 4533's B2 on the capability ledger)
- **Admitted to E\*:** `packages/spine/tests/test_living_loop.py::LivingLoop::test_the_LOOP_ENDS_AT_RESOLVED_and_a_SKEPTIC_VERIFIES_THE_ROUTE_EXPORT` — added by U11e (`e7cfdbb1`), after the inventory's tree `cc207fd5`, so it is in neither §3b's 171 nor §4d. By §2's letter it qualifies, as door 4533 read it: its public entries are the member's `POST /api/reports` and the worker's own `beat`; its artifact is the published verifier's verdict on the route-served export, run in its own process, exit 0 and `GREEN:` asserted. E\* is now 172 tests in 25 modules.
- **The rule this restates:** E\* grows only by a dated append here (§2, §8.5). The capability map (4526) classified the test E\* under §2's rule, but the map is not the doctrine's list; the ledger's header cites this append, never the map, for a witness admitted after the inventory. The second witness the ledger names beside it on I-5 (`test_worker_seams::ProcessEntryAnchors::test_the_PROCESS_ENTRY_anchors_with_the_local_TSA_and_SAYS_when_not`) is on the inventory's "no §2 artifact" list and is NOT admitted: I-5 is GREEN by the loop-ends witness alone.
- *Correction, 03:31 IST (door 4533's re-check, A16), pointing back to the bullet above:* "I-5 is GREEN by the loop-ends witness alone" was written before M-2's cure applied doors 4506/4510's OpenSSL could-not-verify uniformly; in the cured ledger I-5 is AMBER under that hedge, as are L-S1, L-S3, L-S4 and the three R-S8 rows whose witnesses drive the same path. The admission of the loop-ends test to E\* stands unchanged; no GREEN row rests on it (54 of 54 GREEN rows are witnessed under the original 171 alone, the door's item 3).
- *Correction under §8.6, 08:24 IST (records door 4537, B3(d)):* G8's own §6 table flags **eight** §7c-2 can-it-fail controls (P18, P19, P36, P47, P48, P49, P53 and W-1b's scanner control), not "nine guard tests, and W-1b's"; the rule of PR-17 is unchanged and applies to those eight, and to G7's fourteen controls by its §4 list.

### 8.8 · 2026-09-25 19:00 IST — E\* gains twenty-three tests by this dated append (the day's tests that qualify by §2's letter, named)

- **The measurement, copied.** Investigator 4520 (G5), `exchange/investigations/dispositions-G5-INV-4520.md` §0: "Not named, but E\* by §2's letter at this tree (the inventory's classifier re-applied to the 46 tests new since `cc207fd5`): 24 — 11 new CLI tests of `test_third_party_verifier`, 8 of `test_terminal_organ` (beat → a verified export), 4 console refusals of other groups (`test_console_text_boundary` 1, `test_lifecycle` 3), and `test_living_loop::LivingLoop.test_the_LOOP_ENDS_AT_RESOLVED_and_a_SKEPTIC_VERIFIES_THE_ROUTE_EXPORT`". The last of those is already in E\* by §8.7. The nineteen of G5's own modules are named one by one in its §2 (each marked "E\* by §2's letter at this tree, not named"); the four console refusals are named in its section appended 2026-09-25 18:58 IST, re-applying the inventory's §3 rule (ENTRY API-drive → ARTIFACT REFUSAL) to the nine tests those two modules gained since `cc207fd5` at `f714b7ff`: "The count is four, the same four §0 counted"; "None of the four runs `worker.beat`, the CLI or `verify_export`, and none reads back through a GET route. All four are API-drive → REFUSAL, the same shape as the 106 refusals already in the named E\*"; the other five: "None of them ran any route handler … Their refusals are Python `ValueError`s raised by library calls, not 4xx at a boundary".
- **The twenty-three, by this append in E\* from now on** (E\* = 172 + 23 = **195**; the inventory's §3b list plus §8.7 plus these):
  1. `packages/spine/tests/test_terminal_organ.py:212-238::TheTerminalHolds.test_a_FLIPPED_BYTE_in_a_stored_token_HOLDS_the_card_and_NAMES_the_layer`
  2. `packages/spine/tests/test_terminal_organ.py:240-267::TheTerminalHolds.test_the_CARDS_OWN_TOKEN_flipped_HOLDS_it_and_ANCHORS_NOTHING`
  3. `packages/spine/tests/test_terminal_organ.py:269-321::TheTerminalHolds.test_a_REWRITTEN_TAIL_EVENT_with_its_leaf_HOLDS_at_merkle`
  4. `packages/spine/tests/test_terminal_organ.py:323-346::TheTerminalHolds.test_a_HELD_card_is_NOT_RE_ANCHORED_beat_after_beat`
  5. `packages/spine/tests/test_terminal_organ.py:348-394::TheTerminalHolds.test_EVERY_CLAUSE_the_guards_read_OFF_THE_ROWS_holds_its_card`
  6. `packages/spine/tests/test_terminal_organ.py:396-424::TheTerminalHolds.test_an_OPEN_CLOCK_keeps_the_card_ACTIVE_until_a_human_answers_it`
  7. `packages/spine/tests/test_terminal_organ.py:426-482::TheTerminalHolds.test_the_SEAL_names_only_a_checkpoint_that_VERIFIES_in_either_order`
  8. `packages/spine/tests/test_terminal_organ.py:484-517::TheTerminalHolds.test_a_ROOT_no_checkpoint_over_VERIFIES_HOLDS_at_seal_IN_WORDS`
  9. `packages/spine/tests/test_third_party_verifier.py:262-300::TheStandaloneVerifier.test_a_PLANTED_imprint_in_the_replys_status_is_REFUSED_on_the_ESS_path`
  10. `packages/spine/tests/test_third_party_verifier.py:302-347::TheStandaloneVerifier.test_a_LONGER_signed_imprint_holding_the_digest_is_REFUSED_on_the_ESS_path`
  11. `packages/spine/tests/test_third_party_verifier.py:438-462::TheStandaloneVerifier.test_a_MALFORMED_row_beside_a_good_one_is_NAMED_and_the_verdict_is_the_good_ones`
  12. `packages/spine/tests/test_third_party_verifier.py:464-484::TheStandaloneVerifier.test_a_MALFORMED_row_of_EVERY_class_is_NAMED_and_both_verifiers_AGREE`
  13. `packages/spine/tests/test_third_party_verifier.py:486-517::TheStandaloneVerifier.test_a_bundle_whose_EVERY_row_is_MALFORMED_is_UNUSABLE_in_both`
  14. `packages/spine/tests/test_third_party_verifier.py:519-580::TheStandaloneVerifier.test_an_UNPRINTABLE_checkpoint_id_forges_no_line_and_UNUSABLE_stays_ONE`
  15. `packages/spine/tests/test_third_party_verifier.py:608-634::TheStandaloneVerifier.test_y_a_FOREIGN_authority_beside_the_pinned_one_is_GREEN_either_order`
  16. `packages/spine/tests/test_third_party_verifier.py:636-666::TheStandaloneVerifier.test_y_a_GARBAGE_row_over_the_cards_root_is_NAMED_and_it_stays_GREEN`
  17. `packages/spine/tests/test_third_party_verifier.py:668-689::TheStandaloneVerifier.test_y_the_EARLIEST_verifying_genTime_is_the_when_in_EITHER_order`
  18. `packages/spine/tests/test_third_party_verifier.py:691-718::TheStandaloneVerifier.test_y_the_WHEN_is_the_SIGNED_genTime_never_one_PLANTED_in_the_status`
  19. `packages/spine/tests/test_third_party_verifier.py:720-774::TheStandaloneVerifier.test_y_an_openssl_NOT_3x_is_UNUSABLE_and_SAYS_so_before_reading_anything`
  20. `packages/spine/tests/test_console_text_boundary.py::TextBoundaryRoutes.test_A1_the_CONFESSION_refusal_counts_the_unresolvable_names_none`
  21. `packages/spine/tests/test_lifecycle.py::Lifecycle.test_a_RESTING_draft_on_a_card_that_has_LEFT_the_live_span_is_REFUSED`
  22. `packages/spine/tests/test_lifecycle.py::Lifecycle.test_a_CONFESSION_refused_OFF_the_live_span_seals_NOTHING_first`
  23. `packages/spine/tests/test_lifecycle.py::Lifecycle.test_on_a_REOPENED_card_only_the_CORRECTIONS_notice_is_approved`
- **The rule kept:** E\* grows only by a dated append (§8.1); each name above is a test the classifier admitted, copied from the investigator's report, not one the hand chose. The four rehearsal modules landing today (journeys 1, 2, 3, 5; journey 4 following) qualify by the same letter — each ends in the published CLI's verdict in its own process on a route-served export — and are admitted by their own dated append once all five are on main, so one line names the set.
- **A disclosure copied from the same section:** G5's §0 count was taken at its report's tree `30c6f776`; at `f714b7ff` `test_lifecycle` holds one more new test (35, not 34), which does not qualify; the count of four holds at both trees.

### 8.9 · 2026-09-26 04:03 IST — E\* gains the five essential-journey rehearsals by this dated append (§8.8's own line, kept: "admitted by their own dated append once all five are on main")
- **Admitted to E\*** (five tests, one per rehearsal module; each drives its journey through the public entry — the console API, the worker's beat, the published CLI — to an export a stranger verifies in a separate process, which is §2's letter). The five ids below were generated by the records landing's cut script from each module's AST at the landed tip (the `unittest.TestCase` class that encloses the one `def test_`), and each door from the landed report files under `evidence/doors/m4-j<n>-2026-09-25/` — not written by hand (records door 4578, B1, refused the first cut's hand-written list):
  - `packages/spine/tests/test_journey_1_member_reports.py::JourneyOne::test_A_MEMBER_REPORTS_and_a_STRANGER_VERIFIES_EVERY_LEG` (M-4 journey 1; #241; door 4550)
  - `packages/spine/tests/test_journey_2_operator_accepts.py::OperatorAccepts::test_an_OPERATOR_ACCEPTS_RESPONSIBILITY_and_a_STRANGER_VERIFIES_IT` (journey 2; #245; door 4552)
  - `packages/spine/tests/test_journey_3_recipient_guided.py::RecipientGuided::test_the_RECIPIENT_is_GUIDED_and_a_STRANGER_VERIFIES_what_REACHED_them` (journey 3; #243; door 4551)
  - `packages/spine/tests/test_journey_4_maintainer_recovers.py::MaintainerRecovers::test_a_MAINTAINER_brings_a_FAILED_campus_back_and_a_STRANGER_verifies_the_night` (journey 4; #255; doors 4553 and 4568)
  - `packages/spine/tests/test_journey_5_verifier_establishes.py::VerifierEstablishes::test_a_STRANGER_ESTABLISHES_WHAT_HAPPENED_and_REFUSES_every_REWRITE` (journey 5; #238; door 4549)
- **The count:** E\* = 195 (§8.8) + 5 = **200**.
- **What this changes for the deletion batch (ruling 110):** a "nothing caught" row is measured against E\* as it stands at the batch's landing. Door 4570's A1 (the console share) found six `ConsoleReadPathTest` deletions red at the base under a σ of its own (the queue read returning no rows) with no E\* test red at the tip — journey 1 goes red under it and was not yet in E\*. From this append, those six are DELETE naming journey 1; the batch's register entry records them so, never as "nothing caught". The hand did not read the doctrine to say that kept tests outside E\* confer no signal.
- **The rule kept:** E\* grows only by a dated append (§8.1); the five names above are generated from the modules' own `class`/`def` lines at the landed tips, not chosen.
- *Correction under §8.7's correction bullet (line 108), 2026-09-26 04:03 IST (the co-founder account's cross-check B13, verified): the sentence "54 of 54 GREEN rows are witnessed under the original 171 alone" compresses door 4533's finding, which reads "No GREEN row rests on a test outside the named E\* and the carve-out list: 54/54 OK under 171 alone"; the account's INV-JP-4 §7(a) counts fifteen GREEN rows resting on carve-out tests with no E\* witness at 96a6c051. The clause "and the carve-out list" is restored here.*
- *Correction under the bullet "What this changes for the deletion batch (ruling 110)" above (line 149), 2026-09-26 14:58 IST (door 4627's A2, one phrase in its A6 words; maker 4622, the console share's restorer):* of that bullet's six `ConsoleReadPathTest` deletions, **five are restored and one stays DELETE naming journey 1.** Bypass door 4571 (B1; FINDINGS 5–9) cut a one-hunk σ of each of five of them, in the test's own assertion class — O5–O8 in `db/migrations/0038_the_queue_owes_the_implicated_chain_its_silence.sql`, O9 in `packages/spine/console/queue.py` — and found each refused at the base only by the deleted test, and at the tip by nothing in the 14 modules that name the queue, journey 1 among them (`Ran 281 tests … OK`, its §3a). Maker 4622 restored the five byte-equal to `96a6c051` (`claude/batch-console-4556` at `a462969e`), each red alone under its σ and green without; door 4627 re-drove them on that commit and passed it SAFE. The five: `test_TERMINAL_cards_are_not_in_the_operators_work_queue` (O5, `merged` left off the terminal list), `test_the_REPRESENTATIVE_is_stable_under_an_unrelated_update` (O6, the representative's tiebreak dropped), `test_ONE_CARD_IS_ONE_ROW_no_matter_how_many_reports` (O7, the row takes the representative's arrival), `test_an_EMPTY_report_nobody_shredded_is_not_called_shredded` (O8, an empty report read as shredded) and `test_the_queue_sorts_by_the_LAWS_secondary_key` (O9, the queue sorted by report arrival). The one that stays is `test_the_queue_is_NOT_EMPTY_and_reaches_the_seeded_cards`: door 4570's `LIMIT 0` σ (its A1) is refused at the tip by journey 1 and by kept `test_console` tests, so the bullet's reading holds for it alone. Door 4570's A1 had said the six were not "nothing caught"; journey 1's admission answered it for the gross σ only, and door 4571's O5–O9 are the properties it did not reach.

### 8.10 · 2026-10-01 04:05 IST — E\* gains the two tests of `test_your_number_never_reaches_the_mind` by this dated append (ruling 159; the PII-1 landing, ordinary door 4782's finding)
- **Admitted to E\*** (two tests, one module, which the PII-1 landing brings to `main`; the ids were generated from the module's syntax tree at the landing's head, the `unittest.TestCase` class that encloses each `def test_`, not written by hand):
  - `packages/spine/tests/test_your_number_never_reaches_the_mind.py::YourNumberNeverReachesTheMind::test_a_number_TYPED_on_the_web_never_reaches_the_mind`
  - `packages/spine/tests/test_your_number_never_reaches_the_mind.py::YourNumberNeverReachesTheMind::test_a_number_TEXTED_never_reaches_the_mind`
- **§2's letter, in the words of the door that built none of it** (door 4782, its §7, carried as `evidence/doors/pii1-e164-2026-10-01/DOOR-4782.md`): "In my reading, W1 qualifies under the doctrine's §2 as written, and so do both of its tests." Its three grounds: "It drives public entries: the member's `POST /api/reports` and `POST /webhooks/sms/inbound`, then the worker's own `beat`."; "It ends in an artifact read back through its own reader: the sealed `understand.pipeline_degraded` event, read through `GET /api/console/cards/{card_id}/ledger` behind a sign-in."; "It is repeatable: a fixed `NOW`, no clock override, no skip." And: "Admitting it is the hand's act, by a dated append."
- **Ruling 159** (`exchange/RULINGS_2026-09-30.md`), the hand's reading: "An admission is a dated append in a records unit, made only when the test meets the doctrine's written definition; a door that built none of it checks each one and carries every could-not-verify beside the id; each appears in his digest and he strikes any." Door 4782's could-not-verify, carried beside the two ids: "CI on Linux with Python 3.12, and the full oracle." and "The texter-in-danger leg, the operator's queue text and the lexicon's rendering." (not re-driven by it). Bypass door 4783 ran the module green at the same tip: `[tip-W1] HEAD=954e5804 exit=0 wall=22.2s` · `Ran 2 tests in 21.134s` · `OK`. The landing door of the PII-1 landing checks this admission; the two ids appear in his digest, and he strikes any.
- **The count:** E\* = 200 (§8.9) + 2 = **202**.
- **No ledger row moves by this append.** No row of `exchange/CAPABILITY_LEDGER.md` names either test, and ruling 159's reading holds: "an admission is necessary for GREEN, never sufficient."
