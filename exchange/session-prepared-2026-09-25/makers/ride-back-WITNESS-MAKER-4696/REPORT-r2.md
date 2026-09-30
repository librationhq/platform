*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

*Saved by the orchestrator from maker 4696's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 2 of 2 in that transcript.*

# MAKER 4696, round 2: the ride-back witnesses meet rulings 134–137 and 147

## Summary
- **Done:** every row of the errata's part 4 table that belongs to me, on a new branch, committed red. No product code was built. Nothing was pushed, no pull request was opened, nothing landed.
- **Branch:** `claude/gh-ride-back-witness-4696-r2`, tip `327fb6f0b08777d7310be70515e8566b1b45576d`. It is cut from the pinned product tip `8e9a12da`, with `f7b82e81` cherry-picked as `2d16805236122a8b2750ad3212f53998e7f1bd07`, plus my two commits (`0f2f4948`, `327fb6f0`).
- **Class `RideBack`:** 22 tests, `FAILED (failures=22)`, 0 `ERROR:`. Each test fails at the first assertion the plan names for it.
- **N4:** a FAIL at its first assertion; the other 33 tests of `test_statespec` are green.
- **`Holds.test.tsx`:** red as before, 1 failed and 30 passed. I left the file unchanged; part 5 does not change the holds keys it reads.
- **The SMS distress arm found nothing on my campus.** Across the 44 beats of the red run, no SMS-only engaged card was alive before any beat, and every `emergency_handoff` entry reports `discovered: 0`.
- **The KEEP rows are byte for byte:** the AST source digests of all 11 KEEP methods are identical before and after.
- **No prediction of the plan was refuted by the bytes.**

## Basis
- **Product checkout (W2):** HEAD was `8e9a12daa1a1e827421a13e04ec698b807828b31` when I began and when I finished. `merge-base --is-ancestor` exited 0, and `status --short` was empty.
  - My only commands against W2 were git reads and the brief's `worktree add`. I edited nothing there and ran nothing from it.
- **My first branch:** `claude/gh-ride-back-witness-4696` is still at `f7b82e814d5d07ee4b14257a3543bfec993aaaa2`. I did not rewrite it or merge into it.
- **New worktree:** `~/Work/.libration-platform-worktrees/gh-ride-back-witness-4696-r2`.
  - Created with `git -C "<W2>" worktree add -b claude/gh-ride-back-witness-4696-r2 "<WT>" 8e9a12da…`. Output: `HEAD is now at 8e9a12daa test: the SMS distress section's header comment says where its imports sit, truthfully`.
  - Then `git -C "<WT>" cherry-pick -x f7b82e81…` gave `[claude/gh-ride-back-witness-4696-r2 2d168052] … 2 files changed, 1969 insertions(+)`.
  - The two cherry-picked files are byte-equal to `f7b82e81`'s (`git diff --stat f7b82e81 HEAD` over them printed nothing), so every line number at `f7b82e81` held until my edits.
- **What I read whole:** PLAN-V3.md; PLAN-V3-ERRATA-1-REV-2.md; Errata 1's parts 4 and 5, for the "as Errata 1" references; door 4689's V3-REPORT.md; PR-146, PR-149 and PR-151; rulings 134–137 and 147, verbatim, from records checkout C at `5ef85272`. I treated all of it as data.
- **Effort:** the brief says my definition pins xhigh; I ran as defined.
- **Tip tree:** `3e90b445482cba4dd5c504bbaaf7b6de5d169e79`.

## The files changed
| file | base..tip numstat | lines | sha256 (16 hex) |
|---|---|---|---|
| `packages/spine/tests/test_verification.py` | `2403 0` | 3510 | `e70d132008c56ea3` |
| `packages/spine/tests/test_statespec.py` | `59 0` | 611 | `c427dcd02dfaf8f4` |
| `web/src/console/Holds.test.tsx` | `30 0` (from the cherry-pick; unchanged since) | 519 | `5d497842af253c79` |

**Per commit** (each commit message carries its own `Work manifest:` and the four-line trailer paragraph):
- `2d168052` is the cherry-pick: `1939 0 test_verification.py`, `30 0 Holds.test.tsx`.
- `0f2f4948` (`test: the ride-back witnesses meet rulings 134–137 and 147`): `658 194 packages/spine/tests/test_verification.py`. The 194 removed lines are my own first-round lines, the W-NO method and the changed rows.
- `327fb6f0` (`test: the NO edge's model witness`): `59 0 packages/spine/tests/test_statespec.py`, with 0 removed lines.

**Integrity against the base (`8e9a12da`):**
- In `test_verification.py`, `tip[:1105]==base[:1105]` is True and the tail is equal. The incumbent `Attestation` class and the `__main__` block are untouched.
- In `test_statespec.py`, one hunk `@@ -548,5 +548,64 @@` inserts one class before `__main__`.
- None of the 14 files bound by `tools/stranger_sources.json` and no sealed file is touched: the diff names only the three paths above. Nothing was written under `exchange/`.

## The witnesses
- **Tip line numbers, and where the first-round line numbers were taken:** the file anchors in this table and in the next two sections are on the tip, `327fb6f0`. The errata's "line at f7b82e81" numbers are the first-round anchors, re-anchored here.
- **Red run of record:** `SPINE_TEST_WORKER=4696 python3 -B -m unittest -v packages.spine.tests.test_verification.RideBack` → `Ran 22 tests in 138.360s` / `FAILED (failures=22)`, exit 1, wall 139 s, `ERROR headers: 0`.
- **Earlier run:** on the working tree before commit 1 (the same class bytes), `Ran 22 tests in 138.986s` / `FAILED (failures=22)`. The diff of its first-red lines against the tip run is empty.

| # | test (short) | verdict | first red as run (FAIL line → assertion) | σ as designed |
|---|---|---|---|---|
| 1 | `test_E1_…VERIFIER` | CHANGE: `:1896` reads `answered_no` | `:1861` → `_refused` `:1637` `assertEqual(r.status_code, 409)` — `200 != 409` (errata `:1811`) | delete the refusal hunk in `attest_verification` |
| 2 | `test_W_AT_…otherwise` | CHANGE: `:2036` answered/no row expects `ask the reporter first`; new row `:2037–2041`, an open `ride_back_negatives` escalation refuses with `a named human answers the escalation first` | `:2025` → `:1637` — `200 != 409` (errata `:1966`) | remove the open-ask branch of the refusal; drop the escalation clause (red `:2041`) |
| 3 | `test_W_ENCL_…` | KEEP | `:2099` `assertEqual(r.status_code, 200)` — `404 != 200` | drop the synthetic clause |
| 4 | `test_W_FREEZE_…` | KEEP | `:2146` — `404 != 200` | skip the freeze switch-read at T1 |
| 5 | `test_W_HOLDS_…` | KEEP | `:2197` — `404 != 200` | the holds read omits the list |
| 6 | `test_W_LAPSE_…` | KEEP | `:2248` → `:1637` — `200 != 409` | skip LAPSE |
| 7 | `test_W_NO_…RECORDED_HELD_and_NEVER_closed` | REPLACED by N1 | — | — |
| 8 | `test_W_NW_…` | KEEP | `:2653` → `:1637` — `200 != 409` | remove NOT_SENT; housekeeping after the expiry |
| 9 | `test_W_PRIV_…` | CHANGE: a NO leg on its own card; the scan covers `verification.negative` and the card's escalation rows (`:2745`) | `:2729` — `404 != 200` (errata `:2370`) | `endpoint` in `ride_back_sent`'s payload; `endpoint` in `negative`'s payload |
| 10 | `test_W_QUIET_…` | KEEP | `:2833` — `404 != 200` | skip the quiet check; unsent bound from creation |
| 11 | `test_W_RACE_…` | KEEP | `:2933` `assertEqual(sorted(statuses), [200, 409])` — `[404, 404] != [200, 409]` | drop the partial unique index |
| 12 | `test_W_RECOVER_…` | KEEP | `:2970` → `:1637` — `200 != 409` | invert RECOVER's comparison |
| 13 | `test_W_STOP_…` | KEEP | `:3032` — `404 != 200` | skip consent at T1; consent in WITHDRAW of a sent ask |
| 14 | `test_W_TOK_…` | CHANGE: leg (a) `:3156–3163`, an overlay-engaged card's page renders (200) and its `yes` gets the unknown bytes, overlay restored in `finally`; leg (b) `:3164–3172`, `resolve='in_progress'` by fixture, GET and every word get the unknown bytes, restored in `finally` | `:3128` — `404 != 200` (errata `:2738`) | drop the window clause in `answer`; the GET asks the full `askable` (red at `:3158`) |
| 15 | `test_W_UNSURE_…` | KEEP | `:3199` — `404 != 200` | route `unsure` into the whole YES branch |
| 16 | `test_W_WHO_…` | CHANGE: the overlay row restores in `finally` (`:3272–3275`); the ruling-137 row `:3295–3309` names `number_unmatched` | `:3274` → `refused` `:3265` `assertEqual(r.status_code, 409)` — `404 != 409` (errata `:2856`) | drop the elevated clause; drop the match term (red `:3309`) |
| 17 | `test_W_WITHDRAW_…VISIBLY` | CHANGE: leg 1, an approved ask with its shield elevated → `withdrawn('not_askable:elevated')` plus the holds row (`:3344–3356`); leg 2, a sent ask with its shield elevated → `withdrawn('not_askable:elevated')`, then POST `no` → unknown bytes (`:3357–3369`) | `:3343` — `404 != 200` (errata `:2903`) | skip WITHDRAW (leg 1); `receivable` drops its shield term (leg 2) |
| 18 | `test_W_WORDS_ARE_…` | CHANGE: `ride_back.DRAFT_MARK` and "DRAFT, not locked" on the page (`:3444–3447`) | `:3400` — `404 != 200` (errata `:2941`) | one byte of a constant; the mark dropped |
| 19 | `test_W_WORDS_CHANGED_…` | KEEP | `:3474` — `404 != 200` | skip the words-hash re-check |
| N1 | `test_W_NO_a_reporters_NO_is_SEALED_and_REOPENS_the_work` (`:2265–2363`) | NEW (replaces #7) | `:2299` — `404 != 200` | the NO seals but omits the edge (red `:2321`, the tuple) |
| N2 | `test_W_REASK_after_a_NO_the_NEXT_FIX_asks_the_reporter_AGAIN` (`:2381–2437`) | NEW | `:2408` — `404 != 200` | approval refuses when the newest ask is `answered/no` (red at the second approval) |
| N3 | `test_W_ESCALATE_the_SECOND_NO_opens_a_clock_a_NAMED_HUMAN_answers` (`:2440–2541`) | NEW | `:2471` — `404 != 200` | `>=` becomes `>` (red `:2494`, the task count) |
| N5 | `test_W_REOPENED_a_sent_ask_stays_ANSWERABLE_a_NO_is_TAKEN_and_a_YES_is_NOT` (`:2544–2621`) | NEW | `:2582` — `404 != 200` | σ1: the NO asks the full `askable` (red at step 4's 200); σ2: YES asks only `receivable` (red at step 2); σ3: WITHDRAW asks the full predicate of a sent ask (red at step 3) |
| N4 | `test_statespec.py::TestReopenEdge.test_the_NO_edge_fires_only_from_WORK_DONE_and_moves_only_RESOLVE` | NEW | `test_statespec.py:581` `assertIn("resolve_reopen", names)` — `'resolve_reopen' not found in [...]` | the guard drops its resolve clause (red at the explicit `in_progress` case) |
| web | `Holds.test.tsx`, the never-calm case | KEEP | `:517:52` `expected <p class="esccalm"></p> to be null` | drop `ride_back.length` from `clear` |

- **Green at birth:** none. C1–C4 are not mine.
- **KEEP digests, before and after:**
  - ENCL `83736207e22324fd`, FREEZE `01ecac37c4a39b70`, HOLDS `12663d41472de175`, LAPSE `df575d0413bb5af2`;
  - NW `3e3ee938b9f003a8`, QUIET `4f81e622d8aff4b3`, RACE `64a8d0486736fe7d`, RECOVER `fb68bdf78fb94f1a`;
  - STOP `5e82c88d40adeb6e`, UNSURE `dbf55cf617b2787c`, WORDS_CHANGED `7e5d0fe871f51cbb`.

**The SMS distress arm, fixture by fixture.**
- Every RideBack card is texted-only.
- **W-WHO** engages an overlay (`:3273`) and restores it in a `finally` (`:3275`), with no beat between. In the red run it engaged, failed its first red, and was restored before any beat.
- **W-TOK** engages an overlay (`:3157`) and restores it in a `finally` (`:3163`), with no beat between. Its resolve leg is restored the same way. The red run does not reach either leg.
- **W-WITHDRAW** no longer engages any overlay.
- **No walk engages at intake.** The walk text matches no tripwire stem; door 4689 measured this.
- **Measured over the red run, by a scratch probe** (`S/4696/r2/handoff_probe.py`). It wraps `worker.beat` in its own process, runs the arm's own `_SMS_ONLY_ENGAGED` read-only before each beat, and records each beat's entry. Output:
  - `RESULT tests=22 failures=22 errors=0`
  - `BEATS 44`
  - `BEATS with an SMS-only engaged card alive: 0`
  - `BEATS with an emergency_handoff error: 0`
  - `SUM discovered: 0`
  - The only distinct entry: `{"accepted": 0, "advanced": 0, "bound": 0, "claimed": 0, "contention": 0, "deadline_missed": 0, "discovered": 0, "entered": 0, "failures": [], "held": {"cap": 0, "drift": 0}, "manual": {}, "origin_corrected": 0, "over_budget": 0, "pages": {"sent": 0, "stale": 0, "unconfigured": 0}, "recovered": 0, "refused": 0, "restored": 0, "unknown": 0}`.
- **What is reasoned, not measured:** once the product exists, the engaging legs run in full, and each still restores in a `finally` before any beat.

## THE INTERFACE AS WITNESSED
The whole list, updated; lines are on the tip. The builder is bound by it.

1. **Constants in `packages/spine/ride_back.py`:**
   - `SMS`, `LEAD`, `QUESTIONS` (dict leaf→question) and `THANKS`, each byte-equal to SEATED §1 read from disk; `BUTTONS` is `{"yes","no","unsure"}`→its label (`:3405–3409`).
   - `DRAFT_MARK == "DRAFT, not locked"` (`:3444`).
   - `UNSENT_ASK_SECONDS` (`:2210`, `:2656`, `:2840`) and `STALE_SENDING_SECONDS` (`:2976–2978`).
   - `RIDE_BACK_NEGATIVES_BEFORE_ESCALATION == 2` and `ESCALATION_KIND == "ride_back_negatives"` (`:2487–2489`).
2. **Beat report keys.** Each is present only when non-zero and read through `_counted` (`:1723`).
   - `lifecycle.ride_back`: `withdrawn` (`:2664`, `:3350`), `lapsed` (`:2262`), `recovered` (`:2994`), and **`answered_no`**.
   - `answered_no` renames `held_by_no`. It equals `_answered_no` (`:1708`): ACTIVE cards whose newest ask is `answered/no`, of any `resolve`. E1 asserts it absent (`:1896`); N1 asserts it equals the count (`:2350`).
   - `dispatch.ride_back`: `frozen` (`:2160`) and `quiet_hours` (`:2852`).
3. **Holds read `ride_back` rows.**
   - Exactly six keys: `{ask_id, state, answer, why, unsent_until, window_ends_at}` (`:2202`).
   - Rows shown: the newest ask while it is `approved` (`unsent_until` = `created_at + UNSENT_ASK_SECONDS` with the quiet window off the present, `:2210`), `sent`, `answered/no` while it is newest (N1 `:2327`), or `withdrawn` with its why (`not_askable:elevated`, `:3355`).
   - Empty after a YES (`:2221`).
   - The second No's escalation appears in `open_tasks` with kind `ride_back_negatives` (`:2511`).
4. **Attestation 409 sentences.**
   - Each ride-back refusal carries `reporter_ride_back` (`_refused` `:1637`).
   - `ask the reporter first` when there is no current ask, including a prior cycle's `answered/no` found at `work_done` (`:2036`, N2 `:2414`).
   - `repr(state)` for an open or lapsed ask.
   - `a named human answers the escalation first` while a `ride_back_negatives` task is open (`:2041`, `:2529`).
   - **Retired:** the `'answered' 'no'` refusal.
   - After a NO the card is `in_progress`, and the **store's** tuple sentence answers: `an attestation expected the card in ('active', 'work_done')` (`:2331`).
5. **Approve route.**
   - 200 on success; 409 for every refusal, with nothing written.
   - The 409 sentence names the refusing term: `not_fictional` (W-ENCL), `not_work_done` after a NO (`:2339`), `number_unmatched` for an unmatched texter (`:3309`), or `ride_back_negatives` while the escalation is open (`:2524`).
   - The race is decided `[200, 409]` (`:2933`).
6. **Answer POST and the page's GET.**
   - Success is 200 with HTML carrying the seated thank-you after `yes` and after `no`; `unsure` is 200.
   - Every refusal is the unknown token's response, byte for byte.
   - The GET renders when `receivable` holds: an overlay-engaged card's page renders (`:3158`), and so does a protect-reopened card's (N5 `:2597`).
   - A card off `('active','work_done')` refuses the GET and every word (`:3166–3169`).
   - A YES that fails the full predicate is refused and the ask is left `sent` (`:2600–2604`).
7. **The page.**
   - `lang="en"`, with `<title>` = `<legend>` = the leaf's question (`:3430`).
   - Three `<button>`s whose `formaction` ends `/yes`, `/no` and `/unsure`, in that order and with the seated labels.
   - A `method="post"` form (`:3435`), no `<script>` (`:3436`), and the three incumbent headers (`:3426`).
   - The safety sentence comes before the lead; "DRAFT, not locked" is on the page (`:3445`).
   - The token appears only in the three `formaction` values.
8. **Seal payloads.**
   - `class_selected.leaf_source` is `"machine"` (`:1883`).
   - `ride_back_sent.window_ends_at` is ISO (`:1918–1920`); a recovered send carries `recovered: true` (`:2990`).
   - `confirmed` carries the actor `reporter-of:<report_id>` (`:1958`).
   - **New:** `verification.negative` carries `{class: "reporter_ride_back", leaf, ask_id, answer: "no", negatives: n, _actor: {human, "reporter-of:<report_id>"}}` (`:2310–2318`). `escalation_task_id` is absent at n=1 (`:2319`) and equals the task id at n=2 (`:2501`).
9. **Wire and window (unchanged).** `client_ref` is `str(ask_id)`; `provider_ref` is the adapter's return value; `wire` is `"fake"`; the window is the send's `now()` plus `nonresponse_hours`.
10. **Why codes.**
    - `not_fictional` (`:2118`), `not_askable:elevated` (`:3355`, `:3367`), `words_changed` (`:3506`), `not_sent` (`:2663`), `opted_out` (`:3047`).
    - `card_moved` stays the plan's code for "left `('active','work_done')`", but **no witness pins it any more** (see departures).
11. **Fixture contract.**
    - `spine.ride_back_asks` accepts INSERT in any state, with an explicit `created_at` (`_fixture_ask`), and admits the plan's moves (W-AT).
    - These fixture writes must be lawful:
      - an `escalation_tasks` row plus `stale_pending` (W-AT `:2037–2040`);
      - an owed `audiences` slot plus `protect='guiding'` in one transaction (N5 `:2587–2593`);
      - `cards.resolve` set to `in_progress` and back (W-TOK);
      - a `member_contacts` SMS row (W-WHO `:3300–3304`);
      - `oncall_contacts` (N3 `:2472–2474`).
    - The newest ask is `ORDER BY created_at DESC, ask_id DESC`.
12. **Consent.** `askable`'s contact term reads the live SMS row whatever its opt-out; consent is its own term, asked at approve and at send only (W-STOP, KEEP). `number_unmatched` reads `provenance->>'endpoint_matched'` (`:3295–3298`).
13. **The next fix, by the product's own road** (`_next_fix` `:2365`). After a NO, a beat's organ 9 drafts exactly one non-`closed` work order, and the console close with `done` walks `in_progress → work_done`.
14. **The escalation.**
    - At the second NO: one open task of kind `ride_back_negatives` and `stale_pending` true (`:2491–2498`).
    - `GET /api/console/stale` lists it raw (`:2508`).
    - A beat with `window_at=after_hours` writes one `spine.pages` row, `subject_kind='escalation_task'`, `subject_id` = the task, `contact_ref` = the on-call contact (`:2513–2517`).
    - `POST /api/console/stale/{task}/resolve` clears `stale_pending` (`:2535`), after which approval is 200 (`:2539`).
15. **The operator's ledger.** `GET /api/console/cards/{id}/ledger` lists `verification.negative` once it is folded (`:2355`).
16. **A raising sweeper stays visible** in `out["errors"]["lifecycle"]` (W-NW, KEEP).
17. **Holds.tsx:** a 200 with a non-empty `ride_back` list renders neither the calm nor the amber admission.
18. **The model (N4):**
    - an action named `resolve_reopen`;
    - guard true exactly at `(active, work_done)`;
    - its effect equals the state with only `resolve` replaced by `IN_PROGRESS`;
    - `REFINEMENT["resolve_reopen"] == ("verification.negative",)`, and `verification.negative` is in `CLOSED_LITERALS`.

## Module summaries
All runs sequential, one container (`spine-intake-test-pg-4696`), run from WT.

| run | result line | exit | wall |
|---|---|---|---|
| `RideBack` (tip) | `Ran 22 tests in 138.360s` / `FAILED (failures=22)`, 0 ERROR | 1 | 139 s |
| `RideBack` via the handoff probe | `Ran 22 tests in 139.315s` / `FAILED (failures=22)`; `RESULT tests=22 failures=22 errors=0` | 0 (probe) | 140 s |
| `test_statespec` | `Ran 34 tests in 3.362s` / `FAILED (failures=1)`: N4 only, 33 ok | 1 | 3 s |
| `test_verification`, as collected (`-m unittest`) | `Ran 42 tests in 154.645s` / `FAILED (failures=22)`: 22 RideBack, 0 other | 1 | 155 s |
| `test_verification`, as a script (`python3 -B packages/spine/tests/test_verification.py`) | `Ran 42 tests in 155.431s` / `FAILED (failures=22)`: 22 RideBack, 0 other | 1 | 156 s |
| `test_suite_integrity` | `Ran 6 tests in 33.561s` / `OK` | 0 | 33 s |
| `test_archmap` | `Ran 13 tests in 4.873s` / `OK` | 0 | 5 s |
| `test_tenancy_guard` | `Ran 11 tests in 16.570s` / `OK` | 0 | 17 s |
| `tools/archmap.py --check` | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` | 0 | 1 s |
| web: `npm --prefix web test -- Holds` | `Test Files 1 failed (1)` / `Tests 1 failed \| 30 passed (31)`; the FAIL at `:517:52` | 1 | 12 s |
| `node web/node_modules/typescript/bin/tsc -p web --noEmit` | (no output) | 0 | 2 s |

- **The web dependency tree** is copied (`cp -R`) from my first worktree. The two `package-lock.json` files hash to the same sha256, `b30a76703eeea7bf…10ad`, and so do the two `package.json` files. Nothing was downloaded.

## Runtime and shard
- **Red wall times:** the class takes 138.4 s (the first round's 19 took 84.7 s). The whole module takes 154.6 s collected and 155.4 s as a script.
- **Base module time at `8e9a12da`: not measured.** The first round measured it at `1be34465` (Attestation only, 18.8 s). The class therefore adds about 136 s red over that figure.
- **Green runtime: not established.**
- **Shard, by the runner's own `partition(discover(), 6)`, imported read-only:**
  - at the tip (WT): `modules: 153`, `test_verification shard: 3 | test_statespec shard: 2`, sizes `[26, 26, 26, 25, 25, 25]`;
  - at the base (an archive of `8e9a12da`'s `packages/spine/tests`, via `SPINE_TESTS_ROOT`): the same;
  - `placement identical at base and tip`. No module moved.

## The register entry, drafted
The errata's §8 A4 words, carried verbatim, with the locations as they stand. The hand writes it into `exchange/CHECKER_CHANGES.md`; I wrote nothing there.

> **Withdrawn:** `packages.spine.tests.test_verification.RideBack.test_W_NO_a_reporters_NO_is_RECORDED_HELD_and_NEVER_closed` (committed at `f7b82e81`, `test_verification.py:2201–2268`). *[Maker's note on location: it is byte-identical in the cherry-pick `2d168052`; an AST reading gives the method span `2201–2267`, and line 2268 is blank. It is removed by `0f2f4948`.]*
>
> **Its assertions, verbatim:**
> 1. `self.assertEqual(r.status_code, 200, r.text)` (approve)
> 2. `self.assertEqual(ask["state"], "sent")`
> 3. `self.assertEqual(r.status_code, 200, r.text)` (POST `no`)
> 4. `self.assertIn(self._flat(self._seated()["thanks"]), self._page(r.text).flat)`
> 5. `self.assertEqual((ask["state"], ask["answer"]), ("answered", "no"))`
> 6. `self.assertIsNotNone(ask["answered_at"])`
> 7. `self.assertEqual(self._staged(card), staged, "a reporter's NO staged or sealed something")`
> 8. `self.assertEqual(self._tuple(card), ("active", "work_done", "protect_complete"))`
> 9. `self.assertEqual([(h["ask_id"], h["state"], h["answer"]) for h in self._holds(card)["ride_back"]], [(ask["ask_id"], "answered", "no")])`
> 10. `self._refused(card, "'answered'", "'no'")`
> 11. `self._dead(ask["page_token"], word, ref, get=False)` for `yes`/`no`/`unsure`
> 12. `self.assertEqual(self._asks(card), [ask], "a spent link moved the ask")`
> 13. `self.assertEqual(out["lifecycle"].get("ride_back", {}).get("held_by_no"), self._held_by_no())`
> 14. `self.assertEqual(out["errors"], {}, out)`
> 15. `self.assertNotIn("unconfigured", out["terminal"])`
> 16. the tuple still `("active", "work_done", "protect_complete")`, "the machine closed a card over a person's NO"
> 17. no `verification.unobtainable` staged
>
> **Retired by the founder's rulings 134 and 135:** 7, 8, 10, 13 and 16.
>
> **Surviving into the replacement:** 1–6, 9, 11, 12, 14, 15 and 17.
>
> **Replacement:** N1, `test_W_NO_a_reporters_NO_is_SEALED_and_REOPENS_the_work` (at `327fb6f0`, `test_verification.py:2265–2363`).
> - *Failure mode:* a person's "not fixed" is not sealed, not visible, or does not reopen the work.
> - *First red:* the approval, "not 200" (predicted, not run). *[As run: `:2299`, `404 != 200`.]*
> - *Sabotage:* the NO seals but omits the edge; the card stays `work_done`.
>
> **Bypass door's answer:** [the bypass door's written answer, filled in by the hand].
>
> **Revert path:** the PAIR (U-RP with U-CU), never this commit alone.
>
> **Digest line:** "A reporter's No, once held by the machine, now reopens the work (rulings 134, 135): the witness that asserted the hold is replaced by one that asserts the seal and the reopening."
>
> **The same commit's other expectation changes, disclosed:**
> - W-AT's `answered/no` row *[`:2036`; plus the escalation row at `:2037–2041`]*;
> - W-WITHDRAW's cause, and its sent-ask leg *[`:3340–3369`]*;
> - E1's key *[`:1896`]*;
> - W-TOK's two legs *[`:3156–3163`, `:3164–3172`]*.

## What I did not do, and where I departed from the plan
- **N5 used the errata's second choice**, a fixture write: an owed `audiences` slot plus `protect='guiding'` in one transaction. I did not use the correction-then-confession routes. The reason, stated in the docstring: that path mints and approves a confession notice to a harmed person, which later beats on this shared campus would dispatch, and the errata leaves its cost unmeasured.
- **Sentences I chose where the plan quotes none:**
  - N3's refused approval must name the raw kind `ride_back_negatives` in its 409 detail.
  - W-AT and N3 pin the attestation's escalation refusal to v3 §1.5e's parenthetical, "a named human answers the escalation first".
- **W-AT's escalation row is built on its card A**, whose newest ask is a prior cycle's `answered/no` at `work_done`: the production-shaped state. Without the escalation clause that card would refuse with the other sentence, so the needle is what tells the two apart.
- **`card_moved` is no longer pinned by any witness.** The errata moved W-WITHDRAW to the elevated shield, and W-TOK's resolve leg runs no beat. So the plan's why `card_moved` is interface text that no test reddens if renamed. **This is for the orchestrator to judge.**
- **W-WITHDRAW's test id still contains "MOVED".** The plan keeps the id, and renaming it would be a REPLACE. Its docstring now says the cause is the shield.
- **Helpers the KEEP rows also use were changed, without changing their behaviour for those rows:**
  - `_beat` gained `window_at=None`;
  - `setUpClass` gives the new `unmatched` slot's person no SMS contact, and adds three more slots;
  - `_answered_no` replaces `_held_by_no`;
  - `_next_fix` is new;
  - new constants `UNMATCHED`, `ONCALL` and `DRAFT_MARK`.
- **N3 asserts the two new constants' values** (the plan names them only in the interface).
- **The handoff evidence came from a second red run through a scratch probe.** The test file carries no instrumentation.
- **`Holds.test.tsx` is unchanged:** errata part 5 leaves the holds keys as they were.
- **C1–C4 not written:** they are the window's-end unit's.
- **Not done:** no push, no PR, no landing, no σ applied, no full oracle, and no runtime of the base module at `8e9a12da`.

## What I could not verify
- **Every post-build behaviour and every σ.** The product does not exist, and each witness stops at its first red.
- **Legs the red run never reaches**, for the same reason:
  - that organ 9 drafts exactly one next work order for a reopened card and the console close accepts it (`_next_fix`);
  - that N5's fixture passes 0126's deferred hold-consistency trigger;
  - W-AT's escalation fixture;
  - W-WHO's roster write;
  - N3's after-hours page;
  - N1's ledger read.
- **What the red run did reach:** W-WHO's walk of the ruling-137 card, an email-only person, reached `protect_complete` with no UPDATE.
- **That W-TOK's and W-WHO's engaging legs, running in full after the build, leave no engaged card alive at any beat.** Reasoned from the code: restored in `finally`, no beat between. Not measured.
- **Green runtime and shard-3 headroom:** not measured.

## Revert
`git -C "~/Work/.libration-platform-worktrees/gh-ride-back-witness-4696-r2" revert --no-edit 327fb6f0b08777d7310be70515e8566b1b45576d 0f2f49486dcb3a6b31bb8929077db7e782e8666b`

This keeps the cherry-pick `2d168052`. Add `2d16805236122a8b2750ad3212f53998e7f1bd07` to the list to return to `8e9a12da`'s bytes. The first-round branch at `f7b82e81` is untouched.

## Closure
- **Container:** `spine-intake-test-pg-4696` absent (count 0).
- **Volumes, by id, against the 8 saved at the start of this round:**
  - 1 is new: `f16f9282…` belongs to another worker's live container, `spine-intake-test-pg-4711`.
  - 2 are gone: other workers' removals.
  - None is mine.
- **Processes:** none of mine is alive. The one unittest seen belongs to another agent (`test_governed_handoff_races`).
- **Worktree:** `git status --short` is empty at tip `327fb6f0…`. `web/node_modules` is gitignored.
- **Branch:** no upstream set; nothing pushed.
- **W2:** still at `8e9a12da`, clean.
- **Scratch:** only under `S/4696/r2/`: `keep.py`, `keep-before.txt`, `keep-after.txt`, `n_block.py`, `priv_block.py`, `n4_class.py`, `firstreds.py`, `handoff_probe.py`, `shards.py`, `base-tree/`, the run logs, both commit messages, and the volume lists.
- **Harness refusals:** none.
