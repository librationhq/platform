*Saved by the orchestrator from door 4822's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# DOOR 4822 — PLAN door on AR-1, canon's addition ride (investigator 4812's plan)

## Basis

**Who I am.** I am door 4822, a plan door, running as Claude Opus 5.5. My definition pins extra-high effort; the founder asked for high, and I ran as defined. I made none of what I judged: not the plan, not RA-1's witnesses or build, not LK-1 or LK-2. I wrote no product byte, committed nothing, pushed nothing and used no network or `gh`.

**What I judged.** C (`~/Work/.libration-platform-worktrees/claude-continuation-20260923`, HEAD `41d84ca7`), file `exchange/session-prepared-2026-09-25/investigations/ar1-addition-ride-PLAN-INV-4812/PLAN.md`:
- untracked in C;
- `wc -l` gives 585 lines (the brief says 583);
- sha256 `37b25dd4aee2a08b6bd12855e6fce3ff032aba2a3d9477b4d2aa796dc4d1ae5a`.

**Tips, resolved in W2's object store.**
- r17 `claude/r17-integration` = `d3c31be4c45adb9e415cb00cef0437f7988480dd`; `origin/main` = `e1273607`.
- RA-1 witness `claude/ra1-living-audience-witness-4796` = `c4d533404`.
- RA-1 build `claude/ra1-living-audience-build-4804`: I read `07cc5e5f4` (its tip at 07:40 IST, and the tip the plan read). It **moved during my run**, to `767a9d41` (07:48 IST, "chore: ARCHITECTURE_MAP.md regenerated"). `git diff --quiet 07cc5e5f 767a9d41 -- . ':!ARCHITECTURE_MAP.md'` → exit 0, so the product bytes are unchanged.
- The witness file is untouched by the builder: `git diff --quiet c4d53340 07cc5e5f -- packages/spine/tests/test_living_audience.py` → exit 0.
- RA-1 as built has no door. I did not read builder 4804's report.

**Read whole.**
- the unit brief, the standing door brief and investigator 4812's brief;
- the plan;
- THE_HANDOFF §8 and its index (8.8);
- TESTING_DOCTRINE;
- `notify/living_audience.py` and `notify/token.py` at `07cc5e5f`;
- RA-1's diff `d3c31be4..07cc5e5f` outside the witness file.

**Read in part.**
- `send.py:1-1250`; `dispatch.py:330-640`; `restore_reach.py:280-680`;
- `compose.py:139-360` and `:573-897`;
- `test_living_audience.py:1-30`, `:85-720`;
- `ARCHITECTURE.md:430-505` and `:580-705`;
- C's `RULINGS_2026-09-30.md:310-435`;
- RA-1 Errata 1 `:558-563`, AU-2 Errata 1 `:138-150` and its decline lines, LK plan `:310-318` and `:594`, C `PRESUMED_RULINGS.md:564-575`;
- `CHECKER_CHANGES.md` header and entries 1–4; STANDING_AUTHORITY headings only;
- THE_HANDOFF §2, §3 and §4.7 were not read whole.

**What I ran.** All on my own worktree `<S>/4822/wt` (detached at `07cc5e5f`) and my own container `spine-intake-test-pg-4822`, one at a time:
1. `evals/statespec_shards.py::discover/partition`, imported read-only (never `main()`).
2. Two `unittest.mock` semantics checks.
3. Three prototype runs of the plan's §1.1–1.4 and §1.6, in-process only. The prototype is a scratch module that patches `compose.record_approval`, `living_audience._observe` and `restore_reach._high_need` in memory and applies §1.1's SQL to my database; no file in the worktree was edited.
4. A census of RA-1's recorded observations across seven modules at RA-1's tip.

**Clock** (`date`, IST): began Thu Oct 1 07:40:02 IST 2026; ended 08:08:30 IST.

## Findings, by charge

### 0 · The plan's five corrections of its brief — all five are true
1. LK-2 mints the **case** token in `record_approval` (C LK plan `:312-318`). So AR-1 is the first production caller of `issue_token(kind="addition_policy")` and of `commit_policy` (`token.py:223`).
2. Ruling 175's row does not exist yet:
   - r17's `exchange/CAPABILITY_LEDGER.md` has G-A14-a…f (`:194-196`, `:332-336`) and no ride row;
   - C has no `exchange/CAPABILITY_LEDGER.md`;
   - the only text is RA-1 Errata 1's draft (`:560-562`).
3. A rider cannot join the outbox:
   - `current_epoch` refuses any state but `approved` (`dispatch.py:353-361`);
   - 0097's `outbox_one_dispatch_per_notice` (`0097:105`; `worker.py:741-751`) allows one dispatch item per notice;
   - `release_deferred` drives `dispatching|notice_active` NULL-clock rows (`send.py:1161-1181`). My runs confirm it: a rider's queued row was sent by the next wired beat's dispatch organ.
4. B-6 is the **graph** release (`ARCHITECTURE.md:491-498`).
5. The token is §5.6 (heading `:515`; text `:645-660`); the ride's sentence is §5.5 (`:437-441`).

### 1 · Canon's ride against the design
- **The trigger is right.** A within-guard addition is RA-1's `within_guard` with `added` non-empty. That matches §5.5 `:477-480`: "inherits the standing approval only within these guards".
  - Stated cost: an over-guard **drop** parks the whole delta, so a single newcomer beside two departures is not told. That is RA-1's W1 leg 6 shape, the conservative reading of "either direction".
- **"The current notice" is honoured.** Driven: the newcomer was sent once. "body minus link == signed member's minus link: True == artifact rendered_body: True own link differs: True". There is no rider preface.
- **The mint (§1.2), driven.** `record_approval`, prototyped, minted exactly one live `addition_policy` token in the approval's transaction:
  - "anchor == token.digest == commit(raw): True";
  - the six terms are present: keys `approver_ref, criteria_version, expiry, revocation, template, tolerance_bands`; bands `{'row6': [1, 20, 25], 'row7': [1, 10, 20]}`; approver equal; `rendering_hash == approvals: True`; criteria `criteria/v1`;
  - the anchor is immutable — "anchor UPDATE refused: RaiseException INSERT-only at rest" (`approvals_insert_only`).
- **The load (§1.3), driven.** The plan's literal step 3, `commit_policy(token.policy)`, **crashes**: "RAISES: TypeError Object of type mappingproxy is not JSON serializable". `load_token` deep-freezes the policy (`token.py:125`, `:128-138`). Computed over the row's jsonb policy, the load works. See A1.
- **Tampering and σ W3(b), driven.**
  - Tamper (a), policy edited and digest kept → `policy_refused`.
  - Tamper (b), policy and digest re-keyed consistently → `policy_refused` while the anchor comparison stands.
  - Under σ (anchor comparison reverted) the load passes: "LOADED, row6 = [1, 1, 1000]". End to end on its own place, the ride rode `[('proto-a2-newa','sms','queued',True,False)]` and "wired beat sent newcomer: True".
  - With the anchor in place, the forged policy gave `policy_refused`, no rows and one open `addition_ride_parked`.
  - The `approvals` anchor is the only thing that refuses (b), so W3(b)'s σ bites.

### 2 · The ride's limits
- **Over-guard parks** (RA-1). Correct by reading.
- **The sealed bands are not cumulative — B1.** Driven: 21 riders were sent on a 20-person approval, each one passing the plan's row-6 and row-7 checks.
- **Row 7 as inclusive OR.**
  - The repo reads it so in two places: `reassess.py:296` (`delta <= max(int(previous_count * 0.10), 20)`) and `audience_delta.py` b5 (`or_within`, comparator `b5-cumulative-inclusive-v1`).
  - Canon's "+10% or +20 members" (`ARCHITECTURE.md:694-695`; `GROUNDWORK.md:784`) supports that reading but does not settle it.
  - Within the 150 cap no outcome depends on it today. Row-6-within implies row-7-within under OR; under AND, row 7 could bind only when n ≥ 420.
- **The cumulative E9.2 cap holds, driven.**
  - 146 + 5 → `over_cap`: riders 5, rows 0, one park, the whole batch refused.
  - The slice: 146 + 4 rode (4 rows); one more → `over_cap`, riders 1, with "distinct rows 150" and "signed recipient_count 146".
  - The ride's cap (`count(DISTINCT recipient_ref)` + riders) and §1.7's hold cap (`recipient_count` + riders) coincide. `run_send` mints rows for every signed person under the count belt (`send.py:587-592`, `:693`), and `recipient_count` counts people (`0057`).
- **Re-send, driven.**
  - Two more wired beats re-sent 0.
  - A signed member superseded → RA-1 `within_guard {'added': 1, 'dropped': 1}`, no new ride seal, one rider row.
  - σ3 (the "no row yet" filter dropped): `errors: [{'error': 'UniqueViolation'}]`; RA-1 records "before/after 2 2", so the record is rolled back; "rider re-sent 0". With the filter restored the next beat records (3).
- **Sealed decline.** True for declined **people** (AU-2 Errata `:148`). A margin-only newcomer on a declined notice is open — see A8.
- **After the notice ends; non-fictional tenant.** True by reading: the ride sits inside `_observe`, after the enclosure (`:100-106`) and the locked state check (`:206-209`); `_end_notice` ends queued rider rows (`lifecycle.py:306-315`).

### 3 · The last inch and the hold
- **W6 is real, driven.** Setup: a signed member refused at activation (task `channel_failed`), then a rider refused at its drive.
  - Without §1.6: `last_inch {'opened': 0, 'standing': 73, 'refused': 21}`, the rider has no task, and the log reads "restore-reach sweep REFUSED notice … (1 person(s) the sealed traces cannot classify)". All 21 candidates on that notice are blinded, the signed ones included.
  - With §1.6 prototyped: `{'opened': 1, … 'refused': 0}` and the rider's task opens. (The `standing` counts are campus-wide.)
- **W5's failure mode is real, driven.** A declared newcomer rode `('proto-e-decl','sms','queued',True,True)`. After their own revocation, without §1.5, "sent: True". The drive derives withdrawal from the signed traces only (`send.py:937-954`).
- **W4(b), read only.** §1.7 counts riders, and its σ is meaningful. Its stated consequence is incomplete — see A7.

### 4 · The transaction and its failures
- **Rollback, driven.** The ride inside RA-1's record transaction rolls RA-1's record back on any failure (σ3 above).
- **Locks, read.**
  - The new statements take only row locks on new rows. The FK KEY SHAREs fall on the notice and card, which the transaction already holds `FOR NO KEY UPDATE` (`locking.py:31`, `:37`), and on `spine.tenants`.
  - `open_task`'s `ON CONFLICT` on `addition_ride_parked` meets a human's resolve in exactly the shape RA-1's W5 drove for `living_audience_parked`, under the same 250 ms `lock_timeout`.
  - `current_epoch` never takes a `notice_active` notice (`dispatch.py:353-361`).
  - Nothing new is locked beyond what RA-1's W4/W5 races cover.
  - I did not drive concurrency.
- **W8's construction is wrong (A2).** `side_effect=[RuntimeError, real]` returns the function object on the second call. Driven: "call 2 returned: <function real …>".

### 5 · The seal and the export
- **The seal folds.** `notice.addition_dispatched` is closed:
  - `0002:64` registers `('notice.addition_dispatched','notice','v0',NULL)`;
  - `statespec/model.py:725` lists it;
  - `lexicon.ts:224` maps it to `null`;
  - at r17 nothing stages it.
  - The prototype's seals folded into `spine.events`. The Ledger shows payload keys only (`console/ledger.py:57`, `:251`). No instrument moves: `test_console_lexicon` pins null keys, and `test_human_act_actor` is satisfied by a machine actor.
- **One stale prose count.** DESIGN.md A35's "50 have no producer anywhere" goes stale (A11).
- **F-8.** Recommending (2) first is lawful and grounded in §5.5's anti-locating guard, and building (1), canon's letter, is right. But (2)'s benefit is overstated (A5).
- **Limits.** Tokens and the policy digest are not in the chain, so `policy_ref` is unverifiable by a stranger; this is stated. A refused ride is absent from the chain (A4).

### 6 · The migration and the anchors
- **No anchor moves.** `ADD COLUMN` and `ADD CONSTRAINT … CHECK (x IS NULL OR …)` match neither `_WEAKENING` (`test_migrations.py:1321-1335`) nor `_COLUMN_VOCABULARY` (`:1397-1399`, which requires `CHECK (lhs IN (…))`), nor `_DERIVED_VOCABULARY` (`:1405`).
- **The new columns are history, driven.** "ride column UPDATE refused: RaiseException delivery …: who was messaged, …". The guard is `to_jsonb(NEW) - mutable`, so it covers new columns generically (`0089:81-97`; the array is `:84-87`).
- **Nothing else meets them.**
  - no grant exists on either table;
  - `test_console`'s reader census is relation-scoped;
  - `test_rls_probe` fills NOT NULL columns only;
  - `apply_harness.py:1061-1135` names no new column, and all-NULL satisfies the CHECK.

### 7 · What a person sees
See the section below. Every §3 claim checked holds. Two are under-stated: what the approver is shown (A9) and the chain-silent park (A4).

### 8 · Witnesses, partition, forks, buildability
- **Partition, measured at `07cc5e5f`.**
  - "modules 154 test_living_audience shard [3]";
  - `test_ride_addition` "shard [4] moved 43 of 154";
  - `test_addition_ride` "shard [2] moved 147 of 154".
  - D-10 is right: no module changes shard.
- **Seconds.** The plan's 60–90 s is plausible. My prototype runs took 73.1 s (6 scenarios, about 70 beats, including container start), 31.1 s and 24.5 s. Shard 3's total is unmeasured.
- **E-AR1.**
  - The first red ("A's endpoint ∈ sent") is behavioural and correct.
  - Leg 5 meets A1's TypeError, and its tuple-versus-list compare needs the same cure.
- **W2–W10.** The declared reporting reds are honest as declared: at the base nothing rides, so "not sent" is already green (A13).
- **Amendments.**
  - RA-1's W1 leg 3: correct. Leg 2's newcomer now rides, and leg 3's wired beat sends it first, because the dispatch organ runs before last_inch (`worker.py:1783-1788`).
  - `test_epoch_hold.py:586-593`: correct. `_held_notice_at` uses `record_approval`, so a raw second live policy token violates `approval_tokens_one_live_per_kind` (`0064:26-28`).
  - LK's E-L2 `AND kind='case'`: correct (LK plan `:594`).
- **Census of incumbent outcomes.** I ran RA-1's tip, instrumented, over journeys 1–5, `test_living_loop` and `test_confession`: "Ran 78 tests in 258.708s OK".
  - Recorded observations: 9, all `parked`, all in `test_confession`'s `test_a_STRANDED_first_attempt_does_not_block_the_real_confession`.
  - **No `within_guard` record anywhere**, so the ride would change none of the bound journeys' outcomes. That settles the plan's §9.3 for those seven modules.
- **The forks.** F-1…F-8 are correctly his, and none is resolved by the plan.
  - The recommendations for the ambitious road in F-5 and F-8 are sound.
  - The recommendations against it in F-1, F-2, F-3 and F-7 are reasoned.
  - F-6's recommendation against the ambitious road is the weakest, given canon's "signs an explicit AdditionPolicyToken".
  - Costs and second recommendations are missing in several forks (A9).
- **Buildable asking nothing?** Not as written: B1 needs an errata. With B1 cured and A1–A3 applied, yes — subject to the LK-1/LK-2 route shape the plan already names.
- **The hand's decisions D-1…D-14** stand as recommended, except D-6 (needs A1), D-8 (A7) and D-9 (A4).

## What a person sees
- **The added person.**
  - Driven: the same signed body every recipient gets, plus their own `/n/{token}` link, sent once and never again.
  - They are held at night like everyone, by the notice's class (read).
  - If unreached, a named human gets a last-inch task with their own need. This was driven, and only with §1.6.
  - If their own declaration is revoked before the drive, they must be withheld. Without §1.5 they were sent (driven).
  - A signed member who withdrew and later re-enters is never told, and no task opens (A10).
- **The approver.**
  - Under the plan's default they are shown nothing of the authority their click mints: the sign-panel line renders null until it is seated (F-6).
  - The token carries their identity and the ratified D-048 bands.
- **The operator.**
  - The case room's fate counts include rider rows (`notice_read.py:312-320`), while the audience count stays the signed count (`:399-409`), so the numbers differ unexplained until U-S's draft count.
  - A refused ride shows as a raw `addition_ride_parked` task, with nothing on the chain to say why (A4).
  - Answering that task sends no one.
- **The on-call.** No page for a ride; arm 1 pages an open park task (`paging.py:211-225`).
- **The verifier.**
  - One `notice.addition_dispatched{notice_id, policy_ref, member_ref}` per rider, staged before that rider's `delivery.state_changed`.
  - `policy_ref` cannot be checked (tokens are not in the chain).
  - A suppressed rider appears first as `delivery.endpoint_suppressed{member_ref}` (A5).

## BLOCKING

**B1. The ride's band check is not cumulative, so the machine sends past B-5's tolerance band in slices — and the plan's own §2 sentence "Never rides … past the token's sealed bands" is false of its §1.4.** §1.4 step 4 measures `a = |added|`, which it labels "(cumulative since approval)". But `added` is RA-1's current C − B (`living_audience.py:186-187`): a rider who has left C (membership superseded, declaration revoked, window) drops out of `added`, so each new arrival is measured alone. Canon B-5 (`ARCHITECTURE.md:691-699`) checks "*cumulative* audience … against the approved count + a tolerance band … no send to a materially larger population than a human actually blessed". The repo's own evaluator defines cumulative as history ∪ added (`audience_delta.py`, b5: `cumulative = supplied["H"] | added`). Driven on my container against the prototype: on a 20-person approval, 21 cycles of "a newcomer joins → beat → that newcomer's membership superseded → wired beat". Every cycle was RA-1 `within_guard`, every ride passed rows 6 and 7, and the result was "riders sent on a 20-person approval = 21". Under the most permissive (inclusive-OR) reading the band permits 20 + max(2, 20) = 40 cumulatively, so the 21st send is past it, with no park and no human told. The E9.2 cap leg is cumulative and held (driven); only the band is sliced. **Cure:** an errata to §1.4 step 4. Measure row 7 over the cumulative set: `|added ∪ {recipient_ref with ride_policy_token IS NOT NULL on this notice}|`, i.e. everyone ever authorised under the policy, departed or not. Keep row 6 as RA-1's per-delta measure (canon's "any single delta"). Make §2's sentence true. Add a churn witness, red first: the newcomer past the band is `over_policy_band` and not sent; the σ "measure the band over `|added|`" reddens it. The witness can stay short by tightening `_SEEDS["D048-row7"]` at approval time, since the policy is minted from it — e.g. `(1, 10, 1)` with n = 20 refuses the third cycle.

## Advisory

- **A1. `commit_policy(token.policy)` raises, in §1.3 step 3 and in E-AR1 leg 5.** Driven: "TypeError Object of type mappingproxy is not JSON serializable". `load_token` deep-freezes the policy into MappingProxyType mappings and tuples.
  - Cure: compute the commitment over the row's jsonb `policy` as read, before `load_token`, and compare the terms on that dict.
  - Leg 5's comparison of the six terms with `_SEEDS` also fails on the frozen policy: `(1, 20, 25) != [1, 20, 25]`.
- **A2. W8's mock is constructed wrong, and its patch target is unpinned.** `side_effect=[RuntimeError, real]` returns `real` uncalled on the second call (driven), so beat 2 would mint nothing.
  - Cure (driven): `mock.patch.object(living_audience, "_mint_rows", side_effect=[RuntimeError, mock.DEFAULT], wraps=real)` → "call 2 returned: REAL CALLED".
  - §1.4 step 6 spells `send._mint_rows`, but W8 patches `living_audience._mint_rows`. The plan must pin `from packages.spine.notify.send import _mint_rows` in `living_audience.py`.
  - W7's inherited quiet window `"00:00"–"23:59"` leaves 23:59 local unheld: a one-minute flake window.
- **A3. `no_policy` keys on a missing token rather than on a NULL anchor (§1.3 step 1; W2).** On a post-AR-1 approval, a deleted token (the table has no guard) refuses silently: no task, and the newcomer is never told.
  - Cure: `no_policy` only when `approvals.addition_policy_digest IS NULL` (genuinely pre-AR-1, ruling 163's principle).
  - An anchor present with no live token should be `policy_refused` plus a task.
  - W2 should build the NULL-anchor shape and add the deleted-token leg.
- **A4. A refused ride leaves no chain record.**
  - Every other caller of `open_task` carries the task id in a seal (`escalation.py:315-327`, `:345-364`; `ride_back`).
  - The plan's refusals open `addition_ride_parked`, and RA-1's `impact.reassessed` stays unchanged, so the export cannot show that owed people were not told.
  - Cure: carry `{code, task_id}` in a sealed payload — RA-1's seal gains a key, which means a SEAL_KEYS amendment and a register entry — or name the gap in §3's verifier line as a fork.
- **A5. Seal order for a suppressed rider, and F-8's stated benefit.**
  - Step 6 (the mint, which stages `delivery.endpoint_suppressed{member_ref}`) runs before step 7's `notice.addition_dispatched`. The chain then shows a non-signed person suppressed before the authority for adding them. Cure: seal step 7 first.
  - F-8 (2) "keeps the person↔place pair out of the export" only for reached riders: the mint's own seal names a suppressed rider either way.
- **A6. The policy term `revocation: "this_token_or_the_case_token"` is not checked at the ride.** The ride can seal `addition_dispatched` under a revoked case token; only the drive refuses.
  - Cure: the hold's own predicate (`dispatch.py:580-594`) at the ride.
  - Unreachable today: there is no writer of `revoked_at`.
- **A7. §1.7's consequence is wider than §1.7 says.** If the cap is lowered between n and n + riders, `verify_hold_epoch` refuses the whole notice, so the signed audience's held (quiet-hours) rows are also not sent because riders joined.
  - Name this in §1.9 and §3.
  - W4(b) should assert it or name it.
- **A8. A margin-only newcomer can ride on a declined notice once AU-2c lands.** AU-2c's C removes the declined snapshot's **people** only (AU-2 Errata `:148`, "that snapshot's declined people"). Under AR-1, a newcomer present only through step 2 on a notice whose approver declined the margin (ruling 179) would ride.
  - Name it as AU-2c's question, or refuse riders whose every reason is `under_doubt` when the signed snapshot records a decline.
  - Also say which SEC-7 checks the ride performs today: C's own computation only; the per-reason `stale` flag is not consulted.
- **A9. The forks fall short of SR-13's shape (ruling 188).**
  - Costs in person terms are missing for F-2(1), F-6 (all three options), F-7 (all three) and F-8 (both). Second recommendations are not named.
  - F-5 (2)'s cost omits a new reason word in `0091`'s `reason IN (…)` CHECK: an instrument move under `_COLUMN_VOCABULARY`, plus a lexicon word for him.
  - F-6 does not declare what is built meanwhile. Under the plan's default the approver is shown nothing of the authority (the DRAFT line renders null); say so in §3 and in F-6's cost.
  - F-4 (2) runs against ruling 175's own reading ("his word here is the word that admits that row's metadata", C `RULINGS_2026-09-30.md:388`). Cite it, and narrow F-4 to the words of the moved row.
- **A10. People the ride never tells, with no task.**
  - A withdrawn signed member who re-enters holds a `declaration_revoked` row: never ridden, no task. Stated in §2, but without its person cost or a surface.
  - The additions in a parked delta never ride after a human answers the park. State both costs plainly.
- **A11. DESIGN.md A35's prose count goes stale.** The census "50 have no producer anywhere" becomes false by one when `notice.addition_dispatched` gains a producer. No instrument pins it; add a dated correction line with U-S or the records act.
- **A12. Witness the extraction and name the bypass door's charge.**
  - Name which incumbent assertions witness the behaviour-preserving extraction of `_plan_for`/`_mint_rows`: `test_send_deferral`, `test_send_worker`, `test_consent_carveout`, `test_cascade_wire`.
  - Have the bypass door compare `run_send`'s minted rows and seals before and after on one fixture.
  - The bypass door's charge (D-14, PR-28 at C `PRESUMED_RULINGS.md:574`) should name the three witness amendments explicitly as checker changes (rulings 64, 89).
- **A13. The isolated "must not" witnesses are red at the base only by `KeyError ['ride']`.** This applies to W2, W3, W4(a) and W10; their σ carry the signal.
  - Optional: give each a positive control on a sibling notice (an untampered newcomer rides), so its red at the base is behavioural.
- **A14. Citation drift and the unreviewed base.**
  - The mutable list is `0089:84-87`, not `:84-88`.
  - `_SEEDS` is at `audience_delta.py:41-42` at the build tip (`:35-36` is r17's numbering).
  - §1.8's lock order lists the task before the token reads, while §1.4 loads the token first.
  - The build tip moved to `767a9d41` (map only). RA-1 is unreviewed: if its door moves `_observe`, the ride's anchor text moves with it.

## Could not verify
- The published verifier (`_skeptic`) GREEN over an export that carries `notice.addition_dispatched`. The prototype's seals folded into `spine.events`, but I ran no export or verifier.
- AR-1's real bytes, and the full oracle with them. I prototyped; no builder's code exists. The census covers seven modules only, so other modules could still produce within-guard additions.
- LK-1/LK-2/IF-2/SMS-1/AU-2 final bytes; the approve route at AR-1's base; whether LK-1 repairs RA-1's W1 approve posts.
- Shard 3's current total against the sealed 1,800 s cap (no CI read, no network).
- Driven only in part:
  - concurrency (two workers; a human resolving `addition_ride_parked` mid-ride) was not driven;
  - W4(b), W7 and W10 were read, not driven;
  - §1.5's cure was not prototyped (only its failure mode, driven).
- The census log's added/dropped sizes are wrong (my instrument recorded `_digest`'s second call). Its classifications are right.

## Closure
- **Container.** `spine-intake-test-pg-4822` was removed with its volumes by `db_util.stop_db` after each run; `docker ps -a --filter name=spine-intake-test-pg-4822` lists 0. The 4 dangling volumes on the machine date from 2026-09-12/15 and are not mine.
- **Worktree.** `<S>/4822/wt` removed: `git worktree remove` exit 0, `worktree list | grep -c /4822/` = 0. No process of mine runs.
- **My slips, disclosed.**
  1. One command chained `cd /tmp 2>/dev/null; python3 -c …` — a `cd` in a command chain, for a json/mappingproxy check. It wrote nothing.
  2. Subprocesses wrote ignored `__pycache__/` directories into my scratch worktree despite `-B`. Removed with it.
  3. My first prototype run errored at my own σ3 fixture (the mirror guard refused un-superseding a belief) and left the prototype's filter switch off for its later tests. The cap slice was re-driven with the filter on (run 2, "H"), and σ3 was re-driven with a fresh belief (run 3, "OK").
  4. My first seal count doubled folded seals (staging plus events), giving "seals = 42" for 21. Runs 2 and 3 count events plus unfolded staging only.
- **Scratch.** I wrote only under `<S>/4822/` (`partition_probe.py`, `proto/*`).
- **Harness.** The harness refused nothing.

REFUSED
