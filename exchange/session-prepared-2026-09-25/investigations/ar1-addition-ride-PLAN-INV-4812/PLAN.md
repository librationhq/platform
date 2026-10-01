*Saved by the orchestrator from investigator 4812's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# PLAN — AR-1: canon's addition ride. A person added within the guard to a standing notice's audience receives the notice the named human signed, under an AdditionPolicyToken minted with that approval and bound to its digest (the founder's ruling 185 of 2026-10-01)

Investigator 4812. Report-only. Times are from `date`, IST:
- began Thu Oct 1 04:13:33 IST 2026;
- the harness cut the run off at its session limit, after 04:22 IST;
- resumed at 07:17:28 IST;
- worktree removed at 07:25:29 IST, after which this was handed back.

## Basis

**Trees read**
- **r17** `claude/r17-integration` = `d3c31be4c45adb9e415cb00cef0437f7988480dd`. I read it in my own detached worktree `<S>/4812/wt`, built from W2's store and now removed.
- **RA-1, read from W2's object store only:**
  - witness branch `claude/ra1-living-audience-witness-4796` = `c4d533404`;
  - build branch `claude/ra1-living-audience-build-4804` = `07cc5e5f4`. It did not move between my two sessions (re-read at 07:17 IST).
  - Builder 4804's report: I found none, either in C or under `<S>/4804/`. So everything I say about "RA-1 as built" rests on `07cc5e5f4`'s bytes, **which no door has reviewed**.
- **C** (records checkout) at `6b00f4e61`. In it I read:
  - `exchange/RULINGS_2026-09-30.md` :296-434 (rulings 161–192);
  - the RA-1 plan and its Errata 1;
  - the LK-1/LK-2 plan and door 4771's report;
  - the AU-2 Errata 1;
  - PROGRAM-PHASE-1 :440-462, :668-690, :736-800;
  - `AUDIT-OF-FORKS-2026-10-01.md` :61, :128, :146;
  - `QUESTIONS-RESERVED-2026-10-01.md` (the shape only);
  - PRESUMED_RULINGS PR-28 :564-574.
- I also read THE_HANDOFF §8 and its index whole.
- No walled path was opened.

**Effort.** My definition pins extra-high effort; the founder asked for high. I ran as defined.

**Measurements.** One pure-Python run of r17's own `evals/statespec_shards.py::discover/partition`, imported read-only from my worktree (never `main()`). The script is `<S>/4812/partition_probe.py`. No database and no container.

**My slip, disclosed.** I ran that probe as `cd /tmp && python3 …`, which is a `cd` in a command chain. Every path in it was absolute, and it wrote nothing.

**Where the brief is wrong against the bytes**
1. **"`issue_token` gets its first production caller" is true only if AR-1 comes before LK-2.**
   - At r17 there is no production caller. Door 4771 confirmed this against LK's plan §0.5.
   - But LK-2, which AR-1 follows, mints the **case** token inside `record_approval` (LK plan §1.4(a), C `…/lk1-lk2…/PLAN.md:314`).
   - So AR-1 is the first production caller of `issue_token(kind="addition_policy")` and of `token.py::commit_policy` (:223), not of `issue_token`. The ruling's substance is untouched.
2. **"Ruling 175's RED row is the row this unit turns": the row does not exist yet.**
   - `grep -n 'G-A14\|addition' exchange/CAPABILITY_LEDGER.md` at r17 shows G-A14-a…f and no ride row (`:194` is G-A14-a, RA-1's).
   - C has no `exchange/CAPABILITY_LEDGER.md`.
   - The only text of it is RA-1 Errata 1's draft (C `…/ra1…/PLAN-ERRATA-1.md:560-562`). Admitting it is the hand's records act (F-4).
3. **"How a recipient is added to an active notice's outbox": that cannot be done.**
   - `current_epoch` refuses any state but `approved` (`notify/dispatch.py:353-361`).
   - 0097's unique index lets one `notice.dispatch` item exist per notice, ever (`worker.py:741-751`).
   - The lawful road onto an active notice is a **queued delivery row**. `send.py::release_deferred` (:1119-1245) already drives `notice_active` rows and NULL-clock rows (:1136-1146), after `verify_hold_epoch` (:1191).
4. **The brief names B-6 as "the rules release pinned to the signed record"; it is the graph release.**
   - B-6 (`ARCHITECTURE.md:491-498`) pins the **graph** release.
   - The rules-release pin is AU-2 Errata E-4's extension of it (C `…/au2…/PLAN-ERRATA-1.md:140`).
5. **Section numbers.** Ruling 175's reading says "§5.5, the AdditionPolicyToken". The token is §5.6 (`ARCHITECTURE.md:651`); the ride's sentence is §5.5 (:439-441).

---

## §0 What exists

### Canon (quoted)
- **§5.5, the living audience** (`ARCHITECTURE.md:437-447`): *"while a notice is `notice_active`, the recipient set is recomputed … **additions** (the wheelchair user assigned to the affected dorm on day 4) ride the standing approval and receive the current notice; **removals NEVER auto-apply** … A **magnitude anomaly guard** parks any single delta > 5% of the audience or > 25 members (Registry seeds) in either direction for a human"*.
- §5.5, at :477-480: *"Each delta seals as `impact.reassessed{delta, cause, ratified_by?}` … and inherits the standing approval only within these guards; any criteria or content change still invalidates per §5.6."*
- **§5.6, SEC-7** (:639-645): *"additions to a live notice additionally carry the same freshness + provenance checks as the criteria engine's initial computation, and net identity-diff growth past a small threshold re-touches the approver even below the magnitude band"*.
- **§5.6, the tagged union** (:645-660): *"at approval the named human ALSO signs an explicit **AdditionPolicyToken** — criteria version + tolerance bands + template + expiry + revocation + the approver's identity — and every living-audience ADDITION validates against the POLICY token's hash (never the case token's frozen digest), sealing `notice.addition_dispatched{policy_ref, member_ref}` per person … an addition outside the policy's bands parks for a fresh case approval."*
- **B-5** (:691-699): *"The send worker checks *cumulative* audience against the blast-radius cap AND against the approved count + a tolerance band (Registry seed: +10% or +20 members). Growth within the band rides the standing approval"*.
- **Lock 3** (:615-617): *"blast-radius caps (recipient count vs cap → over-cap requires distinct re-approval, E9.2)"*.
- **E9.2** (`3_Engineering.md:374`): *"a within-cap series whose windowed aggregate exceeds the cap IS a beyond-caps send — sliced sending is mass sending"*.
- **GROUNDWORK §7d:**
  - row 6, *"> 5 % or > 25 members parks"* (`GROUNDWORK.md:783`);
  - row 7, *"+10 % or +20 members"* (:784);
  - row 13, quiet hours (:790).
- **DECISIONS.md:**
  - :997-1002, *"additions ride the standing approval; removals from an active notice never auto-apply"*;
  - :2566-2568, *"AdditionPolicyToken the approver signs at approval (criteria+bands envelope; additions validate against the policy hash and seal per-dispatch)"*.

### RA-1 as built (`07cc5e5f4`, `notify/living_audience.py`)
- `_observe` (:135-239) compares B (`send._signed_audience` members) with C (`acquire_candidate`).
- In one transaction (:195-238) it:
  - sets a 250 ms `lock_timeout` (:199-200);
  - takes `lock_notice_parent` (card, then notice);
  - returns `unchanged` when the stored `living_delta_digest` equals sha256(approval, added, dropped) (:210-214);
  - otherwise updates the digest;
  - opens `living_audience_parked` only when parked (:223-224);
  - stages `impact.reassessed`, counts only (:225-238).
- **A within-guard addition is recorded and nothing is sent.** Its witness says so: `test_living_audience.py:578-579`, *"recorded and nothing is sent (the founder's ruling of 2026-09-30)"*.
- **The guard** `exceeds_guard(changed, baseline)` = `changed*_Q > baseline*_P or changed > _ABSOLUTE`, read from `audience_delta._SEEDS["D048-row6"]` (:72, :83-86).
- **The organ** runs first in `worker._sweep(now)`, in its own `except`.
- **The organ is enclosed** to `spine.tenants.synthetic` (:100-106).
- `acquire_candidate`'s people carry `member_ref`, `high_need`, `declared` and `reasons[].origin_ref` (the membership or declaration uuid) (`living_candidate.py:299-313`, :355-372).

### The token (`notify/token.py`)
- `ADDITION_POLICY_FIELDS` is canon's six terms (:161-163).
- `_assert_union` refuses a policy missing any of them (:166-220).
- `commit_policy` is a blake2b-32 over the six (:223-240).
- `issue_token(kind="addition_policy")` stores `commit_policy(policy)` as the digest and refuses an `approver_ref` other than the approval's (:271-306). It refuses a second live token per kind (:307-323; 0064's `approval_tokens_one_live_per_kind`, `0064:26-28`).
- `load_token` checks a **case** digest against the immutable `approvals.snapshot_digest` (:361-366). **It never checks an addition-policy digest against anything immutable.**
- `spine.approval_tokens` has no mutation guard (LK plan §0.1, `0006:49-70`).

### The send path (`notify/send.py`)
- **`run_send`'s mint loop** (:686-727) writes one row per (person, channel):
  - `queued` with the plan's `deferred_until`, or `endpoint_suppressed` + `delivery.endpoint_suppressed{member_ref, channel, why}`;
  - consent comes from `_consent_why` (:254-410);
  - the plan comes from `cascade.plan_channels` over `send_policy`, the tenant's timezone and the wall clock (:598-621).
- **`_drive_queued`** (:803-1046):
  - reads every due queued row of the notice (:924-931);
  - re-derives withdrawal **only from the signed traces** (:937-946);
  - re-asks consent;
  - sends `rendered_body + "\n" + base + "/n/" + page_token` (:1008), so every recipient gets the signed bytes plus their own link.
- **`release_deferred`** drives any due queued row of a `dispatching|notice_active` notice after `verify_hold_epoch` (:1161-1197).

### The fence (`notify/dispatch.py`)
- **`verify_hold_epoch`** (:455-634) refuses on:
  - an expired notice;
  - a state other than `dispatching|notice_active`;
  - a revoked-and-none-live **case** token (:571-594);
  - a cap breach, which it computes **on the signed snapshot's `recipient_count` only** (:595-617);
  - a freeze.
- The cap is `{"cap": 150}` (`0067:32`).
- Its own words: *"No production writer of `revoked_at` exists yet"* (:482-484).

### The store
- **`spine.delivery_projections`:**
  - UNIQUE `(tenant_id, notice_id, recipient_ref, channel)` (`0070:52`);
  - *"INSERTs stay free"* (0070's header);
  - every non-mutable column is immutable under `delivery_moves_are_lawful` (0071 BEFORE UPDATE, `0071:56-60`); the mutable list is `0089:84-88`.
- **`spine.approvals`** is INSERT-only (`approvals_insert_only`, `0006:190-193`).
- **`notice.addition_dispatched`:**
  - is a closed literal (`0002:64`, payload band NULL; `statespec/model.py:725`);
  - is `null` in `web/src/console/lexicon.ts:224`;
  - has no producer (`git grep addition_dispatched -- packages` finds no staging site).

### The last inch (`notify/restore_reach.py`)
- `_high_need` (:584-664) classifies people **from the signed snapshot's traces only**.
- It refuses a "ghost" (:653-663): *"Either a delivery row exists for someone the snapshot never signed … both are shapes this repo did not write"*. In the sweep, that refusal takes down every candidate on the notice (:503-558).
- **So a rider's row on an unreached path would refuse the last inch for the whole notice, the signed audience included.** AR-1 must teach `_high_need` its riders (§1.6).

### Endings, lifecycle and the worker
- `lifecycle._end_notice` ends every queued row of an ended notice (`lifecycle.py:306-315`).
- The worker's order (`worker.py:1762-1839`) is: handoff, understanding, lifecycle, dispatch (`_dispatch` → `release_deferred`, :847-894, gated on the SMS seam), **last_inch** (RA-1's organ), chain, and so on.

### What is witnessed today
- Nothing rides. RA-1's W1 asserts that the parked newcomers are not sent (`test_living_audience.py:603-604`).
- `test_epoch_hold.py:578-614` inserts a raw `addition_policy` token beside a revoked case token.
- `test_notify_token` mints addition-policy tokens over raw approvals.

---

## §1 The design (the smallest ride that reuses the send path)

**In one paragraph.**
- **The mint.** `record_approval` mints the AdditionPolicyToken in the approval's own transaction (ordinary notices only) and anchors its digest in a new immutable `approvals.addition_policy_digest`.
- **The ride.** When RA-1's record step classifies a delta `within_guard` with additions, it rides in **the same transaction**. Under the notice lock it:
  1. loads and validates the policy;
  2. checks the policy's sealed bands and the cumulative E9.2 cap;
  3. mints each new rider's `queued` / `endpoint_suppressed` rows through the **same mint law `run_send` uses**, marked with the rider's authority, reasons and need;
  4. seals `notice.addition_dispatched{notice_id, policy_ref, member_ref}` per rider.
- **The send.** The next beat's dispatch organ drives the rows through `release_deferred` → `verify_hold_epoch` → `_drive_queued`, so the rider receives the signed body and their own link.
- **What learns about riders.** The drive learns the rider's own withdrawal, the last inch learns their need, and the hold check counts them against the cap.

### 1.1 Migration `01NN_a_ride_carries_its_authority.sql` (the number is taken at integration)
```sql
BEGIN;
ALTER TABLE spine.approvals ADD COLUMN addition_policy_digest bytea;
ALTER TABLE spine.approvals ADD CONSTRAINT approval_addition_policy_digest_shape
  CHECK (addition_policy_digest IS NULL OR octet_length(addition_policy_digest) = 32);
ALTER TABLE spine.delivery_projections
  ADD COLUMN ride_policy_token uuid,
  ADD COLUMN ride_reason_refs  uuid[],
  ADD COLUMN ride_high_need    boolean;
ALTER TABLE spine.delivery_projections ADD CONSTRAINT delivery_ride_is_whole CHECK (
  (ride_policy_token IS NULL AND ride_reason_refs IS NULL AND ride_high_need IS NULL)
  OR (ride_policy_token IS NOT NULL AND cardinality(ride_reason_refs) > 0
      AND ride_high_need IS NOT NULL));
-- COMMENTs: what each column is; NULL = the signed audience; never exported.
INSERT INTO spine.schema_migrations … ('01NN', …);
COMMIT;
```
- **What it is not:** no table, trigger, FK, RLS, grant or literal.
- **What it moves:** ADD COLUMN and `ADD CONSTRAINT … CHECK` match neither `_WEAKENING` (`test_migrations.py:1321-1335`) nor `_COLUMN_VOCABULARY` (:1397-1399, which is `CHECK (x IN (…))`). So no anchor moves. The maker confirms this on its run.
- **Existing rows:** every existing row reads NULL, the signed shape.
- **The new columns are history:** they are outside 0089's mutable list, so 0071's trigger refuses changing them.
- **The harness:** `db/apply_harness.py`'s `delivery_projections` INSERTs (:1061-1135) name none of the new columns, so they satisfy the CHECK.

### 1.2 The mint at approval (`notify/compose.py::record_approval`)
**Where:** in the one transaction LK-1b builds, after the notice compare-and-swap and LK-2's case mint, and **only when `not harm_correction`**.

**The policy**, computed before the `approvals` INSERT:
```
policy = {
  "criteria_version": artifact["criteria_version"],
  "tolerance_bands": {"row6": list(_SEEDS["D048-row6"]), "row7": list(_SEEDS["D048-row7"])},  # (1,20,25), (1,10,20) — audience_delta.py:35-36, one copy
  "template": {"template_release": …, "template_id": …, "rendering_hash": artifact_hash(artifact).hex()},
  "expiry": "with_the_notice",            # F-1's first option
  "revocation": "this_token_or_the_case_token",
  "approver_ref": approver_ref,
}
```
**The steps:**
1. The `approvals` INSERT adds `addition_policy_digest = commit_policy(policy)`.
2. After the INSERT: `issue_token(conn, tenant_id, approval_id, kind="addition_policy", policy=policy)`.
3. A failure rolls back the approval, the notice move and the event together.

**What stays the same:**
- `notice.approved`'s payload is unchanged, so `test_console_ledger.py:226`'s key pin holds.
- A confession mints no policy and leaves the column NULL.

**Constraints on the mint:**
- **No other writer** of an addition-policy token exists.
- No backfill, no tool. An approval made before AR-1 never rides (ruling 163's principle).

### 1.3 Loading the policy (`notify/token.py::load_addition_policy(conn, *, tenant_id, approval_id) -> ApprovalToken`, new)
1. Select the approval's live `addition_policy` rows. If there are none and none was ever revoked, raise `NoAdditionPolicy` (code `no_policy`); if any was revoked, the code is `policy_refused`.
2. `load_token`, which checks revocation and constructs the token.
3. Require `commit_policy(token.policy) == token.digest == approvals.addition_policy_digest`.
4. Require `token.policy["approver_ref"] == approvals.approver_ref`.

Any failure raises `ValueError` with code `policy_refused`. `load_token` itself is unchanged (D-6).

### 1.4 The ride (`notify/living_audience.py`, inside `_observe`'s record transaction)
**When it runs:** after the digest UPDATE, when `classification == "within_guard"` and `added` is non-empty. Under the locks already held (card, then notice; `lock_timeout` 250 ms):
1. **Riders** = the added members holding **no** delivery row on this notice:
   `SELECT DISTINCT recipient_ref … WHERE notice_id = %s AND recipient_ref = ANY(added)`.
   Never a second row and never a re-send (0070's key is the belt). If there are none, stop.
2. **Policy:** `load_addition_policy` for the locked notice's `approval_id`.
   - `no_policy` → refused, **no task** (ruling 175's regime);
   - `policy_refused` → refused, with a task.
3. **Terms, against the notice, the approval and the snapshot read under the lock:**
   - `criteria_version` equals the signed snapshot's;
   - `template.rendering_hash` equals `approvals.rendering_hash`;
   - the notice's `expiry IS NULL OR expiry > now()` (the database clock).

   Any mismatch is `policy_refused`.
4. **The sealed bands**, n = |B| as RA-1 measures it, a = |added| (cumulative since approval):
   - row 6: `a*q ≤ n*p and a ≤ abs`, with the token's numbers;
   - row 7 (B-5, "within" read inclusively and as an OR, as `audience_delta.py:648-651` and `reassess.py:296` both read it): `a*10 ≤ n or a ≤ 20`.

   Failing either → `over_policy_band`, with a task. For n ≤ 400, ⌊n/20⌋ ≤ min(⌊n/10⌋, 20), so row 7 never binds beyond row 6. The cap (150) keeps a flying n at or below 150.
5. **Cap, E9.2, cumulative:** `count(DISTINCT recipient_ref)` over the notice's rows (the signed people plus earlier riders) + |riders| ≤ `send_policy.blast_radius_cap` (the typed read). Otherwise `over_cap`, with a task. **The whole batch is refused** — never a machine choice of who is told (F-5).
6. **Mint:**
   - channels = the distinct channels of the notice's existing rows (D-12);
   - the plan and consent come from the extracted `send._plan_for` / `send._consent_why`, with `harm_correction=False` and `withdrawn=∅`; the plan uses the wall clock, as `run_send` does;
   - `send._mint_rows(cur, …, people=riders, ride={member: (token_id, origin_refs, high_need)})` writes exactly `run_send`'s rows and seals, plus the three `ride_*` columns.
7. **Seal**, per rider: `notice.addition_dispatched{"notice_id", "policy_ref": token_id, "member_ref"}`, `_actor` = RA-1's `ACTOR` (D-13).
8. **Refusals** (step 2's `policy_refused`, and steps 3–5) call `open_task(cur, tenant_id, card_id, kind="addition_ride_parked")` and mint nothing. **RA-1's `impact.reassessed` payload is unchanged** (its `SEAL_KEYS`, `test_living_audience.py:95-96`).

**The report.** `observe_standing_notices` gains `"ride": {"ridden": persons, "refused": [{"notice_id", "code"}]}`, only when non-empty. `worker._sweep` adds `"ride"` to its inclusion keys. Counts and notice ids only.

**Two clocks.** RA-1's window uses the beat's domain `now`. The plan uses the wall clock. Expiry and cap are read against the database's `now()`, as the fence does.

### 1.5 The drive (`notify/send.py::_drive_queued`)
- The queued read adds `ride_reason_refs`.
- Riders' withdrawal is re-derived by the same `_signed_audience` over `[{"reason_refs": refs} for each rider]`. A rider whose only reasons are revoked declarations joins `withdrawn`, so the row is withheld `declaration_revoked`, as arc 5b does for signed members (:849-860).
- A superseded membership still resolves, as for the signed audience (:435-437).
- Nothing else in the drive changes.

### 1.6 The last inch (`notify/restore_reach.py::_high_need`)
- A second read takes `recipient_ref, bool_or(ride_high_need)` over the notice's rows with `ride_policy_token IS NOT NULL`.
- Riders join the classified set with their own sealed need.
- **Ghosts** = owed − signed-resolved − riders. The refusal keeps its meaning for every row this repo still did not write.

### 1.7 The cap across the hold (`notify/dispatch.py::verify_hold_epoch`, the cap leg :606-617)
- It compares `recipient_count + (riders on this notice)` with the cap.
- It is identical for every notice without riders.
- A cap lowered after a ride stops the held riders too: *"the operator's stop order stops held sends too"*.

### 1.8 Transactions, locks, idempotency
- **Order:** the whole ride is inside RA-1's record transaction, after RA-1's locks: card, then notice, then (when refused) task and card axis, then token and approval reads, then row INSERTs, then seals.
  - The INSERTs' only waits are the FK's KEY SHARE on the notice, which this transaction already holds `FOR NO KEY UPDATE`, and the unique key, which no other writer of an active notice's rows uses.
  - LK-2's claim and fence never touch a `notice_active` notice (`dispatch.py:353-361`).
  - `acquire_candidate` holds no row lock.
- **Idempotency:**
  - the digest under the lock gives at most one record per delta;
  - the "no row yet" filter plus 0070's key give at most one row per rider per channel;
  - the one-open-per-kind index gives at most one open ride park per card.

### 1.9 What happens on each failure

| When | What happens |
|---|---|
| The worker dies before or inside the record transaction | Nothing commits; the next beat redoes it |
| The worker dies after the commit | The rows are queued; the next beat with the SMS seam drives them. No crash window between record and enqueue (W8) |
| The database refuses (a lock timeout, a deadlock, a CHECK) | The whole transaction rolls back; the error is counted under the notice; the next beat retries |
| No seam | The rows wait `queued`, visible in the case room's counts, as held rows do |
| A freeze | The ride still mints (minting is not a send); the drive refuses until the thaw; nothing is dropped |
| The case token is revoked | `verify_hold_epoch` refuses the release (LK-2 `load_case_token`) |
| The policy is revoked between ride and drive | Not re-read at the drive (D-7; no production writer of `revoked_at`, `dispatch.py:482-484`) |
| The rider revokes between ride and drive | Withheld `declaration_revoked` (§1.5); not tasked (`_OBLIGATION_ENDED`, `restore_reach.py:301`) |
| The rider texts STOP | `_consent_why` at the drive |
| The rider's membership is superseded | Still driven, as for the signed audience |
| The notice expires or is resolved | `_end_notice` ends the queued rider rows (`lifecycle.py:306-315`) |
| Two workers | Serialized on the card lock; the second sees an equal digest |
| A human resolves an `addition_ride_parked` task at that moment | The organ yields after 250 ms (RA-1's cure) |
| The tenant has no timezone (Q-31) | `_plan_for` raises; the transaction rolls back; the error repeats visibly. Unreachable for a notice that already dispatched a holdable class |

---

## §2 What the machine may not do
- **Never mints authority itself.** The only addition-policy writer is `record_approval`, for the approval it just inserted, in that named human's transaction. Never at the ride, never for an existing approval, never for a confession. No tool and no backfill (ruling 163).
- **Never rides:**
  - an over-guard delta (RA-1 parks it);
  - past the token's sealed bands;
  - past the cumulative E9.2 cap ("sliced sending is mass sending");
  - without a live, digest-anchored policy;
  - on an inactive card or a non-fictional tenant (RA-1's enclosure);
  - after the notice ends.
- **Never re-sends.** No second row per person and channel; a person already holding any row on the notice is not ridden. This includes a signed member who withdrew and later re-appears through a membership — named.
- **Never chooses who is told under a cap.** The whole batch parks.
- **Never sends other words.** The signed bytes and the person's own link only (`_drive_queued`). No rider preface.
- **Never removes, ratifies, closes a task or moves the notice.**
- **Never rides a person a sealed decline left out.** C is the only source of riders, and AU-2c makes C drop declined margin people (AU-2 Errata E-4, C `…:146-148`). No decline exists before AU-2d.
- **Never puts a person in the beat return or in `impact.reassessed`.** The rider seal carries `member_ref` per canon's letter (F-8).
- **Stays a named human's act:** answering a ride park; any second approval past the cap.

---

## §3 What a person sees
- **The added person:**
  - the same SMS (and email where the notice has email rows) as every recipient: the signed body, then their own `/n/{token}` link (`send.py:1008`), whose page (`api/app.py:986`) is the notice's page;
  - no words saying they were added;
  - a routine notice at night holds them until morning, as it holds everyone (F-3).
  - If unreached, a named human gets a last-inch task with their need (§1.6).
- **The operator:**
  - the case room's delivery rungs count the riders' rows (aggregate, `console/notice_read.py:312-320`); the audience count stays the signed count (`:399-409`);
  - the Ledger shows `notice.addition_dispatched` raw, keys only;
  - Holds shows `addition_ride_parked` raw.
  - U-S adds one raw count, "added since approval".
- **The on-call:** no page for a ride. Arm 1 pages an open `addition_ride_parked` task after hours. The high-need arm pages a high-need rider's last-inch task (existing).
- **The verifier:**
  - `notice.addition_dispatched` per rider, before that rider's `delivery.state_changed` seals.
  - **Stated limit:** tokens and the policy digest are not in the chain (LK-2's same limit); the digest is anchored in `approvals`.
- **The maintainer:** `last_inch.living_audience.ride` counts; the migration; the `ride_*` columns.

**Words, none seated — each renders raw/null until he seats it (SR-5, ruling 69):**
- (i) Holds kicker for `addition_ride_parked`: "DRAFT — not seated: people who joined could not be sent this notice"
- (ii) The act's well: "DRAFT — not seated: What you did for the people who joined, in your words"
- (iii) Case-room count: "DRAFT — not seated: {k} people who joined after you signed were sent this notice"
- (iv) Ledger headline `event:notice.addition_dispatched`: "DRAFT — not seated: Sent to a person who joined"
- (v) Sign-panel line (F-6): "DRAFT — not seated: If someone joins this audience while the notice stands, within the limits you approve, they will receive these same words."

The U-S changes carry "DRAFT, not locked" and go to a design door (ruling 147).

---

## §4 The paths

**U-B (the builder):**
- `db/migrations/01NN_a_ride_carries_its_authority.sql` (new);
- `packages/spine/notify/compose.py` (§1.2);
- `packages/spine/notify/token.py` (`load_addition_policy`);
- `packages/spine/notify/living_audience.py` (§1.4);
- `packages/spine/notify/send.py`: extract `_plan_for` and `_mint_rows` from `run_send` (:598-621, :686-727), behaviour-preserving, plus §1.5;
- `packages/spine/notify/restore_reach.py` (§1.6);
- `packages/spine/notify/dispatch.py` (§1.7, one statement);
- `packages/spine/worker.py` (`_sweep`'s inclusion keys; one docstring clause);
- `ARCHITECTURE_MAP.md` (regenerated).

**U-W (the witness maker):**
- the new witness classes (§5);
- amendments to the incumbent witnesses: `test_living_audience.py`'s W1 leg 3 assertion (:603-604) narrowed to the parked newcomers newb/newc; the dated correction lines on :2-3, :15-17 and :578-579;
- `test_epoch_hold.py:586-593`: read the product-minted policy token instead of the raw INSERT, which 0064 would refuse;
- LK-2's E-L2, if built: its `DELETE … approval_tokens` adds `AND kind='case'`, because its "1 row deleted" (LK plan :594) becomes 2.
- **Each amendment** keeps the assertion's meaning; all of them go in one register entry (rulings 64, 89).

**U-S (the surface):**
- `console/notice_read.py`: `added_since_approval`, a count;
- `web/src/console/CaseRoom.tsx` and its test;
- `Holds.tsx`: a raw kicker for the new kind, if RA-1's U-S has not already made non-clock kinds raw.

**Incumbent instruments:**

| Instrument | What AR-1 does to it |
|---|---|
| `test_migrations` | New file; anchors unmoved (§1.1) |
| `test_tenant_coherence`, `test_rls_probe` | No FK, no table |
| `test_access_matrix` | No route |
| `test_console_lexicon`, DESIGN.md §11 | No new literal; `addition_dispatched` stays null |
| `test_human_act_actor` | A machine actor; no human site |
| `test_statespec` | No state; the literal is already closed |
| `test_notice_templates` | Untouched |
| `test_living_loop` and the journeys (bound) | Not edited. No bound file references tokens (door 4771 §5); outcomes are confirmed by the runs |
| `test_archmap` | Regenerate the map |
| `test_suite_integrity` | Each DB class owns `start_db` |
| `db/apply_harness.py` | Applies 01NN; no probe added |
| `test_capability_ledger` | The hand moves the rows |
| `test_workorder` shield census | No new `is_name_shaped` caller |

No sealed path and no canon file is on any list.

---

## §5 The witnesses, red first

**Placement.** New classes in `packages/spine/tests/test_living_audience.py` (D-10): no module changes shard.
- The measured alternative, `test_ride_addition.py`: shard 4, with 43 of 154 modules moving. That is r17 + RA-1's module.
- `test_addition_ride` would move 147.
- Re-run `partition()` at the base.
- **Seconds** (estimated, NOT measured): two DB classes at about 18–20 s each, plus about 30 beats and one verifier run, about 60–90 s in shard 3.

**Shared rules for every witness:**
- module top-level imports existing names only; new symbols are imported inside tests;
- every newcomer is fictional (letter-only refs, `+155501xx`);
- no skip, no clock override, no trigger disablement, no `session_replication_role`;
- `mock.patch.object` on a module name is a setting;
- the verifier subprocess uses `timeout=600` (via `_skeptic`).

### E-AR1 · `AdditionRideJourney` (one `start_db`) — the person's journey
**Failure mode.** A person who comes to depend on the affected place while the notice stands is told nothing; or is told different words; or is told twice; or a parked change rides.

**Construction:**
- RA-1 W1's campus: `prepare_living_campus` (`test_living_loop.py:404`) + 15 HALL residents + one declaration-only member = 20 approved.
- `_report`, `_notice_of`, `_sign_in`, `_authority`, `_skeptic`, `_understanding` from `LivingLoop` (:702, :639, :696, :2491, :2597, :513).
- A `BodyWire(FakeWire)` that records `(endpoint, body)` (FakeWire: :139-153).
- The approve goes through the route as it stands at the base: after LK-1, the review GET and its commitment.

**Legs:**
- **0.** Report, beat, approve, beat with the wire → `notice_active`. Keep a signed member's body minus its link line.
- **1.** Newcomer A, a declaration on HALL plus an sms contact. One beat with no wire, then one beat with `BodyWire`.
  - **First assertion: A's endpoint ∈ sent.**
  - A's body minus its link line == the approval's `artifact.rendered_body` == the signed member's.
  - `GET /n/{A's token}` → 200.
  - A's sms row is in `send._ACCEPT_STATE["sms"]`, read, not hard-coded, because SMS-1 moves it.
  - Exactly one `notice.addition_dispatched` for A (events + unfolded staging, the `_seals` pattern), whose `policy_ref` is the approval's live addition-policy token.
  - RA-1's seal: `within_guard`, added=1.
- **2.** Two more beats with the wire → A is not sent again; still one seal.
- **3.** OKAFOR is superseded → one beat → RA-1 `within_guard` (added 1, dropped 1); no new ride seal; A still has one row per channel; `errors == {}`.
- **4.** Newcomers B and C → beat with the wire → RA-1 `parked`; B and C are in no `sent` this beat or the next, and have no rows.
- **5.** The token: `approvals.addition_policy_digest == token.digest == commit_policy(token.policy)`, and the six terms equal the snapshot, `SEAT`, `_SEEDS` rows 6/7 and `approvals.rendering_hash`.
- **6.** No fixture ref appears in `json.dumps(out["last_inch"])` on any beat.
- **7.** `_skeptic` → GREEN. The exported events carry A's `notice.addition_dispatched` exactly once, before A's `delivery.state_changed`.

**First red, and why.** At the base, RA-1 records leg 1 and mints nothing, so `release_deferred` has nothing for A (`send.py:1161-1181`) and A's endpoint ∉ sent. This is behavioural.

**σ:**
1. `_observe` stops calling the ride → leg 1.
2. `record_approval` stops minting → leg 1.
3. The "no row yet" filter is dropped → leg 3 (IntegrityError rolls the record back).
4. The ride ignores the classification → leg 4.
5. The seal is dropped → leg 1.

### Isolated witnesses — class `AdditionRideEdges`, one `start_db`, each method on its own place of 20 residents
For every isolated witness, the first red at the base is a KeyError on `["ride"]` or a missing row/seal. **These are reporting reds, declared, not behavioural.**

| # | Failure mode | Construction | Asserts | σ |
|---|---|---|---|---|
| W2 | An approval with no policy (made before AR-1) rides | `DELETE` the addition-policy token (the table has no guard; LK E-L2's precedent) | Not sent; `ride.refused` ∋ `no_policy`; no task | Ride without the load |
| W3 | A tampered policy rides | (a) policy edited, digest kept; (b) policy and digest re-keyed consistently | Both: `policy_refused`, task open, not sent | Drop the `approvals` anchor comparison (b rides) |
| W4 | Past the cap | (a) cap set to the signed count (`test_epoch_hold.py:125` precedent, restored by cleanup) before the newcomer; (b) the rider minted, then the cap lowered, then a wired beat | (a) `over_cap` and a task; (b) `release_refused`, not sent | (a) drop the ride's cap check; (b) the cap leg counts signed only |
| W5 | A rider's own revocation between ride and drive | A declared newcomer; beat; `revoked_at` fixture; wired beat | Row `endpoint_suppressed/declaration_revoked`; not sent; no last-inch task | Drop §1.5 |
| W6 | A rider's failure blinds the last inch for the whole notice | A signed member refused at activation; then a rider refused (`FakeWire(refuse=…)`) | `last_inch.refused == 0`; a restore-reach task for the rider with `high_need == ride_high_need`; the member's task stands | Drop §1.6's rider read |
| W7 | A routine rider is texted in quiet hours | A routine notice; quiet window over now (`test_living_loop.py:1448-1466`) | Rider row queued with a future `deferred_until`; not sent | Mint with no plan deferral |
| W8 | A crash between record and enqueue loses the ride | `mock.patch.object(living_audience, "_mint_rows", side_effect=[RuntimeError, real])` | Beat 1: an error, no RA-1 seal, no rows; beat 2 records and mints; a wired beat sends | Ride in its own transaction after the record |
| W10 | A band retuned after approval widens the ride | Patch `living_audience._P/_Q/_ABSOLUTE` looser; 2 newcomers on n=20 | `over_policy_band`; not sent | Ride ignores the token's bands |

No new two-worker witness is needed: the ride lives inside the transaction RA-1's W4 serializes, and 0070's key is the second belt. A confession's no-mint is unwitnessed, because a σ changes no person's outcome (RA-1 never observes confessions).

---

## §6 Decisions for the orchestrator (first recommendation first)

| # | Decision | First recommendation | Second |
|---|---|---|---|
| D-1 | Where the ride runs | Inside RA-1's record transaction | A separate step (a crash window needing its own memory) |
| D-2 | The road | Queued rows driven by `release_deferred` | A new outbox type through a widened fence (0097, `current_epoch`) |
| D-3 | The mint law | Extract `_plan_for`/`_mint_rows` from `run_send` | A second copy |
| D-4 | Rider facts | Three columns on `delivery_projections` | A new INSERT-only table (anchors move; ruling 64 + bypass door). Rejected: chain-read, which puts need + person in the export |
| D-5 | Digest anchor | `approvals.addition_policy_digest` | A `notice.approved` key (a `test_console_ledger.py:226` pin move) |
| D-6 | Anchor check | In `load_addition_policy`; `load_token` untouched | In `load_token`, which breaks `test_notify_token`'s raw-approval fixtures |
| D-7 | Drive-time policy revocation | Not built (no writer; LK-3, PROGRAM :453-458) | Built now with a new `why` word |
| D-8 | Cap across the hold | Count riders in `verify_hold_epoch` | Check at the ride only |
| D-9 | Refusal task | New kind `addition_ride_parked` | Reuse `living_audience_parked` |
| D-10 | Witness placement | In `test_living_audience.py` | `test_ride_addition.py` |
| D-11 | `delivery_ride_is_whole` | Keep, as an unwitnessed belt (no product path writes a partial) | Drop |
| D-12 | Rider channels | The notice's row channels | The `notice.dispatched` seal's dict |
| D-13 | Seal actor | RA-1's `notify.living_audience` | `notify.addition_ride` |
| D-14 | Doors | Ordinary + bypass (PR-28: *"Shared delivery changes require separate ordinary and bypass reviews"*, C PRESUMED_RULINGS.md:574) | Ordinary only |

---

## §7 Forks for the founder (SR-13's shape; none resolved here)

Each fork lists every option, the first listed is the recommendation unless said otherwise, the ambitious road is named, and each cost is in person terms.

**F-1 · The policy's lifetime.**
- **(1) As long as its notice stands** (the term `"with_the_notice"`; it ends with the notice's expiry or resolution and with either token's revocation). Recommended. Cost: a person joining on day 6 of a 7-day notice is told.
- (2) A fixed provisional horizon from approval (e.g. 72 h, a PS entry, ruling 72). Cost: people joining after it are parked and not told by this notice.
- **(3) The ambitious road:** the approver sets it at signing (a new review field, under LK-1). Cost: a heavier sign panel.
- Built meanwhile: (1).

**F-2 · What "current" means.**
- An active notice cannot be re-approved (`compose.py:748-759`). A pre-flight re-approval (Q-19, IF-2) mints a fresh policy, and the ride reads the notice's approval under the lock.
- Open: the unbuilt correction revision (G-21).
  - **(1)** Riders are recipients, and the correction re-notifies them as canon says (:592-594); a later joiner rides the active revision's own policy. Recommended.
  - **(2) The ambitious road:** a rider joining long after approval (provisional age) re-touches the approver first. Cost: those people wait for a human.
  - (3) A rider preface. Refused by D-086 (2) unless he signs it.

**F-3 · A high-need rider at any hour.**
- (1) The notice's class decides, as for everyone (B-P3b; elevated, urgent and safety notices are never held). Recommended. Cost: a declared person learns of a routine outage at 07:00.
- **(2) The ambitious road:** declared high-need people are never held, riders and signed alike (a canon cell). Cost: night texts for routine matters.
- (3) High-need riders only.

**F-4 · The ledger row's words (ruling 175).**
- (1) Admit RA-1's draft as RED now (C `…/PLAN-ERRATA-1.md:562`) and move it on AR-1's landing to: "Canon's addition ride: a within-guard addition to a standing notice receives the signed notice under the AdditionPolicyToken minted at approval and anchored in the approval; each ride seals `notice.addition_dispatched`". Recommended.
- (2) Admit it once, in the built words, at AR-1's landing.

**F-5 · Past the cap** (E9.2's second approval is unbuilt).
- (1) The batch parks, counts only (built). Cost: the people are owed, and the human does not see who (RA-1 F-1, the hand's).
- **(2) The ambitious road:** per-person last-inch tasks with a true reason, so a named human reaches them (ruling 131/183's shape). Recommended first.
- (3) Build E9.2's second approval.
- Built meanwhile: (1).

**F-6 · What the approver is shown.** Canon says the human "signs".
- (1) One DRAFT line on the panel (null until seated); the policy is minted from ratified terms. Recommended.
- **(2) The ambitious road:** the policy's terms enter LK-1's reviewed view and commitment.
- (3) A second gesture.

**F-7 · SEC-7's identity-diff threshold** (canon :642-645; no value ratified).
- (1) Named unbuilt; the enclosure holds it (fictional campuses only). It joins the T2→T3 gate. Recommended.
- (2) A provisional value now (a PS entry).
- **(3) The ambitious road:** full SEC-7 now (a source allowlist and a ratified threshold).

**F-8 · The per-person seal carries `member_ref`** (canon's letter; precedents: `delivery.endpoint_suppressed`, `restore_reach.opened`).
- (1) Keep canon's letter. Built.
- (2) A delivery-row reference instead, which keeps the person↔place pair out of the export (§5.5's anti-locating guard). Recommended first.

**Canon cell, for his ratification:** an AS BUILT note under §5.6's tagged union, saying the token is minted in `record_approval`'s transaction, anchored in `approvals.addition_policy_digest`, validated at each ride, and sealed `notice.addition_dispatched{notice_id, policy_ref, member_ref}`.

**Provisional numbers:** none under the defaults. F-1(2), F-2(2) and F-7(2) would each add one.

**Holds of ruling 124:** none needed.

---

## §8 The cut

**Order:** plan door → U-W → U-B → U-S → records.
- AR-1 builds after RA-1 and LK-2 (LK-1 → LK-2 per PR-180 (2)'s queue), in the migration queue, taking `01NN`.
- It shares with:
  - AU-2c, which changes C and therefore the riders;
  - LA-1, whose composed language must cover riders later;
  - MB-1, the `/n/` page;
  - SMS-1, the accept rung, which riders inherit.

**File owners:**
- `dispatch.py`: LK-2 → AR-1 / AU-2b, in the orchestrator's order.
- `compose.py`: LK-1b → LK-2 → AR-1.
- `send.py`: after SMS-1 and IF-2.
- `restore_reach.py`: before HR-1.
- `living_audience.py`: RA-1 → AR-1 → AU-2c.

**U-W done:**
- `SPINE_TEST_WORKER=<id> python3 -m unittest packages.spine.tests.test_living_audience -v` at the base shows:
  - E-AR1 FAIL at "A's endpoint ∈ sent";
  - W2–W10 with their declared reds;
  - RA-1's W1 green with leg 3 narrowed;
- `test_epoch_hold` OK;
- a witness door, and the register entry.

**U-B done:**
- that module all OK;
- σ1–5 and each W's σ applied one at a time, each reddening its witness;
- OK on: `test_epoch_hold`, `test_restore_reach`, `test_send_worker`, `test_send_deferral`, `test_revoked_during_hold`, `test_notify_token`, `test_notify_dispatch`, `test_confession`, `test_cascade_wire`, `test_consent_carveout`, `test_console_ledger`, `test_migrations`, `test_tenant_coherence`, `test_rls_probe`, `test_living_loop` and journeys 1–5;
- `python3 tools/archmap.py --check` exits 0;
- the full oracle GREEN (the orchestrator's run);
- an ordinary door and a bypass door.

**U-S done:** `npm --prefix web test` green, a design door and an ordinary door.

**Records (the hand):** F-4's row; the E\* admission (ruling 159); F-1…F-8 and the words to his digest.

---

## §9 What I could not establish
1. RA-1 as built is unreviewed (`07cc5e5f4`; no builder report or door found). Its line numbers may move.
2. Every seconds figure, and shard 3's current total.
3. Whether `test_confession`'s beat, whose shared place RA-1 parks (Errata §8), or any other module produces a within-guard delta that would now ride. Only the full oracle establishes this.
4. LK-1's, LK-2's and IF-2's final bytes (unbuilt). The approve route's shape at AR-1's base, and whether LK-1 repairs RA-1's W1 approve posts.
5. The `_mint_rows` extraction's behaviour preservation; measured by the runs only.
6. That `acquire_candidate`'s `origin_ref`s resolve through `_signed_audience` for every reason kind. Read, not run.
7. Whether the AU-2c decline exclusion lands before AR-1.

## Closure
- My worktree `<S>/4812/wt` is removed: `git worktree list | grep -c '/4812/'` printed 0.
- No container: `docker ps -a --filter name=spine-intake-test-pg-4812` printed 0 lines.
- I wrote only under `<S>/4812/`: `partition_probe.py`, and `test_living_audience_4804.py` (a copy of the RA-1 witness file read from W2's store).
- Nothing was edited, committed or pushed. No network, no `gh`.
- The harness refused nothing. The run was interrupted once by the session limit.
