*Saved by the orchestrator from investigator 4763 (RA-1 plan, Errata 1 after door 4774)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 2 of 2 in that transcript.*

# PLAN — RA-1, ERRATA 1: comparing the living audience with the approved one, and parking a change beyond the ratified magnitude (G-A14-a; the founder's ruling 164)

Investigator 4763. The clock was read with `date`: I began Errata 1 at Thu Oct 1 02:16:16 IST 2026 and handed back after 02:22:56 IST (20:52:56 UTC, Sep 30).

This hand-back is whole, and it supersedes the first. It applies door 4774's A1–A16 (C `exchange/session-prepared-2026-09-25/doors/ra1-living-audience-PLAN-DOOR-4774/REPORT.md`, read whole) under the hand's decisions as relayed. Every changed passage is marked **(E1·An)**.

## Basis

**The trees I read:**
- The build base is r17 `claude/r17-integration` = `d3c31be4c45adb9e415cb00cef0437f7988480dd`. I re-read it in my own detached worktree for this errata, and that worktree is now removed.
- `origin/main` is now `85434a0e40a8baea4ca094a29e73f407a55e47ff`. It holds records only since `aec4670b`: `git diff --stat aec4670b 85434a0e -- packages db tools evals web` printed nothing.
- In C (HEAD `cbff5cbe1`) I read:
  - the door's report;
  - `exchange/RULINGS_2026-09-30.md`, batches 12–15, whole: ruling 166 (AU-2), ruling 175, and the three "[No preference]" answers with the hand's reading.

**Effort.** My definition pins extra-high effort; the founder asked for high.

**Measurements.** I ran none this time. Every measured figure below is door 4774's, and each is attributed to it. I started no database and no container.

**The door's verdict.** SAFE with 16 advisories and nothing blocking. All 16 are applied below.

**What the brief got wrong, and what I carried over:**
1. The row asks for "a caller for `reassess_notice`", and that fails as written. The door **drove** it at r17 (charge 1). A "rides" second look on an approved notice sealed a fresh ordinary snapshot, and the fence refused that notice's send on three consecutive wired beats while the outbox attempts climbed 1→2→3. RA-1 gives `reassess_notice` no caller. The row's rewording is his (F-3).
2. The build base is r17. `escalation::open_task` exists only there.
3. The ratified magnitude is GROUNDWORK §7d row 6. Row 20 is inapplicable, because no churn calendar exists. Row 7 is B-5's envelope for approved notices.
4. The AC-14 floor's founder-lane "24 magnitude boundary + 10,000 property cases" fold into AC-11 property 18 (`MERGED_FLOORS_PROPOSAL.md`, the AC-14 row). They are not RA-1's.
5. **(E1·A1)** The existing unused B-2 evaluator, `notify/audience_delta.py`, was missing from my first §0, and my first §1 silently chose a policy it leaves open (the denominator, the direction, the zero base). Both are corrected in §0, D-14 and F-7.
6. **(E1·A15)** The program's "+20 s" and my first "45–70 s" are replaced by the door's measurements (§5).
7. **(E1·A16)** My first "14 beat-driving modules" was wrong. It is 12 by `worker.beat(` call sites at r17: `git grep -c "worker.beat(" -- packages/spine/tests | wc -l` printed 12.

---

## §0 What exists

References are by symbol. r17 line numbers are given only where I re-read them this session **(E1·A16)**.

**The approved audience (B) is a sealed set of references, resolvable to people.**
- `notify/compose.py::record_approval` binds the newest snapshot of the notice's lineage (`compose.NEWEST_SNAPSHOT`), and the artifact carries its `snapshot_id`.
- `criteria/people.py::seal_assessment` stores `inclusion_traces` as *"row references and the shape of the reasoning, and no person and no place"*.
- `notify/send.py::_signed_audience` (r17 :413) returns `(signed_people, members, withdrawn)`, where `members` filters revoked declarations because *"A REVOKED DECLARATION DOES NOT NOTIFY"*. `run_send` applies the count belt and sends *"THE SIGNED AUDIENCE, NEVER THE NEWEST"*.
- `notify/reassess.py::_approved_people` is the stricter historical resolver.

**The audience now observed (C) can be read without sealing anything.**
- `notify/living_candidate.py::acquire_candidate` (r17 :433) reads once on an owned idle autocommit connection.
- `_context` (:156) requires `n.state='notice_active' AND n.harm_correction=false`, pins the signed snapshot's graph and ontology, and calls `assert_active_card`.
- It runs `expand → resolve_people → union_declared_dependencies → dedupe` in one READ ONLY REPEATABLE READ transaction, and seals nothing.
- `_thresholds` (:225-230) holds each stage to `doubt is False and relations is None`.
- Its line 3 reads *"There is deliberately no product caller. Production purpose/access-audit custody is unresolved; absence of wiring is not an authorization mechanism."*
- **Measured by the door (charge 2):** B and C agreed in every observation made: 21 = 21 unchanged, and exact added and dropped sets under additions, supersession and a revocation. No false delta appeared in 154 observations.

**(E1·A1) The B-2 evaluator that already exists.**
- `packages/spine/notify/audience_delta.py` is the PR-64 "A" evaluator. It is unused, and its witness is `test_audience_delta.py`.
- Its header (r17 :5-6): *"Full B2 policy is UNEVALUATED: directional arithmetic does not settle its denominator or mixed-direction policy."*
- It carries row 6 as `_SEEDS["D048-row6"] = (1, 20, 25)` (:35).
- Its strict directional comparator `_direction` returns *not evaluated* for the percentage at a zero baseline (:484: `_ne("zero-denominator") if n == 0 else _known(d * q > n * p)`).
- Its r2 re-review (4645) records that it enacted *"No denominator, mixed-direction, zero-base operational policy"*. Door 4651's isolation review: *"deciding the previously unresolved living-audience policies would exceed ordinary implementation discretion"*.

**The seeds the first look used are not recorded anywhere.**
- `notify/draft.py::_assess` expands from the caller's `entities` over the window `[now−1d, now+7d]` and seals through `seal_assessment`.
- `impact_snapshots` has no seeds column.
- The constants are `draft.DEPTH_BOUND`, `draft.CRITERIA_VERSION` and `draft.FRESHNESS_THRESHOLD` (the last is unratified, Q-23).
- `seal_assessment` holds everything it seals to `workorder.contract.is_name_shaped` (printable ASCII, bounded, no space). It does so at the `criteria_version` refusal, and inside `_assert_no_free_prose`.

**Nothing reaches a notice's changed audience today.**
- `run_send` moves a notice `approved → dispatching → notice_active`, normally in the beat it is armed.
- `impact_deltas` (0007) holds **applied** deltas under `removal_is_ratified`.
- Canon's addition ride has no producer: `issue_token` has no production caller, and `notice.addition_dispatched` has no producer (door charge 10).

**The park lane already exists: floor 4's escalation task.**
- There is one open task per (tenant, card, kind): 0115 `escalation_one_open_per_kind`.
- `stale_blocks_terminals` (0115), with the open-task read in `route/apply.py::_real_state`, refuses `resolved`, `closed_*` and `merged` while one is open. It does not refuse `resolved_pending_proof` (door charge 5).
- The surfaces that already exist:

| Surface | Where | Notes |
|---|---|---|
| `GET /api/console/stale` | r17 `console_api.py:1320` | lists open tasks |
| `POST /api/console/stale/{task_id}/resolve` | r17 `:1340`, `console_resolve_stale` | resolves one; its `except` catches only `(ValueError, psycopg.errors.IntegrityError)`, at r17 `:1357` |
| `escalation::resolve_stale_task` | — | takes the task row, then the card |
| The page lane's arm 1 | `paging.py::sweep_pages` | pages every open task after hours |
| The Holds screen | `web/src/console/Holds.tsx::TaskRow` (r17 :534) | his ⚑ mark sits at :540 and the kicker *"escalation · the clock noticed silence"* at :541 |

- `escalation::open_task` (r17 :314) writes the task and the axis, and the caller owns the transaction. r17's ride-back opens `ride_back_negatives` through it.

**Precedents RA-1 follows:**
- **The enclosure.** `ride_back.py::_fictional` and `triage/handoff.py::_fictional` read `spine.tenants.synthetic`. The test tenant is the 0001 seed, Meridian Ridge, which is `synthetic = true` (`db_util.TENANT`).
- **The machine yielding the lock.** `triage/handoff.py::_start` runs `SET LOCAL lock_timeout = '250ms'` (r17 :212) and classifies SQLSTATE `55P03` as contention.

**State, locks and the chain:**
- The notice CHECK is 0003's. `0106`'s `forbid_notice_content_change_after_approval` refuses changes to the four content columns and re-pointing `approval_id`; other columns stay writable. `0126` forbids a live notice on `resolved_pending_proof` or a terminal.
- `notify/locking.py::lock_notice_parent` takes the card `FOR NO KEY UPDATE`, then the notice. `record_approval` and `reassess_notice` take the same order.
- `impact.reassessed` is a closed literal (r17 `statespec/model.py:716`) and is not in `store/fold.py::HUMAN_ACT_LITERALS`. It is `null` in `lexicon.ts` (r17 :223).
- `console/ledger.py` shows payload keys, not values.
- `test_living_loop.py` (**bound**) pins the organ list at `stopped_before`.

**What is witnessed today.** Nothing observes a standing notice's audience. `reassess_notice` and `acquire_candidate` are witnessed in isolation only.

---

## §1 The design (the smallest mechanism that parks and applies nothing)

**Scope.**
- Ordinary `notice_active` notices, the "standing notice" (ARCHITECTURE.md §5.5: *"while a notice is `notice_active`"*).
- On synthetic tenants only, until §10's access logging is ON **(E1·A11; D-12; F-1's first option, built meanwhile as the hand's choice)**.
- `approved` notices are not observed, and `reassess_notice` gets no caller (Basis 1).

**The comparison.** `added = C − B` and `dropped = B − C` are identity sets, where:
- B is `_signed_audience(...).members`: the approved identities still owed, with self-withdrawals excluded;
- C is the observed identities under the recorded seeds, the signed graph, the same criteria, and the first look's window rule applied at the observation's `now`.

**The guard (E1·A1, D-14): one copy of row 6's numbers, plus F-7's first reading.**
- `p, q, absolute = audience_delta._SEEDS["D048-row6"]`, which is (1, 20, 25).
- `exceeds_guard(*, changed, baseline) = changed * q > baseline * p or changed > absolute`.
- A change parks if `exceeds_guard(changed=len(added), baseline=n)` or `exceeds_guard(changed=len(dropped), baseline=n)`, with n = |B|. With n = 0, any addition parks.
- The door found the (5,100) form and an exact-rational reading of row 6 disagree **0 times** over n = 0…3000 (charge 4). The reduced 1/20 form is the same inequality.
- The reading itself (the denominator, the per-direction rule, the zero base) is **F-7, his.** RA-1 builds on its first recommendation meanwhile; switching reading is this one predicate.

**The park.** An escalation task of kind `living_audience_parked` on the card, opened in the same transaction as the seal. A named human answers it through the existing resolve route. While it is open, the card cannot reach a terminal. **Nothing is applied in either direction.**

### 1.1 Migration `01NN_the_living_audience_is_compared.sql` (number at integration)

```sql
ALTER TABLE spine.impact_snapshots ADD COLUMN seeds text[];
COMMENT ON COLUMN spine.impact_snapshots.seeds IS
  'The §5.5 step-1 entities this assessment expanded from, as `_assess` received them. NULL on a snapshot sealed before this migration and on a confession (named, not computed). Name-shaped entity refs only.';
ALTER TABLE spine.notices ADD COLUMN living_delta_digest bytea;
COMMENT ON COLUMN spine.notices.living_delta_digest IS ... -- (E1·A8), text below
```

The digest column's COMMENT **(E1·A8)**:

> sha256 over a JSON list of this notice's approval id and the sorted member references added to and dropped from its living audience, as last recorded by `notify/living_audience.py`. A ONE-WAY DIGEST OVER MEMBER REFERENCES: person-derived, and on a small campus enumerable by anyone who can already read the membership mirror. Operational only: never sealed, never exported, never logged. NOT reached by any shred clock (the membership shred clock is unbuilt; see `compose.py::rendering_artifact`'s note) — a shred of the mirror leaves this digest unreadable, not erased. NULL means nothing recorded since approval.

Then the `schema_migrations` self-record line. There is no new table, trigger, RLS or FK, and no CHECK.

The door applied exactly this shape as a prototype 0129 at r17:
- `test_migrations` ran 10, OK, and the ALWAYS 106 and RLS 64 anchors did not move;
- `test_tenant_coherence` ran 6, OK;
- `test_rls_probe` ran 5, OK;
- `test_schema_immutability` ran 5, OK (charge 7).

A keyed digest is optional (D-15).

### 1.2 Recording the seeds (E1·A7)

`seal_assessment(..., seeds=None)`. When `seeds` is not None it must be a non-empty list or tuple of strings, each `is_name_shaped`. Otherwise it raises `ValueError` **before** the transaction, and the seeds are written to the new column.

**The validation sits inline in `seal_assessment`'s body, never in a new helper.** `test_workorder.py::…::test_the_SHIELD_is_DERIVED_from_the_dataclass_not_ENUMERATED` derives every function that calls `is_name_shaped` and pins the set, which includes `"people.seal_assessment"` and `"people._assert_no_free_prose"`. A new helper would add a member to that set, and changing the set would be an instrument change.

`_assess` passes `seeds=list(entities)`. The window moves into one constant, `draft.IMPACT_WINDOW = (timedelta(days=1), timedelta(days=7))`, which `_assess` and the organ both use.

### 1.3 `packages/spine/notify/living_audience.py` (new)

The imports are top-level and all existing:
- `audience_delta._SEEDS`
- `escalation.open_task`
- `send._signed_audience` (a private import; precedent: `reassess.py` imports `draft._assess`)
- `living_candidate.acquire_candidate` and `CandidateUnavailable`
- `people.assert_active_card`
- `locking.lock_notice_parent`
- from `draft`: `DEPTH_BOUND`, `CRITERIA_VERSION`, `FRESHNESS_THRESHOLD`, `IMPACT_WINDOW`

Names:
- `PARK_KIND = "living_audience_parked"`
- `ACTOR = {"type": "system_job", "ref": "notify.living_audience"}`
- `RECORD_LOCK_TIMEOUT = "250ms"` — **(E1·A3) a provisional engineering number**, the same value `triage/handoff.py::_start` uses
- `exceeds_guard(*, changed, baseline) -> bool`, keyword-only **(E1·A4)**
- `observe_standing_notices(conn, *, tenant_id, now) -> dict`

**(E1·A6) Return shape.** Counts plus notice ids, never people:
```
{"observed": n, "recorded": r, "parked": p,
 "unobservable": [{"notice_id", "code"}],
 "errors": [{"notice_id", "error": TypeName}]}
```
or `{"enclosed": "not_fictional"}`.

**Steps.** The connection is the beat's autocommit one, and each notice is isolated from the others.

0. **The enclosure (E1·A11).** `SELECT synthetic FROM spine.tenants WHERE tenant_id=%s`. If it is not `True`, return `{"enclosed": "not_fictional"}` and read nothing more.
1. **List.** `SELECT notice_id FROM spine.notices WHERE tenant_id=%s AND state='notice_active' AND NOT harm_correction ORDER BY created_at, notice_id`. No per-beat bound (D-8).
2. **Baseline read.** One statement joins the notice to its approval (`a.card_id = n.card_id`) and to `impact_snapshots s` on `s.snapshot_id = (a.artifact->>'snapshot_id')::uuid AND NOT s.harm_correction`. It returns `card_id, approval_id, snapshot_id, seeds, criteria_version, inclusion_traces`. Refusal codes: `no_row`, `seeds_unrecorded` (NULL seeds), `criteria_changed`.
3. **(E1·A12)** `assert_active_card(cur, tenant_id, card_id)` **before any membership read**, as `reassess_notice` does before `_approved_people`. A refusal is `inactive_card`.
4. **B.** `_signed_audience(...)`. If `len(signed) != len(traces)`, or it raises `ValueError`, the code is `baseline_unavailable`. Otherwise `B = set(members)`.
5. **C.** `acquire_candidate(conn, tenant_id, card_id, notice_id, seeds=list(seeds), window_start=now−IMPACT_WINDOW[0], window_end=now+IMPACT_WINDOW[1], evaluation_at=now, depth_bound=DEPTH_BOUND, freshness_threshold=FRESHNESS_THRESHOLD)`.
   - `CandidateUnavailable` gives the code `candidate:<code>`.
   - If the context's approval or snapshot differ from step 2, the code is `moved`.
   - `C = {p["member_ref"] for p in candidate["people"]}`.
6. **Classify.**
   - `added = sorted(C − B)`, `dropped = sorted(B − C)`, `n = len(B)`.
   - `classification = "parked"` when either direction exceeds the guard, otherwise `"within_guard"`.
   - **(E1·A9)** This vocabulary is deliberately disjoint from `reassess_notice`'s `rides | retouch | invalidated`.
   - `digest = sha256(json.dumps([approval_id, added, dropped], separators=(",",":")))`, and `EMPTY` is the digest of `(approval_id, [], [])`.
7. **Record, in one transaction.**
   - `SET LOCAL lock_timeout = RECORD_LOCK_TIMEOUT` **(E1·A3)**.
   - `lock_notice_parent` locks the card, then the notice. A `LookupError` is `moved`.
   - If the notice is not `notice_active`, is a harm correction, or has a different approval or card, the result is `moved`.
   - Read `living_delta_digest`, with `last = stored or EMPTY`. If `last == digest`, the result is `unchanged`.
   - `UPDATE spine.notices SET living_delta_digest=%s WHERE tenant_id=%s AND notice_id=%s AND state='notice_active' AND approval_id=%s`. It must affect exactly one row.
   - If parked: `task_id = open_task(cur, tenant_id=, card_id=, kind=PARK_KIND)`.
   - Stage `impact.reassessed` for the card **(E1·A9)**:
     ```
     {"notice_id", "approval_id", "classification",
      "delta": {"added": a, "dropped": d},
      "approved_count": n, "observed_count": |C|,
      "cause": "observed, not applied: added a, dropped d, against n approved and still owed; guard: more than 1/20 or more than 25 in either direction (GROUNDWORK §7d row 6)",
      "task_id": task_id or null,
      "_actor": ACTOR}
     ```
   - **The seal records an unapplied OBSERVATION, not a removal or an addition.** No one is removed, so canon's *"`ratified_by` mandatory on every removal"* (ARCHITECTURE.md, the living-audience paragraph) does not reach it. A removal act would carry `ratified_by` the day one exists.
   - No identity and no digest go in the payload. `_actor` is exactly `{type, ref}`.
   - A `LockNotAvailable` (55P03) or a `DeadlockDetected` (40P01) rolls back the whole transaction. It is counted as that notice's `errors` entry and retried next beat.

### 1.4 The worker (`worker.py::_sweep`, the `last_inch` organ)
- The organ call becomes `lambda: _sweep(conn, tenant_id=tenant_id, now=now)`.
- `_sweep` runs `observe_standing_notices` **first, in its own try/except**, then the restore-reach sweep unchanged. This is r17's `_expire` ride-back pattern.
- `"living_audience"` is added to its return only when `recorded`, `parked`, `unobservable`, `errors` or `enclosed` is non-empty.
- No new organ: `test_living_loop`'s organ list is bound.

### 1.5 Words only, dated, the old words kept
- `living_candidate.py`'s line 3: a dated line naming its product caller and F-1's reading.
- The `why` of `NO_MAGNITUDE_SEEDS` (D-7), amended going forward.
- `audience_delta.py` is **not** edited. Its header stays true of its evaluator; RA-1 reads only its seed table.

### 1.6 Coupling with AU-2 (E1·A13)

Ruling 166's AU-2 puts step 2's doubt expansion into the first look (`_assess`). C is computed by `acquire_candidate`, whose `_thresholds` (`living_candidate.py:225-230`) requires `doubt is False and relations is None`. The day `_assess` expands with doubt, one of two things happens:
- C stays certain-edge, and the comparison reports false departures;
- or C is extended, the validators refuse, and every new notice is `candidate:computation-unavailable`, blind (door A13).

**AU-2's plan must carry `acquire_candidate` (and so RA-1's C) with it.** W1's leg 2 would redden on blindness. D-13 records the optional guard.

### 1.7 Transactions, locks, idempotency
- Observation (steps 2–5) holds no lock. Step 5 has its own READ ONLY REPEATABLE READ transaction.
- The record step is one short transaction: card first, then notice, then task, then the card's axis, then the digest and the seal. It yields every lock a human holds after 250 ms.
- The digest, under the notice lock, gives at most one record per (notice, approval, delta). The one-open-per-kind index gives at most one open park per card.
- **Measured by the door (charge 5):**
  - two workers produced one seal and one task;
  - after a human's answer, the same delta did not re-park, and a different delta did;
  - the ceiling is that only the *last* delta is remembered: D, then D′, then D again re-parks D.

### 1.8 What happens on each failure

| When | What happens |
|---|---|
| The worker dies before step 7 | Nothing is written; the next beat redoes it |
| The worker dies inside step 7 | Everything rolls back |
| The worker dies after the commit | The digest equals next beat, so nothing duplicates. The staged seal folds in the chain organ of this or the next beat |
| The database refuses (a deadlock, a lock timeout, a hold trigger) | That notice's error is counted and retried next beat. `card_hold_consistency` is untouched, because `state` does not change |
| No seam | None is used |
| The tenant is not synthetic | Enclosed: nothing is read, and the marker is reported every beat |
| The clock moved | The window follows the beat's domain `now`. A backwards jump can only drop members from C, which parks: the conservative direction |
| Two workers race | Serialized on the card lock; the second sees an equal digest (W4; the door measured one seal) |
| A human ends the notice at the same moment | The state is rechecked under the lock; the result is `moved` |
| **A human answers the park while a new delta records on the same card (E1·A3)** | See below |
| The session is interrupted | A stop is honored between organs, and the loop finishes inside the organ |
| The approval is stale | An active notice's approval cannot be re-pointed (0106). A revoked case token does not stop observation, because nothing is sent |
| `acquire_candidate` meets a broken connection | It closes it. The beat raises `OperationalError` from the organ wrapper, and `run_forever` reconnects |

**The human-answer race, measured by the door as a deadlock (charge 5).**
- `resolve_stale_task` takes the task row, then the card. The organ takes the card, then the task (`open_task`'s `ON CONFLICT` waits on the resolver's uncommitted row).
- Without a cure, PostgreSQL aborted the **human's** resolve with `DeadlockDetected`. Nothing was left inconsistent, but the named human's act was refused.
- `console_resolve_stale` does not catch `DeadlockDetected`. By reading (not driven), the operator gets an HTTP 500.
- **The cure is the organ's `SET LOCAL lock_timeout = '250ms'`, so the machine yields.** The organ's wait ends by 55P03 at most 250 ms after it blocks, which is before PostgreSQL's deadlock check (1 s after a wait begins; nothing in the repo sets `deadlock_timeout`). The human's resolve then commits (200). The organ counts `LockNotAvailable` for that notice, and next beat it records the new delta and opens a fresh park, which the operator sees as a new open task.
- **Ceiling:** the yield holds while `deadlock_timeout` exceeds 250 ms plus the organ's own in-transaction time (milliseconds). W5 witnesses it.
- The escalation header's sentence is quoted whole: *"The 30-second resolve/re-open race is untouched for the CLOSING path."*

**Timeouts:** only `RECORD_LOCK_TIMEOUT`.

---

## §2 What the machine may not do

- **Never sends:** no outbox item, delivery row, page or notice to an added person. It does not touch held legs, which keep serving the approved cohort.
- **Never removes:** no discharge, withdrawal, endpoint suppression, or `impact_deltas` row.
- **Never seals an assessment:** no `impact_snapshots` row and no `impact.assessed`, so `NEWEST_SNAPSHOT` never moves.
- **Never moves the notice:** not its state, approval, content or expiry. It never calls `reassess_notice`.
- **Never decides the park:** it never closes a task and never ratifies.
- **Never claims** a within-guard addition rides or was reached.
- **Never puts people where they could travel:** no identity or digest in a sealed payload, the export, a log line or the beat return.
- **Never guesses:** it never observes with guessed seeds, a changed criteria version, an unresolvable baseline, or an inactive card. Each is counted by notice id.
- **(E1·A12)** No person-membership read happens outside an active card context, **for B and for C**.
- **(E1·A11)** No person-membership read happens on a non-synthetic tenant until §10's access logging is ON (the enclosure).
- **Never holds a human waiting:** it never keeps a lock a human's act is waiting on for longer than 250 ms.
- **Stays a named human's act:** answering the park, and any future ratification that applies a delta.

---

## §3 What a person sees

**The operator (the named human who must answer).**
- **What happened:**
  - the card's holds read and `/api/console/stale` list `living_audience_parked` (measured by the door);
  - the Holds TaskRow shows the raw kind, its id and its age;
  - after hours the on-call contact gets a seam page row under arm 1. **This is the hand's choice** (F-5, answered "[No preference]"; recorded as the hand's, reversible by his word).
- **What is uncertain:** the counts are one moment's observation, and nothing says who changed. **Counts only is the hand's choice** (F-1, answered "[No preference]"; recorded as the hand's).
- **Who is responsible:** the answering seat. The card cannot reach a terminal until someone answers.
- **What they can do:** answer with a reason (the route returned 200, measured).
- **(E1·A3)** If a new delta is recording on the same card at that instant, the machine yields and the answer still succeeds. Without the cure it would have been a deadlock and, by reading, an HTTP 500.
- **The kicker is still false.** Today TaskRow's kicker *"escalation · the clock noticed silence"* and its act words (*"What you did about the silence…"*, *"Hold to answer the clock"*) are false for a park. They are equally false for r17's `ride_back_negatives`.
  - U-S makes the kicker raw for non-clock kinds. **(E1·A16)** Every ⚑ line in `Holds.tsx` stays byte-identical.
  - The words are drafted in F-4. `Holds.tsx` is in `test_console_panel_sentences.py::UNRULED_SURFACES`.
- **(E1·A11) What the export reveals.** The route's export carries the seal's **values** (counts); the console ledger shows keys only. A delta of 1 on a small campus is a small aggregate, which §5.6 permits outside an approval (*"aggregate counts … outside an active approval context"*). To single a person out, a reader would need to know the membership change already, and that lives only in the unexported mirror.

**A member added:** told nothing by this notice. The founder has ruled that acceptable until the ride exists (ruling 175). **A member dropped:** nothing new; their obligation stands, because nothing is applied. **Recipients and the reporter:** nothing.

**The maintainer:** `last_inch.living_audience` in the beat return, counts and notice ids, when non-empty.

**The verifier:** `impact.reassessed` seals with actor `system_job/notify.living_audience`, classification `within_guard`/`parked`, `delta`, `approved_count`, `observed_count`, and no identity. The human's answer lives on the task row, as floor 4's does (`console_resolve_stale`'s docstring).

---

## §4 The paths

### What each maker may change

**The core (U-B):**
- `db/migrations/01NN_the_living_audience_is_compared.sql` (new): §1.1.
- `packages/spine/criteria/people.py`: the `seeds` keyword, with `is_name_shaped` checked **inline** in `seal_assessment`; the `NO_MAGNITUDE_SEEDS.why` wording.
- `packages/spine/notify/draft.py`: `IMPACT_WINDOW`, and `_assess` passes seeds.
- `packages/spine/notify/living_audience.py` (new).
- `packages/spine/worker.py`: `_sweep` and its organ call; one docstring clause.
- `packages/spine/notify/living_candidate.py`: the docstring line only.
- `packages/spine/tests/test_living_audience.py` (new): written by the witness maker.
- `ARCHITECTURE_MAP.md`: regenerated with `python3 tools/archmap.py > ARCHITECTURE_MAP.md`.

**The surface (U-S):**
- `packages/spine/console/holds.py::read_holds`: a `living_audience` list of raw rows. Each is the latest organ seal per notice on the card, from folded `spine.events` where `literal='impact.reassessed' AND actor_ref='notify.living_audience'`, with fields `notice_id, classification, approved_count, observed_count, added, dropped, recorded_at`.
- `web/src/console/Holds.tsx`: the type; the raw codes in the mono voice; not calm while a row exists; the kind-aware kicker (floor-4 kinds keep their sentence, other kinds render raw). **⚑ lines byte-identical.**
- `web/src/console/Holds.test.tsx`: red first.

### The migration and anchors
`01NN`, on the r17 queue. No anchor moves; the door measured the prototype (§1.1).

### Each incumbent instrument

| Instrument | What RA-1 does to it |
|---|---|
| `test_migrations`, `test_tenant_coherence`, `test_rls_probe`, `test_schema_immutability` | Unchanged (measured by the door on the prototype) |
| `test_workorder`'s `is_name_shaped` caller census | Unchanged, **only if** validation stays inline (§1.2) |
| `test_access_matrix` | No new route |
| `test_console_lexicon` and DESIGN.md §11 | No new literal |
| `test_console_panel_sentences` | `Holds.tsx` is unruled, and U-S adds raw codes, no prose. Adding DRAFT prose would need a docket, which is an instrument change |
| `test_human_act_actor` | A machine actor only |
| `test_statespec` | No model change (D-6) |
| `test_living_loop` (**bound**) | Unchanged in outcome (measured: ran 20, OK, with the prototype) |
| journeys 1–5 (**bound**) | Unchanged (measured OK, with no organ record) |
| `test_archmap` | Regenerate the map |
| `test_suite_integrity` | Each database class owns `start_db()`. The pure class uses no `TENANT`/`DSN` attribute |
| `db/apply_harness.py` | Applies 01NN. No probe is added. The door read, but did not run, that no harness INSERT names columns in a way the new columns affect |
| `test_capability_ledger` (**bound**) | Unchanged by makers; the hand moves the rows |

No bound file, no sealed path and no canon file is on any list.

---

## §5 The witnesses, red first

All of them go in `packages/spine/tests/test_living_audience.py`.

**(E1·A5) The module imports only existing modules at top level,** so it imports at r17. New symbols are imported inside W2, W4 and W5. **(E1·A6) Three classes, each isolated:**
- `Guard`: pure.
- `LivingAudienceEdges`: one `start_db()`. Methods run in alphabetical order `test_a`…`test_d`, each on **its own fictional place node**, added in `setUpClass` to the living campus's graph release with letter-only ids and its own residents.
- `LivingAudienceJourney`: one `start_db()`, one method.

Classes run alphabetically. Every count is filtered by notice id (the `unobservable` and `errors` lists carry them), and every seal and task is filtered by its notice or card.

**The partition** (door charge 8, re-measured and matching mine): the module lands in **shard 3 of 6**, and **79 of 153** existing modules change shard. No HEAVY module moves.

**Seconds, measured by the door (E1·A15):**
- The W1/W4 smoke against the prototype took **21 s** for the whole script: one container, 11 beats and the verifier subprocess.
- With two database classes, add about one more ~20 s setup (the runner's own note; unmeasured).
- **The re-deal:** by `start_db(` counts, shard 2 gains about 40 s and shard 5 loses about 20 s (the door's estimate, not measured per shard).
- **The organ, per beat:**

| Scope | Beats | Median | p95 | Max | Sum |
|---|---|---|---|---|---|
| `test_living_loop`, `test_terminal_organ`, `test_confession` | 111 | 0.0011 s | 0.0473 s | 0.1402 s (10 standing notices) | 1.91 s |
| 21 further modules | 91 | 0.0009 s | — | 0.0291 s | — |

- Walls of the three modules, baseline against prototype: 38.0 → 39.5 s, 26.9 → 24.5 s, 27.1 → 24.1 s.

### W1 — the end-to-end journey (`LivingAudienceJourney`)

**Failure mode.** A standing notice's audience changes beyond row 6 and no named human is told; or a smaller change parks; or the park repeats; or something is sent to the changed audience; or the park needs the mind.

**Construction.**
- Helpers as `test_walked_reach.py` uses them, taken from `test_living_loop` by symbol: `prepare_living_campus`, `LivingLoop._understanding`, `._report`, `._notice_of`, `._sign_in`, `._authority`, `._skeptic`, `FakeWire`, `HALL`, `NOW`, plus a `_beat` helper with `now=loop.NOW` that can pass `understanding=None`.
- **(E1·A2)** `setUpClass` adds **15** further HALL residents (letter-only refs, SMS contacts in 555-01xx, membership rows shaped as `prepare_living_campus` writes them) and one **declaration-only** member (a `spine.declared_dependencies` row on HALL, shaped as `prepare_living_campus` writes WREN's). B is then 4 + 15 + 1 = **20**.
- Mirror changes are fixture writes: additions are new membership rows; departures are `UPDATE spine.memberships SET superseded_at = now()` (0051's trigger admits it once).
- **(E1·A5)** Leg 7's revocation is a fixture write to `spine.declared_dependencies` (`UPDATE … SET revoked_at = now() WHERE member_ref = %s`; precedent `test_criteria_declared.py` at its "the member's real revocation" step). No product writer exists for either table.

**The legs, in order.**

| Leg | Action | What it must show |
|---|---|---|
| 0 | Report, beat, approve via `POST /notices/{id}/approve`, beat with `FakeWire()` | `notice_active` |
| 1 | No change, one beat | No organ seal for the notice; no park task in holds `open_tasks` |
| 2 | +1 resident, one beat | Exactly one organ seal: `within_guard`, `delta={added:1, dropped:0}`, `approved_count=20`, `observed_count=21` **(E1·A2)**; no park task |
| 3 | +2 more, **one beat with no understanding seam** (`understanding=None`) **(E1·A14)** | The beat's `understanding` reports `unconfigured`, and a `parked` seal records `delta.added=3`, `observed_count=23`. The park task is in holds `open_tasks` and `/api/console/stale`. `FakeWire.sent` holds none of the three new endpoints |
| 4 | Two beats | No new seal, no second task |
| 5 | `POST /api/console/stale/{task}/resolve` with a reason, then two beats | 200; no new seal or task |
| 6 | OKAFOR and TAM superseded, one beat | A `parked` seal with `delta={added:3, dropped:2}` and `observed_count=21`; a new open task |
| 7 | The declaration-only member revokes, one beat | No new seal. B = members drops them (n = 19), C drops them, and added and dropped are unchanged, so the digest is equal (the door measured the sets, charge 2) |
| 8 | Privacy | No organ-seal payload value, and nothing in `json.dumps(out["last_inch"])`, equals any fixture member ref |
| 9 | Ending | `_skeptic(card, ca_path)` is GREEN, and the verified events carry the organ seals in the order `within_guard, parked, parked` |

**The first assertion expected to fail before the build** is leg 2's "exactly one organ seal", which finds 0. It is a **behavioural FAIL at r17**: the module imports, W1 imports no new symbol, and nothing produces an organ seal (door charge 9).

**σ, each a one-hunk change that turns W1 red:**
1. `_sweep` loses the call: leg 2.
2. `>` becomes `>=` in the percentage term: leg 2 (1×20 ≥ 20 parks at n = 20). **(E1·A2) This bites now, where B = 21 did not.**
3. The digest comparison is dropped: leg 4.
4. The `open_task` call is dropped: leg 3.
5. The removal-direction test is dropped: leg 6.
6. `_assess` passes no seeds: leg 2.
7. B is taken from `_approved_people` (no withdrawal filter): leg 7.
8. A member ref is put in the payload: leg 8.
9. The organ is gated on the understanding seam: leg 3.

**What makes it finite.** Real beats, no skip, no clock override, no trigger disablement, no `session_replication_role`. The verifier has `timeout=600`, inherited from `_skeptic`.

### W2 — the guard boundary (`Guard`, pure) (E1·A4, A5)

**Failure mode.** Row 6's strict boundary is computed with `>=`, rounding or floats, or the zero base drifts. W1 cannot reach the absolute term.

**Construction.** `from packages.spine.notify.living_audience import exceeds_guard` **inside the test**, with **keyword calls only**:

| `baseline=` | `changed=` | Expected |
|---|---|---|
| 500 | 25 | False |
| 500 | 26 | True |
| 1000 | 25 | False |
| 1000 | 26 | True |
| 100 | 5 | False |
| 100 | 6 | True |
| 20 | 1 | False |
| 19 | 1 | True |
| 0 | 1 | True (F-7's first reading) |
| 0 | 0 | False |

**First red at r17:** an ImportError inside the test, which is an ERROR, **declared as not behavioural**. **σ10:** `changed > absolute` becomes `>=`, which reddens W2 while W1 stays green. That gives signal (S1 and S2).

### W3 — seeds not recorded (`LivingAudienceEdges.test_a`, own place)

**Failure mode.** A notice whose snapshot recorded no seeds is observed with guessed seeds.

**Construction.**
- A hand-built audience is sealed through `seal_assessment` **without** `seeds`, following `test_notify_compose.py`'s fixture.
- Then `compose_notice` and `record_approval`, and a beat with `FakeWire()` to reach `notice_active`.
- The place's mirror changes beyond the guard, then a beat.
- **Asserted:** `{"notice_id": N, "code": "seeds_unrecorded"} in out["last_inch"]["living_audience"]["unobservable"]`, and no seal or task for N.

**First red at r17:** a `KeyError` on `out["last_inch"]["living_audience"]`, at run time **(E1·A5)**. It is declared. **σ11:** a fallback for NULL seeds reddens W3.

### W4 — two workers (`test_b`, own place)

**Failure mode.** Two beats record one delta twice.

**Construction.** Following `test_walked_reach.py`'s `test_c` barrier pattern and `_connection`:
- two autocommit connections, each with `statement_timeout`/`lock_timeout`;
- `living_audience` imported inside the test;
- `mock.patch.object(living_audience, "acquire_candidate", together)` with a `threading.Barrier(2)` after the real call.

**Asserted:** exactly one new organ seal for N and at most one open task. Measured by the door: `returns [1, 0]`.

**First red:** an ImportError inside the test (declared). **σ12:** the digest read moved before the lock.

### W5 — the human is not refused (`test_c`, own place) (E1·A3)

**Failure mode.** A named human's answer to a park is refused (a deadlock, an HTTP 500) because the machine is recording a new delta on the same card.

**Construction.**
1. The card's **only** open task is its first park, reached through beats. Door note: another open task masks the race.
2. A second over-guard delta is written.
3. `living_audience` is imported inside the test, and its `open_task` is patched with a wrapper that sets `holding` and then waits (at most 10 s) until `pg_blocking_pids` shows the resolver's backend blocked by the organ's pid, and only then calls the real `open_task`.
4. Thread 1 runs `observe_standing_notices`.
5. Thread 2 runs `client.post(f"/api/console/stale/{task}/resolve", …)`.
6. The test **asserts that no more than 0.7 s elapse between observing the block and releasing the organ, or it fails and says so**, so a slow machine cannot mis-attribute the result.

**Asserted:**
- the resolve returns **200**;
- the organ's return carries `{"notice_id": N, "error": "LockNotAvailable"}`;
- no seal from that attempt;
- the next beat records the second delta and opens a new park task.

**First red:** an ImportError inside the test (declared). **σ13:** `SET LOCAL lock_timeout` removed. By the door's measured interleaving, PostgreSQL then aborts the human (`DeadlockDetected`), and the route response is not 200. W1 stays green.

### W6 — the enclosure (`test_d`, own place) (E1·A11)

**Failure mode.** The organ reads person membership on a non-synthetic tenant before §10's access logging is ON.

**Construction.**
- An active notice with an over-guard delta on its place.
- `UPDATE spine.tenants SET synthetic = false` (precedent: `test_governed_handoff_races.py` and `test_verification.py` toggle it), with `addCleanup` restoring `true`.
- A beat.

**Asserted:** `out["last_inch"]["living_audience"] == {"enclosed": "not_fictional"}`, and no seal or task for N.

**First red:** a `KeyError` (declared). **σ14:** the enclosure check removed, and the notice parks.

This is a privacy boundary, so it is a carve-out under doctrine §5.

---

## §6 Decisions for the orchestrator (ordinary engineering)

| # | Decision | First recommendation | Second |
|---|---|---|---|
| D-1 | Where the organ lives | Inside `_sweep`, first, in its own catch (no bound-file change) | A new organ, which needs the bound organ list re-bound (ruling 123) |
| D-2 | Park memory | `notices.living_delta_digest` | A new table (moves anchors; ruling 64) |
| D-3 | Where seeds live | A column on `impact_snapshots` | A key in the `impact.assessed` payload (a new export disclosure) |
| D-4 | Baseline B | `_signed_audience` members | `_approved_people` minus a withdrawal read |
| D-5 | Private imports (`send._signed_audience`, `audience_delta._SEEDS`) | Import as is | Extract public names |
| D-6 | Statespec | No model action (escalation joiners carry their ruling; r17's precedent) | Add `audience_park` |
| D-7 | `NO_MAGNITUDE_SEEDS.why` | Amend going forward | A comment |
| D-8 | Per-beat bound | None, reported by counts. Measured cost: max 0.14 s at 10 notices | A courtesy bound plus a reported backlog |
| D-9 | Build base | r17, or main after r17 lands (`open_task`) | — |
| D-10 | U-S timing | After the core, same week | Same landing |
| D-11 | W4 | Keep ("a posture is not a fence") | Drop |
| D-12 **(E1·A11)** | The enclosure (organ runs on synthetic tenants only until §10's access logging is ON) | Build it now: it only restricts, it is F-1's first option, and it is recorded as the hand's choice until he answers F-1 as amended | Rely on the T2→T3 gate |
| D-13 **(E1·A13)** | AU-2 coupling | Name it only; AU-2's plan carries C | Add a refusal now: a bound snapshot whose `threshold_versions->'doubt_expansion'->>'doubt'` is not `false` is `unobservable: doubt_baseline`, so AU-2's first landing cannot produce false departures. This is one predicate in step 2 (read, not run) |
| D-14 **(E1·A1)** | Row 6's numbers | Reuse `audience_delta._SEEDS["D048-row6"]`: one copy, as the hand prefers | Local constants |
| D-15 **(E1·A8)** | Digest | Unkeyed sha256, with the COMMENT naming its ceiling | Keyed with a server-held secret (new key custody) |
| D-16 **(E1·A3)** | `RECORD_LOCK_TIMEOUT` | 250 ms, provisional, matching `triage/handoff.py::_start` | 100 ms |

**On D-14: why the numbers and not the evaluator.** `_direction` returns *not evaluated* at a zero baseline, and `b2_full_policy` is always not evaluated. It declines exactly the decision a park must make, which is F-7's. Its request contract (six sets, three views, epochs) would be a large adapter for one comparison. It stays unused, and its header stays true.

---

## §7 Forks for the founder (none resolved here)

### F-1 — where the organ may run, and who may see who changed: amended (E1·A11)

**He answered "[No preference]" on the question as first asked** (who may see the people behind a parked change). The hand proceeds on counts only, recorded as the hand's choice and reversible by his word (hand's reading of batch 15).

**Door 4651's fallback, now the first option.** Door 4651's C1: *"limit the initial callable and witnesses to fictional internal engineering use, with production invocation blocked until the audit/purpose dependency is resolved."*

**Evidence.**
- Canon makes snapshot reads *"purpose-bound and access-logged"*, and seals `access.audience_viewed` on full-list renders.
- No access log exists: `people.py`'s header says *"there is no access log and no anomaly surface in this schema"*.
- The first look and every send already make this class of read without one.
- The T2→T3 crossing (*"First real person-data … access logging"*, ARCHITECTURE.md §7.5, r17 :1989) is already his gate.
- The export carries counts only (§3).

**Options:**
1. **The enclosure plus counts only.** The organ reads nothing on a non-synthetic tenant until §10's access logging is ON.
2. All tenants, relying on the T2→T3 gate, with counts only.
3. Full lists of who changed, to the answering seat, sealing `access.audience_viewed` per render.

**Tradeoff.** Option 1 is the strictest reading of C1 and costs nothing on the fictional campus. Option 3 lets a human reach the added by hand, and widens who sees membership changes.

**Recommendations.** First: 1. Second: 2.

**Built meanwhile:** option 1 (D-12). It goes back to him in the next digest, because the enclosure was not part of the question he answered.

### F-2 — changes within the guard (E1·A10)

**Additions: RULED 175.** *"Record it; add a ledger row for the ride."* RA-1 records and sends nothing. The hand drafts the new RED row, whose metadata his ruling admits:

> **DRAFT, the hand's:** "Canon's addition ride (§5.5; the AdditionPolicyToken, §5.6): a within-guard addition to a standing notice's audience receives the current notice under the approval's addition policy — unbuilt (`issue_token` has no production caller; `notice.addition_dispatched` has no producer); witness owed."

**Departures: not yet before him.** Canon: *"a departure is a proposed narrowing, queued for operator ratification under the same floor-1 scrutiny as any narrowing"*. RA-1 records a within-guard departure and asks nobody. That is safe, because nothing is applied, but it is canon's split.

**Options:**
1. Record only, and name the unbuilt removal-ratification queue in the ledger row (or a sibling row). This is symmetric with 175.
2. Every departure, of any size, opens a park for a named human.

**Tradeoff.** Option 1 leaves canon's queue unbuilt but visible. Option 2 follows canon's letter, but routes every single departure into the anomaly lane: after hours it would page on-call for one resident moving out.

**Recommendations.** First: 1. Second: 2.

**Built meanwhile:** option 1. Choosing 2 changes one predicate and W1's leg 6.

### F-3 — the words of the G-A14-a row (unchanged; still his)

**Drafted:**

> "A standing notice's living audience is compared, by identity, with the audience its approval bound; a change beyond §7d row 6 (more than 5% or more than 25 members, in either direction) parks for a named human, and nothing is sent to the changed audience."

**Recommendations.** First: reword by a dated line. Second: keep the words, with an evidence note.

### F-4 — words to seat (SR-5, ruling 69; each renders raw until seated)

| Where | DRAFT — not seated |
|---|---|
| (i) Holds kicker for `living_audience_parked` | "the audience changed beyond the guard" |
| (ii) The act's well | "What you did about the changed audience, in your words" |
| (ii) The act's label | "Hold to answer" |
| (iii) The counts row | "{added} people now in the affected place were not in the audience you approved; {dropped} are no longer in it. Nothing was sent to them." |
| (iv) `event:impact.reassessed` headline | "Audience re-checked" |

### F-5 — a park pages the on-call at night

**He answered "[No preference]."** The hand keeps the inherited arm-1 rule, recorded as the hand's and reversible.

### F-6 — pre-flight changes stay uncovered (information)

A change before a notice flies is covered once it flies. Wiring `reassess_notice` needs the fence to learn the band, which the fence's own header says *"lands with G-21, founder's eyes first"*.

### F-7 — the operational B-2 reading (new) (E1·A1)

**Canon:** *"A magnitude anomaly guard parks any single delta > 5% of the audience or > 25 members (Registry seeds) in either direction for a human"* (ARCHITECTURE.md:445-447).

**Evidence.** The prior art declined to choose:
- the evaluator: *"Full B2 policy is UNEVALUATED"*;
- door 4651: *"deciding the previously unresolved living-audience policies would exceed ordinary implementation discretion"*;
- the two copies' zero bases differ: `audience_delta._direction` gives *not evaluated* at n = 0.

**Options:**
1. **Per-direction on |B|.** Added and departed are each judged against the approved audience still owed. Either direction parks on its own, and n = 0 parks any addition.
2. **Gross churn.** |added| + |dropped| is judged against |B|.

**Tradeoff.** Option 1 reads canon's "in either direction" literally and parks a one-person swap only if one direction alone exceeds. Option 2 is stricter under churn: a 3-for-3 swap counts 6.

**Recommendations.** First: 1. Second: 2.

**Built meanwhile:** option 1. It is one predicate, and W1's legs and W2's rows change with it.

**Ruling 124's holds.** RA-1 needs none of them. PR-76's refused files are not replayed.

---

## §8 The cut

**Order:** plan door (done: 4774, SAFE) → the door on this errata → U-W → U-B → U-S → records.

**U-W, the witness maker** (not the builder). It writes `test_living_audience.py` against §1's contract:
- the names and the keyword-only `exceeds_guard`;
- `PARK_KIND`, `ACTOR` and `RECORD_LOCK_TIMEOUT`;
- the payload keys `notice_id, approval_id, classification, delta{added,dropped}, approved_count, observed_count, cause, task_id`;
- the return keys `observed, recorded, parked, unobservable[{notice_id,code}], errors[{notice_id,error}]` and `enclosed`;
- the codes `no_row, seeds_unrecorded, criteria_changed, inactive_card, baseline_unavailable, candidate:<code>, moved`.

It commits the witnesses red before any product edit. **Done (E1·A5)** means `SPINE_TEST_WORKER=<id> python3 -m unittest packages.spine.tests.test_living_audience -v` at r17 shows:
- **W1 FAIL** at leg 2's seal count (behavioural);
- **W2, W4, W5 ERROR** with ImportError raised inside the test;
- **W3, W6 ERROR** with a KeyError on `out["last_inch"]["living_audience"]`.

All three shapes are declared. The run line, the container and its removal are recorded, and a door signs the witnesses.

**U-B, the builder** (a different agent). It changes §4's core paths on the r17 queue. **Done** means:
- the module is all OK;
- σ1–σ14 applied one at a time, each reddening its named witness, with diffs and run lines kept;
- `python3 tools/archmap.py --check` exits 0;
- the production caller is visible by `git grep`;
- the full oracle (the orchestrator's) is GREEN, with every bound module unchanged in outcome;
- **(E1·A15)** a recorded run of `test_confession` showing its single `worker.beat(` call recording and parking 9 notices with all 53 tests OK. These are true positives of that fixture, not something to fix: `_seed_member` puts every test's member into `space-corr-1`. The door measured exactly this;
- an ordinary door. No bypass door is owed, because no instrument changes.

**U-S, the surface** (after r17 lands, since `holds.py` and `Holds.tsx` are r17-touched). **Done:** `npm --prefix web test` green; ⚑ lines byte-identical (a `git diff` check); the "DRAFT, not locked" mark; a design door (ruling 147) and an ordinary door.

**Records (the hand).**
- Move G-A14-a (ruling 125).
- Add ruling 175's RED ride row.
- Admit W1 to E\* by a dated append (ruling 159, door-checked).
- Carry F-1 (amended), F-2 (departures), F-3, F-4 and F-7 to his digest, and record F-1 and F-5 as the hand's choices.

**Parallel and file owners.**
- U-W can run beside other units' plans. U-B's database runs queue behind other migration units.
- `worker.py` (IF-2's, per the program), `holds.py` and `Holds.tsx`: the orchestrator assigns each. `people.py`, `draft.py` and the new module are RA-1's.

---

## §9 What I could not establish

1. **Existing tests** (E1·A15). Door 4774 ran 24 modules with the prototype, all OK, including every bound beat-driving module (no organ record there). `test_confession`'s single beat recorded and parked 9 notices, which no assertion reads. The remaining modules of the 12 by `worker.beat(` call sites, and the rest of the suite, were not run with the organ. Only the full oracle establishes them.
2. **Seconds per shard after the re-deal**, and the added cost of the second database class. Not measured (the door could not read r17's per-shard seconds either).
3. **The deadlock race.** Only one interleaving was measured, by the door, without the cure. The HTTP 500 is by reading the route. The yield under `lock_timeout` rests on PostgreSQL's default `deadlock_timeout` and on W5's timing bound, and has not been run.
4. **D-13's refusal predicate** (`threshold_versions->'doubt_expansion'->>'doubt'`): read, not run.
5. **The founder's meaning of "standing notice"** (his), and **AC-11 property 18's content** (not in permitted sources).
6. **Scale:** hundreds of standing notices, and seal volume under a flapping feed. Unmeasured; the largest measured was 10 notices in 0.14 s.
7. **Whether `open_task` is on main when U-B starts** depends on r17's landing.

## Closure
- My detached worktree (at r17, used for this errata) is removed: `git worktree list | grep -c "/4763/"` → 0.
- No container was started; `docker ps -a --filter name=spine-intake-test-pg-4763` printed nothing.
- I wrote nothing new. The earlier `<S>/4763/partition_probe.py` and `partition_probe2.py` stand.
- No tree was edited, and nothing was committed or pushed.
