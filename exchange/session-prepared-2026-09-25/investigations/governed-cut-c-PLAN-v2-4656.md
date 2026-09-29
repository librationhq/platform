# Cut C performer plan — v2, a complete re-issue after door 4659's refusal (INVESTIGATOR 4656, report-only)

*Written incrementally, 2026-09-29. Investigator 4656, Claude Opus 5.5, run at its defined effort (xhigh; the brief notes the founder asked for high).*

- **Report-only:** no edit, no database, no Docker, no SQLite write, no network, no agent.
- **v1** (`…/scratchpad/4656/C-PLAN.md`, 103,618 bytes) stays untouched. This file replaces it in full; nothing here relies on v1's text.
- **Door 4659's report** (`…/scratchpad/4659/REPORT.md`) was read whole before a line of this file was written.
- **What this file is:** a plan, not a measurement of anything it proposes.

**Names used below.**
- `PRE(t)` is the prelude and `ROWS(ep)` the row locks (v1 called them P and R).
- **P** always means TC's unresolved-intent predicate, projected as `recovery_pending` (A15).

## Changes from v1

| finding | what door 4659 found (its words, at most 15) | what v2 changes | where in v2 |
|---|---|---|---|
| **B1** | "the guards make it a revalidation" | R5 split into two failure rows. **R5a**, invalid authority (revoke, replace, expiry, graph release change, actors unavailable, source change): manual with the exact reason, the claimed row `cancelled` by D. **R5b**, drift (campus freeze incl. the first INSERT, global freeze, cap change): the fence refuses, D settles `pending` at g with `recovery_completed`, the episode stays `queued` with no reason, B is held while the drift lasts, and a later B reclaims at g+1. C-W16 is rewritten for both sets and both orders | §3.4 (holds), §3.5 (fence refusal), §4 (U5/S4a, U6/S4c), §5 R5a/R5b/R6, §6, §8 C-W16 |
| **B2** | "the mirror turns it into `reconcile`" | R7 "confirm first" and C-W23(b) now say: the row is `claimed`; confirmation makes it `reconcile` with P held; the fence refuses; D resolves by lookup (`not_seen` → `cancelled`, `recovery_completed`, P closes). The v1 route "the cure goes in `release.py`" is **deleted**: `release.py` stays byte-identical, and a C-W23 red is diagnosed to the performer or to a reviewed 0127 unit, never to a change that cancels a possibly-entered claim | §4 closing paragraph, §5 R7, §7 row 6, §8 C-W23 |
| **B3** | "a new emergency is neither dispatched nor paged" | The single `LIMIT 20` episode query is replaced by **five bounded passes over actionable work only**: discovery, state (2a/2b), recovery/restoration, dispatch, pages. Each pass predicate mirrors the guard it feeds, so every selected row can move. Inert episodes (absorbing manual, confirmed without P, awaiting-fold `waiting_proof`) are never selected. The owed-page predicate is now `eh_page_guard`'s own: `phase='manual_required' OR first_due_at < clock_timestamp()`. New failure row **R20** and witness **C-W29** (twenty absorbing episodes plus one new eligible one: it is dispatched in its beat, and paged when overdue) | §3.1, §3.3, §5 R20, §6, §8 C-W29 |
| **A1** | "The plan's basis predates PR-111, PR-112 and PR-113" | Basis moved to the integrated tip `ce911f40`; record checkout at `3301f44f`, PR-111…PR-115 read. Every cited 0127 function was re-read there, with a table of what changed (§0.1). PR-114's pending `handoff.py` cure by maker 4660 is named as a sequencing input | §0, §0.1, §7, §9.2 E-13 |
| **A2** | "the first recommendations meet none of the register's requirements" | E-1 and FF-3 now carry the register's five requirements, contract §8 family 14 and PR-81's words, and the two precedent commits `e7cfdbb1` (`"terminal"`) and `13efd834` (`"workorder"`), each verified to add one element with no register entry | §9.1 FF-3, §9.2 E-1 |
| **A3** | "E-8's first recommendation amends the adopted contract" | Recorded as decided by PR-115: E-8 takes the second recommendation, built in the 0127 amendment unit, not by the C maker. One question for that unit is named: the fake returns `conflict` for a receipt lacking entry evidence, so where is the distinction drawn? | §9.2 E-8 |
| **A4** | "`_log_beat` then logs it only when something moved" is false | Corrected: a counts dict is truthy, so the organ logs every beat, as `lifecycle` already does | §1 |
| **A5** | "`_connection` does not see psycopg's per-connection `isolation_level`" | The performer's entry refuses `conn.isolation_level` other than `None`/`READ_COMMITTED` before `_connection`; C-W13 gains that case | §2, §8 C-W13 |
| **A6** | "cannot pass as the code stands" | C-W13 asserts the class name and the exact message (`organ()`'s format), not the code | §8 C-W13 |
| **A7** | "is left `waiting_proof` forever" | Rule after the E-2 amendment: manualize a `waiting_proof` episode whenever the guard's computed reason is the true one, including `artifact_missing` when the tenant has no artifact head at all | §3.1 pass 2a, §3.3, §9.2 E-2 |
| **A8** | "names no database role for any performer witness" | C-W10, C-W11 and C-W17 hand `beat` a session-level `spine_app` connection built with B's own `make_conninfo(db_util.DSN, options='-c role=spine_app')` | §8 |
| **A9** | "Contract §8 variants with no C row or witness" | A row or a stated reason for every variant the door lists | §8.3 |
| **A10** | "Several named σ's would not turn their witness red" | C-W11's σ replaced (read B's precondition before `ROWS(ep)`). C-W12 dropped with its reason. C-W24's σ replaced (skip the advance after a refusal). C-W10 made deterministic by a test-side pause. C-W4's second σ dropped. C-W27 given a construction. Each row names whether it asserts on `failures`, on `errors` or on state | §8.2 |
| **A11** | "cannot record a meaningful RED on integrated B" | Each witness names the first assertion expected to fail on integrated B. C-W22 and C-W23(a)–(c) are labelled witnesses of B or incumbent code, with their RED taken under the named σ | §8.2 |
| **A12** | "checked against 3 tests, not E\*'s 200" | Stated: the maker or the bypass door measures that column by running E\* (200 tests after TESTING_DOCTRINE §8.9) on each σ, with run lines. The plan's "No" is a prediction | §8.1 |
| **A13** | "collides with the contract's mandatory list" | Named, with reasons. F2/F3 (family 9) and R14 (family 10) are carried as extra assertions inside witnesses that bite other σ's (C-W7, C-W20), disclosed as having no σ of their own | §8.4 |
| **A14** | "omits four keys and never discusses `queue_age_seconds`" | All 14 keys listed; the queue-age subsumption stated | §6 |
| **A15** | "Minor citation and counting slips" | The 268-byte arithmetic restated honestly; `grep -c` (not `git grep -c`); C-W5/C-W25 and R19 traced; P/PRE renamed; the journeys 3/5 fixture traced | §0, §5, §8, §10 |
| **A16** | "does not plan for" keeping the attempted ID | On U8 the performer logs the attempt id and generation (a record id, never a person) and re-raises with them in the message | §3.4 |

**Orchestrator decisions reflected (C `exchange/PRESUMED_RULINGS.md` PR-113, PR-115), not re-decided here.**
- **E-1:** a 17th path, recorded before any worker edit, landing with the register's five things.
- **E-2 and E-3:** a reviewed 0127 amendment unit, source-first.
- **E-8:** the second recommendation (`backend_conflict` reachable), built in that same amendment unit.
- **E-4…E-7 and E-9…E-11:** the v1 first recommendations.
- **FF-1…FF-3:** his, in one batch.

v2 adds new items for the amendment unit (E-2's artifact side, E-12) and one sequencing item (E-13). §9.2 names them; nothing is decided for him.

---

## 0. Basis (pinned, verified before use)

| Input | Identity | Command |
|---|---|---|
| Integrated product tree I (detached, read-only worktree `integrated-ce911f40`) | HEAD `ce911f40d3ffa47e56d1c5d1e768f2dca62046a7`; `git status --short` printed 0 lines | `git -C "$I" rev-parse HEAD`; `… status --short \| wc -l` |
| Record checkout C (`claude-continuation-20260923`) | HEAD `3301f44f92d9798d9e4e50a16f96b3cb8e04e169` | `git -C "$C" rev-parse HEAD` |
| C/exchange/`PRESUMED_RULINGS.md` | 253,257 bytes, sha256 `d9c78aa2…6bde`; PR-81…PR-115 read in the file (PR-111…PR-115 are new since v1) | `wc -c`; `shasum -a 256` |
| The six record documents (contract, GD, TC, SI, CS, frontier) | sha256 prefixes unchanged from v1: `c1dffc8e…`, `ae8a38bf…`, `2fdab1e0…`, `6da52fda…`, `152e26da…`, `b992c316…` | `shasum -a 256` |
| Door 4659's report | 44,925 bytes, sha256 `413fe4eb35e0c603…` | `wc -c`; `shasum -a 256` |
| I's `0127_governed_emergency_handoff.sql` | 1,968 lines, sha256 `5325bca19fdcd7da…` | `wc -l`; `shasum -a 256` |

**The contract's landed copy (A15).**
- It is 58,645 bytes; PR-81 names the adopted text as "58377-byte contract b97f700b", a difference of 268 bytes.
- Its first line (the landing disclosure) is 286 bytes with its newline, and the second line is a 1-byte blank (`head -1 … | wc -c` → 286; `sed -n 2p … | wc -c` → 1): 287 bytes added.
- The disclosed substitution of one account-name path by `~` removes bytes elsewhere.
- I did not reconcile the arithmetic to the byte and did not re-derive `b97f700b`. v1's "consistent with that one added header line" is withdrawn.

**What changed from the last full-oracle baseline to I.**
- `git -C "$I" diff --stat 76ba356a… ce911f40` lists **13** changed paths (definition: any byte difference between the two commits). They are v1's twelve plus `packages/spine/tests/test_tenant_coherence.py` (PR-111's census cure).
- `git -C "$I" diff --stat 76ba356a… ce911f40 -- packages/spine/worker.py packages/spine/triage/release.py packages/spine/paging.py` prints nothing. **The three Cut C product paths are still byte-identical to 76ba356a.**
- Of PR-83's 16 paths, 13 are touched at I and 3 are not.
- From `fa196756` to `ce911f40` only four paths changed: `ARCHITECTURE_MAP.md`, `0127`, `tests/test_migrations.py`, `tests/test_tenant_coherence.py` (`git -C "$I" diff --stat fa196756 ce911f40`). `triage/handoff.py`, `triage/handoff_fake.py`, `worker.py`, `paging.py`, `triage/release.py` and both governed test modules are byte-identical between the two (the same command restricted to them prints nothing).

**Not yet in I.** PR-114 releases maker 4660's cure of `triage/handoff.py`: the revocation replay must return the original committed bytes. It lives on its own branch off the integrated tip and is not in `ce911f40` (`git -C "$I" log --oneline -6` shows no such commit). Cut C also edits `handoff.py`, in different functions, so the C maker bases on whichever tip carries 4660's cure once it is integrated (E-13).

### 0.1 Every 0127 function this plan cites, re-read at `ce911f40` — what changed since fa196756

Source: `git -C "$I" diff fa196756 ce911f40 -- db/migrations/0127_governed_emergency_handoff.sql`, read whole. It has seven `@@` hunks (`… | grep -c '^@@'` → 7), and they touch four existing functions, one new function and its trigger. Every function not named here is byte-identical to fa196756.

| function / trigger | change at ce911f40 | what it means for Cut C |
|---|---|---|
| `spine.eh_episode_guard` | `predecessor_seq` joins the UPDATE immutable set (`eh_episode_immutable`) | none for the performer, which never writes `predecessor_seq` |
| `spine.eh_attempt_guard` | the UPDATE immutability check (`eh_attempt_immutable`) now runs **before** the episode lookup | a moved `episode_id` is named `eh_attempt_immutable`; the performer's typed writes never move identity |
| `spine.eh_permit_guard` | F2b (PR-112): an **unlocked pre-read** of the outbox state, refusing `eh_permit_claim` when it is not `claimed` (a missing row too), **before** `eh_current_epoch` | In B, the permit INSERT follows the claim in the same transaction, so the pre-read sees `claimed`. A permit asked for on an unclaimed row now refuses `eh_permit_claim` before authority is read |
| **new** `spine.eh_episode_mirrors()` + trigger `zz_eh_episode_mirrors` (AFTER UPDATE on `emergency_handoffs`, ENABLE ALWAYS) | when an episode **newly** enters `manual_required` with a reason other than `adapter_missing`/`backend_unavailable`, every **pending** outbox row of the episode becomes `cancelled`. Its comment: "a claimed row under invalid authority … is unmirrored" | A′ manualization now cancels pending rows by itself (the v1 dependency on PR-109's 4653 cure is met). A **claimed** row under invalid authority stays `claimed` and is resolved by D (lookup → `cancelled`); R5a relies on this |
| `spine.eh_staging_guard` | UPDATE/DELETE of a staged `redirect.handoff_progress` row refuses `eh_progress_binding`; other guarded proofs keep `eh_proof_immutable` | none for the performer, which never updates or deletes staged rows |
| `eh_lock_authority`, `eh_current_epoch`, `eh_validate_entry`, `eh_receipt`, `eh_observation`, `eh_outbox_guard`, `eh_invalid_reason`, `eh_budget`, `eh_existing_fact_mirror`, `eh_attempt_mirrors`, `eh_contact_payload`, `eh_page_guard`, `eh_page_fact`, `eh_validate_capture`, `eh_predecessor`, `eh_artifact_proof`, `eh_authority_actors` | **unchanged** (outside every hunk) | v1's readings of them stand, and the door re-derived them (its mandate item 1) |

**Vocabulary.**
- *Contract* = E/makers/`governed-handoff-CONTRACT-4650.md`, where E = C/`exchange/session-prepared-2026-09-25`. §n is its section; "Additive precision" and "Final source corrections" are its authoritative appendices.
- *GD* = GUARD-DESIGN.md; *TC* = TRANSITION-CORRECTION.md (rows U0–U8, S1–S5; "R1 final operation-name correction"); *SI* = SOURCE-INTERFACES.md; *CS* = COVERAGE-AND-SCHEDULES.md.
- Product paths are relative to I.
- "The walking test" = `packages/spine/tests/test_governed_handoff.py` :: `GovernedHandoffCutBWalking.test_cut_b_ready_folded_authority_requires_first_fake_receipt`.

---

## 1. Where the performer sits in `worker.beat`

**Incumbent order, by `organ()` name, in `packages/spine/worker.py::beat`** (byte-identical to 76ba356a at I; door 4659 re-derived the order in its item 1(a)):

| # | organ | function | seam gate |
|---|---|---|---|
| 1 | `understanding` | `_understand` | the `understanding` bundle |
| 2 | `lifecycle` | `_expire` | none |
| 3 | `dispatch` | `_dispatch` (arm, `run_send`, `release_deferred`; the email seam rides inside) | `adapter`, seam_name "adapter (the SMS seam — no provider exists at T0)" |
| 4 | `last_inch` | `_sweep` | none |
| 5 | `chain` | `_seal` → `store.fold.fold_staging` (+ anchoring if `sign`) | none |
| 6 | `terminal` | `_terminal` | `trusted_ca_pem` when `sign` is set |
| 7 | `ratified` | `_route_ratified` | `window_at` |
| 8 | `workorder` | `_draft_work_orders` | none |
| 9 | `stale` | `escalation.sweep_stale` | none |
| 10 | `page` | `paging.sweep_pages` | `window_at` |
| — | not an organ | `_mark_beat` | — |

**Where Cut C goes.** One **bare top-level statement** `organ("emergency_handoff", lambda: sweep(…))`, immediately before `organ("understanding", …)`:
- **No seam argument and no seam_name**, so it runs on every beat.
- The name must be a literal in a bare statement: `ARCHITECTURE_MAP.md`'s own reading rule reads organs only as "a bare top-level `organ("<literal name>", …)` statement of `beat()`".
- The chain organ stays where it is; the performer never calls `fold_staging`.

**Do the stop note and the contract agree? Yes.**
- The stop note (C `exchange/HANDOFF-2026-09-29-governed-handoff-stop.md`, item 6): "before understanding in `worker.beat`; keep fold at its incumbent later place".
- Contract §5: "The handoff organ calls the new performer even when adapter=None".
- Contract "Additive precision", *Actual worker order*: "immediately before the incumbent understanding organ"; "Do not move the existing late chain organ or call fold".
- "Final source corrections": `organ('emergency_handoff', fn)` "has no seam_name gate".
- **Consequence:** a callback committed in beat N is discovered in N as `waiting_proof`, folded later in N, and sent in N+1. In the walking test the fold precedes the beat, so A→B→C happen in its one beat (§3).

**Recognising the concrete fake through the existing seam**, in `beat` before the organs:
```python
handoff_fake = adapter if type(adapter) is GovernedHandoffFake else None   # exact class; never adapter.wire
sms_adapter = None if handoff_fake is not None else adapter
```
- A subclass or a look-alike carrying `wire = "governed_handoff_fake"` is **not** recognised. It goes to the ordinary path, where a `GovernedHandoffFake` subclass's inherited `send` raises `SendRefused`. Contract §5: "recognized by concrete type, not a caller-controlled wire string".
- The performer receives `handoff_fake` (or `None`) and `claimant`, **never `now`**. Contract §6: decisions use `clock_timestamp()`, "never worker `now`".

**What the ordinary SMS organ sees.** `organ("dispatch", lambda: _dispatch(…, adapter=sms_adapter, …), sms_adapter, <incumbent seam_name>)`. With the fake in the seam, `organ()`'s own gate returns `{"unconfigured": "adapter (the SMS seam — no provider exists at T0)"}` and `_dispatch` never runs. Every other adapter value reaches `_dispatch` exactly as today.

The email leg, which rides inside `_dispatch`, also does not run on such a beat. That is the incumbent `adapter=None` behaviour, adopted as E-10's first reading (PR-113). The contract's "Email and other organs remain independent" is read as "their code is unchanged".

**Stop and world behaviour are inherited.**
- `organ()` checks `_stop_requested()` before starting the organ.
- It raises `OperationalError` when `conn.closed`.
- Inside the performer, a per-episode refusal is recorded and the passes continue; a closed connection re-raises at once.

**The return — counts and record ids, never a person.**
- The shape: `discovered, bound, prepared, claimed, entered, accepted, refused, unknown, recovered, settled, cancelled, restored, advanced, exhausted, deadline_missed, manual:{reason:n}, held:{drift:n, cap:n}, contention, over_budget, failures:[{episode_id, error}], pages:{sent, unconfigured, stale}`.
- **Correction of v1 (A4):** `_log_beat` keeps every truthy value except a dict whose keys are a subset of `{"unconfigured"}`. A dict of counts is truthy, so this organ's value is logged on **every** beat, as `lifecycle`'s `{"expired": n}` already is. Harmless, and stated as such.

---

## 2. The connection contract, in psycopg terms

**Library.** CI pins `psycopg[binary]==3.3.4` (`.github/workflows/ai-code-gates.yml`, the pip line). The statements below come from reading that version's installed source: `transaction.py`, and `_connection_base.py` (`_get_tx_start_command`, `isolation_level`, `read_only`). Nothing ran against a database.

**The performer's entry, in order, before any SQL:**
1. **New in v2 (A5):** `if conn.isolation_level not in (None, psycopg.IsolationLevel.READ_COMMITTED): _fail("connection_contract", "This act requires READ COMMITTED.")`.
   - Why: psycopg's `_get_tx_start_command` builds `BEGIN ISOLATION LEVEL <level>` from the per-connection `isolation_level`, and `SHOW transaction_isolation` under autocommit reports only the session default. So `_connection` alone would pass a connection whose every `conn.transaction()` begins REPEATABLE READ or SERIALIZABLE.
   - The guards would then refuse `eh_connection` statement by statement (`eh_context`), but only *after* D's `fake.lookup` had already run under `ROWS(ep)`, and the refusals would surface as per-episode `CheckViolation`s.
   - It is an attribute read and sends no SQL.
   - It lives in the performer's entry, not in `_connection`, because `_connection` is shared by B's producer routes.
2. `handoff.py::_connection(conn)`, reused unchanged:
   - `conn.closed or not conn.autocommit or conn.info.transaction_status != psycopg.pq.TransactionStatus.IDLE` → `_fail("connection_contract", "This act requires an idle autocommit connection.")`;
   - then `SHOW transaction_isolation` must be `read committed`, else `_fail("connection_contract", "This act requires READ COMMITTED.")`.
   - The status checks are attribute reads. The SHOW runs only once no caller transaction is open.

*Optional, not required by the contract:* `conn.read_only`. A read-only connection is refused by PostgreSQL at the first write, or at `eh_validate_entry`'s `SELECT … FOR UPDATE`, before any accept. The maker may fold it into check 1 for a cleaner refusal.

**The exception raised on refusal:** `HandoffRefused` (a `ValueError` subclass; `code='connection_contract'`, status 409). Its `str()` is the message only (`HandoffRefused.__init__` passes `message` to `ValueError`). So `beat`'s `organ()` records exactly `"HandoffRefused: This act requires an idle autocommit connection."` or `"HandoffRefused: This act requires READ COMMITTED."`, and C-W13 asserts those strings (A6).

**No caller work is committed or rolled back.** Every refusal fires before `conn.transaction()` is entered, so psycopg sends no BEGIN, COMMIT, ROLLBACK or SAVEPOINT on the caller's behalf. An `INTRANS` caller keeps its open transaction exactly as it was. B's `GovernedHandoffCutBProducer.test_connection_modes_refuse_without_changing_caller_transaction` shows this for the producer; the performer's own witness is C-W13.

**Tenant context — asserted before every set-computing read, too (the door's item 6, point 2).**
- Each pass's selection SELECT runs on a cursor that first calls `tenancy.assert_session_tenant(cur, tenant_id)`, as `sweep_pages` does ("THE ONE GUARD, before any tenant-scoped read").
- Each transaction's `PRE(t)` calls it again.
- Each 0127 guard calls `spine.eh_context(t)`, which refuses a tenant mismatch (`eh_tenant_context`) or a non-READ-COMMITTED isolation (`eh_connection`).

**Every internal transaction is top-level.**
- Each is `with conn.transaction():` on the autocommit connection. For an outer transaction, psycopg's `Transaction._get_enter_commands` sends the start command, a real `BEGIN`.
- No savepoint is ever used as a durable boundary. Contract §5 B: "A savepoint is never sufficient".
- SQL enforces the same independently: `eh_validate_entry` refuses `eh_committed_intent` / `eh_committed_permit` when `prepared_xid` / `issued_xid` equals the current top-level `pg_current_xact_id()`.

**No second connection** (Contract §5: "No independent privileged connection is opened by the performer"). `load_authority` runs on the same `conn` in its own top-level transaction.

**After every block** the connection is `IDLE` (normal exit, or a server error psycopg rolled back) or `closed`. After any exception the performer checks `conn.closed` and re-raises at once if it is set.

---

## 3. The durable sequence A–D as top-level transactions

### 3.0 Building blocks (reused; none new)

**`PRE(t)`, Contract §5 lock steps 1–7 plus the timeouts and enclosure checks.** It is `handoff.py::_start(cur, t)` followed by `LOCK TABLE spine.emergency_handoff_heads IN SHARE MODE` and `LOCK TABLE spine.emergency_handoff_revocations IN SHARE MODE`, which is exactly `load_authority`'s prelude and exactly what `spine.eh_lock_authority(t)` takes. `_start` does, in this order:
- `assert_session_tenant`;
- `SET LOCAL TIME ZONE 'UTC'`;
- **`SET LOCAL lock_timeout = '250ms'`**;
- **`SET LOCAL statement_timeout = '2000ms'`**;
- SHARE on `emergency_handoff_settings`, `send_policy`, `tenant_send_freeze`, `releases`, `graph_releases`, `operators`, `tenants`;
- the synthetic check (`not_fictional`);
- the exact settings check (`configuration_missing`).

Door 4659 re-derived this in its item 1(d).

**`ROWS(ep)`, steps 8–10.** In this order:
1. `SELECT 1 FROM spine.cards WHERE tenant_id=%s AND card_id=%s FOR UPDATE`.
2. `SELECT 1 FROM spine.emergency_handoff_heads WHERE tenant_id=%s FOR UPDATE`.
3. The episode, outbox and attempt rows, `FOR UPDATE`.

That is the order `eh_current_epoch` and `eh_validate_entry` take, so the guards re-take held locks and add no edge.

**One episode per top-level transaction, always.** Two locks cross episodes, both per tenant and always taken at a fixed position:
- the head row (step 9), before the episode's own rows;
- the tenant row that `eh_budget` locks `FOR UPDATE`, after them.

Two workers therefore serialize and cannot form a cycle. The disclosed cost (Contract §5, "disclosed T0 cost"): a fence holds the head row through its callback, so there is **one fence at a time per tenant**. A concurrent discovery or B waits up to 250 ms, then reports `55P03` contention.

**Every choice is read under the locks it acts on** (door 4659, item 6 point 1; TC U8: "Later acquire the normal serialization locks and independently read"). A pass's SELECT only nominates episodes. Each transaction re-reads its episode's rows after `ROWS(ep)` and does nothing if the row no longer qualifies.

### 3.1 The sweep: five bounded passes over actionable work only (B3)

`sweep(conn, *, tenant_id, fake, claimant) -> dict` runs the §2 entry checks, then the passes below, in order.
- Each selection is a plain SELECT on a cursor that has first called `assert_session_tenant`.
- Each nominated episode is handled in its own transaction(s), isolated per episode.
- `LIMIT` is the settings row's `batch_limit` (20).
- **No pass selects an inert episode.** Inert means: an absorbing `manual_required` episode with nothing to record, a `human_confirmed` episode without P, a `waiting_proof` episode waiting for a fold, or a claimed row inside its live lease.

**Pass 1 — discovery (A).** `SELECT c.card_id FROM spine.cards c WHERE c.tenant_id=%s AND c.overlay='contact_attempted' AND NOT EXISTS (SELECT 1 FROM spine.emergency_handoffs h WHERE h.tenant_id=c.tenant_id AND h.card_id=c.card_id) ORDER BY c.created_at, c.card_id LIMIT %s`
- Only `contact_attempted` cards are nominated. Episodes are unique per card, and a discovered `engaged` card would be absorbed as `no_compatible_predecessor` before its deflection renders. Contract §1 makes `engaged`-only cards "visible exclusions".

**Pass 2a — episodes whose state the guard can move now.** `WHERE h.tenant_id=%s AND h.phase<>'human_confirmed' AND (` any of these arms `)`, ordered by `coalesce(h.first_due_at, h.origin_at), h.origin_at, h.episode_id`, `LIMIT 20`:
- **(bind)** `h.phase='waiting_proof'` AND `spine.eh_predecessor(h.tenant_id,h.card_id)->>'status'='eligible'` AND the tenant's head artifact satisfies exactly the predicate `eh_episode_guard` checks on `waiting_proof→queued`:
  - `spine.eh_artifact_proof(x)='sealed'`;
  - `x.expires_at>clock_timestamp()`;
  - `x.mode='fake_auto'`;
  - no revocation row;
  - `spine.eh_authority_actors(x, coalesce(h.owner_operator_id, x.owner_operator_id))`.
- **(truthful manual, `waiting_proof`)** The guard's computed reason is the true one (A7; §3.3 below). Before the E-2 amendment lands, this arm is **only** `NOT EXISTS (SELECT 1 FROM spine.emergency_handoff_heads hd WHERE hd.tenant_id=h.tenant_id)`: no artifact head at all, so `eh_invalid_reason`'s `artifact_missing` is true. After it lands, the arm adds the amended reasons (§9.2 E-2).
- **(invalid authority, live phase)** `(h.phase IN ('queued','awaiting_human') OR (h.phase='manual_required' AND h.manual_reason IN ('adapter_missing','backend_unavailable')))` AND `spine.eh_invalid_reason(h)` is non-null and not `human_confirmed`.

*Why every arm drains:* each mirrors the admission of the guard branch it feeds, so a nominated row makes its transition and leaves the arm.

**Pass 2b — records owed once.** Same shape, `LIMIT 20`, with these arms:
- **(age)** `h.first_due_at < clock_timestamp() AND h.first_deadline_missed_at IS NULL AND NOT EXISTS (SELECT 1 FROM spine.emergency_handoff_attempts a WHERE a.tenant_id=h.tenant_id AND a.episode_id=h.episode_id AND a.outcome='accepted' AND a.entry_at<=h.first_due_at)` — the guard's own `deadline_missed` predicate;
- **(S1)** `h.origin_basis='discovery_only' AND (spine.eh_predecessor(h.tenant_id,h.card_id)->>'origin_at')::timestamptz < h.origin_at` — the guard's `origin_corrected` predicate.

Each nominated row is written once and leaves the arm. They are kept apart from 2a so a flood of old records cannot delay a binding.

**Pass 3 — recovery and restoration (D; S2).** `WHERE h.tenant_id=%s AND (` any of these `)`, `LIMIT 20`:
- **(expired claim)** a `claimed` row with `lease_expires_at <= clock_timestamp()`;
- **(reconcile, fake present)** a `reconcile` row whose `lease_expires_at` is NULL or `<= clock_timestamp()`, only when `fake` is present. The mirror and the uncertainty paths keep the old lease on a `reconcile` row, and `eh_attempt_guard` refuses a `not_seen` append while it is live; a known receipt found a few seconds later loses nothing;
- **(restoration, fake present)** `h.phase='manual_required' AND h.manual_reason IN ('adapter_missing','backend_unavailable') AND NOT h.recovery_pending AND NOT EXISTS (accepted attempt)`, only when `fake` is present.

Ordering: **fresh first**. Episodes whose last recorded lookup is still `unavailable`/`conflict` sink behind the rest (`ORDER BY <that flag> ASC, h.origin_at, h.episode_id`), so a backend that stays down cannot starve a newly crashed dispatch. Without a fake, only expired `claimed` rows are nominated. They are marked once (U1) and then leave the pass, because a `reconcile` row is not nominated without a fake. Recovery runs **before** dispatch, so an episode settled to `pending` this beat can be reclaimed this beat.

**Pass 4 — dispatch (B, C) and the ladder.** `WHERE h.tenant_id=%s AND h.phase IN ('queued','awaiting_human') AND NOT h.recovery_pending AND h.next_due_at <= clock_timestamp() AND NOT EXISTS (… o.state IN ('claimed','reconcile'))`, then `ORDER BY h.next_due_at, h.origin_at, h.episode_id LIMIT 20`. This is Contract §6's "sweep batch20 oldest due items" with its `(due_at, origin_at, episode_id)` order.
- `queued` → B → observed ACK → C (or A′ `adapter_missing` when there is no fake, or the pinned store is another).
- `awaiting_human` → A′ advance, or `ladder_exhausted` at the last index.
- Rows held by drift or cap stay nominated. Under drift every due row is equally held. Under cap, oldest-first is the contract's rule. Paging does not depend on this pass.

**Pass 5 — pages** (§6). `paging.page_emergency_handoffs(conn, tenant_id=…)`, unbounded: one transaction per owed row, one page per subject ever.

**Starvation argument, the reason B3 is closed.** An absorbing or inert episode matches no arm of passes 2a–4, so it is never nominated and occupies no batch slot. Passes 2a and 2b drain by construction. Pass 3 puts stuck rows last. Pass 4 holds only due work. Pass 5 is independent of every other pass and keyed on `eh_page_guard`'s own predicate, so an episode nobody can move is still paged. R20/C-W29 witness this.

### 3.2 A — discovery (one card per transaction; no fake call)

`with conn.transaction():` `PRE(t)`, then `INSERT INTO spine.emergency_handoffs(tenant_id, card_id) VALUES (%s,%s) ON CONFLICT (tenant_id, card_id) DO NOTHING RETURNING episode_id`. This is SI's typed "Episode discovery" input.

`eh_episode_guard`'s INSERT branch derives everything else:
- the locks;
- `eh_predecessor` → origin and basis;
- four DB-generated `attempt_ids` slots;
- the phase (`queued` / `waiting_proof` / `manual_required` + reason), artifact and owner;
- the `discovered` proof, plus `deadline_missed` if already late.

`ON CONFLICT DO NOTHING` makes a concurrent same-card discovery a no-op. The BEFORE trigger writes nothing itself, and the AFTER proof trigger does not fire for a skipped row. TC: concurrent discovery "must recover the one winning episode and its same slots". **Exit:** COMMIT acknowledged; no lookup, no accept.

### 3.3 A′ — the other non-dispatch transitions (each its own transaction, `PRE(t)` then `ROWS(ep)`, re-read, then one typed UPDATE)

| transition | typed input | guard → proof |
|---|---|---|
| authority binding | `UPDATE spine.emergency_handoffs SET phase='queued' WHERE tenant_id=%s AND episode_id=%s AND phase='waiting_proof'` | `eh_episode_guard` `waiting_proof→queued` → `authority_bound`; `next_due_at` := origin, so it is due, and **the episode continues to pass 4 in the same beat** (door item 6, point 5) |
| first deadline recorded | `UPDATE … SET first_deadline_missed_at=clock_timestamp() WHERE … AND first_deadline_missed_at IS NULL` (the guard overwrites with its own `moment`) | → `deadline_missed` |
| origin correction (S1) | `UPDATE … SET origin_at=%s, origin_basis='callback_stage', first_due_at=%s+interval '60 seconds'` from `spine.eh_predecessor(…)->>'origin_at'` read in the same transaction | → `origin_corrected` |
| manualization (invalid authority; truthful `waiting_proof`) | `UPDATE … SET phase='manual_required', manual_reason=%s` with the reason read in the same transaction from `SELECT spine.eh_invalid_reason(h) …` | → `manual_required`. **`zz_eh_episode_mirrors` then cancels the episode's pending outbox rows** (§0.1). A claimed row stays `claimed` for D |
| no seam / pinned store absent (U0) | `UPDATE … SET phase='manual_required', manual_reason='adapter_missing'` | → `manual_required`; the guard refuses while P or any claimed/reconcile row exists |
| next contact | `UPDATE … SET contact_index=contact_index+1, phase='queued'` | → `contact_advanced` (`next_due_at` := prior `entry_at` + 60 s) |
| ladder end | `UPDATE … SET phase='manual_required', manual_reason='ladder_exhausted'` | → `manual_required` |
| clock regression | `UPDATE … SET phase='manual_required', manual_reason='clock_uncertain'` | admitted only while `clock_timestamp() < last_observed_at`; run after any refusal carrying `eh_clock_uncertain` |
| seam restoration (S2) | §4, row S2 | → `seam_restored` |

**The `waiting_proof` rule (A7, E-2).** A `waiting_proof` episode is one of three things:
- **bound**, when the guard's binding predicate holds;
- **manualized**, *whenever the guard's computed reason (`eh_invalid_reason`) is the true reason*;
- **left alone**, and not nominated, when neither holds.

The true reason is computed as the discovery branch of `eh_episode_guard` computes it: the source status first, then the head artifact (missing, revoked, expired, actors, `human_relay`).
- At ce911f40 the two agree in exactly one case: the tenant has **no artifact head at all**. `artifact_missing` is then true, and the episode is manualized even while its stage still awaits the fold. A7 names journey 1 as taking this path.
- In every other disagreement — a source quarantined after discovery, or an eligible source whose head artifact is revoked, expired, `human_relay` or has unavailable actors — the episode is not manualized with a false reason. It stays `waiting_proof`, is not nominated, and remains visible in the console read and paged by pass 5 once `first_due_at` passes.

The E-2 amendment closes these cases (§9.2 E-2). After it, the rule stays literally the same: manualize when the guard's reason is the true one.

### 3.4 B — intent: preparation, lease, permit (one transaction), then the observed ACK

```
with conn.transaction():                          # top-level BEGIN
    PRE(t); ROWS(ep)
    re-read under the locks; proceed only if: phase='queued', NOT recovery_pending, next_due_at<=clock_timestamp(),
        no claimed/reconcile row, and the current index k has no attempt or a pending one;
        a fake is present and (if an attempt exists) fake.store_uuid == attempt.expected_store_uuid
    [only if index k has no attempt]
    INSERT INTO spine.emergency_handoff_attempts(tenant_id, episode_id, contact_index, expected_store_uuid)
        VALUES (%s,%s,%s,%s) RETURNING attempt_id                  -- expected_store_uuid = fake.store_uuid
    UPDATE spine.emergency_handoff_outbox SET state='claimed', claimant=%s
        WHERE tenant_id=%s AND attempt_id=%s AND state='pending'
        RETURNING lease_generation, lease_expires_at
    INSERT INTO spine.emergency_handoff_permits(tenant_id, attempt_id) VALUES (%s,%s)
        RETURNING permit_id, generation, enter_before
    body_done = True                                              # PR-90's body-end marker, reused as a pattern
# leaving the block sends COMMIT
```

These are SI's rows "Preparation", "Claim/reclaim" and "Permit", the same three statements B's fixture `GovernedHandoffCutBStore._prepared_claim` commits together. The guards derive:
- `attempt_id := attempt_ids[k]`, and the immutable request snapshot, hash and canonical hex;
- the native `prepared_xid`/`issued_xid`;
- the pending mirror;
- `pinned_epoch := eh_current_epoch`;
- generation +1, and a lease of DB time + 10 s;
- `lease_claimed` (g 0→1) or `lease_reclaimed` (settled g≥1 → g+1; TC's final generation rule);
- `reserved_at`, and `enter_before` = +10 s;
- `permit_reserved`.

At ce911f40, `eh_permit_guard`'s F2b pre-read sees the row this transaction just claimed.

**Refusals of B that are not failures, but holds** (the whole transaction rolls back, and nothing is reserved or refunded):
- `23514`, constraint `eh_budget`: ≥ 10 reservations newer than DB time − 70 s. Count `held.cap`; the episode stays `queued` (Contract §6: "Overload queues visibly").
- `23514`, constraint `eh_entry_authority`, raised by `eh_current_epoch` inside the claim. Read `spine.eh_invalid_reason(h)` in a fresh statement.
  - If it is **null**, the refusal is *drift* (a campus or global freeze, or a cap change: B1). Count `held.drift`; the episode stays `queued` with no reason and is retried by the next beat's pass 4.
  - If it is **non-null**, run A′ manualization now.

**What "observe successful commit acknowledgment" means.** The ACK is observed **if and only if** the `with conn.transaction():` block returns normally. In psycopg 3.3.4, `Transaction._commit_gen` sets `status = COMMITTED` *before* it executes `COMMIT`, so `tx.status` is not an ACK (door 4659 re-derived this in item 1(e)). An exception leaving the block means one of two things:
- **Certain rollback**, when either:
  - `body_done` is False: a statement failed and no COMMIT was sent;
  - or `body_done` is True, the error carries a server `sqlstate`, the connection is not `closed`, and it is `IDLE`: the server refused the COMMIT.
- **ACK uncertain (TC U8)**, when `body_done` is True and either `conn.closed` or no `sqlstate`.

**On U8 — no call, no lookup, the id kept (A16).** The performer makes no accept and no lookup in this invocation. It logs one line: `log.warning("emergency_handoff: intent ACK uncertain; attempt %s generation %s — no call made", attempt_id, generation)`. That is record ids only, the C3-4 log law; `handoff.py` gains `log = logging.getLogger(__name__)`.
- If `conn.closed`, it re-raises `psycopg.OperationalError(f"intent ACK uncertain for attempt {attempt_id}")` from the original exception. `beat`'s world path then hands the failure to `run_forever`, whose own warning prints only the class name — which is why the log line comes first.
- The identity survives in the database either way: the slots were committed at discovery (TC "Final U8/S5 precision").
  - If B committed, a later invocation finds a `claimed` row and treats it as **D, never as an entry permit**.
  - If B did not commit, an ordinary later B re-prepares the same slot `attempt_ids[k]`.

**The rule that makes it safe.** An invocation enters C only for the exact `(attempt_id, generation, permit_id)` whose B it committed **with an observed ACK in the same invocation**. A `claimed` row found by a pass is D work even if its claimant string is this process's. GD's committed-intent precision: the performer "must wait for normal successful return".

### 3.5 C — the fence (right after B's observed ACK)

**C.1 — lock 1, the refined capability, in its own top-level transaction before the fence.** `load_authority(conn, tenant_id=t, artifact_id=ep.artifact_id)` returns a `HandoffAuthority`. It needs `IDLE`, so it cannot run inside the fence.
- A `HandoffRefused` (`artifact_head_changed`, `artifact_already_revoked`, `invalid_transition`, `owner_unavailable`, `artifact_proof_pending|refused`) means **no fence and no call**.
- The committed claim is left to D after its lease expires. The episode is manualized now if `eh_invalid_reason` is non-null (A′).
- `load_authority` does **not** read freezes or the cap. Drift is caught by lock 3 below.

**C.2 — the fence transaction.**
```
with conn.transaction():                                         # new top-level BEGIN
    PRE(t); ROWS(ep)                                             # Contract §5 steps 1–10, in order
    re-read: outbox.state='claimed', claimant==mine, lease_generation==g, permit_id==mine, attempt.status='prepared'
    request vs capability: request_snapshot.artifact_id/artifact_sha256 == authority's;
        (contact_ref, endpoint) == authority.contacts[k]; sha256(bytes.fromhex(request_canonical_hex)) == request_sha256
    lk = fake.lookup(tenant_id=t, attempt_id=a, request_sha256=h)             # same-ID lookup BEFORE accept, under the locks
    if lk.status in ('accepted','refused'): append the known observation (receipt) → history; NO accept
    elif lk.status in ('unavailable','conflict'): append it → reconcile/P (TC U2b/U3); NO accept
    else:   # not_seen
        entry = SELECT spine.eh_validate_entry(%s,%s,%s,%s,%s::jsonb)        # t, a, permit_id, claimant, the not_seen observation
        require entry['first_due_at_db'] is not None                         # the fake's canonical_entry refuses null
        t0 = monotonic(); res = fake.accept(bytes.fromhex(request_canonical_hex), entry=canonical(entry))
        over_budget += (monotonic() - t0) > 1.0                              # an observation; locks stay held
        if res.status in ('accepted','refused'):
            UPDATE spine.emergency_handoff_attempts SET receipt_snapshot=%s::jsonb, result_provenance='accept_result' WHERE …
        else:  # 'unavailable' | 'conflict'
            UPDATE … SET actual_result_kind=%s, result_provenance='accept_result' WHERE …
    body_done = True
# COMMIT: outcome, proof and projection together
```

**The fence, element by element** (all unchanged at ce911f40):
- **Common lock order.** `spine.eh_validate_entry` takes `eh_lock_authority` (1–7), `eh_current_epoch`'s card, head and episode `FOR UPDATE` (8–10), then outbox and attempt `FOR UPDATE`. All are already held.
- **Pinned epoch and generation.** It refuses `eh_entry_claim` unless: `claimed`; `claimant = $4`; `lease_generation = permit.generation`; the lease is unexpired; `reserved_at ≤ now < enter_before`; `status = 'prepared'`; and `pinned_epoch = current epoch = permit.authorization_epoch`. It refuses `eh_entry_authority` on any `eh_current_epoch` predicate, and **freeze and cap are among them** (B1).
- **Committed intent and permit.** It refuses `eh_committed_intent` / `eh_committed_permit` on the current top-level xid.
- **Same-ID lookup before accept.** The performer's own `fake.lookup`, under the fence's locks. `eh_validate_entry` requires the observation to be a structurally bound `not_seen` (`eh_observation`), else `eh_observation_binding`. The `not_seen` used for entry is **not** appended: GD records only an observation "used for a real transition", and `eh_validate_capture` refuses an unused one at COMMIT.
- **`entry_at = clock_timestamp()` immediately before the call.** `eh_validate_entry` computes `moment := clock_timestamp()` after its locks and returns it. It is the last SQL statement before `fake.accept`.
- **Locks held through the bounded return.** The fence is idle-in-transaction during the call; `statement_timeout` does not bound that. The call's own bounds are the fake's `sqlite3.connect(timeout=0.1)` and `PRAGMA busy_timeout=100`. Contract §5: over 1 s is "an over-budget observation, not proof of preemption". A stuck filesystem is outside the finite fault model.
- **Outcome, proof and projection together.** The receipt UPDATE fires:
  - `eh_attempt_guard` → `eh_receipt` bindings, `observed`, `outcome_observed`, `first_attempt_at`, `next_due_at = entry_at + 60 s`;
  - `a_eh_attempt_mirrors` → outbox `observed` and, for `accepted` only, the governed `redirect.contact_attempted` (`eh_contact_payload`);
  - `z_eh_stage_capture` → proofs and projection;
  - the deferred `zz_eh_exact_transition` at COMMIT.
- **Callback uncertainty rolls back only the outcome transaction.** The fake converts `OSError`, `sqlite3.Error`, `ValueError` and `TypeError` into `Lookup(...)` results. If anything else escapes `fake.accept`, the block rolls back and a new transaction records `UPDATE … SET uncertainty_cause='callback_error'` (TC U1): `reconcile`, P, and no invented lookup item. If the fence's COMMIT ACK is uncertain, nothing more happens in this invocation. **Never** "nothing was written"; **never** a second accept after a possible entry.
- **A fence refusal before the call** (`eh_entry_authority`, `eh_entry_claim`, `eh_observation_binding`, the Python re-read or capability check) rolls the fence back with **zero calls**. The claimed row is left to D after lease expiry: settle to `pending` under drift, `cancelled` under invalid authority (§4, §5 R5a/R5b).

### 3.6 D — recovery (pass 3; one transaction per episode; lookup first; never an accept)

`with conn.transaction():` `PRE(t)`; `ROWS(ep)`; re-read; then exactly one row of §4, with `fake.lookup` called **under the locks**.
- `PRE(t)` is taken although Contract §5 allows recovery to skip authority locks. Taking them first adds contention but no reverse edge, and lets S2, whose guard calls `eh_current_epoch(…, recoverable=true)`, share the shape.
- A claimed row inside its live lease is never nominated (pass 3's predicate), for two reasons: a live claimant may be in its callback, and the guard refuses a `not_seen` settlement before expiry anyway (`eh_attempt_guard`'s `not_seen` branch).

### 3.7 Contention, holds and failures — where each lands (A10)

- **Contention.** A `psycopg.Error` whose `sqlstate` is `55P03` or `57014` (or `40P01`/`40001`), raised in A, A′, B, C-before-the-call, or D.
  - The block has rolled back, and committed intent and queue are untouched. Count `contention` and go to the next episode.
  - Contract §5: "keep committed pending intent/queue and report contention"; "No broad automatic transaction retry".
  - The same codes raised **after** `fake.accept` mean a possible entry: no retry; D reconciles.
  - `40001` cannot occur under READ COMMITTED. `40P01` is pre-empted by the 250 ms `lock_timeout` whenever `deadlock_timeout` is longer (PostgreSQL's default is 1 s; §10).
- **Holds.** `held.cap` and `held.drift`, per §3.4.
- **Failures.** Any other `psycopg.Error`, or a `HandoffRefused`, raised per episode is appended to the organ's **`failures`** as `{episode_id, error: TypeName}`. Witnesses whose σ produces such a refusal assert on `out['emergency_handoff']['failures']` (§8).
- **`errors`.** Only an exception that escapes the whole sweep lands in `beat`'s `out['errors']['emergency_handoff']`: the entry refusal (§2), or a closed connection (re-raised).

---

## 4. Recovery: lookup first, stable id and hash — mapped to the SQL and the recorded corrections

**The fixed inputs.**
- The attempt's `attempt_id`, fixed as `attempt_ids[k]` at discovery, and its `request_sha256`, fixed at preparation.
- The observation is always `{kind, store_uuid: attempt.expected_store_uuid, tenant_id, attempt_id, request_sha256, observed_at_db: null, receipt}`; `eh_observation` stamps the time.
- If the seam's fake has a different `store_uuid`, the performer **does not look up and does not append**. GD: "A different empty store must not turn an old uncertain attempt into not_seen". That case is the seam being missing: U0 for pending rows, and no write while P is true.

**Typed writes (all from SI; none new):**
- **append** = `UPDATE spine.emergency_handoff_attempts SET lookup_observations = lookup_observations || %s::jsonb WHERE tenant_id=%s AND attempt_id=%s`, as in B's `_append_observation`;
- **known** = an append of kind `accepted`/`refused` with its receipt. The guard sets `receipt_snapshot` and `result_provenance='lookup_result'`. TC: "Only actual `lookup` calls append";
- **settle** = `UPDATE spine.emergency_handoff_outbox SET state=%s …`, in the same transaction as the `not_seen` append (B's `_settle`);
- **close** = `UPDATE spine.emergency_handoffs SET recovery_pending=false …`;
- **uncertain** = `UPDATE … SET uncertainty_cause=%s`;
- **accept-result** = `UPDATE … SET actual_result_kind=%s, result_provenance='accept_result'`.

**The settle target is not the performer's choice.** `eh_outbox_guard` refuses `pending` when `eh_invalid_reason(e)` is non-null, and refuses `cancelled` when it is null (`(NEW.state='pending' AND reason IS NOT NULL) OR (NEW.state='cancelled' AND reason IS NULL)`). The performer reads `eh_invalid_reason` in the transaction and settles to the one the guard admits. That is exactly why drift (no reason) settles `pending` and invalid authority settles `cancelled` (B1).

| case (TC) | when met | action (one transaction, `PRE`+`ROWS`, lookup under locks) | what the guards do | existing B structural witness (a declared model — **not** worker or crash evidence) |
|---|---|---|---|---|
| **U0** no seam, or pinned store absent; nothing or a never-claimed/settled pending intent | pass 4, fake `None` or store mismatch | A′ `adapter_missing`; no lookup, no append | `manual_required` if newly required; the pending row stays; P false | B writes `adapter_missing` only as setup (`test_page_link_and_ack_use_existing_real_page_writes_without_confirmation`, `test_unconfigured_page_projection_requires_actual_absent_contact`); no B test is *about* U0 |
| **U1** callback raised; outcome ACK uncertain on a live connection; an expired `claimed` row found with no lookup possible | C.2 then a new transaction; pass 3 without a fake | *uncertain* with `callback_error` / `outcome_commit_ack_uncertain` / `unresolved_claim_recovered` | `reconcile`, P, `outcome_observed{unknown, execution_uncertainty, cause}` | `GovernedHandoffCutBStore.test_unknown_provenance_has_no_fictitious_lookup_and_cannot_advance`; `GovernedHandoffCutBSourceEdges.test_execution_uncertainty_uses_closed_nonnull_contract_causes` |
| **U2a** lookup `unavailable` on a never-claimed or settled pending row | pass 3, S2 attempt | append `unavailable` | `manual_required/backend_unavailable` if newly required; pending; P false; an identical repeat is a no-op | `GovernedHandoffCutBStore.test_pending_unavailable_is_not_possible_entry_and_repeated_read_is_noop`; `GovernedHandoffCutBProofShapes.test_settled_pending_backend_loss_does_not_reopen_uncertainty` |
| **U2b** lookup `unavailable` on `claimed`/`reconcile` | C.2 before entry; pass 3 | append `unavailable` | `reconcile`, P, `outcome_observed{unknown, lookup_result, unavailable}` + `backend_unavailable` unless confirmed or absorbing; a repeat is a no-op | `GovernedHandoffCutBSourceEdges.test_unavailable_preserves_absorbing_reason_and_identical_repeat_is_noop` |
| **U3** `conflict` from a lookup or from accept | C.2; pass 3 | append `conflict` / accept-result `conflict` | `reconcile`, P, `outcome_unknown` (absorbing for new calls) | `GovernedHandoffCutBProofShapes.test_actual_declared_conflict_is_absorbing_and_not_seen_cancels`; `GovernedHandoffCutBAcceptResultEdges.test_declared_accept_unknown_is_not_a_lookup_and_repeat_is_noop` |
| **U4** accept returned `unavailable` | C.2 after the call | accept-result `unavailable` | as U2b, `provenance: accept_result` | the same AcceptResultEdges test |
| **U5 / S4a** `not_seen`, lease expired, **no invalid reason** — including **drift** (freeze, cap) that made the fence refuse (B1) | pass 3 | append `not_seen` + settle `'pending'` | same g; `settled_*` derived; `recovery_completed{not_seen}` (from `claimed` too, since g>0); P cleared if no other unresolved intent; the episode **stays `queued`, no reason**. A **later, separately acknowledged** B reclaims at g+1 (`lease_reclaimed` + a fresh counted permit) once `eh_current_epoch` admits it, i.e. once the drift has lifted (TC R1) | `GovernedHandoffCutBStore.test_settlement_keeps_generation_then_reclaim_emits_historical_name`; `GovernedHandoffCutBFence.test_old_claimant_and_old_permit_cannot_enter_settled_or_reclaimed_work` |
| **S4b** `not_seen` on a seam-manual episode with P | pass 3 | append + settle `'pending'` | `recovery_completed`; manual kept; restoration only in a later transaction (S2) | the ProofShapes settled-pending test |
| **U6 / S4c** `not_seen` under confirmation, invalid authority, or an absorbing manual reason | pass 3 | append + settle `'cancelled'` | terminal `cancelled`. The outbox guard itself writes `manual_required` with the exact reason first if newly invalid, then `recovery_completed{not_seen}` if P closes. "Cancelled never calls again" (TC's terminal rule). For a **claimed** row this is how R5a ends: `zz_eh_episode_mirrors` cancels only pending rows | `GovernedHandoffCutBRemaining.test_pending_never_claimed_conflict_resolves_only_to_terminal_cancellation`; `GovernedHandoffCutBStore.test_cancelled_is_terminal_after_real_revocation_of_unentered_pending` |
| **U7 / S3** known `accepted`/`refused` from a lookup, even after revocation, expiry, freeze or confirmation | C.2 before entry; pass 3 | *known* append; **in the same transaction**, *close* if P was true and nothing else is unresolved | immutable terminal attempt; outbox `observed`; original entry/permit/epoch; `outcome_observed{…, lookup_result}`, then `recovery_completed{outcome}`; the governed contact fact for `accepted` only; **no accept, no permit** | `GovernedHandoffCutBHistory` (all three methods); `GovernedHandoffCutBRemaining.test_accept_unknown_then_known_history_after_real_revoke_or_manual_confirmation` |
| **S5a** (the in-transaction intermediate) | inside U7/S3 | the *close* statement above **is** S5a: the known outcome is committed with P still true, then closed in the same transaction (TC "S5a is an internal intermediate") | refused at COMMIT if left open (`eh_recovery_consistency`) | `GovernedHandoffCutBHistory.test_incomplete_recovery_closure_refuses_outer_commit_and_rolls_back_outcome` |
| **S5b** identical known replay | — | not selected: an `observed` row is never nominated by pass 3 | an identical `unavailable`/`conflict` repeat is a guard no-op | the Remaining test's repeat block |
| **U8** B's COMMIT ACK uncertain | B | no call, no write; the id is logged and carried in the exception (§3.4) | — | `GovernedHandoffCutBFence.test_same_top_level_intent_and_nested_savepoint_cannot_issue_entry` and `…test_committed_intent_but_new_permit_in_entry_transaction_refuses` — the SQL half only |
| **S1** earlier origin visible | pass 2b | A′ origin correction | `origin_corrected` once | `GovernedHandoffCutBOrigin.test_later_visible_earlier_transaction_stage_corrects_origin_once` |
| **S2** seam restoration | pass 3 | if a pending attempt exists: `fake.lookup` → `not_seen` → append **in this transaction** (the guard requires `observation_xid = pg_current_xact_id()`); then `UPDATE … SET phase='queued', manual_reason=NULL` (or `'awaiting_human'` for a known-refused current attempt); with no attempt, the UPDATE alone | `seam_restored`; refused if P, an accepted attempt, changed authority or an absorbing reason | the ProofShapes settled-pending test (its last block) |

**Human confirmation (B2).** The SQL mirror `spine.eh_existing_fact_mirror`, unchanged at ce911f40, fires on the `redirect.handoff_confirmed` staging row that `triage/release.py::confirm_handoff` inserts in its own transaction. It does three things:
- sets the episode `human_confirmed`, with `recovery_pending` = any claimed/reconcile row;
- turns **pending → `cancelled`**, and **claimed → `reconcile`**;
- locks card → episode → outbox, never the earlier table or head locks.

Between B and C the row is always `claimed`, because B commits the claim with the attempt and the permit. So a confirmation there yields **`reconcile` with P held**. The fence then refuses: `eh_current_epoch` requires `phase='queued'`, `NOT recovery_pending` and overlay `contact_attempted`. D resolves it after lease expiry: lookup `not_seen` → settle `cancelled` (`eh_invalid_reason` = `human_confirmed`) → `recovery_completed{not_seen}`, P closes. A known receipt is recorded instead (U7). This is Contract §5 D: "Manual confirmation cancels unentered attempts, while possible entries keep reconciliation obligations".

---

## 5. Crash and race behaviour: the failure modes, enumerated before any code

**B's evidence is not C's.** B's store, history and fence tests use *declared* observations and *modelled* receipts. CS: "Source declarations … establish local structural consistency only". `GovernedHandoffCutBHistory`'s docstring: "Declared receipt models exercise SQL truth bindings only". The races module: "PG/process-boundary races follow at C". So "existing" below means structural or fake-only evidence, never worker, crash or ACK evidence.

**Kill points:**
- A = the discovery commit;
- B = the intent commit;
- C1 = after `eh_validate_entry`, before `fake.accept`;
- C2 = after SQLite committed, before the PG outcome UPDATE;
- C3 = the outcome COMMIT sent;
- D = recovery.

| id | failure | expected observable state afterwards | witness |
|---|---|---|---|
| F1 | death before A commits | no episode; next sweep discovers; exactly one episode and one slot array | **C-W3** (repeat sweep: no second episode) |
| F2 | death after A, before B | `queued`, no attempt; the next B prepares `attempt_ids[0]` | folded into **C-W7** as an assertion (A13; no σ of its own) |
| F3 | death inside B before COMMIT | nothing from B committed; the same slot re-prepared | folded into **C-W7** (kill before B's COMMIT) |
| F4 | B COMMIT sent, ACK lost (U8) | **zero** accepts and zero lookups in that invocation; the attempt id in the log line; if B committed: after expiry, D (`not_seen` → settle g=1) → B at g=2 → one receipt with `entry.lease_generation` = 2; else an ordinary B at g=1 | **C-W6** |
| F5 | death after B's ACK, before C | `claimed`, no receipt; after expiry D settles → reclaim g+1 → one receipt; the old permit never enters | **C-W7**; old-permit refusal existing structurally (`GovernedHandoffCutBFence.test_old_claimant_and_old_permit_cannot_enter_settled_or_reclaimed_work`) |
| F6 | death at C1 | as F5; SQLite has no row | **C-W7** (second kill point) |
| F7 | death at C2 | PG `claimed`; D's lookup returns `accepted` with the **original** entry; *known* recorded; one governed contact; the fake's `calls` = 1 `accepted`, **0 `replay`**; **no permit consumed** by the recovery | **C-W8**; fake-only durability existing (races `test_receipt_survives_actual_process_exit`) |
| F8 | C3: outcome ACK lost | the next invocation reads `observed` (zero further calls) or `claimed` (→ F7) | **C-W9** |
| F9 | death after C's ACK, before paging | the page, if owed, on the next beat (`page_one_per_subject`) | **C-W15** |
| F10 | death inside D | rolled back; repeated; lookup is read-only | structural (`GovernedHandoffCutBStore.test_progress_payload_corruption_and_outer_rollback_are_observable`); C-W8 runs D end to end |
| R1 | two workers discover one card | one episode; the loser's `ON CONFLICT DO NOTHING` writes nothing | **C-W10** (`spine_app`) |
| R2 | two workers dispatch one episode | one claim, one permit, one receipt; the loser, re-reading under `ROWS(ep)`, skips (or reports `55P03` contention while the winner holds the rows), never a failure | **C-W11** (`spine_app`) |
| R3 | old claimant enters after reclaim while its old permit is unexpired | refused by C.2's Python re-read *and* by `eh_entry_claim`, so zero calls | **no witness** (§8.4: doubly enforced, no one-hunk σ bites) |
| R4 | lease expires during a live callback | the fence holds its rows, so a second worker's pass 3 does not nominate the row (inside the lease) or, after expiry, waits 250 ms → `55P03` contention; the receipt records (entry inside the permit window; `eh_receipt` checks entry, not lease); `over_budget` counted | **C-W14** |
| **R5a** | **invalid authority** between B and C: revocation, replacement, graph release change, owner/ratifier disabled, predecessor changed (artifact expiry is the same class, not constructible) | lock 1 (`load_authority`) or the fence refuses: **zero calls**. The episode is manualized with the exact `eh_invalid_reason` (A′ now, or by the outbox guard at settlement). After lease expiry D: `not_seen` → settle **`cancelled`** | **C-W16 (invalid set)**; structural existing (`GovernedHandoffCutBFence.test_real_freeze_and_revocation_block_current_entry_without_receipt_claim`, revocation half) |
| **R5b** | **drift** between B and C: a campus freeze (incl. the first `tenant_send_freeze` INSERT), a global freeze, a cap version/value change | the fence refuses (`eh_entry_authority` for a freeze; `eh_entry_claim` for a pinned-epoch mismatch): **zero calls**, **no manual reason** (`eh_invalid_reason` has no freeze, cap or policy branch, and the CHECK list no such reason). After expiry D: `not_seen` → settle **`pending` at g**, `recovery_completed{not_seen}`; the episode stays **`queued`**. Freeze: each later B refuses → `held.drift` until the freeze lifts, then B claims g+1 (`lease_reclaimed`, a fresh permit) → one receipt with `lease_generation` g+1. Cap change: B reclaims at g+1 at once under the new epoch. The first deadline passes if the drift lasts → `deadline_missed` + page. Contract "Epoch drift before entry": "requires a new claim generation, new current pinned epoch and new counted permit" | **C-W16 (drift set)** |
| R6 | the first campus-freeze INSERT races an in-flight fence | the INSERT (ROW EXCLUSIVE on `tenant_send_freeze`) waits for the fence's SHARE lock. Fence first: the accept happened and the receipt is retained, not claimed zero; the next B is held. Freeze first: R5b | **C-W16 (both orders)** |
| R7 | human confirmation races dispatch | **Confirm between B and C:** the mirror makes the `claimed` row **`reconcile`**, `human_confirmed` with **P true**; the fence refuses (`eh_current_epoch`); **zero calls**; after expiry D: `not_seen` → `cancelled`, `recovery_completed`, P closes. **Fence first:** confirm's card UPDATE waits for the fence's card lock; afterwards `observed` history kept, P false; no later contact starts. A nested `confirm_handoff` whose outer transaction rolls back leaves the episode unchanged | **C-W23**; the no-episode confirmation structurally (`GovernedHandoffCutBProofShapes.test_incumbent_manual_confirmation_without_episode_stays_named_and_atomic`) |
| R8 | `55P03` before entry | rolled back; intent and queue kept; `contention` counted; zero calls | **C-W17** (`spine_app`); `57014` has no honest construction (same handler branch) |
| R9 | `40P01` / `40001` | `40001` impossible under READ COMMITTED; `40P01` pre-empted by `lock_timeout` | none constructible; stated |
| R10 | DB error after a possible entry | fence rolled back; no second accept; D records the known receipt | **C-W18** |
| R11 | SQLite busy during accept | U4: `reconcile`, P, `backend_unavailable`; zero receipts; after release: `not_seen` → settle → S2 → reclaim → one receipt | **C-W19** |
| R12 | store missing, symlinked or wrong UUID | `unavailable` (U2b/U4); never created by the worker (`GovernedHandoffFake._connect` opens `mode=rw` only); another-UUID store never looked up for a pinned attempt | **C-W20**; fake-only existing (races `test_missing_wrong_store_and_symlink_do_not_initialize_history`) |
| R13 | cap reached | the 11th B rolls back on `eh_budget`: no claim, no permit, `held.cap`, `queued`, aged and paged when overdue; no refund | **C-W21**, **C-W22** |
| R14 | unknown outcome (P) when the next contact is due | no `contact_advanced` (the guard needs `awaiting_human` and no P), no new id | folded into **C-W20** as an assertion (A13) |
| R15 | clean refusal | `observed/refused`; no governed contact; `awaiting_human`; advance at **entry**+60 s | **C-W24** |
| R16 | DB clock regression | the guards refuse `eh_clock_uncertain` / auto-manualize; the performer then writes `clock_uncertain` | **no honest witness** (it needs a DB clock override, which the record forbids); `grep -c -F clock_uncertain packages/spine/tests/test_governed_handoff.py` → `0` |
| R17 | stuck filesystem under SQLite | the fence stays idle-in-transaction holding its locks; nothing unlocks early | **outside the finite fault model** (Contract §5; `handoff_fake.py` module docstring) |
| R18 | caller connection INTRANS / autocommit False / session isolation RR or SERIALIZABLE / **psycopg `isolation_level` RR or SERIALIZABLE** (A5) | `HandoffRefused` with the §2 message; the caller's transaction untouched; zero writes; zero calls; no lookup | **C-W13** |
| R19 | the fake's host clock behind the DB clock | `eh_receipt` refuses `decided_at_fake < entry_at_db` (`eh_observation_binding`); a genuine acceptance is unrecordable until the E-3 amendment removes that comparison | not a C witness: the E-3 amendment carries its own source-first witness (PR-113) |
| **R20** | **starvation: twenty or more episodes that can never move, older than a new eligible one** (B3) | the inert episodes are never nominated (§3.1). The new one is bound and/or dispatched in its beat, and paged by pass 5 once `first_due_at` passes if it is held. The inert ones are paged (manual) independently | **C-W29** |

**Count.** 31 rows: F1–F10 (10), plus R1–R4, R5a, R5b, R6–R20 (4 + 2 + 15 = 21). Counted from the ids above.

---

## 6. Bounded attempts and the named human / manual resolution

**The finite ladder.**
- **Indices.** 0…N−1 for N = the artifact's ordered contacts, 1–4 (`handoff.py::artifact_body`; the `contact_index` CHECK is 0–3).
- **One attempt identity per index.** `attempt_ids[k]` is fixed at discovery, and `UNIQUE(tenant_id, episode_id, contact_index)` holds it to one.
- **Retries.** A reclaim after a proven `not_seen`, or after drift, re-uses the same id and bytes as a new *generation*. There is no retry loop and no index increment from lease expiry (Contract §4).
- **Advance.** Only from `awaiting_human`, with no P, a known outcome at the current index, `clock_timestamp() ≥ entry_at + 60 s`, and no invalid reason (`eh_episode_guard`'s `contact_advanced` branch).
- **Exhaustion.** At the last index: `manual_required/ladder_exhausted` (the guard requires the last index, `awaiting_human`, no P, `next_due_at ≤ now`).

**The settings — all fourteen keys of the immutable version-1 row** (`emergency_handoff_settings`, CHECK `eh_settings_shape`; A14):

| key | value | where it acts |
|---|---|---|
| `first_deadline_seconds` | 60 | first due = the correlated stage's `created_at` + 60 s (`eh_episode_shape`) |
| `next_contact_seconds` | 60 | next due = the attempt's **DB `entry_at`** + 60 s (`eh_episode_guard` advance; `eh_attempt_guard` receipt branch) |
| `artifact_validity_seconds` | 604,800 | `expires_at` set at ratification by B's producer; read by `eh_current_epoch`, `eh_invalid_reason`, `load_authority` |
| `lease_seconds` | 10 | claim lease (`eh_outbox_guard`) |
| `permit_entry_seconds` | 10 | `enter_before = reserved_at + 10 s` (`eh_permit_shape`) |
| `callback_budget_ms` | 1,000 | the `over_budget` observation only (§3.5) |
| `queue_age_seconds` | 60 | **subsumed by pass 5's predicate.** Queue age is measured from `origin_at`, and first due is `origin_at + 60 s`, so an episode reaches queue age 60 s exactly when `first_due_at < clock_timestamp()` begins to hold. An episode at index > 0 passed first due long ago. Contract §6's "overdue page at first/next deadline and queue-age60s" is therefore one instant |
| `rolling_window_seconds` | 60 | the promised rolling cap window; counted conservatively over the 70-s horizon (Contract §6) |
| `reservation_horizon_seconds` | 70 | `eh_budget`'s `interval '70 seconds'` |
| `max_starts` | 10 | `eh_budget`'s `>=10` |
| `batch_limit` | 20 | each pass's `LIMIT` (§3.1) |
| `lock_timeout_ms` | 250 | `_start` |
| `statement_timeout_ms` | 2,000 | `_start` |
| `fake_busy_timeout_ms` | 100 | the fake's own `PRAGMA busy_timeout=100` and `sqlite3.connect(timeout=0.1)` (`handoff_fake.py::GovernedHandoffFake._connect`) |

The SQL and the fake write these as literals rather than reading the row. They agree only because version 1 is immutable. Contract §6: "Version1 constants are not editable in place".

**Which reasons make the episode `manual_required`, and who sets them.**
- **At discovery, by `eh_episode_guard`:** `source_incompatible`, `no_compatible_predecessor`, `ambiguous_predecessor`, `quarantined_predecessor`, `unsupported_occurrence`, `artifact_missing`, `artifact_revoked`, `artifact_expired`, `owner_unavailable`, `shadow_relay`.
- **Later, by A′ with the exact `eh_invalid_reason`:** `predecessor_changed`, `release_changed`, `unsupported_occurrence` and the artifact/owner reasons, plus truthful `waiting_proof` manualization (§3.3).
- **By the outbox guard at a `cancelled` settlement:** the same reasons, when newly invalid.
- **By the performer:** `adapter_missing` (U0) and `ladder_exhausted`.
- **By the guards:** `backend_unavailable` (U2a/U2b/U4), `outcome_unknown` (U3), `clock_uncertain`.
- **After the amendment unit:** `backend_conflict`, which becomes reachable there (PR-115; §9.2 E-8).
- **Freeze and cap are not reasons** (R5b).

Only `adapter_missing` and `backend_unavailable` are resumable (S2); every other reason is absorbing for automation.

**The page — Contract §4, the paragraph beginning "Immediate manual state or any overdue first/next deadline creates a page".** Its rule: page creation and stale processing "must run without calendar_window/business-hour predicates".

**New public function `paging.page_emergency_handoffs(conn, *, tenant_id) -> dict` (pass 5).**
1. `assert_session_tenant(cur, tenant_id)`; then `ack = _ack_minutes(cur)` (reused; it raises if the seeded `oncall_page_ack` row is missing).
2. **Owed** (B3): `SELECT episode_id, card_id, page_status FROM spine.emergency_handoffs WHERE tenant_id=%s AND page_id IS NULL AND phase<>'human_confirmed' AND (phase='manual_required' OR first_due_at < clock_timestamp()) ORDER BY coalesce(first_due_at, origin_at), episode_id`.
   - This is **`eh_page_guard`'s own admission** (`e.phase='manual_required' OR e.first_due_at<clock_timestamp()`), keyed on `first_due_at` and not on `first_deadline_missed_at`, so it depends on no other pass.
   - It pages an episode whose first contact succeeded on time once `first_due_at` has passed — the queue-age reading above.
   - It is unbounded: one transaction per owed row, one page per subject ever.
3. **No `oncall_contacts` row:** for owed rows with `page_status='not_due'` only, `UPDATE spine.emergency_handoffs SET page_status='unconfigured_contact' WHERE tenant_id=%s AND episode_id=%s AND page_id IS NULL AND page_status='not_due'`. `eh_episode_guard`'s page branch admits exactly this. Rows already `unconfigured_contact` write nothing; no `page.sent` is fabricated.
4. **Contact present:** `_page(conn, tenant_id=…, subject_kind='emergency_handoff', subject_id=str(episode_id), card_id=card_id, contact_ref=…, channel=…, ack_minutes=ack, extra={})`, reused byte-identical.
   - `extra` must be `{}`, because `eh_page_fact` requires the `page.sent` payload to be exactly `{page_id, subject_kind, subject_id, contact, channel, ack_deadline, _actor}`.
   - The episode's `page_id` and `page_status='recorded_seam'` are set by the SQL mirror `eh_existing_fact_mirror`.
   - A later configuration pages an `unconfigured_contact` episode, because the selection keys on `page_id IS NULL`.
5. **Stale, window-blind, emergency subjects only:** `sweep_pages`' stale-arm SQL restricted to `subject_kind='emergency_handoff'`. It is idempotent (`stale_sealed_at IS NULL` in the UPDATE and in `eh_page_guard`).

Seam semantics are unchanged: `page_one_per_subject`, and `oncall_page_ack` untouched (Contract §4: "Keep existing oncall_page_ack value unchanged"). A page is "a row plus event, explicitly not evidence of a physical message" (frontier).

**What the authenticated console read shows** (`handoff.py::_episode` via `GET /api/console/emergency-handoffs` and `GET /api/console/cards/{card_id}/emergency-handoff`):
- `phase`, `manual_reason`, `origin_at`/`origin_basis`, `first_due_at`, `first_deadline_missed_at`, `contact_index`, `next_due_at`, `recovery_pending`;
- `owner_operator_id`/`owner_handle`/`owner_status`;
- `page_id`/`page_status` (never "delivered");
- `attempts[]` with `status`, `outbox_state`, `contact_ref`, `entry_at`, `observed_at`, `outcome`, `receipt_sha256` — never the endpoint, the body or the raw receipt.

`scope=open` includes confirmed episodes with P. A drift-held episode reads `queued` with `outbox_state: pending` and `first_deadline_missed_at` once late. A starved-looking episode (R20) cannot exist: pass 5 pages it.

**What a human can do:**
- **Claim the task:** `POST /api/console/emergency-handoffs/{episode_id}/claim` → `claim_handoff` → `owner_claimed`; this is "task ownership, not ratification or handoff confirmation".
- **Confirm the handoff by the incumbent route:** `POST /api/console/cards/{card_id}/handoff-confirmed` → `confirm_handoff` → the SQL mirror (§4, B2).
- **Acknowledge the page:** `POST /api/console/pages/{page_id}/acknowledge` → `acknowledge_page` → `acknowledged_seam`, which is **not** confirmation. B's `test_page_link_and_ack_use_existing_real_page_writes_without_confirmation` asserts that.
- **Replace or revoke the standing artifact.** A replacement authorizes only new episodes.
- **Lift a freeze**, through its incumbent producer. Held episodes then resume (R5b).

**What the machine may not do:**
- confirm a handoff, or treat a fake acceptance or a page acknowledgment as confirmation;
- release the overlay hold;
- choose recipients, content or templates;
- use any backend but the concrete fake;
- re-authorize, rebind or "retry now" (Contract §2);
- reset `origin_at`/`first_due_at`, or refund a reservation;
- manualize a drift;
- act on a non-synthetic tenant (`not_fictional`);
- invent an owner from the on-call contact.

---

## 7. The path plan inside the 16-path ceiling (PR-83), and the one path outside it

The sixteen are Contract §9's fifteen plus `db/apply_harness.py` (PR-83). The "at I" column is from `git -C "$I" diff --stat 76ba356a… ce911f40` (§0).

| # | path | at I (vs 76ba) | Cut C change | what it gains |
|---|---|---|---|---|
| 1 | `db/migrations/0127_governed_emergency_handoff.sql` | changed (B, its parse/alias cures, PR-109's cures and F2b) | **none by the C maker** | E-2 (source and artifact sides), E-3 and E-8 are the **0127 amendment unit** (PR-113, PR-115), a separate unit with its own witnesses and door |
| 2 | `packages/spine/triage/handoff.py` | changed (B) | **add** `sweep(conn, *, tenant_id, fake, claimant)`: the §2 entry, the five passes, and private helpers for A, A′, B, C.1, C.2, D, S2; `log = logging.getLogger(__name__)`. Reuse `_connection`, `_start`, `canonical`, `load_authority`, `HandoffRefused`/`_fail` | Contract §9 item 2, "discover/sweep/recovery"; one finite set of functions |
| 3 | `packages/spine/triage/handoff_fake.py` | changed (B) | none (Contract §7: "The frozen B cut includes this concrete fake module") | — |
| 4 | `packages/spine/api/console_api.py` | changed (B) | none (every Contract §2 route exists) | — |
| 5 | `packages/spine/worker.py` | identical | import `GovernedHandoffFake` and `sweep`; compute `handoff_fake`/`sms_adapter`; the bare top-level `organ("emergency_handoff", lambda: sweep(…))` first; the dispatch organ gets `sms_adapter` twice | Contract §9 item 5 |
| 6 | `packages/spine/triage/release.py` | identical | **none, and no "cure" route (B2 correction).** Contract §9 item 6's role is already performed by the SQL mirror `eh_existing_fact_mirror` inside `confirm_handoff`'s transaction (§4). If C-W23 reds, the red is diagnosed either to the performer (a `handoff.py` defect) or to the mirror (a finding for a reviewed 0127 unit). It is **never** met by a `release.py` change that would cancel a possibly-entered claim and drop its reconciliation obligation (Contract §5 D) | — |
| 7 | `packages/spine/paging.py` | identical | **add** `page_emergency_handoffs(conn, *, tenant_id)` (§6), reusing `_ack_minutes` and `_page`. `sweep_pages` and `_page` byte-identical (E-5, adopted) | Contract §9 item 7 |
| 8 | `packages/spine/statespec/model.py` | changed (B) | none | — |
| 9 | `packages/spine/store/fold.py` | changed (B) | none | — |
| 10 | `packages/spine/tests/test_governed_handoff.py` | changed (B) | the walking test **byte-identical**; **append** the in-process C witnesses of §8 | — |
| 11 | `packages/spine/tests/test_governed_handoff_races.py` | changed (B) | `GovernedFakeReceiptTest` byte-identical; **append** the process-death, concurrency and `spine_app` witnesses of §8 | Contract §9 item 11 |
| 12 | `packages/spine/tests/test_migrations.py` | changed (B + cures) | none | — |
| 13 | `packages/spine/tests/test_tenant_coherence.py` | **changed (PR-111's census cure)** | none | — |
| 14 | `verifier/EXPORT_FORMAT.md` | changed (B) | none | — |
| 15 | `ARCHITECTURE_MAP.md` | changed (B; regenerated at ce911f40) | regenerate only: `python3 tools/archmap.py > ARCHITECTURE_MAP.md` | derived |
| 16 | `db/apply_harness.py` | changed (B) | none | — |

**Count.** The C maker changes **6** of the 16: #2, #5, #7, #10, #11, #15. The rest stay byte-identical to the base the maker is given. That base is ce911f40, or the tip that also carries maker 4660's `handoff.py` cure (E-13).

**The seventeenth path — SR-1, adopted as E-1 by PR-113 and carried with PR-115's conditions.**
- **The file and the edit.** `packages/spine/tests/test_living_loop.py`, `LivingLoop.test_ONE_INCIDENT_IS_CARRIED_BY_THE_WORKERS_OWN_BEATS`: exactly one added element, `"emergency_handoff"`, first in the `stopped_before` list. Nothing else in the file changes.
- **Why it is unavoidable.** The contract's organ placement makes it so; the list's own comment calls a missing organ "an organ a stopping worker could still start".
- **The test is E\*.** `exchange/investigations/testing-inventory-INV-4507.md` classifies it as "**E\*** (a stored record read back through its own reader)" — door 4659 re-derived this.
- **What landing it needs** (PR-115, adopting door 4659's A2; `exchange/CHECKER_CHANGES.md`'s opening sentence: an entry "before it merges"): (1) a register entry before merge, (2) one ordinary door, (3) one bypass door, (4) a revert command, (5) a digest line.
- **Beside the question for the founder (FF-3):**
  - Contract §8 family 14: "old test bodies/negative predicates unchanged";
  - PR-81: "Old126migrations and incumbent assertions/negative predicates remain";
  - two precedents, each adding one element to the same list inside its feature commit, with no register entry. I verified both at I:
    - `e7cfdbb1` adds `"terminal",` (`git -C "$I" show e7cfdbb1 -- packages/spine/tests/test_living_loop.py | grep -n -E '^\+ +"terminal",'` → one line);
    - `13efd834` adds `"workorder",` (same command with `"workorder"` → one line).
  - `git -C "$I" grep -n -E 'test_living_loop|stopped_before' -- exchange/CHECKER_CHANGES.md` finds one line, and it belongs to a deletion-batch entry, not to either addition.

**Conditional returns (no plan item; stop and return if they occur).**
- **SR-2 — journey 1 (E\*: `JourneyOne::test_A_MEMBER_REPORTS_and_a_STRANGER_VERIFIES_EVERY_LEG`).** Its `fire` card reaches `contact_attempted` before BEAT 4, and the tenant has no ratified artifact. Under v2, BEAT 4's pass 1 discovers it as `waiting_proof`, and pass 2a manualizes it `artifact_missing` in the same beat (A7: no head at all). Pass 5 finds no on-call contact (no migration seeds `spine.oncall_contacts`: `git -C "$I" grep -n 'INSERT INTO spine.oncall_contacts' -- 'db/migrations/*.sql'` printed nothing), so it writes `unconfigured_contact` and no `page.sent`. The later API confirmation takes the mirror's episode branch → `human_confirmed`. The staged facts added for `fire` are `redirect.handoff_progress` (`discovered`, `manual_required`, `human_confirmed`). The story assertions are ordered subsequences (`rest = rest[rest.index(literal) + 1:]`), so they should hold. **Not run.** A red is a C defect or a scope return, never an edit of journey 1.
- **SR-3 — other `beat` callers.**
  - The modules that make `contact_attempted` cards are `test_api`, `test_console_holds`, `test_console_text_boundary`, `test_deflection_channel`, `test_governed_handoff`, `test_journey_1_member_reports`, `test_overlay_release`, `test_statespec`. The command is `git -C "$I" grep -l -E 'deflection-rendered|deflection_rendered|contact_attempted' -- 'packages/spine/tests/*.py'`.
  - The only two of those that also call `beat` are `test_governed_handoff` and journey 1. The 15-module `beat`-caller list is `git grep -l -E '(^|[^a-z_])beat\(|run_forever\('`.
  - No migration seeds a card.
  - Every `beat` caller's connection must now meet §2, or its beat gains `errors['emergency_handoff']`. Journeys 3 and 5 reuse `loop.LivingLoop.__dict__["setUpClass"]`, whose connection is `psycopg.connect(db_util.DSN, autocommit=True)` (`test_journey_3_recipient_guided.py` and `test_journey_5_verifier_establishes.py` both bind it; `test_living_loop.py`'s `setUpClass`), so autocommit holds there.
  - The maker runs the whole automatic set.
- **Owed, not a path.** PR-110: the explicit 30-minute acceptance "stands for the integrated source unless a later change touches that path" (and is then re-run). `paging.py` changes under C, so it is **re-run** on the C candidate.

---

## 8. The witness plan

### 8.1 The end-to-end verdict, and how the "refused by an e2e?" column is measured

**C-W1 = the walking test, byte-identical, from its intended RED to GREEN.** Its assertions (read at I; unchanged since fa196756):
- `result['errors'] == {}`;
- `understanding` and `page` report `unconfigured`;
- `chain` is present;
- exactly 1 SQLite `receipts` row for the tenant and 1 `calls` row with `observation='accepted'`;
- the request binds the ratified artifact and the fixed template for this card and report;
- `outcome == 'accepted'`, and `receipt_sha256` equals the independent canonical hash;
- exactly 1 staged governed `redirect.contact_attempted` bound to the receipt and the sealed predecessor, with no `surface`;
- the overlay is still `contact_attempted`;
- 0 notices.

**Its RED is recorded on maker 4653's branch tip, not yet on ce911f40.** PR-112 records 4653's module run reaching "the intended Walking RED", `0 != 1`, at the target assertion "Ready governed work needs its first durable fake receipt". PR-114 schedules the verification run on ce911f40. I did not run it.

**The "refused by an e2e?" column (A12).** The plan's answer in §8.2 is a **prediction**. TESTING_DOCTRINE §3 step 4 requires running **E\*** on each σ with run lines, and E\* is **200** tests after §8.9 ("E\* = 195 (§8.8) + 5 = **200**"). Several of them drive `beat` and will run the new organ: the living loop's `test_the_LOOP_ENDS_AT_RESOLVED…`, eight `test_terminal_organ` tests, and journeys 1–5.

**The maker, or the bypass door, measures the column:**
1. apply each σ in a scratch worktree;
2. run E\*;
3. keep the run lines.

A σ that some E\* test refuses makes its witness REDUNDANT (doctrine §1 (S2)); the plan does not presume the result. The walking test is **not** in E\* (FF-1). Until it is, it is the unit's named verdict, not part of that arithmetic.

**Regression witnesses (existing; must stay green; never edited):**
- journey 1 (SR-2);
- the living-loop stop test (changed only by SR-1's one element);
- every existing `GovernedHandoffCutB*` method;
- races `GovernedFakeReceiptTest`;
- the PR-97/PR-110 30-minute acceptance, re-run because `paging.py` changes.

### 8.2 New witnesses (written and committed before the C code)

**Common rules.**
- **RED discipline.** Every witness drives the **incumbent** `beat(conn, tenant_id=…, adapter=…, claimant=…)`, or B-present names only (`GovernedHandoffFake`, `initialize_fake_store`, `load_authority`, the SQL). It never calls `handoff.sweep` directly, so its RED on integrated B is a named assertion about zero governed work, never an `ImportError` (PR-82; CS).
- **Kill points and barriers** are test-apparatus wrappers of B-present seams, applied in a child process: `GovernedHandoffFake.lookup` / `.accept`, `triage.handoff.load_authority`, and a psycopg connection wrapper that watches its own statements. Contract §7: "Callback process-kill barriers belong to the new test apparatus".
- **Children that must see a second beat** (C-W6, C-W9) reconnect with `worker._connect` after the world error and call `beat` a second time before exiting (door item 6, point 9).
- **Roles (A8).** C-W10, C-W11 and C-W17 hand `beat` a session-level `spine_app` connection: `psycopg.connect(make_conninfo(db_util.DSN, options='-c role=spine_app'), autocommit=True)` plus `set_config('app.tenant_id', …, false)`, B's own idiom (`test_governed_handoff.py`, the two `options='-c role=spine_app'` sites). The others use the owner DSN, as C-W1 does, and say so.
- **"Asserts on"** names where each σ bites: **state** (rows, receipts, calls), **failures** (`out['emergency_handoff']['failures']`), or **errors** (`out['errors']['emergency_handoff']`).
- **"First RED on B"** names the first assertion expected to fail on integrated B (A11).

| witness | failure mode(s) | construction | σ (one hunk) → asserts on | first RED on B |
|---|---|---|---|---|
| **C-W2** two-contact ladder | bounded ladder; next due from **entry**; exhaustion; Contract §8 family 1's "exact artifact+deadline pair" | a two-contact artifact. Beat → contact 0 accepted **at once**: the governed fact's `first_due_at` = origin + 60 s and `first_deadline_met` true. Wait to `entry_at` + 60 s → beat → `contact_advanced` (`next_due_at` = entry + 60 s), contact 1 accepted. Wait → beat → `ladder_exhausted` + page or `unconfigured_contact`. `calls` accepted = 2 | skip the advance branch (exhaust after contact 0) → **state** | `calls` accepted = 1 after beat 1 (0) |
| **C-W3** discovery without adapter, window or config; shadow; `engaged` exclusion; restart | F1; family 11 | `adapter=None`, `window_at=None`: (a) tenant with no artifact → `artifact_missing`, owner unassigned, `unconfigured_contact`; (b) an artifact → `queued` → `adapter_missing` + page state; (c) a `human_relay` artifact → `shadow_relay`, zero calls; (d) an `engaged`-only card → no episode; (e) a second beat → no second episode, no second `discovered` fact | give the organ a seam gate on the fake → **state** | "one episode" for (a) (0) |
| **C-W4** two-beat fold boundary | Contract "Actual worker order"; family 4's "worker's governed contact event" | render then beat N with **no** prior fold → `waiting_proof`, zero `calls`, `origin_at` = the stage's `created_at`; beat N+1 → bound and dispatched in the same beat, one receipt; beat N+2 → no second episode, no `unsupported_occurrence` (the governed fact is no predecessor: `eh_predecessor` reads `surface='member_web'` only — an assertion with no C σ of its own, disclosed) | call `fold_staging` from the performer → **state** (zero calls in N). v1's second σ dropped: `origin_at` is guard-derived (A10) | "episode `waiting_proof` after N" (no episode) |
| **C-W6** B ACK lost | F4 / U8; A16 | child: a connection wrapper forwards the **COMMIT following the permit INSERT**, then raises a connection error and closes the socket; the child reconnects and beats again, then exits. Parent: the fake's `calls` = 0; the child's stderr carries the attempt id; after ≥ 10 s, a parent beat → D settles g=1 → B g=2 → one receipt, `entry.lease_generation` = 2 (or 1 if the B rows did not commit) | enter any `claimed` row whose claimant equals this process's (the child's second beat then calls) → **state** | "a claimed row exists after the child" (none) |
| **C-W7** death before B's COMMIT / after B's ACK / at C1 | F2, F3 (folded, A13), F5, F6 | three kill points in the child: (i) the wrapper exits the process just before sending B's COMMIT; (ii) patched `lookup` → `os._exit` (after the ACK); (iii) patched `accept` → `os._exit` before the real call. Parent: (i) the next beat prepares `attempt_ids[0]`, one receipt; (ii)/(iii) zero calls before expiry, then settle g=1 and reclaim g=2, one receipt, the old permit unused | remove pass 3's expired-claim arm → **state** (no receipt after expiry) | "claimed row exists after the child" for (ii) (none) |
| **C-W8** death at C2 (+ family 10 through the worker) | F7; family 7's "accepted replay lookup" | child: real `accept`, then `os._exit(23)`. Parent after ≥ 10 s: *known* recorded; 1 governed contact; `calls` 1 `accepted` / 0 `replay`; **permit count unchanged by recovery**. Sub-cases between the child's death and the parent's beat: (a) revocation via the route, (b) a campus freeze via `set_freeze` — the receipt is recorded anyway, zero accepts | D calls `accept` instead of lookup-first → **state** (a `replay` row) | "fake receipts = 1 after the child" (0) |
| **C-W9** outcome ACK lost | F8 | the wrapper drops the ACK of the fence's COMMIT; the child reconnects and beats again. Zero further calls | retry `accept` after an uncertain outcome COMMIT → **state** | "receipts = 1" (0) |
| **C-W10** concurrent discovery (`spine_app`) | R1 | two threads, two `spine_app` connections, one card. A wrapper on the loser's connection pauses **before its first `INSERT INTO spine.emergency_handoffs`** until the winner's beat returns, so the race is deterministic (A10). One episode; one `discovered` fact; both beats' `failures == []` | drop `ON CONFLICT … DO NOTHING` (the loser raises `UniqueViolation`) → **failures** | "one episode" (0) |
| **C-W11** concurrent dispatch (`spine_app`) | R2 | two threads, `spine_app` connections, the same queued episode and fake. A wrapper pauses the loser after its pass-4 SELECT until the winner's beat returns. One receipt; `calls` accepted 1; both `failures == []` | **read B's precondition before `ROWS(ep)`** (the loser then tries to prepare and meets `eh_attempt_slot`) → **failures** (A10's replacement σ) | "one receipt" (0) |
| **C-W13** connection contract | R18; A5, A6 | an organ-worthy setup (a rendered, folded card) so the performer would write. Cases: (i) INTRANS (caller's own statement open); (ii) autocommit False, IDLE; (iii) session `default_transaction_isolation` RR, and SERIALIZABLE; (iv) **`conn.isolation_level = psycopg.IsolationLevel.REPEATABLE_READ`**, and `SERIALIZABLE`, on an autocommit connection. Each: `out['errors']['emergency_handoff'] ==` exactly `"HandoffRefused: This act requires an idle autocommit connection."` ((i), (ii)) or `"HandoffRefused: This act requires READ COMMITTED."` ((iii), (iv)); no handoff rows visible to an independent connection; zero `fake.lookup` calls (a counting wrapper around the real method); the caller's transaction still `INTRANS` in (i) | remove the performer's `_connection` call (i–iii), or its `isolation_level` check (iv) → **errors** | `errors.get('emergency_handoff')` is `None` |
| **C-W14** lease expires during a live callback | R4 | child: patched `accept` sleeps 11 s, then the real call. A parent worker beats at ≈ 10.5 s → contention ≥ 1, no call. The child's receipt is recorded; `over_budget` ≥ 1; 0 `replay` | commit the fence after `eh_validate_entry` and call `accept` outside it → **state** (a `replay` row) | "receipts = 1" (0) |
| **C-W15** window-independent paging | F9; Contract §4 | `window_at=None`: (a) a manual episode with on-call configured → an `emergency_handoff` page; (b) no on-call → `unconfigured_contact`, later configured → page; (c) **explicit `acceptance_` method** (PR-97): stale sealing after the real 30-min clock, no window | move the page pass behind `window_at` (a); omit its stale step (c) → **state** | "one emergency page" (0) |
| **C-W16** authority changes between B and C (B1) | R5a, R5b, R6 | tenant with an artifact; a barrier in a test-side wrapper of `triage.handoff.load_authority`, which runs after B's ACK and before the fence. **Invalid set** (each its own case): revoke via the route; replace via the artifact route (`replaces_artifact_id`); a newer graph release (owner-labelled fixture row); owner disabled (owner-labelled `UPDATE spine.operators SET active=false`). Assert zero calls, `manual_required` with the exact reason (`artifact_revoked`, `artifact_revoked`, `release_changed`, `owner_unavailable`), and after expiry the claimed row `cancelled`. **Drift set:** campus freeze via `set_freeze(…, tenant_id=…)` (its first INSERT on a fresh tenant); global freeze via `set_freeze(…, tenant_id=None)`; cap change (owner-labelled `send_policy` row — no cap producer exists in `packages/`). Assert zero calls; after expiry **`pending` at g=1 with `recovery_completed{not_seen}`, phase `queued`, `manual_reason` NULL**; for a freeze, the next beats make zero calls and count `held.drift`; after lifting, `lease_reclaimed` at g=2 and one receipt with `lease_generation` 2; for the cap, reclaim at g=2 at once. **Opposite order (R6):** the campus-freeze INSERT from another connection during patched `accept` waits; the receipt is recorded; later starts are held | skip `eh_validate_entry` (the freeze case calls: `load_authority` reads no freeze) → **state**; settle `pending` regardless of `eh_invalid_reason` (invalid set: the guard refuses) → **failures** + **state** | "a claimed row exists after B" (none) |
| **C-W17** contention before entry (`spine_app`) | R8 | a second connection holds `LOCK TABLE spine.emergency_handoff_heads IN ROW EXCLUSIVE MODE` across one beat: `contention` = 1, errors empty, zero calls; after release, the next beat dispatches | treat `55P03` as fatal (raise) → **errors** | `out.get('emergency_handoff', {}).get('contention') == 1` (reads `None` on B) |
| **C-W18** DB error after a possible entry | R10 | child's patched `accept` first opens a second connection holding `LOCK TABLE spine.event_staging IN SHARE MODE`, then the real call; the outcome's staging insert times out and the fence rolls back. Parent after expiry: *known* recorded, 0 `replay` | on an outcome-write error, call `accept` again → **state** | "receipts = 1" (0) |
| **C-W19** SQLite busy during accept | R11 | a test SQLite connection holds `BEGIN IMMEDIATE` during the beat → accept-result `unavailable`, `reconcile`, P, `backend_unavailable`; release; later beats → `not_seen` → settle → `seam_restored` → reclaim → one receipt | treat an `unavailable` accept as not-entered and re-claim without lookup → **state** | "outbox `reconcile`" (no row) |
| **C-W20** store missing / wrong UUID (performer truthfulness) + R14 | R12; GD §1; R14 (folded, A13) | move the store file away (or seat a fake with another `store_uuid`): no `not_seen` is ever appended for the pinned attempt; P stays; the file is never created; over several beats **`contact_index` stays 0** and no attempt exists at index 1 (R14); restore the file → recovery | map a lookup `unavailable` to `not_seen` → **state** | "P true" (no episode) |
| **C-W21** cap boundary (+ family 7) | R13 | (a) 11 queued episodes, one beat: 10 permits, 10 receipts; the **newest** is held (`held.cap`), no claim, no permit (oldest-first). (b) The 9/10/11 case: 9 reservations made in one beat, then 2 more episodes: one start, one held. (c) Two workers race for the 10th slot (two connections, a wrapper pause): exactly one permit | wrap claim+permit in a savepoint and commit a claim without a permit on `eh_budget` → **state** | "10 receipts" (0) |
| **C-W22** 70-s horizon; cap-induced missed deadline retained; late first contact (B code: `eh_budget`, the deadline guards) | R13; family 6 "after first deadline", family 7 "cap-induced missed deadline retained" | real waits ≥ 70 s (an `acceptance_` method if it cannot fit the 1800-s shard). The held episode's `first_deadline_missed_at` is set and paged; when it later starts, its governed fact has `first_deadline_met` false | **B-code witness** — its RED is taken under the named σ (change `interval '70 seconds'` in `eh_budget`, in a scratch worktree), not on integrated B, where its schedule needs the performer (a setup failure earns no RED) | under σ only |
| **C-W23** confirmation vs dispatch (B2) | R7; family 12 | **(a)** fence first: confirm via the route while patched `accept` holds → confirm waits; after, `observed` history kept, P false, no later start. **(b)** confirm between B and C (barrier in `load_authority`): the outbox is **`reconcile`**, the episode `human_confirmed`, **P true**; the fence refuses; **zero calls**. **(d)** after expiry D: `not_seen` → `cancelled`, `recovery_completed{not_seen}`, P false. **(c)** `confirm_handoff` nested in an outer transaction that rolls back → the episode unchanged. **(e)** family 12: confirm after `ladder_exhausted` → `human_confirmed`; confirm while `awaiting_human` after contact 0 → no contact 1 | (d): D skips `human_confirmed` episodes → **state** (P never closes). (a)–(c) are **schedules over B/incumbent code** (the SQL mirror, `confirm_handoff`'s transaction, PostgreSQL's card lock), labelled as such (A11). Their RED is taken under named σ's in a scratch worktree, not on integrated B: (a) commit the fence after `eh_validate_entry` and call `accept` outside it (confirm stops waiting); (b) remove the mirror's `claimed → reconcile` arm in `eh_existing_fact_mirror`; (c) make `confirm_handoff` commit outside its caller's transaction | (b): "outbox `reconcile`" (no row); (c) is green on B by construction |
| **C-W24** clean refusal keeps the cadence | R15 | `initialize_fake_store(…, refused_contact_refs=("fictional-safety-desk",))` on a two-contact artifact: `observed/refused`, no governed contact; at entry + 60 s `contact_advanced` to index 1 | **skip the advance after a refused outcome** (A10's replacement σ) → **state** | "attempt `observed/refused`" (no attempt) |
| **C-W27** invalid authority after discovery; pending row cancelled | Contract §4; `zz_eh_episode_mirrors` | B's design never leaves a never-claimed `pending` row, and within one beat a settled `pending` row is reclaimed by pass 4. So the pending row is made to persist under **drift**: C-W16's campus-freeze schedule up to "`pending` at g=1, `held.drift`". Then revoke via the route, then beat → `manual_required/artifact_revoked` (pass 2a); the pending row **`cancelled`** by `zz_eh_episode_mirrors`; zero calls; `failures == []`. Lift the freeze at the end | manualize without reading `eh_invalid_reason` (e.g. write `artifact_missing`; the guard refuses) → **failures** + **state**. v1's σ (skip the pass-2a arm) is masked by §3.4's fallback manualization after a refused B, so it is not used | "a claimed row exists after B" (none) |
| **C-W28** seam recognition | §1 | the fake in the seam: `dispatch` = `unconfigured`; an approved ordinary notice is not sent. A **subclass** of the fake, and an object carrying `wire='governed_handoff_fake'`, are **not** recognised: zero governed receipts, ordinary path | `isinstance` for `type is`; or recognition by `.wire` → **state** | "`dispatch` = unconfigured" (B passes the fake to `_dispatch`) |
| **C-W29** starvation (B3) | R20 | a tenant with **no artifact**: 20 web reports rendered, folded, beaten → 20 `manual_required/artifact_missing` (absorbing; real producers). Then ratify and fold an artifact; render and fold a 21st report; one beat → **the 21st is dispatched: one receipt**. Variant with `adapter=None`: the 21st is `adapter_missing` and paged; the 20 are paged too | v1's selection (`ORDER BY coalesce(next_due_at, origin_at) … LIMIT 20` over all open episodes) → **state** | "one receipt for the 21st" (0) |
| **C-W30** injected `now` has no authority | family 6 | beat with `now` far in the past, then far in the future, over a due queued episode: dispatch happens by the DB clock; no `deadline_missed` and no due-time change from `now` | use `now` for the due comparison → **state** | "one receipt" (0) |

**Numbering.**
- C-W5, C-W25 and C-W26 do not exist. In v1, C-W5 was F2/F3, now folded into C-W7; C-W25 was R14, now folded into C-W20; C-W26 was shadow relay, now in C-W3.
- **C-W12 is dropped** (A10). R3 (stale generation while an old permit is live) is refused twice: by C.2's Python re-read (`claimant == mine`, `lease_generation == g`) and by `eh_validate_entry`'s `eh_entry_claim`. A one-hunk σ of either is masked by the other, so by TESTING_DOCTRINE §1 no witness has signal. CS's owed schedule "Old permit still live" is met instead by the bypass door's σ-run that removes both (§8.4).
- New ids **C-W29** (B3) and **C-W30** (A9).

**Count.** 25 new witness rows: C-W2, 3, 4, 6, 7, 8, 9, 10, 11, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 27, 28, 29, 30.

**Minimum real-clock waits implied by the constants (not measured).**
- ≥ 10 s each: C-W6, C-W7, C-W8, C-W14, C-W16, C-W18, C-W19, C-W20, C-W23(d), C-W27.
- ≥ 120 s: C-W2. ≥ 60 s: C-W24.
- ≥ 70 s: C-W22.
- ≥ 30 min: C-W15(c).

Anything that cannot fit the sealed 1800-s shard (PR-97) becomes an explicit `acceptance_` method with its own owned run.

**One more common rule.** Every assertion reads the organ's value defensively, e.g. `out.get('emergency_handoff', {}).get('contention')` and `out['errors'].get('emergency_handoff')`. On integrated B, where the key does not exist, the witness then fails **as an assertion** — never as a `KeyError`, which would be a setup-shaped failure that earns no RED.

### 8.3 Contract §8 variants door 4659 listed (A9): a row or a stated reason for each

| family | variant (contract §8's words, at most 15) | where | note |
|---|---|---|---|
| 1 | "C first approved fake contact with exact artifact+deadline pair" | C-W2 (governed fact `first_due_at`, `first_deadline_met` true); C-W22 (`first_deadline_met` false) | C-W1 stays frozen |
| 6 | "worker injected now has no authority" | C-W30 | — |
| 6 | "forward jump" (and "DB regression") | none | needs a DB clock override, which the record forbids; stated, not claimed |
| 7 | the 9 of "9/10/11" | C-W21 (b) | — |
| 7 | "concurrent workers" at the cap | C-W21 (c) | — |
| 7 | "accepted replay lookup" consumes no permit | C-W8 (permit count unchanged by recovery) | — |
| 7 | "oldest-first" | C-W21 (a) (the newest is held) | — |
| 7 | "cap-induced missed deadline retained" | C-W22 | — |
| 8 | "replace" | C-W16 invalid set | — |
| 8 | "existing … global freeze" | C-W16 drift set (`set_freeze(tenant_id=None)`) | — |
| 8 | "policy/cap/release/owner change" | C-W16: cap (drift), release and owner (invalid) | the cap row is an owner-labelled fixture: no cap producer exists in `packages/` |
| 8 | expiry | none | not constructible without waiting 604,800 s; no backdating |
| 9 | "stopped worker before … intent commit" | C-W7 (i) | folded; §8.4 |
| 10 | "historical acceptance then revoke, freeze, expiry" through the worker | C-W8 (a) revoke, (b) freeze | expiry as in family 8 |
| 10 | "Unknown receipt prevents next contact" | C-W20 | folded; §8.4 |
| 12 | "confirmation versus retry/exhaustion in both orders" | C-W23 (a), (b), (e) | — |

### 8.4 What is folded, what is not written, and the collision with the contract's mandatory list (A13)

**The collision, named.**
- Contract §8 says: "All finite cases below are mandatory prospective members".
- The testing doctrine (ruling 99) says a part-level test "exists only as the named witness of a written failure mode", and a test that no one-hunk σ reddens asserts nothing (TESTING_DOCTRINE §1).
- For F2/F3 (family 9, "stopped worker before … intent commit") and R14 (family 10, "Unknown receipt prevents next contact"), no C-code σ exists:
  - the attempt id is SQL-derived (`eh_attempt_guard` sets `NEW.attempt_id := e.attempt_ids[k]`);
  - the guard refuses an advance while P, and a new preparation while a `reconcile` row exists.

**The resolution (engineering, stated so a door can refuse it).** Each mandatory variant is carried as **extra assertions inside a witness that has signal for another σ**: F2/F3 in C-W7(i), R14 in C-W20. The contract's list is exercised; no standalone test is written to decorate. Each folded assertion is disclosed as having **no σ of its own**, so a later deletion batch cannot count it as signal. If the orchestrator reads the contract as requiring standalone tests, that is his call; the cost is two tests with no σ.

**Not written, and why.**
- **R3 / C-W12:** doubly enforced (§8.2 numbering).
- **R9:** no construction (`40001` is impossible under READ COMMITTED; `40P01` is pre-empted by `lock_timeout`).
- **R16:** needs a DB clock override.
- **R17:** outside the finite fault model.
- **R19:** the E-3 amendment unit writes its own source-first witness (PR-113), and it disappears when that comparison is dropped.

**The three-lock isolation matrix** (Contract §8 family 5: "remove each in isolation and require another boundary to refuse") is a **bypass door's σ-run**, kept as diffs and run lines per TESTING_DOCTRINE §3. It is not a committed test that mocks locks; the contract refuses "fake success solely from mocking all three locks". The cells:
- **lock 1 removed** (`load_authority` skipped): lock 3 must refuse revoked / replaced / graph-changed / owner-disabled — the C-W16 invalid set.
- **lock 3 removed** (`eh_validate_entry` skipped): lock 1 refuses revocation, but **nothing refuses a freeze or a cap change** — C-W16's drift set bites.
- **R3's two refusals removed together** (C.2's Python re-read **and** `eh_validate_entry`'s claim/generation clause): an old claimant holding a live permit must then reach the call. The door measures that each alone is sufficient, and that the pair is not decorative.
- **Lock 2** (the stored guards) cannot be removed by the performer.

---

## 9. Forks for the founder, and the orchestrator's decisions

### 9.1 Founder forks (his; not decided here)

**The plan opens no new founder fork.** Contract §1 reserves a change to "who may authorize a real class, recipients/content, human hold release or institutional promises", and the frontier adds "real egress". Cut C as planned touches none of these:
- fictional tenants only (`not_fictional`);
- the concrete fake only;
- the ratified contacts and the fixed template only;
- human confirmation stays the incumbent act.

PR-113 names three items as his, in one batch. They are restated with what PR-115 added.

**FF-1 — E\* admission of the walking test, once green.**
- *Hold:* the stop note keeps "formal CHECKER_CHANGES/E*/ledger/floor/admission holds".
- *First recommendation:* keep it outside E\* for Cut C, as the unit's named verdict. Bring the admission to him with the doctrine keeper's §2 classification (E-6).
- *Second recommendation:* ask him now, so that §8.1's column has a named E\* member to answer against.
- *Reasoning, bare:* the admission is a metadata act already refused once under delegated authority. The unit's evidence does not need it; only the doctrine's redundancy arithmetic does.

**FF-2 — how Cut C leaves the machine.**
- *Hold:* the stop note, item 7: "External cuts/PR/CI/merge sequencing still awaits the specific founder disposition".
- *First recommendation:* keep A, B and C as local commits and bring one disposition for the whole unit once C's full local oracle is green.
- *Second recommendation:* A+B first, C after.
- *Reasoning, bare:* one coherent unit is cheaper for him. Splitting lands a producer whose performer does not exist.

**FF-3 — SR-1, the seventeenth path, as a checker change on an E\* test (PR-115 adopted door 4659's A2).**
- *The facts for him:*
  - the one added list element, and why the contract makes it unavoidable (§7);
  - the register's five requirements (an entry before merge, an ordinary door, a bypass door, a revert command, a digest line);
  - contract §8 family 14, "old test bodies/negative predicates unchanged", and PR-81, "Old126migrations and incumbent assertions/negative predicates remain" — the element adds an assertion and removes none;
  - the two precedents, `e7cfdbb1` (`"terminal"`) and `13efd834` (`"workorder"`), which added one element each inside their feature commits **with no register entry** (verified at I; §7).
- *First recommendation:* land it with all five register requirements, as PR-113/PR-115 already direct the hand. He is told, so he may say otherwise.
- *Second recommendation:* he rules it his own act before landing, and Cut C waits.
- *Reasoning, bare:* the change strengthens the list the E\* test pins. The precedents show the same act done twice without the register, which is the practice the register exists to end.

### 9.2 The orchestrator's decisions — as recorded, and what v2 adds

| id | status in the record | what v2 adds (inputs, not decisions) |
|---|---|---|
| **E-1** | adopted (PR-113), with PR-115's five conditions | §7's facts; FF-3 |
| **E-2** | adopted as a reviewed 0127 amendment, source-first (PR-113: "a final non-eligible predecessor status is the reason when the predecessor is null") | **Scope input for the amendment unit.** PR-113 records only the *source* side. The *artifact* side has the same defect: an awaiting-fold `waiting_proof` episode whose source later becomes `eligible` while the tenant's head artifact is revoked, expired, `human_relay` or has unavailable actors. `eh_invalid_reason` still returns `artifact_missing`, which is false because a head exists. The discovery INSERT would have said `artifact_revoked` / `artifact_expired` / `shadow_relay` / `owner_unavailable`. First recommendation: amend `eh_invalid_reason` so that, for a null `artifact_id`, it computes exactly what the INSERT branch computes (source status first, then the head artifact). Second: amend the source side only, and leave artifact-side cases un-nominated but paged (§3.3). Until the amendment lands, v2's pass 2a manualizes a `waiting_proof` episode only in the one case that is already truthful (no head at all; A7) |
| **E-3** | adopted: drop `eh_receipt`'s `decided<entered`, keep every DB-clock check; its own witness (PR-113; section citation corrected in PR-115) | none. R19 depends on it |
| **E-4** | first recommendation adopted: no new cause; D records the known receipt; `unresolved_claim_recovered` only if D cannot | none |
| **E-5** | first recommendation adopted: `paging.py` additive; `sweep_pages`/`_page` byte-identical | none |
| **E-6** | first recommendation adopted: the doctrine keeper classifies the walking test (feeds FF-1) | none |
| **E-7** | adopted: run journey 1 unchanged; never edit it | v2's prediction for journey 1 (§7 SR-2): `artifact_missing` at BEAT 4, `unconfigured_contact`, then `human_confirmed` |
| **E-8** | **second recommendation adopted by PR-115**: `backend_conflict` becomes reachable for a receipt lacking first-entry evidence, built in the 0127 amendment unit beside E-2 and E-3, **not by the C maker** | **One design question the amendment unit must answer** (not C's). The fake's `GovernedHandoffFake._existing` returns `Lookup("conflict")`, with no receipt, for a stored receipt whose entry metadata fails `canonical_entry`. So the performer never holds such a receipt to submit; it can only append a `conflict` observation, which the guard maps to `outcome_unknown`. Making `backend_conflict` reachable therefore needs either (a) the guard classifying a `conflict` observation as `backend_conflict` under some stated condition, or (b) the fake distinguishing that case — and the fake is frozen (Contract §7). The C performer passes the fake's status through unchanged either way |
| **E-9**, **E-10**, **E-11** | first recommendations adopted | E-11's bound now applies per pass (§3.1) |
| **E-12 (new)** | — | **A residual for the amendment unit.** A `waiting_proof` episode whose source is `eligible` and whose head artifact's ratification proof is **`refused`** (`eh_artifact_proof`) can never bind, and `eh_invalid_reason` has no proof branch, so it can never be manualized either. The manual-reason CHECK list has no reason for it. v2 does not nominate it (pass 2a's arms exclude it) and pass 5 pages it once `first_due_at` passes; it stays visible in the read. First recommendation: the amendment unit decides whether a refused proof maps to an existing reason or needs a contract amendment. Second: accept "un-nominated, paged, visible" as the finite behaviour and record it. The same residual touches §3.4's classification: a **queued** episode whose artifact proof stopped being `sealed` gets `eh_entry_authority` from B with a null `eh_invalid_reason`. It would be counted `held.drift`, which is correct in effect (held, visible, paged) but mislabelled. The label is exact only once this residual is decided |
| **E-13 (new)** | — | **Sequencing.** PR-114's maker 4660 cures `triage/handoff.py` (the revocation replay format) on its own branch. C also edits `handoff.py`, in new functions only. First recommendation: brief the C maker on the tip that already carries 4660's integrated cure. Second: brief on ce911f40 and resolve the textual merge at integration, re-running the affected producer witness |

---

## 10. Could not determine

1. **Whether any v2 prediction holds when run.** Nothing was run against a database; each prediction is read from 0127 and the Python at `ce911f40`. That covers:
   - the drift path settling to `pending` and holding (B1);
   - the `claimed → reconcile` confirmation path (B2);
   - the pass predicates draining (B3);
   - the `isolation_level` path (A5);
   - `ON CONFLICT DO NOTHING` under `spine_app` with FORCE RLS and the ALWAYS BEFORE trigger;
   - every σ bite in §8.2.
2. **The walking test's RED on ce911f40.** PR-112 records it at 4653's tip; PR-114 schedules the verification run on the integrated tip. I did not see that run's result.
3. **Journey 1 and the living loop under C.** Predicted (§7), not run.
4. **Clock skew between the Docker VM and the host** (R19). PR-113 records one probe ("no gross skew now"); I did not repeat it.
5. **The fixture's `deadlock_timeout`.** `db_util.start_db` passes only `-c max_connections=150`. The claim that `40P01` is pre-empted rests on PostgreSQL's default of 1 s, unread from a live server.
6. **Runtimes.** Only minimum waits are given; nothing is measured against the sealed 1800-s shard.
7. **Feasibility of the connection wrappers** (C-W6, C-W7(i), C-W9, C-W10, C-W11, C-W21(c)): drop an ACK after forwarding COMMIT, exit before COMMIT, pause before a statement. These are designs I did not build.
8. **Whether the pass predicates' per-row function calls** (`eh_predecessor`, `eh_invalid_reason`, `eh_artifact_proof`, `eh_authority_actors` in WHERE clauses) cost acceptably at a campus's episode count. Not measured. The sets they scan are bounded by live, non-inert work.
9. **Artifact expiry, DB clock regression and forward jumps** — not constructible without backdating or clock overrides, which the record forbids.
10. **The contract's "Email and other organs remain independent"** — E-10 adopted a reading; the author's intent is not recoverable from the text.
11. **An observation (unchanged from v1):** `eh_current_epoch`'s returned object pins versions (freezes, cap, settings, graph, artifact, owner), not every field of Contract §5's epoch list. Mode, synthetic and predecessor are enforced as predicates instead. It is B's surface; I did not judge it.
12. **Import-cycle risk** from `worker.py` importing `triage.handoff` (which imports `api.session`). The maker runs `python3 -c "import packages.spine.worker"` first.
13. **The token cost of this revision.** Not measurable from inside; the orchestrator's ledger records costs (PR-115 records v1's).

---

## 11. What this revision read, and conduct

**Read whole:**
- door 4659's report;
- PR-111…PR-115 in C's `PRESUMED_RULINGS.md`;
- `git diff fa196756 ce911f40` of 0127, all seven hunks.

**Re-read at I by named function:**
- `eh_episode_mirrors`, the `zz_eh_episode_mirrors` trigger, `eh_permit_guard`, `eh_attempt_guard`'s head, `eh_staging_guard`'s UPDATE/DELETE arms;
- plus confirmation, via the diff, that every other cited function is byte-identical.

**Also read:**
- psycopg 3.3.4's `_connection_base.py` (`_get_tx_start_command`, `isolation_level`) and `_enums.py` (`IsolationLevel`);
- `notify/freeze.py::set_freeze`'s signature and docstring;
- `exchange/CHECKER_CHANGES.md`'s opening and its one `test_living_loop` match;
- `git show` of `e7cfdbb1` and `13efd834` restricted to `test_living_loop.py`;
- the `setUpClass` binding of journeys 3 and 5;
- `ARCHITECTURE_MAP.md`'s organ-reading rule (in v1).

**Writes.** None anywhere except this file. v1 is untouched: `wc -c` → 103,618 bytes, and its sha256 prefix `73fc2fb8…` equals the value taken when v1 was delivered.

**Walls.** Searches were `git -C … grep`/`show`/`diff`/`log` over I and C, or `grep`/`sed`/`wc`/`shasum` of named non-walled files. No walled path was opened; no line from one was printed.
