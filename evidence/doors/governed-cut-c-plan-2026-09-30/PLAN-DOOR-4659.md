# DOOR 4659 — independent review of investigator 4656's Cut C performer plan

*Door 4659, Claude Opus 5.5, run at its defined effort (xhigh; the brief notes the founder asked for high). Report-only on a PLAN. Written incrementally, 2026-09-29. No database, no Docker, no SQLite write, no network, no edit anywhere; scratch only under `…/scratchpad/4659/`.*

## Basis (re-derived)

- Plan: `…/scratchpad/4656/C-PLAN.md`, 103,618 bytes (`wc -c`).
- Product tree P = `~/Work/.libration-platform-worktrees/acceptance-fa196756`: `git -C P rev-parse HEAD` → `fa196756d50c3d80d6f5aa6672aac9fabc67a08c`.
- Record checkout C = `~/Work/.libration-platform-worktrees/claude-continuation-20260923`: `git -C C rev-parse HEAD` → `3387e31fe44ebb220d59ebb2655f1735113af234` (the plan's §0 recorded `2471275d…`; the record moved after the plan — see advisories). The six record documents' sha256 all equal the plan's §0 prefixes (`shasum -a 256`: contract `c1dffc8e…9217`, GD `ae8a38bf…aaa8`, TC `2fdab1e0…fc6f`, SI `6da52fda…7486`, CS `152e26da…4c15`, frontier `b992c316…9bc1`). `PRESUMED_RULINGS.md` is now 246,593 bytes / `6cf5d132…78c6` (the plan read 237,658 / `a684b355…`), i.e. PR-111/PR-112 were appended after the plan was written.

(Findings are appended below as each mandate item is checked.)

Pointers used below: P = the product worktree above; "0127" = `P/db/migrations/0127_governed_emergency_handoff.sql`; "the plan" = `…/scratchpad/4656/C-PLAN.md` (line numbers are the plan file's, read today); "contract" = `C/exchange/session-prepared-2026-09-25/makers/governed-handoff-CONTRACT-4650.md`; TC/GD/SI/CS as the plan defines them. Walls: every search was a `git -C P grep`/`grep` over named non-walled files; no walled path was opened and no line from one printed.

## Mandate item 1 — the load-bearing byte claims, re-derived

**1(a) Organ order and the three byte-identical paths — TRUE.** `grep -n 'organ(' P/packages/spine/worker.py` lists, in `beat` (def at `worker.py:1625`): `understanding` (1681), `lifecycle` (1689), `dispatch` (1694), `last_inch` (1698), `chain` (1700), `terminal` (1706), `ratified` (1722), `workorder` (1732), `stale` (1743), `page` (1752); `_mark_beat` is not an organ (1766–1769). `git -C P diff --stat 76ba356a fa196756 -- packages/spine/worker.py packages/spine/triage/release.py packages/spine/paging.py` printed nothing, `exit3=0`.

**1(b) Seam gates — TRUE.** `organ(name, fn, seam=None, seam_name="")` checks `_stop_requested()` first (1655–1657), then `if seam_name and seam is None: out[name] = {"unconfigured": seam_name}` (1658–1660), isolates exceptions into `errors` as `f"{type(exc).__name__}: {exc}"` (1666–1667), and raises `psycopg.OperationalError` when `conn.closed` (1677–1679). Dispatch is gated on `adapter` with seam_name `"adapter (the SMS seam — no provider exists at T0)"` (1694–1697) under the comment "gated on the SMS seam alone" (1690); terminal on `trusted_ca_pem if sign is not None else None` (1709); ratified and page on `window_at` (1725, 1755); understanding on `understanding` (1684).

**1(c) `_connection` — TRUE.** `P/packages/spine/triage/handoff.py:181–186`: one `if` short-circuiting `conn.closed or not conn.autocommit or conn.info.transaction_status != psycopg.pq.TransactionStatus.IDLE`, then `SHOW transaction_isolation` must equal `read committed`; refusal is `_fail("connection_contract", …)` → `HandoffRefused` (`handoff.py:42–49`, a `ValueError` subclass whose `str()` is the message only — see A6).

**1(d) `_start` vs `eh_lock_authority` — TRUE.** `handoff.py:189–216`: `assert_session_tenant`; `SET LOCAL TIME ZONE 'UTC'`; `SET LOCAL lock_timeout = '250ms'`; `SET LOCAL statement_timeout = '2000ms'`; `LOCK TABLE … IN SHARE MODE` over `emergency_handoff_settings, send_policy, tenant_send_freeze, releases, graph_releases, operators, tenants`; synthetic check (`not_fictional`); exact settings check (`configuration_missing`). `0127:263–280` `eh_lock_authority`: `eh_context` then the same seven tables in the same order, then heads and revocations SHARE when `writer` is false. P(t) = `_start` + heads SHARE + revocations SHARE is exactly `load_authority`'s prelude (`handoff.py:421–424`) and exactly `eh_lock_authority(t)`.

**1(e) psycopg 3.3.4 ACK claim — TRUE.** `python3 -c "import psycopg,inspect;print(psycopg.__version__);print(psycopg.__file__)"` → `3.3.4` at `~/Library/Python/3.14/lib/python/site-packages/psycopg/`. `transaction.py` `_commit_gen`: `ex = self._pop_savepoint("commit")`, then `self.status = self.Status.COMMITTED`, then `for command in self._get_commit_commands(): yield from self._conn._exec_command(command)` — status is set before `COMMIT` executes. `_get_enter_commands` yields `self._conn._get_tx_start_command()` for an outer transaction (`_connection_base.py:550–568` builds `BEGIN [ISOLATION LEVEL …]`). CI pins the same version (`P/.github/workflows/ai-code-gates.yml:60`, `"psycopg[binary]==3.3.4"`). One consequence the plan does not draw is A5.

**1(f) The fence against 0127 — TRUE.** `eh_validate_entry` (`0127:1312–1338`): `eh_lock_authority`; `eh_entry_claim` if attempt or permit absent; `eh_committed_intent` / `eh_committed_permit` on `prepared_xid` / `issued_xid` = `pg_current_xact_id()`; `eh_current_epoch` (card, head, episode `FOR UPDATE`, `0127:436–438`); then outbox and attempt `FOR UPDATE` (1324–1325); `moment:=clock_timestamp()` (1328); the `eh_entry_claim` predicate set the plan lists (1329–1332); `eh_observation` must be `not_seen` (1333–1334); returns exactly `entry_at_db, first_due_at_db, permit_id, lease_generation, entry_epoch` (1336–1337), which equals the fake's `_ENTRY_KEYS` (`handoff_fake.py:29–30`). `eh_receipt` (987–1019), `eh_attempt_mirrors` (1360–1377: outbox mirror, then the governed contact fact for `accepted` only via `eh_contact_payload`, 1340–1359). The plan's claim that an appended-but-unused `not_seen` is refused at commit is TRUE (`eh_validate_capture`, `0127:1707–1717`). The plan's R(ep) order (card, head, episode, outbox, attempt) equals the order the guards take.

**1(g) SR-1 — TRUE.** `git -C P grep -n stopped_before -- 'packages/spine/tests/*.py'` → `test_living_loop.py:1286` (the exact list) and `test_worker_seams.py:692,694` (comment and `assertNotIn`). The list at `test_living_loop.py:1286–1307` is `["understanding", "lifecycle", "dispatch", "last_inch", "chain", "terminal", "ratified", "workorder", "stale", "page"]`, with the comment "an organ added without landing here would be an organ a stopping worker could still start" (1293–1295). `P/exchange/investigations/testing-inventory-INV-4507.md:361` classifies `test_living_loop::LivingLoop.test_ONE_INCIDENT_IS_CARRIED_BY_THE_WORKERS_OWN_BEATS` as "**E\*** (a stored record read back through its own reader). The only journey driven by the worker's beat."

**1(h) Settings — TRUE for every row the plan lists.** The seeded row (`0127:87–88`) and the CHECK `eh_settings_shape` (`0127:84`) carry 14 keys; the plan's §6 table lists 10 of them (it omits `artifact_validity_seconds`, `queue_age_seconds`, `rolling_window_seconds`, `fake_busy_timeout_ms`; see A14). Literals: `interval '70 seconds'` and `>=10` in `eh_budget` (`0127:1164–1165`); `interval '10 seconds'` in `eh_permit_shape` (245), the lease (1237) and `enter_before` (1304); `interval '60 seconds'` in `eh_episode_shape` (177), the advance (895, 897) and the receipt (1136).

**1(i) E-2 — TRUE.** `eh_invalid_reason` (`0127:1167–1185`) returns `artifact_missing` whenever the artifact row is absent (1172–1173); the manual branch (899–914) computes `reason:=spine.eh_invalid_reason(OLD)` and, for every reason except `adapter_missing`/`backend_unavailable`/`clock_uncertain`/`ladder_exhausted`, refuses `NEW.manual_reason IS DISTINCT FROM reason` (913). The INSERT branch leaves `artifact_id` NULL for an `awaiting_fold` source (780–782). The `waiting_proof→queued` branch refuses a non-eligible source or an invalid artifact (879–883).

**1(j) E-3 — TRUE.** `eh_receipt` sets `entered:=(r->'entry'->>'entry_at_db')::timestamptz; decided:=(r->>'decided_at_fake')::timestamptz` (1006) and refuses `decided<entered` (1014). `decided_at_fake` is the fake's host clock: `decided = datetime.now(timezone.utc)…` (`handoff_fake.py:328`); `entry_at_db` is `eh_validate_entry`'s `clock_timestamp()` (1328, 1336). The record's words: contract §7 (line 118) "Fake wall-clock timestamps are labeled as such and never used for authorization or deadline compliance"; contract §6 (line 106) "All authority/lease/cap decisions use PostgreSQL clock_timestamp(), never worker `now`, a caller timestamp, fake backend wall clock or transaction-start now()"; contract "Additive precision" (line 193) "Fake wall clock remains separately labeled and never substitutes for database entry time". GD says nothing about the fake's wall clock: `grep -n -i -E 'clock|decided|fake time'` on GD finds only the receipt key list (GD:5) and "its clock readings" (GD:9).

**1(k) E-8 — TRUE.** `grep -n backend_conflict` over 0127, `handoff.py`, `handoff_fake.py` finds only the CHECK list (`0127:178`) and `eh_progress_shape`'s allowed list (`0127:1507`); no guard assigns it, and the manual branch can admit it only if `eh_invalid_reason` returned it, which it never does (1167–1185). `grep -rn -c backend_conflict` over GD, TC, SI, CS and the frontier: 0 in each; it appears in the record only in the contract (lines 193, 213). The fake's `_existing` returns `conflict` for a receipt whose entry metadata is incomplete (`handoff_fake.py:280–286`).

**1(l) The 16 paths — TRUE.** `git -C P diff --stat 76ba356a fa196756` → 12 files: `ARCHITECTURE_MAP.md, db/apply_harness.py, db/migrations/0127…, packages/spine/api/console_api.py, packages/spine/statespec/model.py, packages/spine/store/fold.py, packages/spine/tests/test_governed_handoff.py, …/test_governed_handoff_races.py, packages/spine/tests/test_migrations.py, packages/spine/triage/handoff.py, packages/spine/triage/handoff_fake.py, verifier/EXPORT_FORMAT.md` ("12 files changed, 6569 insertions(+), 7 deletions(-)"). Byte-identical at fa196756: `worker.py`, `triage/release.py`, `paging.py`, `tests/test_tenant_coherence.py` — 4, as the plan says. (PR-111, recorded after the plan, releases a cure to `test_tenant_coherence.py`; see A1.)

**Caution (§0) — the plan says so, and no step silently assumes a cured function.** The plan's §0 "Caution" (line 21) and §10.1 name PR-109's cures; the one step that depends on a cure (A′ invalid-authority manualization cancelling pending rows, plan line 161, and C-W27) names maker 4653's mirror explicitly.

## Mandate item 2 — the failure-mode table against contract §8 and TC

**TC rows.** TC's C1 table (TC:21–32) and C2 table (TC:50–59) name U0–U8 and S1, S2, S3, S4a, S4b, S4c, S5a, S5b. The plan's §4 table (plan lines 328–343) carries U0, U1, U2a, U2b, U3, U4, U5/S4a, S4b, U6/S4c, U7/S3, U8, S1, S2, S5b. **S5a has no row**; TC:90 makes it the in-transaction intermediate that the U7/S3 row's "then, in the same transaction, *close*" already performs, so this is a labelling gap, not a behavioural one. The plan follows TC's later "R1" and "Root's exact generation rule (final)" (TC:149–161; settle to pending at g, later reclaim at g+1 with `lease_reclaimed`) rather than TC:55's superseded one-step reconcile→claimed, and the guards agree (`eh_outbox_guard` refuses `claimed` from anything but `pending`, `0127:1232`).

**Contract §8 families (contract:138–151) — every family has at least one row or witness**, but several named variants have none; they are listed under A9. None of those gaps is BLOCKING on its own.

**Rows whose expected observable state the guards contradict — three, each BLOCKING (B1, B2, B3 below):**
- R5 (plan:377) and C-W16 (plan:577) expect a freeze or cap change between B and C to end in a manual reason and a cancelled row; the guards make it a revalidation.
- R7 (plan:379) and C-W23(b) (plan:584) expect a confirmation between B and C to cancel a pending row; between B and C the row is always `claimed`, and the mirror turns it into `reconcile`.
- The episode selection of §3.1 step 3 (plan:132) produces a failure mode no row names: a new emergency is neither dispatched nor paged once 20 older episodes that can never leave the selection exist.

## Mandate item 3 — the witness plan against the doctrine and PR-82/PR-97

- **One-hunk σ, and the "refused by an e2e?" column.** 22 of the 24 witnesses name a σ in the performer's code. The other two name a σ in 0127: C-W12 ("drop the generation equality in `eh_validate_entry`") and C-W22 ("change `interval '70 seconds'`"). So they witness Cut B's finished SQL, not C (A11). Three named σ's would not turn their witness red as specified:
  - C-W12's σ is masked by the plan's own Python re-read in C.2.
  - C-W24's σ is refused by `eh_episode_guard`.
  - C-W11's σ is masked by B's own precondition.
  - The details are in A10.
- Every "refused by an e2e?" answer is "No". I found no σ that C-W1, journey 1 or the living-loop stop test would refuse. These answers are predictions, though, and doctrine §3 step 4 requires running E\* on each σ. E\* is 200 tests after §8.9, not the three the plan consults (A12).
- **RED discipline.** Driving every witness through the incumbent `beat` signature and B-present names, never `handoff.sweep`, matches PR-82 ("zeroattemptB cut cannot be replaced bymissingimport/TypeError/invalidauthority") and CS:26. Making C-W15's 30-minute half an explicit `acceptance_` method matches PR-97. Measuring the other waits against the sealed 1800 s cap (`P/evals/run_evals.py:267`, `timeout=1800`) matches PR-97.
- The blanket sentence "run once on integrated B to record a meaningful RED" (plan:549) cannot hold for C-W12, C-W22 or C-W23(a)–(c). Their schedules need a performer that B does not have (a setup failure, which earns no RED by PR-82 and CS:26), or they exercise B's existing mirror, which is green on B (A11).
- **Tests after the fact (doctrine §4).** The plan orders witnesses before the C code (plan:549). Its "Not written" list (plan:591–594) declines witnesses that would bite no σ, which is doctrine-consistent. Two limits:
  - That list collides with contract §8's "All finite cases below are mandatory prospective members" for family 9's "stopped worker before … intent commit" and family 10's "Unknown receipt prevents next contact". The plan should name the collision rather than settle it silently (A13).
  - C-W12, C-W22 and C-W23(a)–(c) are witnesses of already-finished B code (A11).

## Mandate item 4 — scope, holds, founder questions, E-1

- **Inside the sixteen.** Cut C's planned edits are paths #2, #5, #7, #10, #11 and #15 (plan:499). #6 changes only if C-W23 finds a gap; #1 changes only through an adopted E-item amendment. All of these are inside PR-83's ceiling (C `PRESUMED_RULINGS.md` PR-83: "Extend PR81/82 ceiling to16paths by adding only db/apply_harness.py").
  - The only path outside the ceiling is SR-1 (`test_living_loop.py`), marked "scope RETURN … before editing" (plan:501–507).
  - SR-2 and SR-3 are conditional returns.
  - No planned edit touches the sealed 15 (the stop note's list, C `exchange/HANDOFF-2026-09-29-governed-handoff-stop.md:107`).
- **Holds (stop note:98–107) — respected.**
  - Fictional tenant and the concrete fake only. Pages are rows plus events, not messages (plan:447).
  - No E\* admission: FF-1 keeps the walking test outside E\* and brings it to him.
  - No PR, CI or merge sequencing: FF-2 is left to him, with commits kept local.
  - No sealed edit.
  - No real recipients, providers or egress.
- **FF-1, FF-2, FF-3 are named, not decided.** Each carries a first and a second recommendation and the reasoning (plan:621–635).
- **E-1 against `P/exchange/CHECKER_CHANGES.md`.**
  - The register's opening sentence: "Every change to a checker, gate, guard, workflow or `tools/` instrument that lands by the hand is entered here before it merges: what changed, why, the doors (one ordinary review; one door charged only with the bypass question), the revert command, the digest that told the founder."
  - An edit to an E\* test's expected list is a change to a checker by that sentence. By the register's own words, landing it needs five things: an entry before merge, one ordinary door, one bypass door, a revert command, and a digest line.
  - E-1's first recommendation ("record a scope extension …", plan:641) names none of the five. FF-3's first recommendation names only the two doors (plan:634).
  - Two further constraints bear on it:
    - The stop note's hold "Preserve formal CHECKER_CHANGES/E\*/ledger/floor/admission holds" (stop note:89). Under it, a register entry may itself be a held act, which is why FF-3 correctly stays his.
    - Contract §8 family 14 ("old test bodies/negative predicates unchanged", contract:151) and PR-81 ("Old126migrations and incumbent assertions/negative predicates remain"). Neither is cited by E-1 or FF-3.
  - Precedent, for the record: the two earlier additions to the same list — `e7cfdbb1` ("The stop list gains "terminal" after "chain"") and `13efd834` (workorder) — landed inside their feature commits. `grep -n 'test_living_loop\|stopped_before'` over `CHECKER_CHANGES.md` finds no entry for either.
  - (A2.)

## Mandate item 5 — the plan's own counts

- **Failure-mode rows.** `grep -c -E '^\| F[0-9]+ \|'` → 10 and `grep -c -E '^\| R[0-9]+ \|'` → 19, listed as F1–F10 and R1–R19. The plan's "29 rows: 10 + 19" is TRUE.
- **Witness rows.** `grep -o -E '^\| \*\*C-W[0-9]+'` lists 24: C-W2, 3, 4, 6–24, 27, 28. So "C-W2…C-W28 with C-W5/C-W25 absent" plus C-W26 folded into C-W3 is TRUE (27 − 3 = 24). The plan never states 24.
  - C-W5, C-W25 and C-W26 occur only at plan:589.
  - The plan says C-W5 and C-W25 are "listed below as not written", but the "Not written" list (plan:591–594) names failure ids (F2/F3, R14, R9/R16/R17), never C-W5 or C-W25. Which failure each absent number belonged to cannot be traced (A15).
- **Six paths.** #2, #5, #7, #10, #11, #15 = 6. TRUE at fa196756.
- **"Not written" list.** It names F2, F3, R14, R9, R16 and R17. R19 is also unwitnessed (plan:391, "not witnessed; see E-3") but is not in the list (A15).

## Mandate item 6 — where two makers would build two different things

For each place: what is ambiguous, then the reading the record supports.

1. **Where B's precondition is checked** (plan:170 "Run B only when …", plan:175 "[only if no attempt exists at index k]"). It could be read before the locks or after R(ep).
   - *Supported:* after R(ep). TC's U8 row (TC:32) says "Later acquire the normal serialization locks and independently read to resolve commitment; a still-running prior transaction must finish/refuse before choosing work".
   - This choice decides whether C-W11's σ can bite (A10).
2. **Whether the set-computing reads assert the tenant first.** These are the discovery SELECT, the episode SELECT and the owed-page SELECT (plan:130, 132, 439). The plan puts `assert_session_tenant` only inside P(t).
   - *Supported:* assert first, as `sweep_pages` does ("THE ONE GUARD, before any tenant-scoped read", `P/packages/spine/paging.py:102–106`). `tenancy.assert_session_tenant`'s docstring says the same (`tenancy.py:78–82`).
3. **What C-W13 asserts.** It says `errors['emergency_handoff']` "names `connection_contract`". `organ()` records `f"{type(exc).__name__}: {exc}"` (`worker.py:1667`), and `str(HandoffRefused)` is the message alone (`handoff.py:43–44`), so that string never contains `connection_contract`.
   - *Supported:* assert the class name and the message, or have the performer surface `.code`. The bytes make the plan's literal reading unsatisfiable (A6).
4. **Where per-episode refusals land.** They could go in the organ's `failures` (plan:67, 310) or in `beat`'s `errors`. The σ's of C-W10, C-W11 and C-W24 bite only if the witness asserts on `failures`.
   - *Supported:* `failures`, by the plan's own §3.7. The plan should say so in each row (A10).
5. **§3.6(d): does a successful binding continue to (h) in the same step?** The text says only "otherwise stop".
   - *Supported:* continue. The contract's "Actual worker order" says beat N+1 "can send", and C-W4 expects the receipt at N+1.
6. **§3.6(e) for `waiting_proof`.** Should manualization be skipped always (plan:312), or done when `eh_invalid_reason(OLD)` equals the true reason? The case is no ratified artifact at all, where the guard's `artifact_missing` is true. After E-2's amendment (adopted since, PR-113), the question widens.
   - *Supported:* manualize whenever the guard's computed reason is the true one. Contract §4 says discovery "records these reasons" (contract:65) (A7).
7. **C-W27's "the pending row cancelled".** The plan's B commits the INSERT, the claim and the permit together (plan:172–185), so a never-claimed pending row never exists after discovery.
   - The maker must pick the construction: a settled-pending row after D, or a B-fixture row. The plan does not say which (A10).
8. **C-W12's schedule.** Between lease expiry and permit expiry (both +10 s from two statements of one B transaction) the window is milliseconds. CS:50 says the naive schedule "cannot isolate this predicate".
   - *Supported:* a test-side delay between the claim UPDATE and the permit INSERT inside B, so that `enter_before` outlives the lease by seconds. The plan names no construction (A10).
9. **The child in C-W6 and C-W9.** The σ "after reconnect, enter any claimed row whose claimant equals this process's" needs a reconnect inside the child, but the plan re-raises a closed connection out of `beat` (plan:93). So the child must run `run_forever` (or two beats), and the plan does not say which.
10. **The database role handed to `beat`.** The plan never states one. C-W1 runs as `postgres` (`P/packages/spine/tests/db_util.py:27`, `handoff_fixture` at `test_governed_handoff.py:144`).
    - *Supported:* at least the race and contention witnesses run as `spine_app`. Contract §5 says "exercised as actual spine_app" and family 8 says "Lock timeout/deadlock as actual spine_app" (A8).
11. **The email leg with the fake in the seam (E-10).** The plan names this itself.
    - The record does not settle it. Contract §5 says both "Email and other organs remain independent" and "simultaneous ordinary SMS and fake handoff adapters is not claimed in this unit".

## BLOCKING

**B1. R5 and C-W16 get the outcome wrong for a freeze or cap change between B and C: the guards and the contract make it revalidation, not a manual reason and a cancelled row.**
- *What the plan says.* R5 (plan:377) lists "revocation, replacement, expiry, existing campus/global freeze, cap or graph change, or owner disable between B and C". Its expected state for all of them is "the claimed row goes to D (`not_seen` → `cancelled` under invalid authority); the episode is manual with the exact reason". C-W16 (plan:577) builds exactly the freeze case (a campus freeze via `notify.freeze.set_freeze` inside the `load_authority` barrier) and asserts "zero calls, a manual reason, the claimed row resolved by D".
- *What the bytes do.*
  - No freeze or cap reason exists: the `manual_reason` CHECK list has none (`0127:178`).
  - `eh_invalid_reason` has no freeze, cap or policy branch (`0127:1167–1185`); it returns a reason only for confirmation, an absorbing manual state, a missing, revoked, replaced or expired artifact, unavailable actors, the source, the graph release, or `human_relay`.
  - `eh_outbox_guard` refuses to settle to `cancelled` when that reason is NULL: `(NEW.state='cancelled' AND reason IS NULL)` → `eh_outbox_transition` (`0127:1254–1255`).
  - So under a freeze the fence refuses: `eh_entry_authority` from `eh_current_epoch`'s freeze predicate (`0127:448–450`), or `eh_entry_claim` on the pinned-epoch mismatch (`0127:1329–1332`). D can only settle the row to `pending` at g. The episode stays `queued` with no reason, and each later B refuses until the freeze lifts, after which a claim at g+1 proceeds.
- *What the contract says.* This is exactly its authoritative "Epoch drift before entry" paragraph (contract:195): "A harmless freeze/release/settings epoch drift requires a new claim generation, new current pinned epoch and new counted permit after authoritative not_seen … Invalid/revoked/expired authority makes the episode manual, not a new attempt." The plan's rule holds for revoke, replace, expiry, graph and owner (`artifact_revoked`, `artifact_expired`, `release_changed`, `owner_unavailable`). It is false for freeze, cap and policy drift.
- *Why it blocks.* Built as written, C-W16 reddens on a correct performer at its manual-reason assertion. The only "cures" available are a new freeze reason in 0127 or a performer that manualizes on a refused fence. Either makes a frozen campus's queued emergencies permanently manual, which contradicts the contract rule above. The fix is a plan correction:
  - split R5 into invalid-authority cases (manual plus `cancelled`) and drift cases (settle `pending` at g, stay `queued`, reclaim at g+1 once the drift is valid);
  - change C-W16's freeze assertions accordingly (zero calls; after lease expiry, `pending` at g with `recovery_completed`; no manual reason; after the freeze is lifted, `lease_reclaimed` at g+1 and one receipt).

**B2. R7 and C-W23(b) expect a confirmation between B and C to cancel a pending row. Between B and C the row is always `claimed`, and the guards turn it into `reconcile` with the recovery obligation held.**
- *What the plan says.* R7 (plan:379): "Confirm first: the SQL mirror sets `human_confirmed`, pending → `cancelled`; the fence refuses … zero calls". C-W23(b) (plan:584): "confirm between B and C: pending → `cancelled`, the fence refuses, zero calls".
- *Why no pending row exists at that point.* The plan's own B commits the attempt INSERT, the claim UPDATE (`pending→claimed`) and the permit INSERT in one transaction (plan:172–185).
- *What the bytes do.*
  - `eh_existing_fact_mirror` turns `claimed` into `reconcile`, not `cancelled`: `ELSIF box.state='claimed' THEN UPDATE … SET state='reconcile'` (`0127:1448`).
  - The episode's `human_confirmed` branch sets `recovery_pending` true when a claimed or reconcile row exists (`0127:943–944`).
  - The plan's own §4 paragraph (plan:345) states this correctly: "pending → `cancelled`, claimed → `reconcile`".
- *What the contract says.* §5 D (contract:94): "Manual confirmation cancels unentered attempts, while possible entries keep reconciliation obligations". §4's reconcile row (contract:75): "Human confirmation cancels future calls but leaves recovery_pending true".
- *Why it blocks.* A C-W23(b) built as written reddens on correct code at the outbox-state assertion. The plan then routes a C-W23 red into a product "cure": "if C-W23 finds a gap, the cure goes in this file" (`triage/release.py`, plan:487). That route would cancel a possibly-entered claim and drop the reconciliation obligation the contract keeps.
- *The fix is a plan correction.*
  - C-W23(b): the outbox is `reconcile` with P true, the fence refuses, zero calls. Its resolution is (d): lookup `not_seen` → `cancelled`, `recovery_completed`, P closes.
  - R7's "Confirm first" clause gets the same correction.

**B3. The episode selection lets absorbing episodes starve new emergencies: once 20 older ones exist in a tenant, a new emergency is neither dispatched nor paged, and no row names this.**
- *What the plan says.*
  - §3.1 step 3 (plan:132) selects `… WHERE tenant_id=%s AND (phase<>'human_confirmed' OR recovery_pending) ORDER BY coalesce(next_due_at, origin_at), origin_at, episode_id LIMIT %s` with the limit at `batch_limit` = 20. It cites "Contract §6: oldest due first, batch 20".
  - The owed-page predicate (plan:439) makes a queued episode at index 0 owed only once `first_deadline_missed_at IS NOT NULL`, and that is recorded only by step (b) of `step(ep)`.
- *Which episodes never leave the selection.*
  - Absorbing `manual_required` episodes: `source_incompatible`, `no_compatible_predecessor`, `artifact_missing`, `ladder_exhausted`, `outcome_unknown` and the rest. The guard creates the first three directly at discovery (`0127:780–790`). Their `next_due_at` is their origin, or NULL, which coalesces to the discovery time (`0127:776–777, 799`), so they sort oldest.
  - `waiting_proof` episodes that can never bind (E-2's case, and §3.6(d)'s "otherwise stop").
  - Every such episode stays in the set until a human confirms, and the per-tenant set only grows.
- *What follows.* With 20 of them in a tenant, no newer episode is ever passed to `step(ep)`. It is never dispatched. Its first deadline passes unrecorded. §6 therefore never pages it. `eh_page_guard` itself would admit that page (`first_due_at<clock_timestamp()`, `0127:1412`), but the plan's selection never asks for it.
- *How reachable this is.* Contract §8 family 11 names "backlog existing before configuration" as a mandatory case, and every source-incompatible (SMS-era) `contact_attempted` card becomes such an episode at its first discovery. So this is reachable on a campus's first beats.
- *What the contract says.* §6 says "sweep batch20 oldest **due** items" and "No silent drop … Overload queues visibly, pages overdue" (contract:108, 112). The plan's query is not "due items", and its consequence is the silent drop the contract forbids. No failure row and no witness names it; C-W21 uses 11 fresh queued episodes.
- *The fix is a plan correction.*
  - Select only actionable work, or order actionable before inert. Actionable means: due `queued`/`awaiting_human`, seam-manual with a fake present, `waiting_proof` with an eligible source, any `claimed`/`reconcile` row, an unrecorded passed first deadline, and a `discovery_only` origin.
  - Key the owed-page predicate on `first_due_at < clock_timestamp()` as the guard does.
  - Add a failure row and a witness: 20 absorbing episodes plus one new eligible one must still dispatch or page.

## Advisory

- **A1. The plan's basis predates PR-111, PR-112 and PR-113, and two of them change what it describes.**
  - Evidence: `wc -c C/exchange/PRESUMED_RULINGS.md` → 246,593 bytes (the plan read 237,658, plan:17), and the C tip is now `3387e31f` (plan:10 recorded `2471275d`).
  - PR-111 releases a cure of path #13 (`test_tenant_coherence.py`'s two anchors), so the plan's row 13 ("identical | none", plan:494) and its "other paths stay byte-identical to fa196756" (plan:499) go stale for #13. This is not a C change.
  - PR-112 adds a sixth 0127 cure (F2b: an unlocked pre-read in `eh_permit_guard`), which the plan's "five 0127 defects" (plan:21) does not count. `eh_permit_guard` belongs on the maker's re-read list.
  - PR-113 adopts E-1, E-2, E-3 and "E-4…E-11 as the plan's first recommendations" (E-8's included, see A3), and names FF-1 to FF-3 as his.
  - A citation slip in PR-113 itself, not in the plan: it quotes "never … fake backend wall clock" as contract §7. That sentence is contract §6 (contract:106); §7's is "never used for authorization or deadline compliance" (contract:118).
  - I read PR-111 to PR-113 for context only; they were outside my brief's range, and I did not door them.
- **A2. E-1 and FF-3 against `CHECKER_CHANGES.md`: the first recommendations meet none of the register's requirements.**
  - Adding `"emergency_handoff"` to an E\* test's exact list is a checker change by the register's opening sentence. Landing it needs a register entry before the merge, one ordinary door, one bypass door, a revert command and a digest line (item 4 above).
  - E-1's first recommendation names none of these. FF-3's names only the two doors.
  - Neither cites contract §8 family 14 ("old test bodies/negative predicates unchanged") or PR-81 ("incumbent assertions/negative predicates remain"). Both texts bear directly on SR-1, and the plan should quote them in FF-3.
  - The earlier precedent (`e7cfdbb1`, `13efd834`, each with no register entry) is worth putting beside the question for him.
- **A3. E-8's first recommendation amends the adopted contract; it is not only an engineering reading.**
  - The contract's appendix says "An accepted receipt missing this evidence is backend_conflict/manual" (contract:193) and names "manual release_changed/backend_conflict" as exact codes (contract:213).
  - PR-81 adopted the contract "including all authoritative appendices". Leaving `backend_conflict` unreachable and surfacing such a receipt as `outcome_unknown` amends that text.
  - The plan quotes the sentence, so nothing is hidden. But whoever adopts E-8's first recommendation should record it as an amendment of contract "Additive precision". PR-113 recorded it as an engineering reading.
- **A4. Plan:67's "`_log_beat` then logs it only when something moved" is false in its letter.**
  - `_log_beat` keeps any truthy value except a dict whose keys are a subset of `{"unconfigured"}` (`worker.py:2203–2205`).
  - A counts dict of zeros is truthy, so the new organ logs on every beat, as the incumbent `lifecycle` organ's `{"expired": n}` already does (`worker.py:712`).
  - Harmless in effect, but not a behaviour claim to carry forward.
- **A5. A missing failure mode for R18/C-W13: `_connection` does not see psycopg's per-connection `isolation_level`.**
  - psycopg starts every `conn.transaction()` with `BEGIN ISOLATION LEVEL …` when `conn.isolation_level` is set (`_connection_base.py:550–568`). `SHOW transaction_isolation` under autocommit (`handoff.py:185`) reports only the session default. B's own witness sets the GUC instead (`test_governed_handoff.py:650`).
  - So a caller with `conn.isolation_level` set to REPEATABLE READ or SERIALIZABLE passes `_connection`. Every guarded statement then refuses `eh_connection` through `eh_context` (`0127:258–262`), so no mutation and no accept occur.
  - Two effects remain:
    - D's `fake.lookup` (plan:276) runs under R(ep) before any guarded statement.
    - The refusals surface as per-episode `CheckViolation`s, not `connection_contract`.
  - Suggested fix: add `conn.isolation_level not in (None, READ_COMMITTED)` to the performer's entry check, and give C-W13 a case for it.
- **A6. C-W13's assertion that the organ error "names `connection_contract`" (plan:574) cannot pass as the code stands.**
  - `organ()` formats `f"{type(exc).__name__}: {exc}"` (`worker.py:1667`), and `HandoffRefused`'s `str()` is its message only (`handoff.py:43–44`: `super().__init__(message)`).
  - A correct performer that re-raises `_connection`'s refusal unchanged therefore fails this assertion. Assert the class and the message instead, or surface `.code` on purpose.
- **A7. A `waiting_proof` episode with no artifact at all is left `waiting_proof` forever, although `artifact_missing` is then true and the guard admits it.**
  - In the contract's normal two-beat flow (discovery before the fold) with no ratified artifact, §3.6(d)'s "otherwise stop" and plan:312's blanket exclusion leave the episode `waiting_proof` for good.
  - The guard's computed reason is `artifact_missing` (`0127:1172–1173`), which is then the truth, and contract §4 says discovery "records these reasons" (contract:65).
  - Journey 1 (E\*, no artifact) takes this path under C.
  - E-2's amendment (adopted in PR-113) makes plan:312's exclusion wrong as written; the plan should state the rule after the amendment.
  - Such episodes also add to B3's set of episodes that never leave the selection.
- **A8. The plan names no database role for any performer witness, though the contract requires `spine_app` for locks and contention.**
  - Contract §5 (contract:98): "PostgreSQL SHARE locking is to be exercised as actual spine_app with these grants … No claim that owner success proves app permission". Family 8: "Lock timeout/deadlock as actual spine_app".
  - C-W1 runs as `postgres` (`db_util.py:27`). §10.8 flags `ON CONFLICT` under `spine_app` as undetermined but plans no witness for it.
  - No production consequence today: the shipped worker's role is superuser (`worker.py:376–388`), and B already exercises the typed writes and the lock shape as `spine_app` (`test_governed_handoff.py:1513–1524`, among some 30 `SET LOCAL ROLE spine_app` sites).
  - Suggested fix: require at least C-W10, C-W11 and C-W17 to hand `beat` a session-level `spine_app` connection, using B's own idiom `make_conninfo(db_util.DSN, options='-c role=spine_app')` (`test_governed_handoff.py:398, 987`).
- **A9. Contract §8 variants with no C row or witness** (from contract:138–150). Each needs a row, or a stated reason: a named B structural witness, or no C σ to bite.
  - Family 1: "C first approved fake contact with exact artifact+deadline pair". No C witness asserts the governed fact's `first_due_at`/`first_deadline_met`, and the frozen C-W1 does not.
  - Family 6: "worker injected now has no authority"; the "forward jump".
  - Family 7:
    - the 9-reservation case of "9/10/11";
    - "concurrent workers" at the cap;
    - "accepted replay lookup" consumes no permit;
    - "oldest-first";
    - "cap-induced missed deadline retained".
  - Family 8: "replace", "existing … global freeze", "policy/cap/release/owner change". R5 lists them, but C-W16 builds only a campus freeze and a revocation.
  - Family 10: "historical acceptance then revoke, freeze, expiry" through the worker; C-W23(d) covers confirmation only.
  - Family 12: "confirmation versus … exhaustion".
- **A10. Several named σ's would not turn their witness red as specified.**
  - **C-W11.** Its σ (drop `AND state='pending'`) never executes if B's precondition is re-checked under R(ep): the loser sees `claimed` and skips. If the precondition is read before the locks, the loser's INSERT refuses `eh_attempt_slot` in the correct design too (`0127:1038–1040`), and that is recorded as a per-episode failure just like the σ's `eh_outbox_transition`. Either way the witness cannot tell σ from correct code.
  - **C-W12.** Its 0127 σ is masked by the plan's own C.2 Python re-read (`claimant==mine, lease_generation==g`, plan:226–227): the old claimant is refused in Python before `eh_validate_entry`. With two independent refusals, no one-hunk σ reddens it, so by doctrine §1 it asserts nothing as designed. Its schedule is also unspecified (item 6, point 8).
  - **C-W24.** Its σ ("advance immediately after a refusal") is refused by `eh_episode_guard`'s `moment<attempt.entry_at+interval '60 seconds'` (`0127:895–896`). The state does not change, so the σ bites only an assertion on `failures`.
  - **C-W10.** Its σ bites only through `failures`, and only when the loser reaches the conflict check within the 250 ms `lock_timeout`; otherwise both designs report `55P03` contention. The result is timing-dependent.
  - **C-W4.** Its second σ ("set origin_at from discovery time") is not in the performer's control: the INSERT guard derives `origin_at` (`0127:776`).
  - **C-W27.** Its construction presupposes a pending row that the plan's B never leaves (item 6, point 7).
- **A11. C-W12, C-W22 and C-W23(a)–(c) witness Cut B's finished code and cannot record a meaningful RED on integrated B.**
  - C-W12's and C-W22's σ's are in 0127. C-W23(a)–(c) exercise B's mirror and the incumbent route.
  - On integrated B:
    - C-W23(c) is green, because the mirror exists.
    - C-W12, C-W22 and C-W23(a) cannot reach their schedule without a performer. That is a setup failure, which earns no RED (PR-82; CS:26).
  - Replace the blanket sentence at plan:549 with, for each witness, the first assertion expected to fail on B.
  - Label these as CS's owed C-schedules of B code (CS:50–51), with their RED taken under the named σ.
- **A12. The "refused by an e2e?" column is checked against 3 tests, not E\*'s 200, and nothing has been run.**
  - The plan answers it against C-W1, journey 1 and the living-loop stop test only (plan:540, 560).
  - E\* is 200 tests after `TESTING_DOCTRINE.md` §8.9 ("E\* = 195 (§8.8) + 5 = **200**"). Several are driven by `beat` and now run the new organ: the living loop's `test_the_LOOP_ENDS_AT_RESOLVED…` (§8.7), eight `test_terminal_organ` tests (§8.8), and journeys 2 to 5 (§8.9).
  - Doctrine §3 step 4 requires running E\* on each σ, with run lines. The plan should say that the maker or the bypass door measures the column.
- **A13. The "Not written" list collides with the contract's mandatory list, and the plan does not say so.**
  - Contract §8 says "All finite cases below are mandatory prospective members" (contract:136). Family 9's "stopped worker before … intent commit" (F3) and family 10's "Unknown receipt prevents next contact" (R14) are in that list.
  - The plan declines both on doctrine grounds (no C σ). Under ruling 99 that is defensible, but the plan should name the collision and give its reason, not settle it silently.
- **A14. The settings table omits four keys and never discusses `queue_age_seconds`.**
  - The omitted keys are `artifact_validity_seconds`, `queue_age_seconds`, `rolling_window_seconds` and `fake_busy_timeout_ms`.
  - Contract §6 says "overdue page at first/next deadline and queue-age60s" (contract:108).
  - My reading is that queue age is subsumed: at index 0 a queued episode cannot age 60 s without passing origin+60 s, and at index > 0 the plan pages on `contact_index > 0`. The plan should say so.
- **A15. Minor citation and counting slips.**
  - Plan:11 says the 268-byte difference is "consistent with that one added header line". The header line is 286 bytes with its newline, plus a 1-byte blank line (`head -1 … | wc -c` → 286; `sed -n 2p … | wc -c` → 1). 268 fits only once the path substitution the header discloses is counted too.
  - Plan:388 says "`git grep -c -F clock_uncertain` … prints 0". `git grep -c` prints nothing on no match (exit 1 here); `grep -c` prints `0`. The substance is TRUE.
  - C-W5 and C-W25 are untraceable to any failure id, and R19 is missing from the "Not written" list (item 5).
  - "P" means both the prelude P(t) and TC's unresolved-intent P (e.g. plan:162, "refused while any claimed/reconcile row or P exists"). One of them should be renamed.
  - §10.14's untraced fixture is traced here. Journeys 3 and 5 both reuse `loop.LivingLoop.setUpClass` and `_beat` (`test_journey_3_recipient_guided.py:219, 222`; `test_journey_5_verifier_establishes.py:117, 120`). That fixture's connection is `psycopg.connect(db_util.DSN, autocommit=True)` (`test_living_loop.py:420`), so autocommit holds for both.
- **A16. TC U8 asks for the attempted ID to be kept in the invocation's evidence; the plan does not plan for it.**
  - TC U8 (TC:32): "Preserve the attempted ID in the invocation result/evidence."
  - The plan's U8 "records nothing" and re-raises on a closed connection (plan:212), so `beat` returns no result.
  - The attempted `attempt_id` should ride in the re-raised exception's message or in the log line.

## Could not verify

- **Nothing was run against a database.** B1, B2 and B3 are read from the SQL and Python at fa196756, not measured:
  - B1: the freeze path settling to `pending` and staying `queued`.
  - B2: `claimed` becoming `reconcile` on confirmation.
  - B3: starvation from absorbing episodes, and the missing page.
  - Also unmeasured: A5 (the `isolation_level` path), `INSERT … ON CONFLICT DO NOTHING` under FORCE RLS or `spine_app`, and every σ bite in A10. Each is reasoned from the cited lines.
- **The post-cure 0127 was not seen.** That covers makers 4652/4653, including PR-112's F2b. Every 0127 line I cite is fa196756's. If a cure touches `eh_invalid_reason`, `eh_outbox_guard`, `eh_existing_fact_mirror` or `eh_episode_guard`'s manual branch, B1 and B2 must be re-read against the integrated source. PR-109's text says the 4653 mirror covers only pending rows ("claimed→reconcile under invalid authority is out of scope"), which leaves B2's premise intact.
- **Not run: journey 1, the living loop, and the rest of E\* under C;** likewise the walking test's RED on integrated B (plan §10.2–3).
- **Not established:**
  - whether C-W12's schedule, or the lost-ACK wrappers of C-W6/C-W9, can be built;
  - the fixture's `deadlock_timeout`;
  - clock skew between the Docker VM and the host (E-3).
  PR-113 records one probe of that skew. I did not repeat it.
- **Not re-derived:** the contract's pre-landing identity `b97f700b` (as the plan also says).
- **"Refused by an e2e?"** My agreement that no answer should be "yes" is a reading, not an E\* run on any σ.
- **Effort:** I ran at my defined effort (xhigh). The brief notes the founder asked for high.

REFUSED
