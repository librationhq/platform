*Landed copy: 2 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay in this copy; nothing else differs from the report the agent wrote.*

*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` in this copy (records door 4537, B4: the account name in such a path is person-data by shape); nothing else differs from the report the agent wrote.*

*Saved by the orchestrator, verbatim from the maker's hand-back message: the harness refused the maker's own report file, and the maker did not route around that. The scratch files beside this file are the maker's own; `final/` is the interrupted run the maker declared void, `final2/` is its verdict run.*

# MAKER 4677 — Cut C, unit C-P: the governed handoff performer (PR-117, PR-119)

Maker 4677, Claude Opus 5.5, run at its defined effort (the definition pins xhigh; the founder asked for high). Written 2026-09-29.

**The report file was refused.** The harness refused the write of `…/scratchpad/4677/REPORT.md` ("Subagents should return findings as text"). As the brief directs, this text is the whole report. I did not route around the refusal.

**The session was interrupted, and the verification was redone.** My first full verification run (`scratchpad/4677/final/`) was killed mid-module at about 19:50 IST when the session's process ended. That run is **void**: its `summary.txt` is empty and nothing from it is used here. After the coordinator's resume message I:
- re-verified the tip and a clean tree;
- removed the container that run left Up (`f96213fd9d29`, volume `f46dc437b91ec6093977c62008d4024601246738ff1e700085883b4d0a23f097`, removed with `-v`);
- re-ran everything into a fresh `final2/`.

No code changed after the interruption. No new commits.

## 0. Basis
- **Pin, checked first:** `git -C "<W2>" rev-parse HEAD` → `9887e5b5f7db25fbf9efd8c1d5be397813971d72`. Re-checked at resume and at closure: still `9887e5b5…`, so W2 did not move.
- **WT:** `~/Work/.libration-platform-worktrees/gh-cut-c-performer-4677`, branch `claude/gh-cut-c-performer-4677`, made with the brief's exact `worktree add` line. The output was `HEAD is now at 9887e5b5 test: C-W16a expects …`.
- **Read before any command:** the brief; plan v2 (whole); door 4659's REPORT-v2 (whole); contract 4650 whole with both appendices; TRANSITION-CORRECTION (whole); GUARD-DESIGN (whole); 0127 at WT (whole); `handoff.py`, `handoff_fake.py`, `paging.py` (whole); the relevant parts of `worker.py`; every C-W class; the living-loop list; TESTING_DOCTRINE (whole); THE_HANDOFF §3.14–§3.20, §8 and §8.8.
- **U2 is on the base.** In 0127 at WT, `eh_invalid_reason`'s `IF a.artifact_id IS NULL` branch carries the E-2 comment. It computes the source first (NULL for `awaiting_fold`), then the head artifact. So Decision A6's single arm is built, and plan v2's "no head at all" arm is not.
- **Environment:** Docker 29.8.1; python3 3.14.3; psycopg 3.3.4. Worker 4677, container `spine-intake-test-pg-4677`, port 5501+4677 = 10178.
- **Pre-state:** my container filter printed nothing. `docker volume ls -q` listed 6 volumes, saved to `volumes_before.txt`.

## 1. RED baseline on the untouched worktree (default discovery)

**`test_governed_handoff`:** `Ran 91 tests in 444.039s` / `FAILED (failures=15)`, `real 444.69`, exit 1. Every failure is an AssertionError at the witness's own named first assertion:
- Walking `test_cut_b_ready_folded_authority_requires_first_fake_receipt` → `AssertionError: 0 != 1 : Ready governed work needs its first durable fake receipt`
- C-W24 → `[] != [('observed', 'refused')]`
- C-W2 → `0 != 1` (accepted calls)
- C-W3 → `[] != [('<card>',)]`
- C-W4 → `None != 'waiting_proof'`
- C-W13 → six subtests, each `None != 'HandoffRefused: This act requires …'`
- C-W28 → `{'armed': 0, …} != {'unconfigured': 'adapter (the SMS seam — no provider exists at T0)'}`
- C-W30 → `0 != 1`
- C-W15 → `0 != 1` (pages)
- C-W29 → `[] != [None]`

**`test_governed_handoff_races`:** `Ran 32 tests in 101.077s` / `FAILED (failures=20)`, `real 101.70`, exit 1. All 20 C-W methods failed at their named first assertions:
- C-W16a → `[] != [('reconcile', 1)]`
- C-W16b and C-W27 → `[] != [('claimed', 1)]`
- C-W16c → `0 != 1`
- C-W21a → `0 != 10`
- C-W21b and C-W21c → `0 != 9`
- C-W10 and C-W11 → `0 != 1`
- C-W17 → `None != 1`
- C-W23a → `0 != 1`
- C-W23b → `[] != ['reconcile']`
- C-W14, C-W18, C-W8 and C-W9 → `0 != 1`
- C-W6 and C-W7 → `[] != [('claimed', 1)]`
- C-W19 → `[] != ['reconcile']`
- C-W20 → `None is not True`

The 11 `GovernedFakeReceiptTest` tests and C-W23c were green. Nothing else failed. There were no import errors, so the run was not contaminated by my first edit, which landed after it finished.

## 2. What was built, per component
Six paths only. `git -C "<WT>" diff --numstat 9887e5b5f7db25fbf9efd8c1d5be397813971d72 HEAD`:
```
15	12	ARCHITECTURE_MAP.md
1	1	design/console/DESIGN.md
91	0	packages/spine/paging.py
1	1	packages/spine/tests/test_living_loop.py
592	2	packages/spine/triage/handoff.py
19	2	packages/spine/worker.py
```
Every other path is byte-identical to the pin, including every migration, `handoff_fake.py`, `release.py`, `console_api.py`, `statespec/model.py`, `store/fold.py`, both governed test modules, `test_migrations.py`, `test_tenant_coherence.py`, `EXPORT_FORMAT.md`, `apply_harness.py` and the sealed set.

| file | lines | sha256 (16 hex) |
|---|---|---|
| packages/spine/triage/handoff.py | 1362 | 947833b6b2cfe231 |
| packages/spine/paging.py | 428 | fc7ebbec6d8155f6 |
| packages/spine/worker.py | 2400 | 7b2901a7969466d2 |
| ARCHITECTURE_MAP.md | 1590 | 46d8cef685621a9a |
| design/console/DESIGN.md | 1111 | f1bf114216464b07 |
| packages/spine/tests/test_living_loop.py | 2945 | 2ad86c75ef65a5f5 |

**`triage/handoff.py`.** Only additions, plus the module docstring's "no discover/sweep" sentence struck through with a dated RETIRED note. The additions are `import logging`, `import time`, `from packages.spine.paging import page_emergency_handoffs`, `log`, and a Cut C block from line 780 onward:
- **Entry (plan §2):** `sweep` (:1315) refuses psycopg `isolation_level` other than None or READ COMMITTED (:1336). It then reuses `_connection`, so no SQL is sent before a refusal.
- **Passes (§3.1):** each nominates by a plain SELECT outside any transaction, through `_nominate` (:1308), after `assert_session_tenant`.
  - Pass 1: `_UNDISCOVERED` (:829).
  - Pass 2a: `_MOVABLE` (:835), made of `_BINDABLE` (:801) OR `_INVALID` (:814).
  - Pass 2b: `_OWED` (:839), made of `_LATE` (:819) and S1's `_EARLIER`.
  - Pass 3: three arms, `_EXPIRED` (:847), `_RECONCILE` (:855) and `_RESTORABLE` (:865).
  - Pass 4: `_DUE` (:878).
  - Pass 5: `page_emergency_handoffs`.
- **Every move** is its own top-level transaction: `_pre` (PRE(t), :892) and `_rows` (ROWS(ep), :899), then a re-read under those locks.
- **A** is `_discover` (:943), an INSERT … ON CONFLICT DO NOTHING.
- **A′** is `_state` (:955), which binds or manualizes, with the reason read by `spine.eh_invalid_reason(h)` under the locks. `_record` (:1003) handles S1 and the deadline. `_clock` (:990) handles PR-123. The ladder's advance, `ladder_exhausted` and U0 `adapter_missing` sit in `_intent`.
- **B** is `_intent` (:1110): attempt INSERT, claim, permit and a body-done marker. U8 is at :1168–1179.
- **C.1 and C.2** are `_enter` (:1183): `load_authority`, then the fence. The fence re-reads, checks capability, looks up the same id, calls `eh_validate_entry`, makes the one `accept`, and records the accept result. Decision A5 and U1 are at :1245–1269.
- **D** is `_recover` (:1025): lookup first, settle target from the guard's reason (:1057–1060), and the S5a close (:1063). **S2** is `_restore` (:1069).
- **Isolation** is `_isolated` (:1282): contention, holds, drift, clock and failures. `_dispatch` (:1272) runs the advance and the next contact's start in one beat.

**`paging.py`.** It adds `page_emergency_handoffs` (:340):
- the owed predicate as Decision A7 writes it (:368–373);
- `_page` reused byte-identical with `extra={}`;
- `unconfigured_contact` written only from `not_due`;
- the stale arm, window-blind, restricted to `emergency_handoff` pages.

`sweep_pages` and `_page` are unchanged.

**`worker.py`.** It imports `sweep` and `GovernedHandoffFake`. `handoff_fake` and `sms_adapter` are set at :1655–1656. One bare `organ("emergency_handoff", lambda: sweep(…))` sits at :1695, immediately before `understanding`, with no seam. The dispatch organ receives `sms_adapter` in both places (:1712, :1714). Nothing else moves.

**`DESIGN.md` §11 row A35 only.**
- 31 → 30.
- TWO → THREE, naming `redirect.handoff_progress` beside `event:quarantine.readmitted` and `event:understand.card_landed`, with what makes it reach a surface: "staged CARD-SCOPED by 0127's own triggers from the worker's `emergency_handoff` organ — its discovery of an episode and every move it captures — and sealed by the chain organ — `Ledger.tsx` renders each…".
- 81 → 80.
- The "no organ code creates an episode yet" clause is struck, and "the newest, 0127's three" becomes "two".
- The heading now names 0120's three page words (`page.sent`, `page.acknowledged`, `page.stale_escalated`) and 0122's two assignment words (`assign.reassigned`, `assign.acknowledged_on_behalf`), counted from the migrations' `event_literals` INSERTs.
- I checked by script that the backticked `event:`… token list is identical in order and that the EVENT LITERALS…CHANNELS span is byte-identical: `True True`, 91 distinct tokens.

**`test_living_loop.py`.** One line, `["emergency_handoff", "understanding", …` (numstat 1/1). This is the only test byte I touched.

**Witnesses turned from the RED lines in §1 to `ok`:**
- in `test_governed_handoff`: C-W2, C-W3, C-W4, C-W24, C-W13 (all six subtests), C-W28, C-W30, C-W15, C-W29 and the Walking test;
- in `test_governed_handoff_races`: C-W6, C-W7, C-W8, C-W9, C-W14, C-W18, C-W10, C-W11, C-W17, C-W16a, C-W16b, C-W16c, C-W27, C-W19, C-W20, C-W21a, C-W21b, C-W21c, C-W23a and C-W23b.

C-W23c was green before and after.

**The Walking test's GREEN line** (final2 log, lines 88–89; the test's own capture print interleaves):
```
test_cut_b_ready_folded_authority_requires_first_fake_receipt (packages.spine.tests.test_governed_handoff.GovernedHandoffCutBWalking.test_cut_b_ready_folded_authority_requires_first_fake_receipt) ... CUT_B_BEFORE_TARGET_ASSERTION {… "receipt_count": 1, "accepted_calls": 1}
ok
```
Its organ value was `{'discovered': 1, 'claimed': 1, 'entered': 1, 'accepted': 1, 'held': {'drift': 0, 'cap': 0}, 'contention': 0, 'failures': [], 'pages': {'sent': 0, 'unconfigured': 0, 'stale': 0}, …}`, with `errors {}` and `dispatch {'unconfigured': 'adapter (the SMS seam — no provider exists at T0)'}`.

## 3. Method step 4 at the tip `419912b4` (fresh `final2/`, sequential, one container)
Each line is the runner's summary: module, exit code, wall time, then the `Ran` and `OK` lines verbatim.
```
test_governed_handoff rc=0 wall=611s | Ran 91 tests in 610.491s | OK
test_governed_handoff_races rc=0 wall=259s | Ran 32 tests in 257.781s | OK
test_living_loop rc=0 wall=36s | Ran 20 tests in 35.998s | OK
test_journey_1_member_reports rc=0 wall=22s | Ran 1 test in 20.426s | OK
test_archmap rc=0 wall=5s | Ran 13 tests in 5.008s | OK
test_confession rc=0 wall=24s | Ran 53 tests in 23.667s | OK
test_journey_2_operator_accepts rc=0 wall=22s | Ran 1 test in 21.060s | OK
test_journey_3_recipient_guided rc=0 wall=29s | Ran 1 test in 28.510s | OK
test_journey_4_maintainer_recovers rc=0 wall=28s | Ran 1 test in 26.758s | OK
test_journey_5_verifier_establishes rc=0 wall=20s | Ran 1 test in 19.857s | OK
test_paging rc=0 wall=17s | Ran 12 tests in 16.504s | OK
test_process_export rc=0 wall=19s | Ran 1 test in 18.688s | OK
test_terminal_organ rc=0 wall=25s | Ran 28 tests in 24.483s | OK
test_triage_exits rc=0 wall=17s | Ran 36 tests in 16.855s | OK
test_walked_reach rc=0 wall=21s | Ran 7 tests in 19.772s | OK
test_worker_seams rc=0 wall=108s | Ran 19 tests in 107.453s | OK
test_migrations rc=0 wall=0s | Ran 10 tests in 0.413s | OK
test_tenancy_guard rc=0 wall=19s | Ran 11 tests in 18.616s | OK
test_suite_integrity rc=0 wall=37s | Ran 6 tests in 37.269s | OK
test_access_matrix rc=0 wall=19s | Ran 6 tests in 18.316s | OK
test_assignment_words rc=0 wall=18s | Ran 5 tests in 17.827s | OK
test_console_lexicon rc=0 wall=1s | Ran 17 tests in 0.391s | OK
test_console_design rc=0 wall=0s | Ran 20 tests in 0.142s | OK
test_human_act_actor rc=0 wall=18s | Ran 10 tests in 17.141s | OK
test_notice_templates rc=0 wall=107s | Ran 47 tests in 107.012s | OK
```
- **Coverage of the beat callers:** `git -C "<WT>" grep -l -E '(^|[^a-z_])beat\(|run_forever\(' -- 'packages/spine/tests/*.py'` lists 16 modules. All 16 are above: the two governed modules, archmap, confession, journeys 1–5, living_loop, paging, process_export, terminal_organ, triage_exits, walked_reach and worker_seams.
- **Map:** `python3 -B tools/archmap.py --check` → `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0.
- **Tenancy tooth on my SQL:** `_unscoped_statements` found no hits in `handoff.py`, `paging.py` or `worker.py`.
- **Dev runs before the commits** (not the verdict): `Ran 4 tests in 33.752s OK` (Walking plus OrganBoundaries); `Ran 6 tests in 277.381s` all ok (DiscoveryAndLadder plus PagingAndStarvation); races `Ran 32 tests in 233.074s OK`.

**Journey 1, unchanged: SR-2's path was not taken; PR-121 (i)'s second path was.** I observed it by running journey 1 unchanged under a scratch wrapper (`scratchpad/4677/j1_observe.py`) that prints the organ's value and the staged `handoff_progress` operations after each of the 7 beats: `Ran 1 test in 20.944s` / `OK`.
- At BEAT 4 the fire card was discovered `waiting_proof` (`('discovered', None, 'waiting_proof', None)`), because its stage awaited the fold.
- The later route confirmation took the mirror's episode branch straight from `waiting_proof`: `('human_confirmed', 'waiting_proof', 'human_confirmed', None)`.
- It was never manualized, and `page_status` stayed `not_due`, because it was never owed.

## 4. Map diff (the `chore` commit)
- The public-symbol count went from 474 to 476, with two new lines (`def page_emergency_handoffs`, `def sweep`).
- The organ table went from **10 → 11 organs**: row 1 is now `emergency_handoff` / `sweep` / — / —.
- Every other organ is renumbered one down. The dispatch organ's seam column now reads `sms_adapter`.

The command I ran was `python3 -B tools/archmap.py > ARCHITECTURE_MAP.md.new && mv …`. That is equivalent in output to the brief's redirect, which it avoids because the redirect truncates the file first.

## 5. σ results
Each σ was applied in place with a scratch applier (`scratchpad/4677/sigma.py`). Each diff was saved as `sigma_*.diff`. After each, the file was restored with `git checkout -- packages/spine/triage/handoff.py`; `git status --porcelain` counted 0 lines and HEAD was still `419912b4…`; then the witness was re-run green.

1. **A9 / C-W29.** The σ deletes the one line `" AND h.phase IN ('queued','awaiting_human')"` from `_DUE` (handoff.py:880).
   - RED: `AssertionError: Lists differ: [] != ['ab35ee1d-b1da-436d-8e88-6ffed9dba243']`, `Ran 1 test in 80.446s`, `FAILED (failures=1)`.
   - Restored, then GREEN: `Ran 1 test in 82.436s` / `OK`.
2. **C-W13 (iv).** The σ deletes the two-line `isolation_level` check (handoff.py:1336–1337).
   - RED: the subtests `psycopg_repeatable_read` and `psycopg_serializable` each fail with `AssertionError: None != 'HandoffRefused: This act requires READ COMMITTED.'`. `Ran 1 test in 19.639s`, `FAILED (failures=2)`.
   - Under this σ the guard still refused the discovery (`failures: [{'card_id': …, 'error': 'CheckViolation'}]`), but the organ no longer refuses the connection.
   - Restored, then GREEN: `Ran 1 test in 18.143s` / `OK`.
3. **C-W10.** The σ replaces `" ON CONFLICT (tenant_id,card_id) DO NOTHING RETURNING episode_id"` with `" RETURNING episode_id"`.
   - RED: `AssertionError: Lists differ: [[], [{'card_id': 'df1147fb-1e9d-431a-af2b-609a[35 chars]n'}]] != [[], []]`, with the loser's failure `'error': 'UniqueViolation'`. `Ran 1 test in 16.960s`, `FAILED (failures=1)`.
   - Restored, then GREEN: `Ran 1 test in 16.631s` / `OK`.

I did not run E\* on these σs, so the doctrine's "refused by an end-to-end test?" column is not measured here. The plan says the maker or the bypass door measures it; I did not.

## 6. Runtime budget (local wall time; not the CI oracle)
- **test_governed_handoff:** 444.69 s real at the base, 611 s wall at the tip, a local increase of 167 s.
- **test_governed_handoff_races:** 101.70 s at the base, 259 s at the tip (233.64 s in an earlier dev run).
- **Shards:** `statespec_shards.partition(discover(), 6)` at the tip puts `test_governed_handoff` in **shard 6** (25 modules) and `test_governed_handoff_races` in **shard 1** (26 modules). My change adds no module, so the partition is the base's.
- **Estimate against the cap:** shard 6 took 745 s on ce911f40 (the brief's figure, not re-measured by me). The C-W classes were added after ce911f40, so the governed module's added cost there is somewhere between my local +167 s and its whole local 611 s. That puts shard 6 at roughly 912–1356 s, under the ~1500 s line.
- **Not established:** shard 1's current time is unknown to me, and local timings are not CI timings. The explicit acceptances (C-W15c, C-W22, B's 30-minute page) are outside default discovery. I moved nothing.

## 7. Decisions as built
- **A3:** handoff.py:847 `_EXPIRED`, :855 `_RECONCILE` (store match :861), :865 `_RESTORABLE` (store match, or no attempt, :874). They run as three sequential SELECTs, each `LIMIT batch_limit` (:1352–1358), with "fresh first" inside each ORDER BY. A restoration refused by drift or by a refused proof reaches `_drift` through :1302 and counts `held.drift`; it is not retried in the beat.
- **A4:** handoff.py:1293 re-raises `not_fictional` and a closed connection to the organ. Other per-episode HandoffRefused and psycopg.Error go to `failures` at :1305. Contention codes go to `contention`.
- **A5:** handoff.py:1251–1269. With a live connection and an uncertain fence COMMIT, one new transaction writes `uncertainty_cause='outcome_commit_ack_uncertain'` (:1262); `eh_attempt_immutable` → log a record id only (:1264). A closed connection writes nothing and re-raises. An exception escaping `fake.accept` (:1230) becomes `callback_error` in a new transaction (:1245–1249). There is never a second accept.
- **A6:** handoff.py:814–817 `_INVALID`, with both `IS NOT NULL` and `<>'human_confirmed'` literally. `manual_reason` is read by `SELECT spine.eh_invalid_reason(h)` under ROWS(ep) in `_state` (:955–975), never composed in Python.
- **A7:** paging.py:368–373, `page_id IS NULL AND phase<>'human_confirmed' AND (phase='manual_required' OR first_due_at<clock_timestamp())`.
- **A9:** handoff.py:977–987. `_drift`'s docstring states that a valid cap change does not refuse B and refuses `eh_entry_claim` at the fence. Classification is at :1302. C-W29's σ is confirmed in §5.
- **PR-121:**
  - (i) Journey 1's path is reported in §3.
  - (ii) The fake's status passes through unchanged (:1240), and the performer never writes `backend_conflict`.
  - (iii) The approximate `held.drift` label for E-12 is stated in `_drift` (:983).
- **PR-123:**
  - `_clock` (:990) manualizes `clock_uncertain` first, in its own transaction.
  - D and S2 read `clock_timestamp()<h.last_observed_at` under the locks and return `regressed` before any lookup or append (:1042, :1089).
  - Any refusal named `eh_clock_uncertain` goes to `_clock` (:1300).
  - This has no witness (R16 needs a clock override).
- **PR-124:**
  - Every nomination is a plain SELECT outside a transaction (`_nominate`, :1308). C-W11's loser therefore pauses at B's BEGIN and holds no lock, and C-W11 is green.
  - An advance and the next contact's start happen in one beat: `_dispatch` (:1272–1279) calls `_intent` again after `"advanced"`.
  - C-W16a's claimed-to-`reconcile` step is done by the mirror, not by the performer (green).
  - **Placement differs from PR-124's wording.** The advance lives in pass 4's handler, as plan §3.1 places it, not in pass 2a as PR-124's parenthesis says. It still precedes that episode's dispatch in the same beat, as C-W2 and C-W24 require.

## 8. Commits (local, not pushed)

| sha | tree | subject |
|---|---|---|
| `56e24dfe8e31055d2ecb40d8155c70f786e6a29c` | `999455092e3efc9cf9a233210de5cdd52688a1b1` | feat: the governed handoff performer — discovery, the non-dispatch transitions, intent, the fence and recovery (A, A′, B, C, D) |
| `95cbe78f34bbe83b1fbea9672a0c338da0916dc1` | `994482b1ec50a91eeb7471d2c96ea3873c0a4b9c` | feat: the governed handoff performer — the worker organ, first and ungated, and §11-A35's bucket that it moves |
| `56bd148474e06a81f0c63f0cca381224a2a0bbef` | `061cf655a417c41b3a57b51d45e7df6d4f93b164` | chore: ARCHITECTURE_MAP.md regenerated for the emergency_handoff organ |
| `419912b4d656bd05387c81cd1ee55fede789f59e` | `9d2dafeee5ad16ae8eca3e09b51bacdec8aaa73c` | test: the living loop's stopped-before list names the emergency_handoff organ (E-1; PR-115's conditions: register entry, ordinary door, bypass door, revert, digest) |

- The branch tip is `419912b4d656bd05387c81cd1ee55fede789f59e`, **not pushed**.
- Each body carries its `Work manifest:` numstat and one final trailer paragraph with no blank line inside.
- **Disclosure on the trailer:** the paragraph carries the brief's three lines (`Landing-Basis: founder 2026-09-29 · PR117/PR119/PR121/PR123/PR124 Cut C performer under live continuation`, `Claude-Session: 1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1`, `Co-Authored-By: Claude Fable 5.1 <[an address-shaped token the person-data guard refuses, redacted]>`), then a fourth line, `Co-Authored-By: Claude Opus 5.5 <[an address-shaped token the person-data guard refuses, redacted]>`. The harness's attribution instruction asks for that line. `check_landing` was not run on it.

**Revert:** `git -C "~/Work/.libration-platform-worktrees/gh-cut-c-performer-4677" revert --no-edit 419912b4 56bd1484 95cbe78f 56e24dfe`, newest first. The checker change alone is `git -C "<WT>" revert --no-edit 419912b4`.

## 9. What the brief asked that I did not do, and why
- **No push and no pull request**, as the brief orders.
- **Not mine:** the full oracle (`python3 evals/run_evals.py`) and the explicit 30-minute acceptances. Those are `acceptance_real_thirty_minute_page_deadline_seals_stale_exactly_once`, owed again because `paging.py` changed (PR-110), and C-W15c. C-W22's acceptance is not mine either. All of these are the root's to run on the integrated candidate.
- **E-1 / PR-115's conditions** for the living-loop element are the hand's, owed before merge: the `CHECKER_CHANGES.md` register entry, the ordinary door, the bypass door and the digest line. I supplied only the commit and its revert.
- **The E\* column** for my σs is not measured (§5).
- **The report file** was refused by the harness; this text replaces it.
- **Small deviations from the plan's wording, stated plainly:**
  - The organ's count keys are a subset of plan §1's list. There are no `prepared`, `settled`, `cancelled` or `exhausted` keys; exhaustion shows as `manual['ladder_exhausted']`.
  - `_uncertain` wraps A5's exact UPDATE in PRE(t), to get the transaction-local timeouts.
  - Discovery failures are keyed `card_id`, because no episode exists yet.
  - The ladder advance placement is as described under PR-124 in §7.

## 10. What I could not verify
- **Paths with no witness, built by reading only:**
  - S1 origin correction (pass 2b);
  - `callback_error` (an exception escaping `accept`);
  - Decision A5's live-connection branch;
  - the clock-regression path (R16);
  - the capability-mismatch `store_refused` in the fence;
  - the `first_due_at_db` null refusal;
  - the restoration branch for a known-refused latest attempt.
- **That `redirect.handoff_progress` folds and renders on `Ledger.tsx`.** The DESIGN row now claims this. I did not drive it; the fold path is B's and was not asserted by me.
- **The A35 heading's arithmetic.** With 0120's and 0122's words named, I did not reconcile the list to NINETY-ONE (door 4669's A7 left the shortfall unsettled, and so do I).
- **CI shard timings** (§6).

## 11. Closure (22:19 IST)
- `docker ps -a --filter name=spine-intake-test-pg-4677` returned 0 lines.
- `docker volume ls -q` lists 6 volumes, a set identical to `volumes_before.txt`. The stale container's volume `f46dc437…` was removed with it.
- No child process of mine is alive: the process grep for my worker, runner, observer and child patterns returned 0.
- WT is clean (`git status --porcelain` → 0 lines) at `419912b4d656bd05387c81cd1ee55fede789f59e`. W2 is still at `9887e5b5f7db25fbf9efd8c1d5be397813971d72`.
- Scratch files, all under `…/scratchpad/4677/`: `red_handoff.log`, `red_races.log`, `dev1.log`–`dev3.log`, `msg1.txt`–`msg4.txt`, `archmap_new.md`, `runall.sh`, `final/` (void), `final2/` (the verdict), `j1_observe.py`, `j1_observe.log`, `sigma.py`, `sigma_{w29,w13,w10}.diff`, their `_red`/`_green` logs, and the volume listings.
- Tokens used by this unit were not measured from inside.
