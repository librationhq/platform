*Saved by the orchestrator from investigator 4763 (RA-1 plan, ruling 164)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# PLAN — RA-1: comparing the living audience with the approved one, and parking a change beyond the ratified magnitude (G-A14-a; the founder's ruling 164, planned afresh)

Investigator 4763. The clock was read with `date`: I began at Wed Sep 30 22:45:41 IST 2026 and handed back at 23:29:43 IST (17:59:43 UTC).

## Basis

**The trees I read, all through git objects or my own detached worktree:**
- `origin/main` = `aec4670ba83f7613a85f83a33628e2034ffa5c3e`. My detached worktree was at `<S>/4763/wt` and is now removed.
- r17 `claude/r17-integration` = `d3c31be4c45adb9e415cb00cef0437f7988480dd`. I read it only as a diff against main (`git diff aec4670b d3c31be4`). It changes 28 files, adds 0128 and `ride_back.py`, and adds no test module.
- The records checkout C = `8ff58c8c3`. From it I read ruling 164 and the hand's reading (`exchange/RULINGS_2026-09-30.md:315-324`), the program's RA-1 entry (`PROGRAM-PHASE-1.md:672-676`) and its Parts E and F, PR-64 to PR-76 plus the PR-76 source hold (`exchange/PRESUMED_RULINGS.md:874-980`), the Q6e brief (`phase1-scope-decisions-INV-4736/DECISION-BRIEF.md:472-499`), and the prior art named in my unit brief:
  - the frontier report 4651;
  - the living-audience design r2 (4651);
  - the living-candidate isolation review 4651 (C1–C3 and its addendum);
  - the signed-comparison design review 4645, and its brief;
  - the PR-76 witnesses brief.

**What I did not open or replay.** No walled path was opened. The two refused files (`test_living_signed_comparison.py` and its map hunk) were not opened, because they do not exist on any tree I read, and nothing below reconstructs them. This plan has no `approved_identity.py`, no `acquire_signed_comparison`, and no opaque B/C partition object.

**Effort and measurements.** My definition pins extra-high effort; the founder asked for high. The only measurement I ran was a pure Python run of `evals/statespec_shards.py::partition`, from my scratch directory against my worktree. I started no database and no container.

**Where my brief is wrong against the bytes (a brief is a claim):**
1. **The row's mechanism fails as written.** The ledger row reads "A caller for `reassess_notice`, so that the magnitude guard parks a notice for ratification" (`exchange/CAPABILITY_LEDGER.md:194`).
   - `reassess_notice` refuses a standing (active) notice: *"the notice is ACTIVE: its second look is the corrected-REVISION branch … nothing can reach notice_active until then"* (`packages/spine/notify/reassess.py:259-264`).
   - On an `approved` notice its "rides" branch seals a fresh ordinary snapshot, and the wire then refuses the send for good. The fence requires the card's newest ordinary snapshot to equal the signed one (`notify/dispatch.py:1004-1018`). The module states this itself: *"A LAWFUL WITHIN-BAND RECOMPUTE IS NOW A PERMANENT, SILENT UNDELIVERABLE"* (`dispatch.py:103-119`).
   - So giving `reassess_notice` a caller would make every within-band approved notice undeliverable. **RA-1 does not give it a caller.** It meets the row's intent by another mechanism (§1).
2. **The build base must be r17.** The brief says to plan against main, but the one writer RA-1 needs, `escalation.open_task(cur, *, tenant_id, card_id, kind)` (it opens the task and sets the axis, and the caller owns the transaction), exists only on r17 (`d3c31be4:packages/spine/escalation.py:314`). On main it is still private inside `_open` (`escalation.py:314`), which seals with a hard-coded actor. RA-1 therefore builds on r17 or after r17 lands. RA-1 also needs a migration, so it queues on r17 anyway.
3. **"The ratified magnitude" has several rows; this is the one that applies.**
   - It is GROUNDWORK §7d row 6: *"Living-audience magnitude guard | > 5 % or > 25 members parks | §5.5/B-2"* (`GROUNDWORK.md:783`).
   - Row 20's widening applies only "inside ratified calendar windows" (`:797`). No churn calendar exists anywhere (`git grep -i churn -- packages db/migrations` finds no calendar), so the tight band always holds (ARCHITECTURE.md:448-455).
   - Row 7, *"+10 % or +20 members"* (`:784`), is B-5's envelope for approved notices, which is the band `reassess.py:296` uses. It is not the B-2 guard.
4. **Which part of AC-14 this unit serves.** The AC-14 floor row (`exchange/MERGED_FLOORS_PROPOSAL.md:66`) says the founder lane's *"24 magnitude boundary + 10,000 property cases"* are **folded**: *"Magnitude-guard boundary cases fold into AC-11 property 18 (dedup noted)"*.
   - RA-1 serves AC-14's third leg, *"a recompute delta beyond the magnitude guard parks for ratification instead of applying (B-2)"* (GROUNDWORK.md:247, :315-319), and supplies the guard function that property 18 would exercise.
   - Property 18's list is not in any permitted source (`PROGRAM-PHASE-1.md:984`, "Not found"). The 24 + 10,000 cases stay with AC-11's unit (RT-1), not with RA-1.
5. **The "access-audit custody" question is mostly already answered in the bytes.** The program's "possibly his" (`PROGRAM-PHASE-1.md:675`) is established in §7 F-1: the machine read RA-1 makes is not a new class, and only one sub-question (who may **see** a parked change's identities) is his. It does not block the build.
6. **The program's cost estimate is low.** Its "+20 s" (`:676`) is below my own estimate of about 45–70 s. Mine is unmeasured (§5).

---

## §0 What exists

**The approved audience (B) is a sealed set of references, resolvable to people.**
- `notify/compose.py::record_approval:573` binds the card's newest snapshot of the notice's lineage (`NEWEST_SNAPSHOT`, `compose.py:110-113`, used at `:739`). The artifact carries `snapshot_id` (`compose.py:305`).
- `criteria/people.py::seal_assessment:950` stores `inclusion_traces` as *"row references and the shape of the reasoning, and no person and no place"* (`people.py:1059-1072`).
- `notify/send.py::_signed_audience:413` resolves those traces through the mirror. It returns `(signed_people, members, withdrawn)`, where `members` filters revoked declarations because *"A REVOKED DECLARATION DOES NOT NOTIFY"* (`send.py:438-448`).
- `run_send` refuses when `len(signed_people) != len(traces)` (the count belt, `send.py:587-592`) and sends to *"THE SIGNED AUDIENCE, NEVER THE NEWEST"* (`send.py:13-15`).
- `reassess.py::_approved_people:102` is a stricter historical resolver with no withdrawal filter.

**The audience now observed (C) can be read without sealing anything.**
- `notify/living_candidate.py::acquire_candidate:433` is *"Read once on an exclusively owned live idle autocommit connection"*.
- It binds context through `_context:156`, which requires `n.state='notice_active' AND n.harm_correction=false` (`:170`) and pins the signed snapshot's graph and ontology (`:180-192`).
- It runs `expand → resolve_people → union_declared_dependencies → dedupe` in one READ ONLY REPEATABLE READ transaction (`:467-498`), returns a frozen mapping with `people[].member_ref` and `signed_context.criteria_label`, and *"Nothing here seals an assessment, writes an event…"* (`:5-6`).
- Its line 3: *"There is deliberately no product caller. Production purpose/access-audit custody is unresolved; absence of wiring is not an authorization mechanism."* Its limits carry `"live_purpose_audit_custody": "unresolved"` (`:399`).
- Its callers today are `test_living_candidate.py` only (`git grep acquire_candidate`).

**The seeds the first look used are not recorded anywhere.**
- `notify/draft.py::_assess:213` expands from the caller's `entities` (`:230-232`), uses the window `[now−1d, now+7d]` (`:258-259`), and seals through `seal_assessment` (`:275-281`).
- `impact_snapshots` has no seeds column. The `impact.assessed` payload carries `unknown_seeds` but not the seeds (`people.py:1228-1259`).
- The first-look entities come from U3 in memory (`walk.py:113-114`), or from `claim.ratified` (`worker.py:1036,1067`).
- Constants: `DEPTH_BOUND = 4` (`draft.py:45`, row 10), `CRITERIA_VERSION = "criteria/v1"` (`:48`), `FRESHNESS_THRESHOLD = timedelta(days=2)` (`:55`, unratified, Q-23).

**Nothing reaches a notice's changed audience today.**
- A notice goes `approved → dispatching → notice_active` inside one `run_send` (`send.py:658-668`; `_activate:1049`), normally in the same beat it is armed (`worker.py:_dispatch:833-872`).
- Held legs are driven only for the cohort frozen at the mint (`dispatch.py:493-497`).
- `impact_deltas` (0007:48-66) records **applied** deltas. `removal_is_ratified` requires `ratified_by` on every removal (`:63-65`). Its one writer is `reassess.py:348`, which has no caller.
- Canon's addition ride (ARCHITECTURE.md:437-447, :650-660 AdditionPolicyToken) has no producer. `issue_token` has no production caller (frontier 4651 §1).

**The park lane already exists: floor 4's escalation task.**
- `spine.escalation_tasks` has one open task per (tenant, card, kind) (`0115:62-64`). `stale_blocks_terminals` stops a card with an open task from reaching a terminal (`0115:73`, plus the guard in `route/apply.py:110-118,145`).
- The surfaces that already exist:

| Surface | Where | What it does |
|---|---|---|
| `GET /api/console/stale` | `console_api.py:1310` | lists open tasks: ids, kinds, ages; *"never a person"* (`escalation.py::read_stale_tasks`) |
| `POST /api/console/stale/{task_id}/resolve` | `console_api.py:1330` | a named human answers, with a reason (`resolve_stale_task`, main `escalation.py:344`, r17 `:367`) |
| The page lane's arm 1 | `paging.py:208-225` | pages every open task after hours |
| The Holds screen | `Holds.tsx:519-551` (main; r17 `:534-566`) | renders open tasks with a fixed kicker, *"escalation · the clock noticed silence"* (`:526`), which is build-authored, not seated |

- r17's ride-back already opens a non-clock kind (`ride_back_negatives`) through `open_task`. That is the precedent RA-1 follows.

**Other constraints the unit meets:**
- **States:** the notice CHECK is `draft … notice_resolved` (`0003:117-119`). `0106:178-230` refuses content changes and re-pointing `approval_id` after approval; other columns stay writable. `0126` forbids a live notice on `resolved_pending_proof` or on a terminal (`0126:81-106`).
- **Lock order:** `notify/locking.py::lock_notice_parent` takes the card `FOR NO KEY UPDATE`, then the notice (parent first, PR-38).
- **The fold:** `impact.reassessed` is a closed literal (`0002:50`; `statespec/model.py:708`), is not in `HUMAN_ACT_LITERALS` (`store/fold.py`), and has no payload constraint.
- **The console:** the word is `null` in `web/src/console/lexicon.ts:215`. The ledger shows payload keys, not values (`console/ledger.py` header).
- **Bound files:** `test_living_loop.py:1285-1300` pins the organ list. It is a **bound** file.

**What is witnessed today.** Nothing observes a standing notice's audience. `test_reassess*.py` and `test_writer_order.py` witness `reassess_notice` in isolation only. `test_living_candidate.py` witnesses the fictional acquisition only.

---

## §1 The design (the smallest mechanism that parks and applies nothing)

**Scope.** Ordinary `notice_active` notices only: the standing notice, the context canon's living audience names (*"while a notice is `notice_active`"*, ARCHITECTURE.md:437-438).
- `approved` notices are left alone. They fly within a beat when the wire is configured, they send exactly the signed set, and any change made before activation is caught once the notice is active.
- A pre-flight re-touch through `reassess_notice` stays unwired (see Basis 1).

**The comparison.** B is the approved identities that are still owed, from the approval's bound snapshot. C is the identities observed now, under the same seeds, the signed graph, the same criteria and the first look's window rule applied at the observation's `now`. RA-1 computes `added = C − B` and `dropped = B − C` as **identity sets**, never counts.

**The guard (row 6), in integers.** For each direction, `exceeds_guard(d, n) = d*100 > 5*n or d > 25`, where n = |B|. A change parks if either direction exceeds. Equality does not exceed. With n = 0, any addition parks, which is the conservative direction.

**The park.** A new escalation task of kind `living_audience_parked` on the card, opened in the same transaction as the seal. A named human answers it through the existing resolve route. While it is open, the card cannot reach a terminal. Nothing is applied in either direction.

### 1.1 Migration `01NN_the_living_audience_is_compared.sql` (number assigned at integration)
- `ALTER TABLE spine.impact_snapshots ADD COLUMN seeds text[];` with a COMMENT: the §5.5 step-1 seeds this computation expanded; NULL on snapshots sealed before 01NN and on confessions.
- `ALTER TABLE spine.notices ADD COLUMN living_delta_digest bytea;` with a COMMENT: the sha256 of the last recorded living delta for the notice's approval; operational; never exported; no person data.
- The `schema_migrations` self-record line.
- No new table, trigger, RLS or FK, and no CHECK. The ALWAYS and RLS anchors do not move.

### 1.2 Recording the seeds
- `seal_assessment(..., seeds=None)`. When not None, it must be a non-empty list or tuple of `has_visible_character` strings, refused with `ValueError` **before** the transaction, and it is written to the new column.
- `_assess` passes `seeds=list(entities)`.
- The window arithmetic moves into one constant in `draft.py`, `IMPACT_WINDOW = (timedelta(days=1), timedelta(days=7))`, used by `_assess` and by the organ: one reading, not a copy.

### 1.3 `packages/spine/notify/living_audience.py` (new)

Constants:
- `GUARD_PERCENT = 5` and `GUARD_ABSOLUTE = 25`, quoting row 6 with its cite.
- `PARK_KIND = "living_audience_parked"`.
- `ACTOR = {"type": "system_job", "ref": "notify.living_audience"}`.

Functions:
- `exceeds_guard(changed: int, baseline: int) -> bool`.
- `observe_standing_notices(conn, *, tenant_id, now) -> dict`. It returns counts only: `{"observed": n, "recorded": r, "parked": p, "unobservable": {code: k}, "errors": [{"notice_id", "error": TypeName}]}`.

Each step, per notice. Every notice is isolated from the others. The connection is the beat's autocommit connection.

1. **List.** `SELECT notice_id FROM spine.notices WHERE tenant_id=%s AND state='notice_active' AND NOT harm_correction ORDER BY created_at, notice_id`. No per-beat bound (decision D-8).
2. **Baseline read.** One statement joins the notice to its approval (`a.card_id = n.card_id`) and to `impact_snapshots s` on `s.snapshot_id = (a.artifact->>'snapshot_id')::uuid AND NOT s.harm_correction`, the same cast `send.py:566` uses. It returns `card_id, approval_id, snapshot_id, seeds, criteria_version, inclusion_traces`. Refusals, each counted under this code and nothing else done:
   - `no_row`;
   - `seeds_unrecorded` (NULL seeds);
   - `criteria_changed` (`criteria_version != CRITERIA_VERSION`).
3. **B.** `send._signed_audience(cur, tenant_id=…, traces=traces)`, a private import with precedent in `reassess.py:94` importing `draft._assess`. If `len(signed) != len(traces)`, or it raises `ValueError`, the code is `baseline_unavailable`. Otherwise `B = set(members)`.
4. **C.** `acquire_candidate(conn, tenant_id, card_id, notice_id, seeds=list(seeds), window_start=now−IMPACT_WINDOW[0], window_end=now+IMPACT_WINDOW[1], evaluation_at=now, depth_bound=DEPTH_BOUND, freshness_threshold=FRESHNESS_THRESHOLD)`.
   - `CandidateUnavailable` gives the code `candidate:<exc.code>`.
   - If the returned `context.approval_id` or `signed_snapshot_id` differ from step 2, the code is `moved`.
   - `C = {p["member_ref"] for p in candidate["people"]}`.
5. **Classify.**
   - `added = sorted(C − B)`, `dropped = sorted(B − C)`, `n = len(B)`.
   - `parked = exceeds_guard(len(added), n) or exceeds_guard(len(dropped), n)`.
   - `classification = "parked" if parked else "within_guard"`.
   - `digest = sha256(json.dumps([approval_id, added, dropped], separators=(",",":")))`.
   - `EMPTY = digest over (approval_id, [], [])`.
6. **Record, in one transaction** (`with conn.transaction(), conn.cursor()`):
   - `lock_notice_parent` locks the card, then the notice. If it raises `LookupError`, the code is `moved`.
   - If the locked notice is not `notice_active`, is a harm correction, or has a different `approval_id` or card, the code is `moved`.
   - Read `living_delta_digest`, with `last = stored or EMPTY`. If `last == digest`, the result is `unchanged`.
   - `UPDATE spine.notices SET living_delta_digest=%s WHERE tenant_id=%s AND notice_id=%s AND state='notice_active' AND approval_id=%s`. It must affect exactly one row, or the step raises.
   - If `parked`: `task_id = escalation.open_task(cur, tenant_id=, card_id=, kind=PARK_KIND)`. The result is `None` when a task of that kind is already open on the card.
   - Stage `impact.reassessed` for the card with this payload:
     ```
     {"notice_id", "approval_id", "classification",
      "delta": {"added": a, "dropped": d},
      "previous_count": n, "recipient_count": |C|,
      "cause": "added a, dropped d, of n approved; guard: more than 5% or more than 25 in either direction (GROUNDWORK §7d row 6)",
      "task_id": task_id or null,
      "_actor": ACTOR}
     ```
   - No identity appears in the payload. `_actor` is exactly `{type, ref}`, as the fold's rule 4d requires.

### 1.4 The worker (`worker.py::_sweep`, the `last_inch` organ)
- The organ call becomes `lambda: _sweep(conn, tenant_id=tenant_id, now=now)`.
- `_sweep` runs `observe_standing_notices` **first, in its own try/except**, then the restore-reach sweep exactly as today.
- It adds `"living_audience": {...}` to its return only when `recorded`, `parked`, `unobservable` or `errors` is non-zero. This is r17's ride-back precedent (`d3c31be4:worker.py:709-728`), so `{"opened","standing","refused"}` reads the same as before.
- **No new organ**, because the organ list is pinned in the bound `test_living_loop.py:1287`.
- The module docstring's "THE LAST INCH" item gains one clause saying so.

### 1.5 The docstring corrections (words only, dated, the old words kept)
- `living_candidate.py:3` gets a dated line naming its product caller and §7 F-1's reading. The old sentence is kept struck.
- The `why` of `NO_MAGNITUDE_SEEDS` (`people.py:786-791`) says *"the B-2 living-audience guard that would consume it is … unbuilt"*. It becomes false after RA-1. Decision D-7: amend the text going forward. Sealed rows keep the old text, because history is append-only.

### 1.6 Transactions and locks
- Observation (steps 2–4) runs outside any lock. Step 4 has its own READ ONLY REPEATABLE READ transaction, owned by `acquire_candidate`.
- The record step is one short transaction, locking the card and then the notice, the same order as `record_approval` and `reassess_notice`. The task, the axis, the digest and the seal commit together or not at all.

### 1.7 Why it is idempotent
- The digest under the notice lock ensures the same delta for the same approval records at most once, across beats, restarts and two workers.
- The one-open-per-kind index ensures at most one open park per card.
- After a human answers, the same delta does not re-park, because the digest still equals the stored one. A different delta, in either direction, records again, and if it is over the guard it opens a new task.

### 1.8 What happens on each failure

| When | What happens |
|---|---|
| The worker dies before step 6 | Nothing is written; the next beat redoes it |
| The worker dies inside step 6 | Everything rolls back |
| The worker dies after the commit | The digest equals next beat, so nothing duplicates. The staged seal folds in the chain organ of the same or the next beat |
| The database refuses (deadlock, a hold-trigger violation) | That notice's error is counted and the next beat retries. `card_hold_consistency` is untouched, because `state` does not change |
| No seam | None is used |
| The clock moved | The window follows the beat's domain `now`. A backwards jump can drop members out of C, which parks: the conservative direction |
| Two workers race | Serialized on the card lock; the second sees an equal digest (witness W4) |
| A human resolves or ends the notice at the same moment | The state is rechecked under the lock and the code is `moved` |
| A human answers the park task while a new delta records | `resolve_stale_task`'s `stale_pending` clear races `open_task`. This ceiling is inherited, named in `escalation.py`'s header ("the 30-second resolve/re-open race is untouched") and not cured here |
| The session is interrupted | A stop is honored between organs. The loop over notices finishes inside the organ, bounded by the number of standing notices |
| The approval is stale | An active notice's approval cannot be re-pointed (`0106`). A revoked case token does not stop observation, because nothing is sent |
| `acquire_candidate` meets a broken connection | It closes it. The beat then raises `OperationalError` from the organ wrapper, and `run_forever` reconnects (the world, not the organ) |

**Timeouts:** none are added, and none exist on `acquire_candidate` (inherited).

---

## §2 What the machine may not do

- **Never sends:**
  - no outbox item, delivery row, page or notice to any added person;
  - no send to a dropped person beyond the cohort already frozen at the mint;
  - it does not touch held legs, and they keep serving the approved cohort.
- **Never removes:** no discharge, no withdrawal, no endpoint suppression, no `impact_deltas` row. Removals *"NEVER auto-apply"* (ARCHITECTURE.md:441-443).
- **Never seals a new assessment:** no `impact_snapshots` row and no `impact.assessed` from the organ, so `NEWEST_SNAPSHOT` never moves. That protects the console count (`notice_read.py:399-409`) and the fence.
- **Never moves the notice:** not its state, approval, content or expiry. It never re-approves, never un-approves and never calls `reassess_notice`.
- **Never decides the park:** it never closes a task and never ratifies. The answer is a named human's (`resolved_by`, `resolution_note`).
- **Never claims an addition rides or was reached,** and never labels a within-guard delta as delivered.
- **Never puts identities anywhere they could travel:** no member identity or digest in a sealed payload or the export, and no identity in a log line or the beat return (counts and notice ids only, C3-4).
- **Never guesses inputs:** it never observes with guessed seeds, a changed criteria version, another graph or an unresolvable baseline. Such notices are counted as `unobservable`.
- **Never reads outside the context:** no person-membership read outside an active card context (`assert_active_card` inside `_context`), and nothing is rendered to anyone.
- **Stays a named human's act:** answering the park, and any future ratification that applies a delta.

---

## §3 What a person sees

**The operator (the named human who must answer).**
- **What happened:** the card's Holds panel shows an open escalation task of kind `living_audience_parked` (raw), with its task id and age (`Holds.tsx` TaskRow; holds read `holds.py:273`). `/api/console/stale` lists it. After hours the on-call contact gets a seam page row, under arm 1's existing rule (`paging.py:14-19`: *"every breach the floor made visible is page-worthy; narrowing that set is his call"*).
- **What is uncertain:** the counts are an observation at one moment, *"current_at_return: unknown"* (`living_candidate.py:391`). Nothing says who changed; counts only, per §7 F-1.
- **Who is responsible:** the answering seat. The card cannot reach a terminal until someone answers.
- **What they can do next:** answer with a reason through `POST /api/console/stale/{task_id}/resolve`.
- **The false kicker.** Today TaskRow's kicker says *"the clock noticed silence"*, which is false for a park. It is equally false for r17's `ride_back_negatives`. The surface unit (U-S, §8) makes the kicker raw for non-clock kinds and adds the counts as raw codes.
- **Words:** none of these are seated. All are drafted in §7 F-4. Until they are seated the surface renders raw, and `Holds.tsx` is in `UNRULED_SURFACES` (`test_console_panel_sentences.py:200`).

**A member added to the affected place:** told nothing by this notice. That is unchanged from today and named in §7 F-2. **A member dropped:** nothing new; the notice they already received stands. **The notice's recipients:** nothing changes. **The reporter:** nothing.

**The maintainer:** `last_inch.living_audience` counts in the beat return and log, when non-zero.

**The verifier:** the route's export carries `impact.reassessed` seals with actor `system_job/notify.living_audience`, classification and counts, and no identity. The human's answer lives on the task row, not the chain, as floor 4's does (`console_api.py:1335-1339`: *"the record of the answer is the TASK ROW itself"*).
- `impact.reassessed` now has two producers: `reassess_notice` (no caller) and RA-1. The actor ref and the classification vocabulary tell them apart.

---

## §4 The paths

### What each maker may change

**The core (U-B):**
- `db/migrations/01NN_the_living_audience_is_compared.sql` (new): §1.1.
- `packages/spine/criteria/people.py`: the `seeds` keyword and its refusal, and the `NO_MAGNITUDE_SEEDS.why` wording (D-7).
- `packages/spine/notify/draft.py`: `IMPACT_WINDOW`, and `_assess` passes seeds.
- `packages/spine/notify/living_audience.py` (new).
- `packages/spine/worker.py`: `_sweep` and its organ call; one docstring clause. It is a shared file; see §8 for the owner.
- `packages/spine/notify/living_candidate.py`: the dated docstring line only; no code.
- `packages/spine/tests/test_living_audience.py` (new): written by the witness maker (§5, §8).
- `ARCHITECTURE_MAP.md`: regenerated with `python3 tools/archmap.py > ARCHITECTURE_MAP.md` (`tools/archmap.py:9-10`) at integration.

**The surface (U-S):**
- `packages/spine/console/holds.py`: a `living_audience` list of raw rows, the latest organ seal per notice (see below).
- `web/src/console/Holds.tsx`: the kind-aware kicker, and the raw rendering or not-calm rule.
- `web/src/console/Holds.test.tsx`: red first.
- `design/console/DESIGN.md`: only if the design door asks for a §11 flag line.

**What the surface read is.** From `spine.events` (folded): `literal='impact.reassessed' AND actor_ref='notify.living_audience' AND card_id=%s`, DISTINCT ON the payload's `notice_id`, ordered by seq descending. It carries `notice_id, classification, previous_count, recipient_count, added, dropped, recorded_at`. Counts only.

### The migration
Needed as `01NN`, so this is the r17 migration-queue lane. **It moves no measured anchor.** On main the ALWAYS count is 104 and the RLS count 63 (`test_migrations.py:1716,1722`); on r17 they are 106 and 64. Neither moves, because nothing adds a table or a trigger.

### Each incumbent instrument, and the lawful move

| Instrument | What RA-1 does to it |
|---|---|
| `test_migrations` | New file, gapless, self-recording. ADD COLUMN is not an L6 weakening shape; the maker confirms on the run. No `ALLOWED_WEAKENINGS`, `KNOWN_WIDENINGS` or `GLOBAL_TABLES` change. **No instrument change** |
| `test_tenant_coherence`, `test_rls_probe` | No new table or FK. Unchanged |
| `test_access_matrix` | No new route; U-S adds a field to an existing read. Unchanged |
| `test_console_lexicon` and DESIGN.md §11 | No new event literal; `impact.reassessed` stays `null` (`lexicon.ts:215`). Unchanged |
| `test_console_panel_sentences` | `Holds.tsx` is unruled (`:200`). U-S adds no prose, only raw codes, so it stays unchanged. If any DRAFT prose were added, it would need a docket, which is an instrument change under ruling 64 |
| `test_human_act_actor` | A machine actor only. Unchanged |
| `test_notice_templates` | Untouched |
| `test_statespec` | No model change (D-6: escalation joiners carry their ruling, and r17's `ride_back_negatives` precedent added no action for its task). `impact.reassessed` is already closed-table |
| `test_living_loop` (**bound**) | Not changed. Its outcomes must not change; see §9 for the static reading |
| `test_archmap` | Regenerate the map |
| `test_suite_integrity` | Each database class owns `start_db()` (`:282`). The pure class uses no `TENANT`/`DSN` attribute (the PR-71 lesson) |
| `db/apply_harness.py` | Applies 01NN. No probe is added; adding one would be an instrument change |
| `test_capability_ledger` (**bound**) | Not changed by any maker. The hand moves G-A14-a at landing (ruling 125) |

- **The fourteen bound files:** none changed. W1 imports fixtures from `test_living_loop` and `stranger_capture` through `_skeptic`, as `test_walked_reach.py:27` already does.
- **The sealed fifteen:** none on the list. **Canon:** none on the list.

---

## §5 The witnesses, red first

All witnesses go in one module, `packages/spine/tests/test_living_audience.py`. Its partition result: at 153 modules plus this one, with `SPINE_SHARDS=6` (`ai-code-gates.yml:88,106`) and `partition` at `evals/statespec_shards.py:268`, it lands in **shard 3**, and **79 of the 153 existing modules change shard**. Measured by `<S>/4763/partition_probe.py`. r17 adds no test module, so r17 gives the same result. Splitting W2 into its own `test_living_guard` would land in shard 5 and re-deal again; one module is the recommendation.

**Seconds (estimated, not measured):** one database class (about 18–20 s of container and migrations) plus about 20 beats plus two verifier subprocess runs, about **45–70 s** in shard 3. The organ also adds per-beat work in the 14 existing beat-driving modules (listed in §9). That cost is unmeasured.

### W1: the end-to-end journey (`class LivingAudience(unittest.TestCase)`, one `start_db()`)

**Failure mode.** A standing notice's audience changes beyond row 6 and no named human is told, or a smaller change is parked, or the park repeats, or something is sent to the changed audience.

**Construction.**
- It mirrors `test_walked_reach.py:33-116`: `db_util.start_db`, `loop.prepare_living_campus` (`test_living_loop.py:404`), `_understanding :513`, `_report :702`, `_notice_of :639`, `_sign_in :696`, `_authority :2491`, `_skeptic :2597`, `FakeWire :139`, `HALL :119`, `NOW :107`, and a `_beat` with `now=loop.NOW` (walked_reach `:60`).
- In `setUpClass`, 16 further fictional HALL residents are added: letter-only refs, SMS contacts in 555-01xx, and membership rows shaped as at `test_living_loop.py:453-466`. The baseline B is then 20.
- **Mirror changes are fixture writes to `spine.memberships`**, because no product route or ingest exists. `git grep "INTO spine.memberships"` finds no writer outside tests.
- Additions are new rows. Departures are `UPDATE … SET superseded_at = now()`, which the 0051 trigger admits once (`0051:103-117`).

**The legs, in order.**

| Leg | Action | What it must show |
|---|---|---|
| 0 | Report, beat, approve via `POST /notices/{id}/approve`, `_beat(wire=FakeWire())` | `notice_active` |
| 1 | No change, then a beat | No organ `impact.reassessed`; no `living_audience_parked` in `GET /api/console/cards/{id}/holds` `open_tasks` |
| 2 | One resident added, then a beat | Exactly one organ seal (events plus unfolded staging, as `test_walked_reach.py:95-101` reads): `classification=within_guard`, `delta={added:1, dropped:0}`, `previous_count=20`; no park task |
| 3 | Two more added (+3 in all), then a beat | A seal with `classification=parked` and `delta.added=3`; the park task is in holds `open_tasks` and `/api/console/stale`; `FakeWire.sent` has none of the three endpoints |
| 4 | Two more beats | No new seal, no second task |
| 5 | The answer: `POST /api/console/stale/{task}/resolve` with a reason, then two beats | 200; no new seal, no new task |
| 6 | Removal direction: two original residents superseded, then a beat | A new `parked` seal with `delta.dropped=2`; a new open task |
| 7 | Withdrawal: an extra declaration-only fictional member (added before the report) revokes their declaration after activation, then a beat | No seal attributable to that member. Canon: a member's own revocation is not a narrowing (`send.py:438-448`) |
| 8 | Privacy | No value in any organ seal's payload, nor in `json.dumps(out["last_inch"])`, equals any fixture member ref |
| 9 | Ending | `_skeptic(card, ca_path)` GREEN, and its verified events contain the organ seals in the order `within_guard, parked, parked`. This is the verifiable artifact |

**The first assertion expected to fail before the build** is leg 2's "exactly one organ seal", with 0 seals found. It must be that one because leg 1 is vacuously green, and on r17 or main nothing observes a standing notice: `acquire_candidate` and `reassess_notice` have only test callers (`git grep`). The legs import no new symbol, so the red is behavioural.

**σ, each a one-hunk change that turns W1 red:**
1. `_sweep` no longer calls `observe_standing_notices`: leg 2.
2. `>` becomes `>=` in the percentage term: leg 2, because 100 ≥ 100 parks.
3. The digest comparison is dropped: leg 4.
4. The `open_task` call is dropped: leg 3.
5. The removal-direction test is dropped: leg 6.
6. `_assess` stops passing seeds: leg 2, because the notice becomes unobservable.
7. B is taken from `_approved_people`, so withdrawals are not filtered: leg 7.
8. A member ref is put in the payload: leg 8.

**What makes it finite.** No skip. Real beats. No clock override, no trigger disablement, no `session_replication_role`. The verifier subprocess has `timeout=600` (inherited from `_skeptic`). No waits.

### W2: the guard boundary (pure `class Guard(unittest.TestCase)`, no database)

**Failure mode.** The strict row-6 boundary is computed with `>=`, rounding or floats, so exactly 5% or exactly 25 parks, or 5.x% rides. W1 cannot reach the absolute bound without 500 or more members.

**Construction.** Direct `exceeds_guard` calls:
- (500,25) → False, (500,26) → True
- (1000,25) → False, (1000,26) → True
- (100,5) → False, (100,6) → True
- (20,1) → False, (19,1) → True
- (0,1) → True, (0,0) → False

**First red:** before the build this is an `ImportError`. **That is not a behavioural red, and it is declared as such.** Its bite is proven after the build by σ9: `d > 25` becomes `d >= 25`, which turns W2 red and leaves W1 green, so W2 has signal (S1 and S2).

### W3: seeds not recorded (same database class)

**Failure mode.** A notice whose approved snapshot recorded no seeds is observed with guessed seeds and produces a false delta or park.

**Construction.**
- The pre-01NN shape is built by `seal_assessment` without `seeds`, following `test_notify_compose.py:80`.
- Then `compose_notice`, `record_approval`, and `_beat(wire=FakeWire())` to reach `notice_active`.
- Then the mirror changes beyond the guard, and a beat.
- Asserted: `out["last_inch"]["living_audience"]["unobservable"]["seeds_unrecorded"] == 1`, and no seal or task for that notice.

**First red:** before the build, the `living_audience` key is missing. That is a reporting red, not a behavioural one, and is declared. **σ10:** a fallback for NULL seeds, for example the routing seal's `reached`, turns W3 red. W1 always has seeds, so W1 stays green.

### W4: two workers (same database class)

**Failure mode.** Two beats on one campus record the same delta twice (two seals, or two tasks).

**Construction.** Following `test_walked_reach.py:173-243`:
- two autocommit connections, each with `statement_timeout`/`lock_timeout`;
- `mock.patch.object(living_audience, "acquire_candidate", together)` with a `threading.Barrier(2)` after the real call;
- `observe_standing_notices` run on both concurrently.
- Asserted: exactly one new organ seal and at most one open task.

**First red:** `ImportError` before the build (declared). **σ11:** the digest read moved before the lock turns W4 red; W1, a single worker, stays green.

---

## §6 Decisions for the orchestrator (ordinary engineering)

| # | Decision | Options | First recommendation | Second |
|---|---|---|---|---|
| D-1 | Where the organ lives | Inside `_sweep`, first, in its own catch, reported when non-zero (r17's pattern); or a new organ | Inside `_sweep`: no bound-file change | A new organ, which needs `test_living_loop.py:1287` re-bound under ruling 123 |
| D-2 | Park memory | `notices.living_delta_digest`; or a new table (moves the RLS and ALWAYS anchors: a ruling-64 register entry and two doors); or counts only (a same-count swap after an answer is never re-parked, which is a hole in the promise) | The column | A new INSERT-only table |
| D-3 | Where seeds live | A column on `impact_snapshots`; or a key in the `impact.assessed` payload (no migration for seeds, but a new disclosure in the export, and a read from the chain) | The column | The payload key |
| D-4 | Baseline B | `_signed_audience` members (withdrawals excluded, the send's own definition); or `_approved_people` (historical) | `_signed_audience` | `_approved_people` minus a separate withdrawal read |
| D-5 | Private imports | Import `send._signed_audience` as is; or extract public names | Import as is (precedent: `reassess.py:94` imports `draft._assess`) | Extract |
| D-6 | Statespec | No model action; or add `audience_park` refining to `impact.reassessed` | None (escalation joiners carry their ruling; r17's precedent) | Add it with the generated table |
| D-7 | `NO_MAGNITUDE_SEEDS.why` | Amend going forward; or leave it and add a comment | Amend: tests import the object, not the text (`git grep`) | Comment |
| D-8 | Per-beat bound | None, with counts reported; or a courtesy bound (starvation needs rotation memory) | None for Phase 1 | A bound plus a reported backlog |
| D-9 | Build base | r17, or main after r17 lands | Either, because `open_task` exists only there | — |
| D-10 | The surface unit | After the core; or in the same landing | After the core, same week | Same landing |
| D-11 | W4 | Keep; or drop, relying on the one-worker-per-campus posture | Keep ("a posture is not a fence", `worker.py:722-731`) | Drop |

---

## §7 Forks for the founder (none is resolved here)

### F-1: who may see the people behind a parked change (the access-audit custody question)

**What `living_candidate.py:3` means.** It carries door 4651's C1 condition: canon makes snapshot reads *"purpose-bound and access-logged exactly as the §5.6 audience views are"* (ARCHITECTURE.md:580-584). It seals `access.audience_viewed` on every full-list render (`:733-735`). It calls reads outside an active card context *"access-logged anomalies (§7.4)"* (`:487-489`). The door asked who owns the audit for a non-render read.

**Established by the bytes:**
- RA-1's read is the class the first look (`_assess`) and every send (`_signed_audience`) already make, inside an active card context, for the purpose canon itself orders (§5.5 living audience). No access log exists for any of them: *"there is no access log and no anomaly surface in this schema … Building an anomaly log to satisfy a sentence would be inventing a surface ahead of the §7.4 work that owns it"* (`people.py:17-27`).
- Access logging is his crossing gate before real person data: *"First real person-data (rosters/memberships) | T2→T3 | §10 machinery ON before ingest: retention clocks, access logging"* (ARCHITECTURE.md:1979). That gate is already his, not new.
- **What is new and his** is whether the answering operator may see **who** was added or dropped. That would be a list outside a live approval, where §5.6 allows only *"aggregate counts + k-thresholded samples outside an active approval context"* (`:730-731`).

**The alternatives:**
- A: counts only (built).
- B: the k-thresholded sample by person-reference (lawful, but opaque ids help no one).
- C: the full list to the answering seat, sealing `access.audience_viewed` per render.

**Tradeoff.** C lets a human reach the added people by hand; it widens who sees membership changes.

**Recommendations.** First A for Phase 1. Second C, together with the act that applies a delta.

**What can be built without him:** all of RA-1.

### F-2: an addition within the guard is recorded, not delivered

**Canon:** *"additions … ride the standing approval and receive the current notice"* (ARCHITECTURE.md:439-441). Every addition validates against the AdditionPolicyToken (`:650-658`).

**Evidence.** No delivery path for additions exists, and `issue_token` has no production caller. No ledger row names the ride: `grep -i "ride\|addition\|living" exchange/CAPABILITY_LEDGER.md` finds only ride-*back* rows. An added person within the guard is therefore unreached, as today, but now on the record.

**Alternatives:**
- (1) record only, and add a ledger row for the ride (register metadata, which is under his hold);
- (2) until the ride exists, park **every** addition.

**Tradeoff.** (1) is canon's own split and leaves a known silent reach gap. (2) over-parks against canon's bands, at no operator load on a fictional campus.

**Recommendations.** First (1) plus the row. Second (2) for Phase 1 only.

**Build meanwhile:** RA-1 as planned. Choosing (2) changes one predicate and W1's leg 2.

### F-3: the wording of the G-A14-a row

The row names `reassess_notice` (`CAPABILITY_LEDGER.md:194`). Drafted replacement: *"A standing notice's living audience is compared, by identity, with the audience its approval bound; a change beyond §7d row 6 (more than 5% or more than 25 members, in either direction) parks for a named human, and nothing is sent to the changed audience."* This is register metadata under his hold (ruling 159 lifted it only for end-to-end admissions).

- **First recommendation:** reword it by a dated line.
- **Second:** keep the words and let the evidence line explain.

### F-4: words to seat (SR-5, ruling 69); each renders raw until seated

| Where | DRAFT — not seated |
|---|---|
| (i) Holds kicker for `living_audience_parked` | "the audience changed beyond the guard" |
| (ii) The act's well | "What you did about the changed audience, in your words" |
| (ii) The act's label | "Hold to answer" |
| (iii) The counts row | "{added} people now in the affected place were not in the audience you approved; {dropped} are no longer in it. Nothing was sent to them." |
| (iv) Ledger headline `event:impact.reassessed` | "Audience re-checked" |

No canon cell and no new provisional number arise. Row 6 is ratified. The window and `FRESHNESS_THRESHOLD` are reused unchanged, and the latter is already provisional (Q-23).

### F-5: a park pages the on-call at night

This is inherited from arm 1 (`paging.py:14-19`, *"narrowing that set is his call"*).

- **First recommendation:** keep it. An overnight change of more than 5% or more than 25 people is the truncated-batch or poisoned-feed class B-2 exists for.
- **Second:** exclude `PARK_KIND` from arm 1.

### F-6: pre-flight changes stay uncovered (information)

A change before a notice flies is covered only after it flies. Wiring `reassess_notice` needs the fence to learn the band, which the fence's own header says *"lands with G-21, founder's eyes first"* (`dispatch.py:113-115`). Recommendation: leave it.

**The holds of ruling 124:** RA-1 needs none of them. PR-76's refused files are not replayed; ruling 164 replaced that hold with this plan.

---

## §8 The cut

**The order:** plan door, then U-W, then U-B, then U-S, then records.

**U-W, the witness maker** (not the builder). It writes `test_living_audience.py` (W1–W4) against the contract fixed in §1:
- names: `observe_standing_notices`, `exceeds_guard`, `PARK_KIND`, `ACTOR`;
- the payload keys;
- the return keys, and the `unobservable` codes `no_row`, `seeds_unrecorded`, `criteria_changed`, `baseline_unavailable`, `candidate:<code>`, `moved`.

It commits the witnesses red before any product edit. **Done** means:
- `SPINE_TEST_WORKER=<id> python3 -m unittest packages.spine.tests.test_living_audience -v` shows W1 FAIL at leg 2's seal count, and W2–W4 ERROR on import (declared, not behavioural);
- the run line, the container name and its removal are recorded;
- a door on the witnesses.

**U-B, the builder** (a different agent). It changes the core paths of §4 on the r17 queue and takes the next migration number at integration. **Done** means:
- the module above is all OK;
- σ1–σ11 applied one at a time, each reddening its named witness, with diffs and run lines kept;
- `python3 tools/archmap.py --check` exits 0 after regeneration;
- `git grep -n "observe_standing_notices\|acquire_candidate(" -- packages/spine ':!packages/spine/tests'` shows the worker's call;
- the full oracle (the orchestrator's run) is GREEN, including every bound module unchanged;
- an ordinary door. No bypass door is owed, because no instrument changes.

**U-S, the surface.** It needs U-B's payload keys, and it goes after r17, since `holds.py` and `Holds.tsx` are r17-touched. The scope is `holds.py`, `Holds.tsx` and `Holds.test.tsx`, red first:
- a card holding a living row plus a park task is never calm;
- the kicker for a non-clock kind is raw.

It carries the "DRAFT, not locked" mark. **Done:** `npm --prefix web test` green, a design door (ruling 147) and an ordinary door.

**Records (the hand).** Move the G-A14-a row (ruling 125). Admit W1 to E\* by a dated append once it qualifies (ruling 159, door-checked). Carry F-1 to F-5 to his digest.

**Can run beside one another:** U-W beside other units' plans. U-B's database runs cannot run beside another migration unit (the queue).

**File owners:**
- `worker.py` (the program names IF-2 as its owner, `PROGRAM-PHASE-1.md:686`; r17 also edits it), `holds.py` and `Holds.tsx`: whoever holds each when RA-1 builds. The orchestrator assigns them.
- `people.py`, `draft.py` and the new module: RA-1's.

---

## §9 What I could not establish

1. **Whether existing tests change outcome.** I did not establish that no existing test changes. Static reading shows the bound end-to-end files seed memberships only in setup: `test_journey_1:282` inside `setUpClass:234`; `test_journey_2:286` in `:235`; `test_third_party_verifier:156` in `:118`; `test_living_loop:455,488` in `prepare_living_campus`. Fourteen modules drive the beat. Of those, `test_confession` (4 writes) and `test_terminal_organ` (1 write) have membership writes whose timing relative to an active notice I did not trace. A new seal or park there would alter their counts. Only the full oracle run establishes it, and any change it finds is a finding, not a test to edit.
2. **Seconds.** Shard 3's current total, the module's added seconds, and the organ's per-beat cost in existing modules are all unmeasured.
3. **The founder's meaning of "standing notice".** Whether his question (`RULINGS_2026-09-30.md:316`) meant to include `approved` notices; I read it as active (§1).
4. **AC-11 property 18.** Its content, and the 24 boundary cases, are not in permitted sources.
5. **Member-ref agreement between B and C.** Whether `_signed_audience` and `acquire_candidate` agree byte for byte on member refs in every fixture. They read the same column; this was not run.
6. **`open_task` on main.** Whether it will be on main when U-B starts depends on r17's landing (which waits on the records part carrying rulings 150–156).

## Closure
- My detached worktree `<S>/4763/wt` is removed; `git worktree list` shows 0 entries for 4763.
- No container was started; `docker ps -a --filter name=spine-intake-test-pg-4763` printed nothing.
- I wrote only `<S>/4763/partition_probe.py` and `<S>/4763/partition_probe2.py`, the pure shard-partition measurement.
- No tree was edited, and nothing was committed or pushed.
