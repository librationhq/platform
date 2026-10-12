## M-ACT0-1 (worker 4865): the E1–E4 baseline, run once under main's own fixture. Result: RED at the product's assertions, with no setup failure

*Disclosure by the hand: the agent returned this report as its hand-back text and wrote no file. Extracted by script from the agent's own transcript and saved verbatim on 2026-10-11, unedited below the rule.*

----

**Report file:** I did not try to save `exchange/session-2026-10-11-claude/act0/M-ACT0-1-e1e4-baseline-report.md`. This harness tells a sub-agent not to write report files, and your memory note `libration-subagent-report-files-refused` records the same refusal. Please save this text verbatim.

**Clock:** IST, read from `date`. Start 03:54:14, run 03:58:40–03:59:17, end 04:02:02.
**Tip I built on:** `a2eed0dfb42a3416b5ef437168285d245d555c81`.
**Worktree W:** `/Users/deepankerseth/Work/.libration-platform-worktrees/act0-e1e4-4865`, branch `claude/act0-e1e4-baseline-4865`.
**Pushed:** nothing, as the brief says.

### Headline
- The witness reached main's PostgreSQL. That is `db_util.start_db()`, DSN `127.0.0.1:10366`, container `spine-intake-test-pg-4865`.
- **All four E methods passed their setup checks and then failed at their own discriminating assertions.** Each failure is the "intended baseline" that the witness's CASE-MAP names. Nothing failed in setup or apparatus.
- ActivationPrimitive (P01–P03) stopped in setUpClass with `SetupBindingDebt: primitive interface unimplemented`, because `packages.spine.enclosure` does not exist on main. The witness itself classes this as "FUTURE API, never missing-module red".
- Q01 passed.

### 1. Import closure at a2eed0dfb
Measured by a script that resolves each name (`scratchpad/4865/closure.py`, result in `closure.txt`; exit 0, `unresolved 0`) and by grep of `db/migrations/`. No product module is imported at collection time; the only collection imports are standard library (witness lines 5–16).

| Name | Witness line | On main? | Note |
|---|---|---|---|
| `packages.spine.tests.db_util`: `start_db`, `stop_db`, `DSN`, `TENANT` | 46–53, 70, 204, 391–400 | yes, db_util.py:52, 81, 27, 31 | CONTAINER `spine-intake-test-pg-4865`, PORT 10366, 128 migrations |
| env `SPINE_TEST_WORKER` | (db_util:24) | yes | set to 4865 |
| env `SPINE_DATABASE_URL`, `SPINE_TENANT_ID`, `SPINE_SESSION_SECRET` | 52–56 | set by the witness with `mock.patch.dict` | the secret is fictional |
| `psycopg.connect`, `psycopg.pq` | 58, 70, 261 | yes (psycopg 3.3.4) | |
| `fastapi.testclient.TestClient` | 59 | yes (starlette testclient.py:376) | prints a deprecation warning |
| `packages.spine.api.app.app` | 60 | yes | |
| `test_verification`: `T`, `HANDLE`, `PW`, `RideBack`, `RideBackWindowsEnd` | 61, 65, 141 | yes, :106, :108, :1106, :3671 | `T == TENANT` |
| the 15 RideBack helpers (`_q`, `_now`, `_sign_in`, `_mind`, `_authority`, `_beat`, `_wire`, `_room`, `_walk`, `_answer_clocks`, `_tuple`, `_staged`, `_asks`, `_fixture_ask`, `_synthetic`) | 134–185 | yes, test_verification.py:1385–1671 | |
| `RideBackWindowsEnd._silent`, `._unobtainable` | 187–191 | yes, :3740, :3749 | |
| `test_living_loop.T1`, `LivingLoop._skeptic` | 62, 65, 238 | yes, :100, :2597 | `stranger_capture` hooks do nothing unless a capture is `activated` (stranger_capture.py:535–569) |
| `test_cascade_wire.CascadeWire._set_quiet` | 63, 98 | yes, :114 | |
| `ride_back.closable` | 219, 230, 252, 376, 384 | yes, ride_back.py:482 | worker calls it as a module attribute (worker.py:1523), so the patch reaches it |
| `worker.commit_action` | 281, 289 | yes, imported into worker.py:280 from route/apply.py:156 | called through worker's global name (:1604), so the patch reaches it |
| what the delegates reach: `worker.beat`/`Understanding`/`assemble_signer`, `DbProviderHealth`, `_generate_local_tsa`, `test_notice_page.Adapter`, `damper.headroom`, `VERIFIER` | via the delegates | yes, all resolved | |
| literal `HandoffRefused: This handoff unit serves the fictional enclosure only.` | 125 | yes, triage/handoff.py:206 | |
| literal `sign + trusted_ca_pem (the anchor…` | 131 | yes, worker.py:1794 | |
| tables `spine.ontology_types`, `releases`, `graph_releases`, `graph_nodes`, `graph_edges`, `memberships`, `member_contacts`, `tenants` (`synthetic`, `timezone`), `checkpoints`, `cards`, `event_staging`, `ride_back_asks` | 75–97, 215, 260, 304–305 | yes: 0005:123, 0005:19, 0031:57/78/108, 0050:75, 0069:23, 0001:33 (+37), 0075:73, 0002:241, 0003:44, 0002:156, 0128:49 | the inserted columns match; vocabulary `entrance`, `duty_seat`, `route_to` is in 0005:139/151/172, `asserted_fact` in 0031:87 |
| tables reached through the delegates: `send_policy`, `chain_state`, `approvals`, `reports`, `notices`, `work_orders` | — | yes: 0067:22, 0002:217, 0006:18, 0004:64, 0003:112, 0040:59 | |
| `pg_stat_activity`, `pg_blocking_pids`, `set_config('app.tenant_id')` | 74, 324 | built into PostgreSQL | |
| `packages.spine.enclosure` (`require_enclosure`, `EnclosureRefused`, `DeclarationError`) | 402–406 | **ABSENT** | stops P01–P03, as the witness intends |

Interpreter: python 3.14.3 (`/opt/homebrew/bin/python3`). CI uses 3.12, so **this is not the same oracle**.

### 2. Commit
`150d47a7896677bc4e08c0a3846c74b70bc63bca`, subject `ACT0: the accepted E1–E4 witness, byte for byte, for one native run under main's fixture`. Numstat: `463	0	packages/spine/tests/test_activation_enclosure.py`.

| File | Lines | Bytes | sha256 (16 hex) |
|---|---|---|---|
| packages/spine/tests/test_activation_enclosure.py | 463 | 25999 | 32163f196525d504 |

Before copying I checked the source: `wc -c` gave 25999 and the sha began `32163f196525d504b881…`. After copying, `cmp` returned 0.

### 3. Commands and verbatim results
- `docker info` → `29.8.1 Docker Desktop`. The image was local: `sha256:2ba9ca5f2e7d… arm64`. Nothing was listening on 10366 and no container of mine existed.
- **The run:** `cd W && SPINE_TEST_WORKER=4865 PYTHONDONTWRITEBYTECODE=1 python3 -m unittest packages.spine.tests.test_activation_enclosure -v > scratch/4865/run1.txt 2>&1; echo "exit=$?"`
  - **Deviation:** I redirected to a file instead of `| tee`, so the pipe could not hide the exit status (THE_HANDOFF E-2/§3.19).
  - Result `exit=1`. `run1.txt` is 8672 B, sha `ff9fa6affde27cbe`.

Result lines, verbatim:
```
test_E1_flip_before_selection_preserves_card_then_restores_proof (...ActivationEnclosure.test_E1_...) ... FAIL
test_E2_committed_flip_after_actual_selection_refuses_commit (...ActivationEnclosure.test_E2_...) ... FAIL
test_E3_actual_tenant_lock_orders_close_before_flip (...ActivationEnclosure.test_E3_...) ... FAIL
test_E4_direct_closable_context_refusal_and_valid_control (...) (context='unset') ... FAIL
test_E4_direct_closable_context_refusal_and_valid_control (...) (context='malformed') ... FAIL
test_E4_direct_closable_context_refusal_and_valid_control (...) (context='mismatch') ... FAIL
test_Q01_retained_class_ownership_refuses_before_any_acquisition (...ActivationOwnership...) ... ok
setUpClass (packages.spine.tests.test_activation_enclosure.ActivationPrimitive) ... ERROR
Ran 5 tests in 36.291s
FAILED (failures=6, errors=1)
```
(I shortened the module paths inside the parentheses here; the full lines are in run1.txt.)

Tracebacks, last lines:
- **E1:** `line 226 … self.assertEqual(self._tuple(c['card']),self.ACTIVE)` → `AssertionError: Tuples differ: ('closed_unverified', 'closed_unverified', 'protect_complete') != ('active', 'work_done', 'protect_complete')`
- **E2:** `line 269 … self.assertEqual(self._tuple(c['card']),self.ACTIVE)` → the same tuple difference.
- **E3:** `line 328 … self.assertTrue(waiting,'E3: real flip backend never waited on terminal owner')` → `AssertionError: False is not true : E3: real flip backend never waited on terminal owner`
- **E4, each of the three contexts:** `line 375 … with self.assertRaises(ValueError) as caught:` → `AssertionError: ValueError not raised`
- **ActivationPrimitive:** `line 402 … importlib.import_module('packages.spine.enclosure')` → `ModuleNotFoundError: No module named 'packages.spine.enclosure'`, then `line 404 … raise SetupBindingDebt('primitive interface unimplemented') from exc` → `packages.spine.tests.test_activation_enclosure.SetupBindingDebt: primitive interface unimplemented`

**Law tests on W (both with `SPINE_TEST_WORKER=4865`):**
- **`test_suite_integrity`** → `exit=0`, `Ran 6 tests in 35.087s`, `OK`. All six were `ok`: no method defined twice; no skip or expected-failure; nothing structurally unreachable; every DB-touching TestCase builds its own database; every defined test is collected; the guard can see the suite.
- **`test_tenancy_guard`** → `exit=0`, `Ran 11 tests in 17.518s`, `OK`, 11 results all `ok`. **This green says nothing about the witness.** All three of its source scans skip `tests/` (test_tenancy_guard.py:566, 618, 698), so it never reads the file.

### 4. Container lifecycle
- **Mid-run:** `e0bbe2f18744 spine-intake-test-pg-4865 pgvector/pgvector:pg18 0.0.0.0:10366->5432/tcp, [::]:10366->5432/tcp 2026-10-11 03:58:40 +0530 IST Up 5 seconds`.
  - Main's fixture publishes on **all interfaces**, not on loopback only.
- **A second container I did not see:** ActivationPrimitive's setUpClass calls `start_db()` (line 396) before its import check, so a second container started under the same name. I never observed its ID.
- **Cleanup:** the class cleanups called `stop_db()`. Afterwards `docker ps -a --filter name=spine-intake-test-pg-4865` printed nothing. The final `docker rm -f -v spine-intake-test-pg-4865` returned 0 with no output.
- **Other containers:**
  - Before the run: `spine-intake-test-pg-4855` (running, another worker's), plus `-1019` and `-732` (exited three weeks ago).
  - After: only `-1019` and `-732`. 4855 left on its owner's schedule; I did not touch it.
  - I created no container other than `-4865`.
- **Worktree:** W is clean (`git status --porcelain --ignored` is empty).

### 5. What E1–E4 established, and what they did not
In every E method the setup checks ran green before the failing assertion, so each red is a semantic red, not setup debt.

- **E1:**
  - **Got through:** the walk to a lapsed ask; the flip to `synthetic=false`; the proof beat; and `_beat_errors(nonfictional_at_start=True)` at line 224. The emergency handoff refused with not_fictional, and the terminal organ ran with proof.
  - **Established:** the incumbent terminal organ **closed the card `closed_unverified` on a campus marked non-fictional, in the same beat whose handoff refused.**
  - **Not reached:** the no-seal, staging, closable and restore/standalone-verifier legs (lines 227–245).
- **E2:**
  - **Got through:** a real target selection happened (the line-267 debt did not fire), and `_beat_errors` passed with no errors.
  - **Established:** a flip committed after selection, and the close was **still committed** (line 269).
  - **Not reached:** the enclosure-hold vocabulary (lines 272–275).
- **E3:**
  - **Got through:** the commit-entry barrier was reached and the flip thread was scheduled.
  - **Observed:** in 10 s of polling, the flip's backend was never seen waiting on a Lock held by the owner (line 328). The race threads quiesced. I infer that from two facts: Q01 passed, and ActivationPrimitive's setUpClass got past its live-participant refusal at lines 392–393.
  - **Source read:** the terminal path takes no lock on `spine.tenants`. worker.py:1512–1524 reads with no FOR clause, and apply.py:95 locks only the card row, FOR NO KEY UPDATE.
  - **Not established:** that is consistent with a product red, but it is not proof. I did not observe when the flip completed or what lock state it had beyond the poll. Lines 329–340 were not reached.
- **E4:**
  - **Established:** with the context unset, malformed, or set to a mismatched tenant, `closable` raised no ValueError. ride_back.py:482–505 has no session-tenant guard; its own docstring says "The caller has asserted the session tenant".
  - **Not reached:** the per-vector preservation checks at lines 381–382, in each vector.
  - **Valid control (383–384): passed.** I infer this from the absence of any E4 failure outside the three subtests.

### 6. What I did not do, and why
- **No cure commit.** Every E failure is at an assertion about product behaviour, and the P-class stop is the absent product primitive, which the witness treats as setup debt by design. None of them is a fixture-lifecycle matter. These are findings for you.
- **No `| tee`**, so the exit status stayed visible (disclosed above).
- **No push, no landing, no PR.**
- **No `--internal` apparatus**, no owned helper, no capsule and no private capture were used or looked for.
- **I did not run C1–C4**; the brief did not ask for them.
- **The second container's ID was not observed.**
- **I did not open any walled path**, and no search printed a line from one.
- **Gate consequence, not established by a gate run:** filed on main as it stands, this witness would turn the statespec shard red (four E failures plus a setUpClass error) until the ACT-0 product exists.

### Revert
```
git -C "/Users/deepankerseth/Work/Libration AI Platform" worktree remove "/Users/deepankerseth/Work/.libration-platform-worktrees/act0-e1e4-4865"
git -C "/Users/deepankerseth/Work/Libration AI Platform" branch -D claude/act0-e1e4-baseline-4865
```

Scratch evidence is in `/private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad/4865/`:
- `run1.txt`, `run1.start`, `run1.exit`
- `closure.py`, `closure.txt`
- `integrity.txt`, `tenancy.txt`
- `ps_before.txt`, `ps_after.txt`
- `msg1.txt`
