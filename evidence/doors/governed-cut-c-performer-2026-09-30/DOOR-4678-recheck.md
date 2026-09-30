*Saved by the orchestrator, verbatim from the door's hand-back message: the harness's standing instruction to sub-agents refuses a report file, and the door did not route around that. The harness indents every line of a hand-back by two spaces; that indentation is removed here and nothing else is changed. The scratch files beside this file are the door's own.*

*The harness refuses a sub-agent's report file (its standing instruction: "Do NOT Write report/summary/findings/analysis .md files"). I did not route around that, so this message is the whole re-check report.*

# DOOR 4678, re-check: maker 4680's cure of the Cut C performer (PR-125: R5, R6 and R7 are mine; R1–R4 checked for conformance)

Door 4678, Claude Opus 5.5. My definition pins xhigh effort; the founder asked for high. I ran as defined. I refused the unit this cure is for, and I built none of the cure. I spawned no agents. Written 2026-09-30, 00:41–01:32 IST.

- I wrote nothing in any worktree except my own detached scratch worktree (`…/scratchpad/4678/recheck/wt`), which is now removed.
- My evidence is under `…/scratchpad/4678/recheck/`:
  - `red_class.log`, `green/`, `sigma/`, `drive1.log`, `drive2.log`;
  - `measure_run{1,2,3}.log`, `ast/`;
  - the scripts `run_red.sh`, `run_green.sh`, `sigma/apply.py`, `sigma/run_sigma.sh`, `drive2_4678.py`, `measure_4678.py`, `chain.sh`.

## Basis
- **The tip.** First command: `git -C "<W>" rev-parse HEAD` printed `276fde735d2e0a0aef960a2f956c703a3ca380c2`, and `status --porcelain` printed nothing (exit 0). W is `…/gh-cut-c-performer-cure-4680`. At the end, HEAD is unchanged and `status --porcelain | wc -l` → `0`.
- **The three commits.** `git log --format='%H %P %ci %s' 419912b4..HEAD` shows three linear commits:
  - `d683da3f` (tests, 23:51:13);
  - `2360c011` (fix, 23:56:34);
  - `276fde73` (map, 23:56:44).
- **What I read:** PR-125 whole; the maker's brief and hand-back; the whole diff (`handoff.py`, `worker.py`, `paging.py`, the map, the 449 appended test lines); 0127's `seam_restored` branch (0127:921–938) and the advance branch (0127:889–899); psycopg 3.3.4's `transaction.py` and `_connection_base.py::_exec_command`.

## 1. The maker's disclosures, re-derived
- **RED of the new witnesses on the performer's tip plus only the witness commit.** My scratch worktree was at `d683da3f`, whose parent is `419912b4`. `git diff --quiet 419912b4 HEAD -- packages/spine/triage packages/spine/paging.py packages/spine/worker.py` → exit 0. Running the class gave `Ran 10 tests in 93.385s` / `FAILED (failures=9)`, with no ERROR. Each FAIL is at its docstring's named first assertion:
  - E-W1 R:1734: `None != 'HandoffRefused: This handoff unit serves the fictional enclosure only.'`
  - E-W1b R:1759: `Tuples differ: ([(1,)], [(1,)]) != ([(0,)], [(0,)])`
  - E-W2 R:1781: `None != 'HandoffRefused: …'`
  - E-W3 R:1801: `[('manual_required', 'artifact_missing', 'unconfigured_contact', None)] != […'not_due', None)]`
  - E-W4 R:1832: `'emergency_handoff' not found in {'errors': {'emergency_handoff': "LookupError: …"}, …`
  - E-W5 R:1878: `True is not false : ('the beat waited for the held row lock', …`
  - E-W6 R:1919: `Tuples differ: ('awaiting_human', None, 1) != ('manual_required', 'adapter_missing', 1)`
  - E-W7 R:1979 and E-W7b R:2016: the beat returned a dict, carrying `'last_inch': 'ValueError: open_restore_reach_tasks requires an idle AUTOCOMMIT connection…'`.
  - E-W6b is `ok` there, by construction and as disclosed.
- **At the cured tip,** all ten are `ok` (item 8).
- **The maker's other disclosures** are addressed below:
  - the stale seal is unwitnessed;
  - E-W7's state is constructed;
  - the private-name import;
  - the incumbent `sweep_pages` stale arm.

## 2. My own drive, unchanged, against the cured tip
Command: `drive/drive_4678.py` run from my scratch worktree at `276fde73`. Result: `Ran 8 tests in 116.217s` / `FAILED (failures=1)`.

- **D3 now ends honestly manual.** The observations:
  - after the no-seam beat, `phase manual_required, manual_reason adapter_missing, contact_index 1`;
  - after the seam's return (`D3_BEAT3_SEAM_BACK`) and three more beats, the same state;
  - each organ reports only `{held:{drift:0,cap:0}, pages:{…0}}`;
  - operations end `…,'contact_advanced','manual_required'`, with no `seam_restored`;
  - the store holds `{'refused': 1}`.
  - Its last assertion, which I wrote to expect the ladder to continue, now fails: `AssertionError: {'refused': 1} != {'refused': 1, 'accepted': 1}`.
  - **This is the ruled behaviour, not a regression.** PR-125 chose option (a): fail closed; contact 1 is not attempted until E-19's reviewed 0127 amendment lifts R5. The parked state is replaced by an honest one: manual, owned by a human, in the open console read. `read_handoffs`' open scope is `phase <> 'human_confirmed' OR recovery_pending`.
- **D1, D2, D4, D5, D8, D9 behave exactly as before:**
  - D1 is `callback_error` → reconcile, then a reclaim at generation 2 → `{"accepted": 1}`.
  - D2 has zero lookups and zero accepts, `HandoffRefused` in failures, then generation 2 → one receipt.
  - D4 logs `outcome ACK uncertain; attempt … already observed`, with `closed false` and accept 1.
  - D5 has `origin_corrected: 1` once.
  - D8 has `restored: 1` then `{"accepted": 1}`.
  - D9 records known `accepted` through `lookup_result`, then `recovery_completed`.
- **D7, unchanged, no longer injects its fault.** It patches `paging._page`, but the cured performer calls the name it imported (`handoff.py:30`, `from packages.spine.paging import _ack_minutes, _page`). So the real page is written: `organ_present true`, `errors {}`, `pages.sent 1`.
  - Re-aimed as D7b (`recheck/drive2_4678.py`, patching `handoff._page`), it shows the report beside the error: `errors {"emergency_handoff": "RuntimeError: fictional page transaction fault"}`, with the organ present, `discovered 1` and `manual {adapter_missing: 1}`.
  - (Advisory A5.)

## 3. R5, line by line
- **The same attempt as the guard.**
  - `_CURRENT = "(a.attempt_id IS NULL OR a.contact_index=h.contact_index)"` (handoff.py:879).
  - It is used in the restoration arm's nomination (`_RESTORABLE`, :881–890; the lateral now selects `x.attempt_id,x.contact_index` of the latest attempt) and in `_restore`'s re-read under ROWS (:1118–1127, the same lateral `x.*` latest).
  - 0127's `seam_restored` branch reads the latest attempt (`ORDER BY contact_index DESC LIMIT 1`, 0127:926–927).
  - So both sites read the attempt the guard reads, and additionally require that it is the current one or absent.
- **Every case:**
  - *No attempt:* `queued`, `no_intent`. D8 and E-W6b behave (`restored 1`, then `{"accepted": 1}`).
  - *A pending current attempt:* a fresh `not_seen`, then `queued`. C-W19 is green in item 8.
  - *A known-refused current attempt:* driven (D10). A two-contact authority. The fake's accept commits a refusal but returns `unavailable` (TC U4), giving `manual_required/backend_unavailable`, P true. After the lease, D's lookup records the known `refused`. Then, in the same beat, `seam_restored` with data `{"from_reason": "backend_unavailable", "resolution": "refused", "restored_phase": "awaiting_human"}`. After `entry_at` + 60 s: `contact_advanced` → contact 1 → store `{"accepted": 1, "refused": 1}`. `Ran 3 tests in 203.934s` / `OK`.
  - *An earlier attempt and no current one:* neither nominated nor restored. E-W6, D3, and D11 with three contacts (next bullet).
- **The three-contact case (D11).** Three contacts, the fake refusing the first two.
  - BEAT 1: index 0 refused.
  - BEAT 2, after `entry_at` + 60 s: advance and index 1 refused.
  - BEAT 3, no seam, after 60 s more: advance to index 2 and `adapter_missing`.
  - Three beats with the seam: `manual_required/adapter_missing` at index 2, restored 0 in each, store `{"refused": 2}`, one page.
- **Is any episode the tip restored correctly now stranded? No.**
  - By reading, the newly excluded set is exactly B1's case. An index advances only past an `observed` attempt (0127:894, `attempt.status IS DISTINCT FROM 'observed'` refuses). So an earlier attempt is always known.
  - An accepted one was already excluded by the unchanged `NOT EXISTS(… outcome='accepted')`, which leaves only a refused earlier attempt. That is B1.
  - D10 shows the one legitimate awaiting_human restoration still works.
- **Visible, paged, and not occupying a batch.**
  - `_CURRENT` is in the WHERE before `LIMIT`, so the episode cannot occupy the arm's batch.
  - No other pass nominates it: it is manual and recoverable, with no claimed or reconcile row, and it is neither queued nor awaiting_human. It is inert.
  - It is in the open read.
  - Its page is the episode's one lifetime page, which may predate the parking (A2).

## 4. R6, line by line
- **Both branches.** `_unless_idle(conn)` (:965–975) is called at :1218 (U8, after the log line) and at :1297 (Decision A5). Each is followed by the existing `if conn.closed: raise psycopg.OperationalError(… ACK uncertain for attempt …)`.
- **What reaches the close:** a `psycopg.Error` with `body_done` True, and (no sqlstate, or closed), and then `not conn.closed` and `transaction_status != IDLE`.
- **Nothing is written as a SAVEPOINT.** After the close, no SQL runs on the connection:
  - `_isolated` re-raises on `conn.closed` (:1388);
  - `_handoff` re-raises on `conn.closed` (worker.py:1640);
  - `organ()` then raises `OperationalError`, the world path.
- **D reconciles by lookup.** E-W7 is green at the tip: the attempt is `('prepared', None, 'claimed')`; counts are `{'lookup': 1, 'accept': 1}`; after the lease it becomes `('observed','accepted','lookup_result','observed')` with accept 1 and store `{'accepted': 1}`.
- **Is the withheld COMMIT a real psycopg state? Not established; by my reading, practically not.**
  - `_exec_command` (psycopg 3.3.4, `_connection_base.py:445–490`) first runs `_check_connection_ok()`, which raises only for a BAD connection (so `closed` would be True).
  - It then calls `send_query`. libpq defers a socket write failure until the read and then marks the connection BAD.
  - A result error arrives as `FATAL_ERROR`, which carries a sqlstate: the certain-rollback arm, never this one.
  - So an open, INTRANS connection with a no-sqlstate error needs the COMMIT to fail before its bytes leave, for example `PQsendQuery` refusing on out-of-memory.
- **It does not change whether R6 is right.**
  - R6 acts only outside IDLE, so in reachable states it costs nothing.
  - Without it the tip ran the rest of the beat inside the uncommitted fence. E-W7's RED shows exactly that: the A5 probe was refused by its own uncommitted outcome, the beat carried on INTRANS, and `last_inch` errored.
  - Closing is the conservative end: the server rolls back and D looks up.
  - The witnesses have signal (item 9), but they certify a guard against a constructed state (A3).

## 5. R7, every key against its increment
- **True as written:**
  - `discovered` (:994), `bound` (`_state`), `claimed` (:1222, after COMMIT);
  - `entered` (:1277, before the outcome write; the A5 and refused-write cases count `entered` and no outcome — D4 shows `entered 1` beside an accepted receipt);
  - `accepted` / `refused` / `unknown` (:1312, after COMMIT, from the accept or from the fence's lookup);
  - `restored`, `advanced`, `deadline_missed`, `origin_corrected`, `manual`;
  - `held.cap`, `contention` (:1391–1392, any pass), `over_budget`, `failures`;
  - `pages` (present after the configuration reads, :1515; `sent`/`unconfigured`/`stale` at :1345/:1352/:1374).
- **Not true as written:**
  - `recovered` is defined as "pass-3 lookups appended, whatever the seam said". But arm 3's S2 lookup (`_restore`, :1142–1145) is a pass-3 lookup that is appended and counted in no key. It counts `restored` only after a `not_seen` and a write.
  - `held.drift` reads as if every `eh_entry_authority`/`eh_entry_claim` refusal counts. `_drift` (:1019–1030) counts only when the re-read finds no guard reason; with one, the row is manualized and counted in `manual`.
  - (Advisory A1.)
- **No count's code changed.**
  - The increment lines are those of `419912b4`.
  - The dict literal moved verbatim into `out.update(…)` (:1489–1492), with the same keys and zeros.
  - `pages`' three counts moved from `paging.py` with the same meaning (sent `+= _page(…)`, unconfigured `+= rowcount`, stale `+= 1` after the staging insert).
  - With no contact, `_UNPAGED` now nominates only `not_due` rows, which were the only rows the old loop wrote for.

## 6. R1–R4 for conformance
- **R1.** A plain read, `assert_session_tenant` then `_fictional` (:1485–1487), before any nomination. `_fictional` is a pure extraction of `_start`'s check (:200–207; `_start` calls it where it did). No write precedes it; E-W2 and E-W1 are green.
- **R2.** Lock order matches contract §5 steps 1–10:
  - `_page_owed` (:1336–1352) and `_page_stale` (:1361–1374) each open with `_pre` (`_start`: tenant assertion, `lock_timeout 250ms`, `statement_timeout 2000ms`, SHARE on the seven tables, the synthetic check), then heads/revocations SHARE, then `_rows(ep)`, then a re-read. The owed re-read is `_PAGE_OWED`; the stale seal's UPDATE WHERE re-reads unacked, unsealed and overdue.
  - `_page` nests as a savepoint inside the top-level transaction. The durable boundary is the outer transaction.
- **R3.** Each row goes through `_isolated(…, classify=False)`, with the label `page_id` for a stale seal (:1516–1520).
- **R4.** `_handoff` (worker.py:1627–1642) wraps `sweep(…, out=report)`:
  - an empty report (entry refusal) or a closed connection re-raises;
  - otherwise it raises `_Partial(report, "Type: sentence")`.
  - The organ statement stays bare and seam-free before `understanding` (worker.py:1714–1716).
- **Byte identity by AST.** Segments extracted with `ast.get_source_segment` at `419912b4` and `276fde73`, then `cmp`:
  - `_page` rc=0 (2278 bytes, sha256 prefix `281df6f06f1532f6`);
  - `sweep_pages` rc=0 (8054 bytes, `65eed30c7ebf13c4`);
  - `_ack_minutes` equal (544 bytes).
- **No import cycle.** `python3 -B -c "import packages.spine.paging, sys; print('packages.spine.triage.handoff' in sys.modules)"` → `False`. `import packages.spine.worker` → ok.
- **Pages.** `paging.py` equals its `9887e5b5` bytes (`git diff --quiet 9887e5b5 HEAD -- packages/spine/paging.py` → 0). `page_emergency_handoffs` is deleted; the map shows 476 → 475 symbols.

## 7. Shape
- **Numstat.** `git diff --numstat 419912b4 276fde73` (exit 0) names only permitted paths:
  ```
  2	3	ARCHITECTURE_MAP.md
  0	91	packages/spine/paging.py
  449	0	packages/spine/tests/test_governed_handoff_races.py
  175	16	packages/spine/triage/handoff.py
  21	2	packages/spine/worker.py
  ```
- **The test module.** `diff -U0 | grep '^@@'` → `@@ -1576,0 +1577,449 @@`. `git show 419912b4:<R> | wc -l` → 1576. Removed lines `grep -c '^-[^-]'` → 0. So every earlier class, fixture and apparatus class is byte-identical.
- **Untouched paths.** `git diff --quiet 419912b4 HEAD -- <p>` → exit 0, and `cat-file -e` → exists, for each of:
  - `db/migrations`, `handoff_fake.py`, `release.py`, `console_api.py`;
  - `store/fold.py`, `statespec/model.py`;
  - `test_governed_handoff.py`, `test_living_loop.py`, `DESIGN.md`.
  - The sealed set plus `1_Vision.md`, `CAMPAIGN_CONTRACT.md`, `CLAUDE.md` and `exchange`: exit 0.
- **The map.** `python3 -B tools/archmap.py --check` printed "archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration" (exit 0). The map hunk is 476→475, the `page_emergency_handoffs` line removed, and organ 1's Runs cell `sweep` → `_handoff`.
- **Trailers.** `interpret-trailers --parse` gives four lines for each commit: `Landing-Basis: founder 2026-09-29 · PR125 Cut C performer cure under live continuation`, `Claude-Session: 1aea38f1-…`, `Co-Authored-By: Claude Fable 5.1 …`, plus a disclosed `Co-Authored-By: Claude Opus 5.5 …`.
- **Manifests.** Each `Work manifest:` block equals `git show --numstat`: `449 0` / `0 91 · 175 16 · 21 2` / `2 3`.

## 8. GREEN, re-run by me
At `276fde73`, sequentially, one container, from W's root: `SPINE_TEST_WORKER=4678 python3 -B -m unittest -v packages.spine.tests.<m>`. The 16 modules from `git grep -l -E '(^|[^a-z_])beat\(|run_forever\(' -- 'packages/spine/tests/*.py'` are all included.
```
test_governed_handoff rc=0 wall=600s | Ran 91 tests in 599.803s | OK
test_governed_handoff_races rc=0 wall=328s | Ran 42 tests in 327.714s | OK
test_living_loop rc=0 wall=36s | Ran 20 tests in 35.161s | OK
test_paging rc=0 wall=16s | Ran 12 tests in 15.786s | OK
test_journey_1_member_reports rc=0 wall=21s | Ran 1 test in 20.610s | OK
test_archmap rc=0 wall=5s | Ran 13 tests in 4.871s | OK
test_confession rc=0 wall=22s | Ran 53 tests in 20.836s | OK
test_journey_2_operator_accepts rc=0 wall=20s | Ran 1 test in 19.644s | OK
test_journey_3_recipient_guided rc=0 wall=29s | Ran 1 test in 28.729s | OK
test_journey_4_maintainer_recovers rc=0 wall=27s | Ran 1 test in 26.476s | OK
test_journey_5_verifier_establishes rc=0 wall=20s | Ran 1 test in 18.981s | OK
test_process_export rc=0 wall=18s | Ran 1 test in 18.194s | OK
test_terminal_organ rc=0 wall=24s | Ran 28 tests in 23.146s | OK
test_triage_exits rc=0 wall=17s | Ran 36 tests in 16.301s | OK
test_walked_reach rc=0 wall=19s | Ran 7 tests in 18.271s | OK
test_worker_seams rc=0 wall=108s | Ran 19 tests in 108.141s | OK
test_migrations rc=0 wall=1s | Ran 10 tests in 0.450s | OK
test_tenancy_guard rc=0 wall=17s | Ran 11 tests in 17.358s | OK
test_suite_integrity rc=0 wall=35s | Ran 6 tests in 34.956s | OK
test_access_matrix rc=0 wall=17s | Ran 6 tests in 15.962s | OK
test_assignment_words rc=0 wall=15s | Ran 5 tests in 15.434s | OK
test_console_lexicon rc=0 wall=1s | Ran 17 tests in 0.361s | OK
test_console_design rc=0 wall=0s | Ran 20 tests in 0.134s | OK
test_human_act_actor rc=0 wall=17s | Ran 10 tests in 16.630s | OK
test_notice_templates rc=0 wall=97s | Ran 47 tests in 96.482s | OK
```
- The governed logs count 91 and 42 `ok` lines, with 0 `FAIL`/`ERROR`.
- `test_cut_b_ready_folded_authority_requires_first_fake_receipt` is `ok`.
- All ten `test_E_W*` are `ok`, and every C-W method is `ok`.

## 9. σ, applied by me
On my scratch worktree at `276fde73`, one exact replacement each (`diff -U0 | grep -c '^@@'` → 1), with journey 1 and the living loop under each. After each, `git checkout`; `diff --quiet` → 0 every time.
- **E-W1 — drop `sweep`'s entry check** (:1485–1487).
  - RED at R:1736: `'emergency_handoff' unexpectedly found in {'errors': {'emergency_handoff': 'HandoffRefused: …'}, 'emergency_handoff': {…}}`. `Ran 1 test in 16.437s` / `FAILED (failures=1)`.
  - E\*: journey 1 `19.270s OK`; living loop `33.897s OK`.
- **E-W5 — the owed loop without `_isolated`.**
  - RED at R:1880: `Tuples differ: (0, {'sent': 0, 'unconfigured': 0, 'stale': 0}, []) != (1, {'sent': 1, …}, [])`. `17.007s` / `FAILED (failures=1)`.
  - E\*: 20.830 s OK; 34.371 s OK.
- **E-W6 — `_CURRENT` → `"true"`.**
  - RED at R:1919: `Tuples differ: ('awaiting_human', None, 1) != ('manual_required', 'adapter_missing', 1)`. `77.316s` / `FAILED (failures=1)`.
  - E\*: 20.411 s OK; 34.906 s OK.
- **E-W6b — `_CURRENT` → `"(a.contact_index=h.contact_index)"`**, which forgets the no-attempt case. This is my own σ, not the maker's `"false"`.
  - RED at R:1948: `0 != 1 : {…'restored': 0…}`. `17.744s` / `FAILED (failures=1)`.
  - E\*: 22.208 s OK; 34.284 s OK.
- **E-W7 — drop `_unless_idle` in `_enter`.**
  - RED at R:1979: the beat returned a dict with `'last_inch': 'ValueError: … requires an idle AUTOCOMMIT connection…'`. `16.531s` / `FAILED (failures=1)`.
  - E\*: 19.971 s OK; 33.722 s OK.
- **Result.** Every σ reddens its witness, and neither E\* module reddens on any of them. Each witness is the only refuser among that pair.

## 10. Runtime
- **Wall times at the cure:** `test_governed_handoff` `Ran 91 tests in 599.803s`, against 628.985 s at `419912b4` (same content). `test_governed_handoff_races` `Ran 42 tests in 327.714s`, against 236.601 s (+10 tests).
- **Shards.** `statespec_shards.partition(discover(), 6)` at the cured tip, read-only: `[26, 26, 26, 25, 25, 25]`, 153 modules. `test_governed_handoff_races` is in shard 1 and `test_governed_handoff` in shard 6, as at `419912b4`.
- **Arithmetic, not a measurement.** PR-120's d5ddb3f4 per-shard list, "602.1/756.4/699.9/576.2/612.6/913.7 s", read as shards 1–6 in order.
  - Shard 1: 602.1 + at most 327.7 ≈ 930 s.
  - Shard 6: unchanged from my first review's ~1,220–1,300 s.
  - Both are under the sealed 1,800 s cap.

## 11. Will these witnesses hold under load?
- **Method.** I ran the class three times in a row under `recheck/measure_4678.py`. It runs the class unchanged, with timing-only wrappers on `worker.beat`, `gh.cutc_until` and `_owed_unpaged`. Run 3 added ten self-terminating busy processes on this 10-core machine (`sysctl -n hw.ncpu` → 10) to stand in for the oracle's load.
  - run 1: `Ran 10 tests in 89.775s` / `OK`
  - run 2: `Ran 10 tests in 89.005s` / `OK`
  - run 3 (10 burners): `Ran 10 tests in 107.575s` / `OK`
- **Measured margins** (max over the three runs; bound in brackets):
  - **E-W5's beat against its 15 s Timer:** 0.296 / 0.317 / 0.394 s, the beat including pass 5's 250 ms `lock_timeout` wait. Margin ≥ 14.6 s.
  - **The 250 ms `lock_timeout`:** deterministic. The only held lock is the test's `FOR UPDATE` on episode 1, which lasts until the Timer. Nothing else in the class's own database competes. The beat did not block on the fold or any other organ (0.39 s).
  - **The construction's "first deadline more than 10 s away":** 59.7–59.96 s left, against a need of >10 s. Margin about 50 s.
  - **E-W6's real cadence wait (`cutc_after_entry`, bound 90 s):** it took 60.083 / 59.901 / 59.812 s. Margin about 30 s. Load delays only the moment the wait starts, which shortens the remaining wait rather than the margin.
  - **E-W7's lease wait (bound 25 s):** 9.906 / 9.942 / 9.989 s. Margin about 15 s.
  - **E-W7b:** no lease wait, by reading. Nothing committed, so its fresh beat follows `_session_gone` directly.
  - **`_session_gone` (bound 15 s):** 0.001–0.010 s.
  - **Other beats:** at most 0.557 s (E-W7b, run 3).
- **No time-bound witness is near its bound.** I found no flake risk, so no widening is proposed.

## Resource closure (01:32 IST)
- `docker ps -a --filter name=spine-intake-test-pg-4678` printed nothing.
- **Volumes.** Before, `docker volume ls -q` held 7 ids, including `69d7b537`. `spine-intake-test-pg-4679`, door 4679's, was Up at that moment. After, 6 ids: `7e6cf19d 9cd26430 892c55f8 b68ff35d d8b0b02e d79c49f5`. The only difference is 4679's volume leaving, and none of mine remains.
- The process grep for my runners, drives, measure and burners returned nothing (exit 1).
- The scratch worktree was clean (0) at `276fde73`; `git worktree remove` exited 0 and the path is gone.
- W is clean at `276fde73`.
- Door 4679's container and files were not touched.

## The orchestrator's three questions
1. **What D3 now reads, and whether anything the tip restored correctly is stranded.** D3 now reads manual_required/adapter_missing at index 1 throughout, with no `seam_restored`; its "ladder continues" assertion fails as the ruling intends. Nothing the tip restored correctly is stranded:
   - the excluded set equals B1's case by reading (0127:894 plus the unchanged no-accepted rule);
   - the no-attempt restoration (D8, E-W6b), the pending-current restoration (C-W19) and the known-refused-current restoration (D10, run end to end) all still work.
2. **Is the withheld COMMIT real?** Not established, and by my reading of psycopg 3.3.4 and libpq, practically unreachable. R6 is right either way, because it is free outside IDLE and prevents the savepoint cascade E-W7's RED shows. The witnesses should say the state is constructed (A3).
3. **Will the time-bounded witnesses hold under load?** Yes, by the measured margins: 14.6 s, about 50 s, about 30 s, about 15 s and about 15 s. Three runs were green, one of them with the machine's cores saturated.

## BLOCKING

**None.**

## Advisory
- **A1. Two of R7's definitions are not true as written** (law 2). No count's code changed.
  - `recovered` says "pass-3 lookups appended". But arm 3's S2 lookup (`_restore`, :1142–1145) is appended and counted in no key.
  - `held.drift` says rows refused `eh_entry_authority`/`eh_entry_claim`. But `_drift` (:1019–1030) counts only when the re-read finds no guard reason; otherwise the row is counted in `manual`.
  - Two sentences would make both true.
- **A2. "Paged" for an R5-parked episode means the episode's single lifetime page, which may predate the parking.**
  - In D11 the one page was sent in BEAT 2, while the episode was `awaiting_human` at index 1 after `first_due_at` passed (`page_status recorded_seam`, page `72f52a0d…`). The manualization at index 2 came in BEAT 3 and brought no new page (`page_one_per_subject`; contract §4 "Dedup remains one page per subject").
  - If that page was already acknowledged, no fresh signal says the ladder has stopped; the episode is visible only in the open read.
  - This is the contract's dedup rule, not a defect of the cure. It belongs beside E-19.
- **A3. E-W7 and E-W7b certify a guard against a constructed state.** `CutCUnsentCommit` withholds a COMMIT and raises a no-sqlstate error, leaving libpq INTRANS. By my reading this is not reachable with real psycopg 3.3.4 (item 4).
  - The witnesses have signal: σ reddens them.
  - But their docstrings do not say that the state's reachability is unestablished; the maker's report does.
  - Like `CutCWatch`, both ride psycopg's private `_exec_command`.
- **A4. The third `_uncertain` call site (`callback_error`, :1291) has no IDLE check.** It runs after the with-block's ROLLBACK, and a failed ROLLBACK leaves the connection BAD, by my reading. It is outside R6's letter (U8 and A5) and unreachable by reading.
- **A5. My unchanged D7 no longer injects its fault,** because the cured performer calls `handoff._page`, the name it imported, not `paging._page`. D7 therefore shows a real page and no error. D7b, re-aimed, confirms R4, and E-W4 is its committed witness. This is recorded so the unchanged D7 is never read as a witness of R4.
- **A6. The incumbent `sweep_pages` stale arm** (paging.py:109–151, byte-identical by E-5) reads no subject kind and no synthetic flag. When the window-gated `page` organ runs, it can therefore seal emergency pages stale outside the enclosure and outside PRE/ROWS. The maker flagged it; I confirm it by reading. It is outside this unit and for the docket (door 4679's domain).
- **A7. Two double-enforcements, noted.**
  - R1's σ reddens E-W1 only at its R4 assertion (R:1736). With the entry check dropped, pass 5's prelude still refuses before any write. So E-W2 (the idle campus) is R1's sole witness of the enclosure's loudness.
  - `_CURRENT` guards both the nomination and the re-read, so a σ of one site alone would be masked by the other (by reading; not run). The shared-constant σ bites.
- **A8. The E\* column** was again measured against journey 1 and the living loop only. The full E\* set was not run.
- **A9. `handoff.py` imports paging's private `_page` and `_ack_minutes`** (disclosed; no precedent in product code). This is the brief's permitted "the loop lives where the prelude lives". It is style only.

## Could not verify
- **Pass 5's stale seal under PRE/ROWS and its per-row isolation:** built by reading only. A stale page needs the unchanged 30-minute ack clock, and I ran no `acceptance_` method. C-W15c, which is the root's, would exercise `_page_stale`.
- **Whether real psycopg or libpq ever reaches the withheld-COMMIT state:** established by reading only, not by any run.
- **CI or Linux timings, and the full oracle's six-shard concurrency.** Item 11's load is ten CPU burners on one machine with one database, not six databases.
- **The full E\* set** under any σ.
- **`check_landing.py`** on the three commits.
- **Door 4679's re-check** of R1–R4 against its own attacks.

SAFE
