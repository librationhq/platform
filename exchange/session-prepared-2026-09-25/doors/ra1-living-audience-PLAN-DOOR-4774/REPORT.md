*Saved by the orchestrator from door 4774 (RA-1 plan)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# DOOR 4774: the PLAN door on RA-1 (investigator 4763's plan for the living-audience comparison and the over-magnitude park; ruling 164; ledger row G-A14-a)

## Basis

- **Who I am.** I am DOOR 4774, running as Claude Opus 5.5 (`claude-opus-5-5`). My definition pins extra-high effort and the founder asked for high. I ran as defined, at extra-high.
- **Clock** (read with `date`): I began at Wed Sep 30 23:38:26 IST 2026 and handed back at Thu Oct 1 00:22:52 IST 2026.
- **I made none of what I judge.** I wrote none of these:
  - the plan or its brief;
  - the prior-art designs;
  - any witness or any build of RA-1.
- **What I did write, as a measurement only:**
  - an uncommitted prototype of the plan's own §1.1–§1.4 in my own scratch worktree. It was never committed, and I reverted it before removing the worktree.
  - measurement drivers under `<S>/4774/probe/` and `<S>/4774/proto/`.
- **Tips.**
  - Build base: r17 `d3c31be4c45adb9e415cb00cef0437f7988480dd`, in my own detached worktree `<S>/4774/wt` made from `<W2>`.
  - `origin/main` `85434a0e40a8baea4ca094a29e73f407a55e47ff` holds records only since `aec4670b`: `git diff --stat aec4670b 85434a0e -- packages db tools evals web` printed nothing.
  - The plan was read from C (HEAD `88b85bddb`), where the file is untracked. `wc -l` says 513 lines; the unit brief says 511.
- **What I read whole:**
  - the standing door brief and my unit brief;
  - the plan and the planner's brief;
  - in C's `exchange/RULINGS_2026-09-30.md`: ruling 124, and BATCH 10–14 with the hand's readings (ruling 164 whole);
  - `exchange/THE_HANDOFF.md` §2, §4.7 and §8 (including the §8.8 index), and §3.1–§3.11. §3.12–§3.20 I read by heading only;
  - `exchange/TESTING_DOCTRINE.md`;
  - `exchange/STANDING_AUTHORITY.md` rules 19–38;
  - the `exchange/CHECKER_CHANGES.md` headings, plus entries 1–3 and the headings of entries 22–23;
  - `STANDING-PLAN-BRIEF-r17.md`;
  - the prior art: the isolation review 4651 (C1–C3 and its addendum), the signed-comparison review 4645, the living-audience design r2 (4651) and its re-review (4645), and the frontier report 4651.
- **Product bytes read whole:** `notify/reassess.py`, `notify/living_candidate.py`, `notify/draft.py`, `notify/locking.py`, `escalation.py`.
- **Product bytes read in the cited parts:**
  - `notify/dispatch.py`: the header's ⚠ list, `current_epoch`, `verify_hold_epoch`, and the fence at 930–1034;
  - `notify/send.py`: `_signed_audience`, and `run_send` to the dispatch move;
  - `criteria/people.py`: the header, `resolve_people`, `NO_MAGNITUDE_SEEDS`, `seal_assessment`;
  - `worker.py`: `_connect`, `_expire`, `_dispatch`, `beat`, `_sweep`;
  - `ride_back.py`: the enclosure, `_lock`, `answer`, `askable`;
  - `console/ledger.py` (header); `console_api.py` (the stale routes); `paging.py` arm 1; `Holds.tsx` TaskRow;
  - migrations 0003, 0007, 0051, 0106, 0115 and 0126;
  - `notify/audience_delta.py` (header and seeds).
- **What I ran.**
  - All database work ran in my one container, `spine-intake-test-pg-4774` (port 10275), one run at a time.
  - Every driver put my worktree first on `sys.path` and asserted each imported module's `__file__` lay under it.
  - Each database class removes the container with its volume through `db_util.stop_db` (`docker rm -f -v`).

## Findings, numbered as my charges

### 1. The plan's Basis item 1, driven at r17 (no prototype): TRUE

I ran a driver on the living-campus fixture (23:53:30–23:53:50 IST): a report, a beat with no wire, then approval through `POST /api/console/notices/{id}/approve`. Then:

- **Before the second look.** The first look used the seeds `[['space-loop-hall']]`. After approval: `state approved | signed == newest ordinary: True | ordinary snapshots: 1`.
- **The second look.** I added one fictional HALL resident and called `reassess_notice(...)`. It returned `{'classification': 'rides', 'previous_count': 4, 'recipient_count': 5}`. After it: `state approved | signed == newest ordinary: False | ordinary snapshots: 2 [5, 4]`.
- **Three wired beats.** Each printed `dispatched=0 refused=["outbox '…' failed the compare-and-proceed INSIDE the claim: the authorization moved at some point before the wire, …"] wire.sent=[] notice=approved errors={}`:
  - `armed` read 1, 0, 0;
  - the outbox read `('pending', 1)`, then `('pending', 2)`, then `('pending', 3)`.

So a lawful "rides" second look on an approved notice seals a fresh ordinary snapshot. The fence (`dispatch.py:1004-1018`) then refuses that approval's send on every beat. `impact_snapshots` is INSERT-only, so "newest" can only move forward. The only exit is a human's `withdraw_from_approved_notice` and a fresh notice.

The plan is right that giving `reassess_notice` a caller, as the ledger row words it, would make every within-band approved notice undeliverable. The rewording belongs with the founder (F-3).

### 2. B and C agree on what a person is: TRUE, measured

This driver ran at r17 without the prototype (23:53:56–23:54:16 IST). The fixture was W1's: 16 further HALL residents plus a declaration-only member, all added before the report. It went report → beat → approve → wired beat → `notice_active`. B is `_signed_audience(...).members`; C is `acquire_candidate(...)`'s `people[].member_ref`, with the first look's seeds, window, depth and freshness:

- `unchanged mirror: |signed|=21 |B=members|=21 withdrawn=[] sealed_count=21 traces=21 |C|=21 observed_count=21 B==C:True added(C-B)=[] dropped(B-C)=[]`
- `one resident added: … |C|=22 … added(C-B)=['loop-newa'] dropped(B-C)=[]`
- `two originals superseded: … |C|=20 … added(C-B)=['loop-newa'] dropped(B-C)=['loop-okafor', 'loop-tam']`
- `declaration-only member revoked: |signed|=21 |B=members|=20 withdrawn=['loop-decl'] … |C|=19 … added(C-B)=['loop-newa'] dropped(B-C)=['loop-okafor', 'loop-tam']`

The two sides also agreed in every other observation I made:

- 130 observations across three modules with the prototype;
- 24 observations across 21 further modules;
- no false delta anywhere (charge 3).

The reason is that the two reads resolve the same reason references: `_signed_audience` resolves the sealed traces through the mirror, and C runs the same four primitives over the signed graph. Staleness only flags a person (`people.py:402`) and never excludes one. Supersession excludes a person immediately (`people.py:393`), which is the departure the plan wants to see.

### 3. The organ on every beat: no asserted outcome changed; one unasserted change; cost measured

**Baseline at r17** (23:54:53–23:56:26 IST):

| Module | Result | Wall |
|---|---|---|
| `test_living_loop` | ran 20, OK | 38.0 s |
| `test_terminal_organ` | ran 28, OK | 26.9 s |
| `test_confession` | ran 53, OK | 27.1 s |

**The same three modules with my prototype of §1.1–§1.4** (23:58:46–00:00:15 IST):

| Module | Result | Wall |
|---|---|---|
| `test_living_loop` (bound) | ran 20, OK | 39.5 s |
| `test_terminal_organ` | ran 28, OK | 24.5 s |
| `test_confession` | ran 53, OK | 24.1 s |

The prototype's instrumented `_sweep` logged:

- 111 beats: observed 130, recorded 9, parked 9, unobservable `{}`, errors `{}`;
- organ seconds: min 0.0005, median 0.0011, p95 0.0473, max 0.1402, sum 1.91.

All nine records came in one beat, the last one logged: `test_confession`'s single `worker.beat(` call, which observed 10 notices and recorded and parked 9 in 0.1402 s. They are true positives of that fixture. `_seed_member` (`test_confession.py:153-164`) puts every test's member into the one place `space-corr-1`, so older notices' audiences grew after approval. That beat armed and flew 10 approved notices, and the organ then parked 9 of them. No assertion in the module reads escalations, so its 53 tests stay OK. This is an outcome change nobody asserts; the plan's §9 item 1 should record it.

**A second prototype run over 21 further modules** (00:01:38–00:20:09 IST), all OK:

| Module | Tests | Wall |
|---|---|---|
| `test_migrations` | 10 | 0.5 s |
| `test_tenant_coherence` | 6 | 17.9 s |
| `test_rls_probe` | 5 | 20.5 s |
| `test_schema_immutability` | 5 | 18.1 s |
| `test_tenancy_guard` | 11 | 17.7 s |
| `test_human_act_actor` | 10 | 16.9 s |
| `test_criteria_seal` | 34 | 18.1 s |
| `test_statespec` | 34 | 3.8 s |
| `test_reassess` | 4 | 18.2 s |
| `test_reassess_identity` | 14 | 19.0 s |
| `test_living_candidate` | 23 | 19.4 s |
| `test_walked_reach` | 7 | 20.4 s |
| `test_journey_1_member_reports` | 1 | 21.9 s |
| `test_journey_2_operator_accepts` | 1 | 40.2 s |
| `test_journey_3_recipient_guided` | 1 | 29.7 s |
| `test_journey_4_maintainer_recovers` | 1 | 30.6 s |
| `test_journey_5_verifier_establishes` | 1 | 19.8 s |
| `test_third_party_verifier` | 26 | 36.2 s |
| `test_capability_ledger` | 3 | 0.7 s |
| `test_worker_seams` | 19 | 109.2 s |
| `test_governed_handoff` | 91 | 630.4 s |

The organ logged 91 beats: observed 24, recorded 0, parked 0, unobservable `{}`, errors `{}`. Its seconds: min 0.0005, median 0.0009, p95 0.0203, max 0.0291.

Every bound module that drives the beat is unchanged in outcome and has no organ record: `test_living_loop` and journeys 1–5.

**The W1/W4 smoke against the prototype** (00:01:00–00:01:21 IST) put the per-beat organ cost at n=11 beats, min 0.0009 s, max 0.0353 s, mean 0.0214 s, for one standing notice of 21. The whole script took 21 s, including the container, 11 beats and the verifier subprocess. The plan's "45–70 s" estimate is conservative.

**Beat-driving module count.** By `worker.beat(` call sites, 12 modules drive the beat at r17 (11 at main). 16 name `worker.beat` at all. The plan and my brief both say 14.

### 4. The guard in integers: correct; two errors in the witnesses

The plan's `exceeds_guard(d, n) = d*100 > 5*n or d > 25` agrees with an exact-rational reading of row 6 everywhere I checked. Over n = 0…3000 and d = 0…n+39 there were **0 disagreements**, with n=0 read as "any addition parks".

- **Smallest parking d per n:** `{0: 1, 1: 1, 4: 1, 19: 1, 20: 2, 21: 2, 100: 6, 500: 26, 1000: 26}`.
- **Boundaries:** equality at the percent term never parks (for example 5 of 100, 25 of 500, 25 of 1000). The absolute term parks at 26. Both directions are judged separately against n = |B|.
- **The reading's basis.** Canon's own sentence supports it: "parks any single delta > 5% of the audience or > 25 members … in either direction" (`ARCHITECTURE.md:445-447`). But see A1 on who settles it.
- **Error one: W2's argument order.** W2's table is written as (baseline, changed), while §1.3's signature is `exceeds_guard(changed, baseline)`. Called positionally, five of its ten rows invert (A4).
- **Error two: σ2's predicted bite.** σ2 relies on n = 20, and W1's own fixture gives n = 21 (A2).

### 5. The record step

- **Lock order.** The organ uses `lock_notice_parent`: the card `FOR NO KEY UPDATE`, then the notice. That matches `record_approval` (`compose.py:788`) and `reassess_notice` (`reassess.py:310`). The ride-back takes the card `FOR UPDATE` first (`ride_back.py::_lock`) and touches no notice. All of them are card-first.
- **Two workers (W4), measured on the prototype.** Two autocommit connections ran with a `threading.Barrier(2)` after the real `acquire_candidate`. Result: `W4: new organ seals 1 | open park tasks 1 | returns [1, 0]`.
- **The digest across a human's answer, measured** in the smoke:
  - leg 4: two beats, no new seal and no second task;
  - leg 5: the answer through `POST /api/console/stale/{task}/resolve` returned `resolve 200`, then two beats, still 2 seals and the task closed;
  - leg 6: a different delta gave `('parked', {'added': 3, 'dropped': 2}, 21)` and a new open task.

  The same delta does not re-park after an answer; a different one does. The ceiling is that only the *last* delta is remembered: D, then D′, then D again re-parks D.
- **`stale_blocks_terminals` with the park open.** `route/apply.py:110-118` reads ANY open task on the card, and 0115's CHECK refuses `resolved`, `closed_*` and `merged` while `stale_pending` is set. So the park blocks the card's terminal until a named human answers it. It does not block `resolved_pending_proof`. The terminal organ holds the card, the floor-4 behaviour already witnessed.
- **The resolve race: NOT as the plan names it; measured.** The plan says `resolve_stale_task`'s `stale_pending` clear races `open_task`, "inherited". By the bytes the mechanism is a deadlock:
  - `resolve_stale_task` takes the task row, then the card;
  - the organ takes the card, then the task (`open_task`'s `ON CONFLICT` waits on the resolver's uncommitted row).

  I paused the prototype's record step inside its transaction and had a named human resolve the old park, which was the card's only open task. After the other open task had been answered first, the smoke printed: `human's resolve after 1 s while the organ holds the card: still waiting`, then `organ: {'observed': 1, 'recorded': 1, 'parked': 1, …} | human: raised DeadlockDetected: deadlock detected`, and finally `park_tasks(open?) [True], stale_pending True, organ_seals 2`.

  Nothing silent happens: the state stays consistent and the human must answer again. But the human's act is the one refused. `console_resolve_stale` catches only `ValueError` and `IntegrityError` (`console_api.py:1356-1358` at r17), so by reading, the operator gets an HTTP 500. I did not drive that through the route. See A3.

  (My first attempt did not exercise this at all: the card also carried an open `card_waiting_owner_assigned` task, so the resolver's `NOT EXISTS` matched no row and took no card lock.)

### 6. Privacy

- **Beat returns and seals** (smoke leg 8): `any fixture member ref in organ payloads or last_inch returns: []`. The seal's keys, as the export shows them (leg 9), are `['approval_id', 'cause', 'classification', 'delta', 'notice_id', 'previous_count', 'recipient_count', 'task_id']`.
- **The console ledger shows keys only.** Confirmed by `ledger.py`'s header ("THE PAYLOAD'S KEYS TRAVEL; ITS VALUES DO NOT") and `LedgerEntry.payload_keys`, and driven: `GET /api/console/cards/{card}/ledger` returned 200. The `impact.reassessed` entry's fields are `['actor_ref', 'actor_type', 'event_id', 'literal', 'payload_keys', 'recorded_at', 'seq']`, with `payload_keys` as above.
- **The export carries the values** (the counts). Leg 9 shows `skeptic GREEN; organ seals in the verified export: ['within_guard', 'parked', 'parked']`.
  - A delta of 1 on a small campus is a small aggregate. That is lawful under §5.6 ("aggregate counts … outside an active approval context", `ARCHITECTURE.md:730-731`) and the same class as the `recipient_count` already exported with `impact.assessed`.
  - A person could be singled out only by someone who already knows the membership change. That knowledge sits in the mirror, which is not exported. The plan should still say this in F-1.
- **The task row** carries no identity (kind, card, the answerer's name and sentence).
- **The digest column** is person-derived; see A8.
- **The B read is not active-card guarded;** see A12.

### 7. The migration and the queue

I applied a prototype `0129` (the two `ADD COLUMN`s, two `COMMENT`s and the self-record) and ran the anchor modules with it:

- `test_migrations`: ran 10, OK. It is gapless and self-recording, and adds no L6 shape. The ENABLE ALWAYS anchor (106) and RLS anchor (64) asserted there did not move.
- `test_tenant_coherence` (the tenant pins): ran 6, OK.
- `test_rls_probe`: ran 5, OK.
- `test_schema_immutability`: ran 5, OK.
- **The 0106 trigger** (`forbid_notice_content_change_after_approval`) is a deny-list of four content columns plus `approval_id`. The 0126 `zz_card_hold_serialize` fires only on hold or identity change. So the digest UPDATE is admitted, as the smoke's legs 2–7 show.
- **`db/apply_harness.py`:** not run (see Could not verify). By reading, every harness INSERT into `spine.notices` or `spine.impact_snapshots` names its columns explicitly, and no probe censuses those two tables' columns.
- **The queue.** The plan writes `01NN`, lawfully per the standing plan brief; the number and queue position are for integration.

### 8. The partition

I re-measured with `evals/statespec_shards.py::partition`, imported from my worktree and never `main()`: 153 modules. The new name lands in **shard 3**, and **79** modules change shard. Both match the plan. No HEAVY module moves: they are dealt first by size, and the counts are unchanged.

| Shard | HEAVY | Before: modules / bytes | After: modules / bytes |
|---|---|---|---|
| 1 | test_confession | 26 / 1,157,012 | 26 / 1,103,092 |
| 2 | test_workorder | 26 / 1,329,602 | 26 / 1,134,462 |
| 3 | test_pipeline | 26 / 1,257,976 | 26 / 1,240,525 + the new module |
| 4 | test_console | 25 / 1,043,677 | 26 / 1,206,526 |
| 5 | test_damper | 25 / 1,101,320 | 25 / 1,230,113 |
| 6 | none | 25 / 993,070 | 25 / 967,939 |

- **Database-building modules per shard** (modules with a `start_db(` site): before `[22, 19, 18, 18, 19, 21]`, after `[22, 21, 18, 18, 18, 21]`, counting the new module as one.
- **`start_db(` sites:** before `[32, 24, 23, 27, 21, 38]`, after `[33, 25, 22, 23, 25, 38]`.
- **Estimate.** By the runner's own "~20 s of setup apiece" note, shard 2 gains about 40 s and shard 5 loses about 20 s. I could not read the per-shard seconds at r17 (see Could not verify).

### 9. The witnesses W1–W4

- **W1's first red.** At r17 nothing produces an organ seal, so leg 2's "exactly one organ seal" finds 0. That is a behavioural FAIL, but **only if the module imports at r17** (A5).
- **W1's legs 1–9, driven against my prototype of the plan's own design, behave as the plan says**, with one exception: leg 2 prints `('within_guard', {'added': 1, 'dropped': 0}, 21)`, so `previous_count` is 21, not 20. Leg 3's park is visible in both `/api/console/stale` and the card's holds `open_tasks`, and `wire.sent` is empty.
- **σ2 does not bite as predicted.** Under σ2 (`>=` in the percent term) leg 2 still classifies `within_guard` at n = 21 (A2).
- **W2** is declared non-behavioural (ImportError red), with its signal proven after the build by σ9, which reddens W2 and leaves W1 green (it never nears 25 changes). That is lawful under the doctrine (§1 S1/S2; §4, "written before the code"). The declaration is honest.
- **W3's first red** is a missing key at run time, a KeyError, not an import error. The plan's §8 done line ("W2–W4 ERROR on import") is wrong for W3 (A5).
- **W4** works as specified (measured above).
- **The mirror writes.** W1's writes to `spine.memberships` are lawful fixture writes. `git grep` finds no product writer of `spine.memberships` or of a declaration's `revoked_at`. There is precedent: `test_living_loop.py:453-466`, and `test_criteria_declared.py:200,381,455` for revocations. Leg 7's revocation is a fixture write to `spine.declared_dependencies`, which the plan does not say (A5).
- **Isolation between witnesses is unspecified** (A6).

### 10. The forks as they would reach him, and buildability

- **F-2** is stated with the evidence he needs. `issue_token`'s only definition is `token.py:243`, with no product caller. `notice.addition_dispatched` has no producer. No ledger row contains "addition". The plan's parenthetical "grep … finds only ride-*back* rows" is not literally true: 27 ledger lines contain "living", from the living-loop witness names. The substance holds.
- **F-1, F-3, F-4 and F-5** are his and correctly left to him. F-6 is information.
- **Nothing of his is decided outright.** But one choice the prior art says is not ordinary discretion is made silently in §1: the operational B-2 denominator, per-direction versus gross churn, and the zero base (A1).
- **Two gaps in the forks:**
  - within-guard departures, which canon queues for ratification (A10);
  - door 4651's fictional-only fallback for C1 (A11).
- **Ruling 124.** The plan reconstructs nothing held by it. There is no `approved_identity.py`, no `acquire_signed_comparison` and no opaque partition object: B and C are plain sets inside the organ.
- **Can a maker build asking nothing?** Not as written. σ2's promised red would not appear (A2), W2's calls are ambiguous (A4), and W3's red and the module imports are misdescribed (A5). With A1–A6 applied, yes.

### The standing plan-door charge: paths, symbols and lines

Every mechanism the plan names exists as it says, by these checks:

- `reassess.py:259-264` and `:296`;
- `dispatch.py:103-119` and `:1004-1018`;
- `send.py:413`, `:438-448`, `:566`, `:587-592` and `:1049`;
- `living_candidate.py:3`, `:156`, `:170`, `:180-192`, `:391`, `:399` and `:433`;
- `people.py:17-27`, `:786-791`, `:950`, `:1059-1072` and `:1228-1259`;
- `compose.py:110-113`, `:305` and `:573`;
- `escalation.py`: `open_task` at r17 `:314`, and `_open` at main `:314`;
- 0115 `:62-64` and `:73`;
- 0007 (`0007_retention_and_residue.sql`) `:48-66`;
- `test_living_loop.py`: 107, 119, 139, 404, 453-466, 513, 639, 696, 702, 1287, 2491 and 2597;
- `test_walked_reach.py:27` and `:59-64`;
- `test_console_panel_sentences.py:200`;
- `ai-code-gates.yml:88,106` (`SPINE_SHARDS: 6`);
- `statespec_shards.py:268`;
- `GROUNDWORK.md:247,315-319,783,784,797`;
- `CAPABILITY_LEDGER.md:194`;
- PROGRAM `:672-676`, `:686` and `:984`;
- r17 changes 28 files and adds 0128 and `ride_back.py` but no test module.

The line drift is listed in A16.

**One omission** matters: the existing unused B-2 evaluator `packages/spine/notify/audience_delta.py` (A1).

## What a person sees

- **The operator (the named human).**
  - The card's holds read and `/api/console/stale` both list `living_audience_parked` (measured).
  - The Holds TaskRow renders the kind raw under the kicker "escalation · the clock noticed silence" (`Holds.tsx:541`), with well and label "What you did about the silence…" and "Hold to answer the clock". These are false for a park. U-S and F-4 are right to name them, and those lines sit beside his ⚑ marks (A16).
  - After hours, arm 1 pages the task (`paging.py:208-225`).
  - The answer through the resolve route returned 200 (measured). At the rare moment a new delta records on the same card, that answer can be refused by a database deadlock, and by reading the route the operator then sees an HTTP 500 (A3).
  - Until someone answers, the card cannot reach its terminal.
- **A member added to the place** is told nothing, as today (F-2). **A member dropped** gets nothing new, and their obligation stands, since nothing is applied. **Recipients and the reporter:** nothing changes.
- **The maintainer** sees counts only, under `last_inch.living_audience`, when non-zero (measured).
- **The verifier.** The route export verifies GREEN with the organ seals in it (measured). The seal values are counts; the console ledger shows keys only.

## BLOCKING

**None.**

## Advisory

- **A1. The existing B-2 evaluator is unnamed, and the plan settles its unsettled policy silently.**
  - `packages/spine/notify/audience_delta.py` is on main and r17. It is the PR-64 "A" evaluator, unused, with its witness `test_audience_delta.py`. It already carries row 6 as `_SEEDS["D048-row6"] = (1, 20, 25)` and its strict directional comparator.
  - Its header says: "Full B2 policy is UNEVALUATED: directional arithmetic does not settle its denominator or mixed-direction policy."
  - Door 4651's isolation review closed with "deciding the previously unresolved living-audience policies would exceed ordinary implementation discretion". The r2 re-review (4645) records that A enacted "No denominator, mixed-direction, zero-base operational policy".
  - The plan names none of this. It adopts n = |B|, per-direction, and "n = 0 parks any addition" in §1, and it adds a second copy of row 6's numbers (`GUARD_PERCENT`, `GUARD_ABSOLUTE`). The zero-base semantics of the two copies already differ: A treats the percentage as not evaluated at a zero denominator.
  - **Cure:**
    - name the module in §0;
    - add a D-row: reuse its row-6 seed, or say why not;
    - carry the reading to him as a fork, F-7, with canon's words "of the audience … in either direction" (`ARCHITECTURE.md:445-447`). First recommendation: per-direction on |B|, with n = 0 parking any addition. Second: gross churn |A|+|R|.
    - build meanwhile on the first; it is one predicate.
- **A2. W1's fixture makes B = 21, not 20, so σ2's predicted red does not appear.**
  - 4 fixture residents, 16 further residents and the declaration-only member make 21. Measured twice: charge 2's `|B=members|=21`, and the smoke's leg 2 `previous_count` 21.
  - Under σ2, leg 2 stays `within_guard`, because 1×100 ≥ 5×21 is false.
  - **Cure:** add 15 further residents (B = 20 with the declaration-only member), or keep 16 and re-derive σ2's leg. Correct leg 2's `previous_count` either way.
- **A3. The §1.8 row "A human answers the park task while a new delta records" misnames the mechanism.**
  - Measured: a deadlock. `resolve_stale_task` takes the task, then the card; the organ takes the card, then the task. PostgreSQL aborted the human's resolve with `DeadlockDetected`. Nothing is left inconsistent, but the named human's act is the one refused. By reading `console_api.py:1356-1358`, that surfaces as an HTTP 500.
  - **Cure:** have the organ's record transaction yield to the human, for example with a short `SET LOCAL lock_timeout` (named as a provisional engineering number); a timeout is counted as the notice's error and retried next beat. Add the race as a W-case, or at minimum name it truthfully as a ceiling with what the operator sees.
- **A4. W2's table is written as (baseline, changed) against `exceeds_guard(changed, baseline)`.**
  - Called positionally, rows (500,25), (1000,25), (100,5), (20,1) and (0,1) invert (measured).
  - **Cure:** keyword calls in the table, `exceeds_guard(changed=…, baseline=…)`.
- **A5. One module holds three red shapes, and §8 describes them wrongly.**
  - W1 can FAIL behaviourally at r17 only if the module imports at r17. So W2's `exceeds_guard` and W4's `living_audience` patch target must be imported inside those tests.
  - W3's first red is a KeyError or assertion at run time, not an import error.
  - Leg 7's revocation is a fixture write to `spine.declared_dependencies` (precedent `test_criteria_declared.py:200`), not a membership write.
  - **Cure:** state the lazy imports and W3's actual first red, and correct §8's done line.
- **A6. Isolation between witnesses is unspecified.**
  - W1, W3 and W4 share one database class and one place (the fixture's U3 always answers `space-loop-hall`). Every beat observes every active notice on the campus.
  - W3's "mirror changes beyond the guard" would perturb W1's audience depending on unittest's alphabetical method order.
  - **Cure:** W3 and W4 on their own card or place, or their own class, costing about 20 s each; filter every count by notice id; name the order.
- **A7. Seeds validation is too weak for an INSERT-only row.**
  - §1.2 validates seeds with `has_visible_character`. The row is INSERT-only under ENABLE ALWAYS and never shreds, and `seal_assessment` holds everything sealed there to `is_name_shaped` (`people.py:830`; `criteria_version` at `:1003`).
  - **Cure:** refuse seeds that are not `is_name_shaped`.
- **A8. The digest column's COMMENT is not accurate.**
  - It claims "no person data". The column holds sha256 of a JSON list of member references, which is person-derived, enumerable on a small campus, and untouched by the membership shred clock.
  - **Cure:** a true COMMENT that names it as a one-way digest over member references, operational and never exported, with the shred ceiling named. A keyed digest is optional.
- **A9. The seal's shape against canon.**
  - Canon spells `impact.reassessed{delta, cause, ratified_by?}` with "`ratified_by` mandatory on every removal" (`ARCHITECTURE.md:476-478`). A parked organ seal with `dropped > 0` carries none.
  - `recipient_count` means the observed |C| here, while in `reassess_notice`'s seal the same key means the new sealed audience.
  - **Cure:** state in §1.3 and §3 that the seal records an unapplied observation, not a removal. Name the counts for what they are, for example `approved_count` and `observed_count`. Keep the classification vocabulary distinct from reassess's.
- **A10. Departures within the guard are not surfaced to him.**
  - Canon: "a departure is a *proposed narrowing*, queued for operator ratification" (`ARCHITECTURE.md:442-444`). The plan records a within-guard departure with nobody asked. It is safe, because nothing is applied, but it is canon's split.
  - **Cure:** extend F-2, or add a fork, to cover departures as well as additions.
- **A11. F-1 does not carry door 4651's fallback.**
  - C1's fallback: "limit the initial callable and witnesses to fictional internal engineering use, with production invocation blocked until the audit/purpose dependency is resolved".
  - The enclosure precedent exists: `spine.tenants.synthetic`, used by `ride_back.py::_fictional` and `triage/handoff.py::_fictional`.
  - **Cure:** put it in F-1 as an option. First recommendation: the enclosure until §10's access logging is ON. Second: rely on the T2→T3 gate, as the plan argues (`ARCHITECTURE.md:1989` at r17).
- **A12. The B read runs before the active-card guard.**
  - Step 3 runs `send._signed_audience`, a membership read, before `_context`'s `assert_active_card`. So §2's "no person-membership read outside an active card context" is true only of C. `send.py` never calls the guard.
  - **Cure:** call `assert_active_card` before step 3, as `reassess.py` does at its `_approved_people` call.
- **A13. Coupling with AU-2 (ruling 166) is unnamed.**
  - When step 2's doubt expansion reaches `_assess`, `acquire_candidate`'s `_thresholds` (`living_candidate.py:225-230`) refuses `doubt ≠ False`, and the organ goes blind on every new notice (`candidate:computation-unavailable`).
  - **Cure:** name the coupling, so AU-2's plan carries C with it. W1's leg 2 would catch it.
- **A14. AC-14's letter is "the emergency floor holds without the model".**
  - **Cure:** add one W1 beat with no understanding seam at leg 3. The organ is ungated, so it costs nothing, and it makes W1 serve the floor's letter.
- **A15. The unasserted parks in `test_confession`.**
  - Record in §9, and in U-B's done evidence, that `test_confession`'s single beat records and parks 9 notices (fixture-true growth in `space-corr-1`) with no assertion changed.
  - Replace the seconds estimates with the measurements in charges 3 and 8.
- **A16. Citations and marks.**
  - Many line numbers are main's and have moved at r17, the build base:
    - `lexicon.ts` 215 → 223;
    - `model.py` 708 → 716;
    - `console_api.py` 1310, 1330, 1335-1339 → 1320, 1340;
    - `worker.py` 1036, 1067 → 1058, 1089;
    - `ARCHITECTURE.md` 1979 → 1989;
    - `Holds.tsx` → 534-566.
  - `draft.py` 45, 48 and 55 are 44, 47 and 54.
  - The quotation of the `escalation.py` header drops its end: the source reads "The 30-second resolve/re-open race is untouched for the CLOSING path".
  - The count of 14 beat-driving modules is not reproduced (charge 3).
  - `Holds.tsx` TaskRow carries his ⚑ mark directly above the kicker (line 540). U-S must leave ⚑ lines byte-identical.
  - **Cure:** cite by symbol.

## Could not verify

- **`db/apply_harness.py`.** Not run: its container is fixed as `spine-scratch-pg`, the full oracle's, not mine. "Needs nothing" rests on my reading only (charge 7).
- **Per-shard seconds.** The full oracle is not mine to run. I did not measure per-shard seconds after the re-deal. I could not read the brief's "1,319 s" for r17: no `gh`, and it is not in C's committed records.
- **The σ list.** I drove only σ2 (at W1's leg 2). σ1, σ3–σ11, and W2–W4's signal were not driven one by one, and W4 ran without σ11.
- **The deadlock race.** I measured one interleaving; which side PostgreSQL aborts depends on who waits first. The HTTP 500 is by reading `console_resolve_stale`'s `except`, not driven through the route.
- **The U-S surface** (`holds.py`, `Holds.tsx`) was not prototyped. It is the design door's (ruling 147).
- **Scale.** Cost at real scale (hundreds of standing notices, thousands of members) and seal volume under a flapping feed are unmeasured. My largest was 10 notices in 0.1402 s.
- **Baselines.** I have no r17 baseline wall for `test_worker_seams` (109.2 s) or `test_governed_handoff` (630.4 s), only their prototype walls. Their organ time was at most 0.0291 s per beat.
- **Left open in the plan's own §9:** the founder's meaning of "standing notice" (item 3, his) and the content of AC-11 property 18 (item 4). I did not look further into either.

## Closure

- **Container:** `spine-intake-test-pg-4774` was removed with its volume by `db_util.stop_db` at the end of every run. `docker ps -a --filter name=spine-intake-test-pg-4774` printed nothing at 00:21:54 IST.
- **Processes:** none of mine are running (`ps` matched 0).
- **Scratch worktree:** reverted before removal (`git status --porcelain --untracked-files=all` gave 0 lines at `d3c31be4`), then removed with `git -C "<W2>" worktree remove --force`. `git worktree list | grep -c /4774/` → 0.
- **What I wrote:** only under `<S>/4774/`:
  - `probe/`: drivers `drive.py`, `smoke.py`, `smoke2.py`, `run_mods.py`, `partition_probe.py`, `partition_db.py`, `guard.py`, with their outputs and organ logs;
  - `proto/`: the prototype sources.
- **Nothing** was committed, pushed or fetched. No `gh` and no network.
- **The harness refused one command of mine.** I did not re-issue it in another form; I waited with `run_in_background` and plain status reads instead. Its words, verbatim except that the scratchpad path is written `<S>` (the path contains the account name): "Blocked: sleep 60 followed by: S="<S>" date grep -E 'RESULT|NOT-OK|exit=' "$S/4774/probe/proto2.out" sed 's/ file=.*//' tail -8. To wait for a condition, use Monitor with an until-loop (e.g. `until <check>; do sleep 2; done`). To wait for a command you started, use run_in_background: true. Do not chain shorter sleeps to work around this block."

SAFE
