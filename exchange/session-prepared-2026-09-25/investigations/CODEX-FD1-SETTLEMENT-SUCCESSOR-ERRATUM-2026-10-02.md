# FD1 — proposed successor erratum for settlement R196/R212

**Status:** T0, off-cliff, read-only preparation. Returned as text for preservation and independent review. No file was written; no product, witness, prototype, import, test, container, provider, network or Git mutation was executed. No guard refusal occurred.

**Author:** D / `first_fire_cost_door`, requested GPT-6.1 Sol High; serving configuration was not measured.

**Clock:** final clock reading `2026-10-02 12:53:02 UTC`.

This erratum composes with the preserved `PLAN.md` and `PLAN-ERRATA-1.md`. It supersedes only the conflicting passages identified below. Original plans and door reports retain their bytes and historical verdicts. This is neither plan acceptance nor an FD1 completion claim.

## 1. Controlling disposition

R196 selects:

- FD1: D03 and D04 in lane M.
- FD2: inbound idempotency in the migration queue before U5.
- FD3: queued receipt after MB1 and OV1.
- The four ledger rows remain owed.

R212 selects **process-memory alternation now**, independently witnessed with several actual processes. The **stored per-channel turn, FD1b, remains mandatory before the Phase 1 claim**. B1/B2 are answered; the former FIFO-only build default and instructions to await those answers no longer control.

R198 governs the ordinary canon text accompanying the unit. R201 governs fictional DRAFT rendering and real-campus seating. R209 governs provisional fictional exercise settings. R232 pauses cost work and removes cost closure as an audit/build prerequisite. R233 withdraws spending ceilings while retaining explicit paid-run approval and all specific holds.

PR225 C17 assigns **FD1c separately**: script-independent submission, legal intake handling and persisted receipt/refusal. FD1’s static safety line cannot be described as completing that submission capability.

PR278 authorizes this finite investigation while GS’s exact first write remains Q35-held. Nothing here retries or reconstructs GS.

## 2. Correct the historical toggle account

Replace the conflicting E19 “Named only, each refuted” account with:

> The loop-index forms were historically refuted for the beat’s one-row calls: one parity reproduced priority-only ordering; the other reproduced overdue-first ordering.
>
> The per-process toggle was **not refuted**. Door 4803’s probe protected both tested paths in one process: the ordinary target was claimed in window 3 and the emergency target in window 5. These are historical probe measurements, not measurements of implemented FD1.
>
> The toggle requires process memory and no migration. It persists across calls within that process, but separate processes have separate phases. Restarts discard those phases. A succession of processes serving only one claim can repeatedly exercise the initial arm.
>
> R212 selected that bounded memory implementation with an actual multiprocess witness, followed by mandatory FD1b durability.

The recheck’s further statement that the share “holds overall” must be read within its conditions. Several processes starting on the same phase can make several consecutive global claims from that arm. Repeated restarts or single-claim processes can defeat the opposite arm indefinitely. Neither historical one-process success nor the proposed witness establishes globally alternating, durable or rollback-synchronized progress.

## 3. Literal process-turn interface

These are proposed engineering choices for the independent plan door to challenge. They are not implemented source facts.

### 3.1 Scope and identity

Proposed memory container: `_CLAIM_TURN_BY_SCOPE`.

Each key is:

`(str(tenant_id), source_channel)`

Each value is exactly `overdue` or `law`. An absent key means `overdue`.

The key deliberately preserves the **same tenant spelling and channel string used in the existing advisory-lock expression**. It contains no reporter, endpoint, IP, report ID, time window or person counter.

Both actual callers currently use:

`f"{tenant_id}:{channel}"`

They do not establish, in the inspected spans, a common normalization of alternate textual UUID spellings. Therefore:

- This proposal does **not** claim alternate UUID spellings share that advisory lock.
- The admitted fairness claim requires consistent tenant/channel spelling across the relevant callers.
- The proposed fixtures use one canonical UUID string per tenant.
- Alternate-spelling normalization in actual caller configuration remains unestablished.
- If actual callers use inconsistent spellings, that is a concrete qualification gap requiring a bounded caller correction or supported-contract proof before attributing the same-channel guarantee to them.

A canonicalized memory key alone would conceal the lock mismatch; it is not proposed here.

### 3.2 Selection

The turn survives consecutive calls and changes inside the shared `_drain_locked` row loop. It does not restart with the loop index, batch, tick, admission window or connection.

For an `overdue` turn:

1. Execute the actual `_CLAIM_OVERDUE_SQL`.
2. If it returns no row, execute the actual `_CLAIM_SQL`.
3. A fallback result occupies this one claim slot.

For a `law` turn:

1. Execute the actual `_CLAIM_SQL`.

The law query already includes every eligible overdue row. An additional overdue fallback after a law query returning no row is unnecessary and must not silently create another claim slot.

Eligibility is scoped to the tenant and channel and requires:

- The row is active under the schema in force.
- `not_before IS NULL OR not_before <= now()`.
- For the overdue arm, `enqueued_at < now() - make_interval(secs => bound)`.

Equality at the bound is not overdue. Age uses PostgreSQL’s transaction `now()`, not a substituted Python clock.

### 3.3 Advance boundary

**Recommended first road:** advance once after a nonempty result has been unpacked and its row identity recorded in `claimed`, before calling `intake_report`.

Consequences:

| Observation | Memory effect |
|---|---|
| Both permitted queries return no row | No advance |
| Claim SQL raises before a row is obtained | No advance; original error propagates |
| Overdue returns none; law fallback obtains a row | One advance |
| A row is obtained and lands | One advance |
| A row is obtained, then a WORLD failure rolls it back | One advance; row remains queued |
| A row is obtained, then the existing poison path succeeds | One advance |
| A row is obtained, then poison handling itself fails | One advance; do not invent a successful quarantine |

This implements alternation over **observed row claims**. It does not equate claims with committed deliveries.

The arrival and beat wrap `_drain_locked` in outer transactions. A memory advance can therefore survive an outer rollback. It cannot truthfully promise synchronization with transaction commit, global committed progress or recovery after process death.

**Second ordinary engineering road:** advance after local row handling completes successfully. This avoids consuming a turn for a WORLD failure, but a released inner savepoint still does not establish the outer commit. Its fairness accounting must distinguish successful local handling from claimed attempts and must have separately frozen failure expectations.

The first road is recommended because its event is definite and corresponds directly to R212’s claim wording. No implicit change between these roads is permitted after witness freezing.

### 3.4 Locks and concurrency

The inspected product paths are:

- `submit_report`: obtains the channel advisory lock, reads headroom, then calls `_drain_locked` with at most three rows.
- `worker.drain_tick`: try-locks that same textual channel key, reads headroom, then calls `drain_overflow(limit=1)`.

For supported product calls using identical keys, this serialization orders the relevant turn reads and advances within each process. No new database lock, shared counter or migration is proposed.

Direct calls to `drain_overflow` can bypass the advisory key, as an incumbent concurrency test does. Existing row-lock/no-double-land protection remains mandatory, but those bypassing calls are not evidence of the product’s channel-serialized fairness guarantee.

Failed advisory acquisition and zero headroom do not enter the claimer and do not consume a turn.

### 3.5 Supported protection

When both arms have eligible rows, each continuing process alternates its own observed claims between:

- The longest-waiting eligible overdue row, regardless of priority.
- The existing priority order, then oldest within priority.

This protects ordinary overdue work while preserving priority service for emergency and LEP work. It does not guarantee half the claims to every individual priority lane: the priority arm still ranks tripwire before LEP before normal; the overdue arm serves age across all three.

Empty fallback, external row locks, failures, headroom, arrival rate, restarts and inconsistent caller spellings limit delivery conclusions. A growing backlog still prevents a general finite waiting-time promise.

No idle eviction or window reset of a live scope’s turn is proposed. Process exit resets memory. FD1b must supply the durable successor; this erratum does not choose its schema.

## 4. Claim SQL and incumbent preservation

Retain the lane-head design from the original plan:

- Three eligible overdue heads, for lane positions 1, 2 and 3.
- Literal priority array matching the incumbent law.
- Tenant/channel, active-row, eligibility and overdue predicates in each head.
- Oldest head per lane; oldest of those heads.
- Outer row selection with tenant/channel, active-row, eligibility and overdue predicates rechecked before `FOR UPDATE SKIP LOCKED`.

Every `spine.intake_overflow` reading statement retains an explicit tenant predicate.

Write `_CLAIM_OVERDUE_SQL` as **one implicitly concatenated literal**, not separate `+`-assembled fragments that the tenancy detector examines independently.

At the fixed main basis, `_CLAIM_SQL` remains unchanged:

- Evaluated string: **313 bytes**
- SHA256: `bf3f18b912bc29cb250d436d363cfce8897d375730853f5f34777b12bfddb767`

Its source assignment, excluding a terminal LF, is 377 bytes, SHA256 `db7254b7f8316212422903f534f59dc8f1a5587615ff79d9184a109844d3e087`.

OV1’s subsequent active-row changes require an explicit rebase and fresh evidence. Historical measurements on its partial indexes do not prove the current applied schema or performance with finished rows.

Keep E15’s derived incumbent interval and guard:

- Older comparison row remains younger than the bound.
- Bound must leave room for that distinction.
- Instrument change receives its registered ordinary/bypass ceremony.
- The incumbent priority and query-order witnesses are not weakened to accommodate alternation.

## 5. Carry R-A1 through R-A6

| Item | Controlling correction |
|---|---|
| **R-A1** | E14’s drifted-literal sabotage retained three index uses in the historical recheck; its discriminating assertion was **no Sort node**, not index count. The rechecker’s age-form sabotage was caught by no-Sort and index-count assertions, not the absent-age-index assertion. E9(b) must name W6’s no-Sort assertion for that historical discrimination. Keep cost-on plain EXPLAIN and the separate Incremental Sort check. |
| **R-A2** | W4, W4b and W6 each start with their own empty queue, admission window and relevant content-key state. New turn scopes start fresh. Reset only fixture-owned resources; do not copy incumbent unscoped cleanup into a shared database. |
| **R-A3** | Preserve PS16’s existing values. R209 supersedes weekly ratification and the historical “asked when back” wording. Proposed exercise values require ordinary registration with reason, reader, date, brought/ratified state and fictional-only scope. No new ID is assigned here. |
| **R-A4** | FD1 has no stored turn. FD1b must weigh a lawful stored home; `intake_meta`’s verification/de-dup restriction is not permission to store scheduling state there. This remains FD1b’s concrete plan obligation. |
| **R-A5** | Append to the historical B1(B) cost: no texter gains inbound dedupe before the signed route passes its message ID through U5, irrespective of earlier migration landing. R196 selects the split; do not reopen it. |
| **R-A6** | The overdue statement is one implicitly concatenated SQL literal, with tenant scoping in the complete statement. Current tenancy-guard source supports this requirement. |

These corrections concern specification fidelity. Their historical successful runs are not fresh runtime proof.

## 6. D03 and design acceptance

Retain the safety-line, tappable-number and explicit-true elevation obligations. Retain fictional contact values and DRAFT/seating controls.

E2/E18 establish three unresolved harms:

1. Static-link focus was lost to BODY during the historical jsdom swap.
2. A transient banner gap was not ruled out in a real browser.
3. Submit elevation was not announced.

These are **design and acceptance obligations**, not accepted limitations that disappear because the queue rule is corrected.

The ordinary engineering first road preserves a usable safety line through mounting, retains or deliberately maps focused controls to their equivalent, and announces the relevant elevated guidance. The second road may use a different mounting strategy, but must satisfy the same protection; it cannot declare the known loss acceptable without authority.

The existing inside-`#root` block is therefore a proposed starting design, conditional on curing those defects. A stable static/render handoff or a hydration approach may be considered by the design door; this investigation does not assert either exists or authorize additional product paths.

The exact remaining design-source need is the actual mounting/router handoff needed to choose that cure. The next bounded act is design-door review of those exact definitions and the proposed focus/banner/announcement witnesses. No general accessibility sweep is requested.

FD1c’s script-independent form and submission remain separately owned. A safety-line-only page is not a completed no-script reporting experience.

## 7. Finite witness allocation

The following **23 named cases** are proposed for the independent witness brief. They create no files here. Method grouping may change before freezing, but these case identities, observations and controls must remain mapped. No case is counted as executed.

Proposed witness homes remain:

- `web/src/FrontDoor.test.tsx`
- `packages/spine/tests/test_front_door.py`

### 7.1 Common fixture settings

Retained settings:

- PS16: claim age **600 seconds**; inbound receipt **86,400 seconds**.
- Admission cap **20** per channel/window.
- Production admission and burst windows **60 seconds**.

Proposed fictional exercise values, unregistered here:

- Three independent fresh interpreter processes: P0, P1, P2.
- Startup offsets from parent release: **0, 0.05, 0.10 seconds**.
- Ready barrier before claims; offsets do not determine SQL claim order.
- Scaled admission window and claim bound: **2 seconds**.
- Real inter-window wait: **2.4 seconds**.
- Cohort beat courtesy bound: `MAX_ROWS_PER_CHANNEL = 1`, confined to the cohort fixture.
- Existing flood shapes: 20 fill reports, 40 flood reports per window, maximum 12 windows.
- Cohort shape: six older ordinary rows plus six later tripwire rows.
- Parent/child readiness and command-response deadline: **10 seconds** each.
- Process completion deadline: **60 seconds** for a cohort case; **120 seconds** for a flood case.
- Owned cleanup attempts occur only after identity/custody verification.

These deadlines classify harness/setup failure; they are not fairness floors.

Proposed fictional tenant strings:

- T: `10000000-0000-4000-8000-000000000001`
- U: `20000000-0000-4000-8000-000000000002`

Reporter references use `example.edu`. Both `member_web` and `member_sms` are exercised. The existing fictional English ordinary, fire and Spanish LEP bodies remain suitable fixture candidates, but the witness must first establish their actual lanes through production `priority_of`.

All cohort rows are enqueued through production `submit_report`; all positive claims use production `drain_tick` or `drain_overflow`. No copied scheduler/query, injected fair ordering or mock `intake_report` supplies a positive result.

Each process has its own connection and module memory. Fork-inherited memory and three threads masquerading as processes do not qualify.

### 7.2 Case matrix

| ID | Allocation and expected observation | Negative or omission control |
|---|---|---|
| **F01 — W1** | Raw static document, two dialing links, equal words/hrefs/role/label, DRAFT within a landmark, axe, settled one-banner result. Preserve E11. | Remove block/link; alter text/role/label; duplicate banner; move mark outside landmarks. |
| **F02 — focus handoff** | Focus each static link before mounting. After handoff, its usable equivalent retains or receives focus; no unexplained BODY loss. | Remove focus preservation/mapping. |
| **F03 — banner continuity** | Browser-observed handoff with slow script loading preserves accessible emergency guidance through the transition. DOM settlement alone is insufficient. | Restore the historically empty intermediate handoff. |
| **F04 — W3** | Posture false, submit explicit elevation true: guidance returns. | Delete the response-raising path. |
| **F05 — elevation announcement** | The changed guidance is accessibly announced; the person’s usable focus is preserved. Browser/AT evidence accompanies the chosen mechanism. | Remove the announcement mechanism while leaving visible text. |
| **F06 — W3b** | Posture true; submit false or absent elevation does not lower it. Incumbent pending-posture control survives. | Boolean coercion that lowers on false/missing. |
| **F07 — W4** | Original tripwire-flood ordinary target, through intake and three live beat processes, reaches a claim within 12 windows; retain the original ≤4-window check and its construction. | Priority-only; priority among overdue rows; loop-index reset. |
| **F08 — W4b** | Original normal-flood emergency target, introduced after window 4, reaches a claim within 12 windows through the same actual multiprocess path. | Omit the priority arm; skip tripwire in overdue heads. |
| **F09 — W6** | Explain the actual overdue constant on the quiet web channel against other-channel floods. Preserve 2,000/20,000 sizes, both priority mixes, main/OV1 schema distinctions, no Seq Scan/Sort/Incremental Sort, three claim-index uses and absent age index. Finished-row OV1 coverage remains owed. | Drifted expression and age-form controls, with the actual reddening assertions recorded. |
| **F10 — web cohort** | Three processes, four claim rounds each, one channel, both arms populated. Expected wave sets below. Every child participates in all four rounds. | Per-call or loop-index reset; always-law; always-overdue. |
| **F11 — SMS cohort** | Same four-round construction on `member_sms`, in a fresh fixture. | The same independent controls; omitting this channel leaves coverage incomplete. |
| **F12 — namespaces** | Within one continuing process: T/web, T/SMS and U/web start separately; revisiting T/web resumes its phase. No other-tenant row is claimed. Same-spelling keys match advisory scope. Alternate spelling is recorded as a separate textual scope, not claimed normalized. | One module flag shared by all scopes; key missing tenant/channel. |
| **F13 — empty/deferred** | Empty queue and deferred-only queue consume no turn. Deferred rows survive. After eligible rows arrive, initial overdue then law observations remain. | Flip on invocation, empty fetch or ineligible row. |
| **F14 — overdue SQL failure** | An intentional claim-statement error before any row is obtained propagates; no quarantine, no removed row and no turn advance. Restored real query drains the positive control. | Advance before executing the query; swallow/refile the error. |
| **F15 — law SQL failure** | After establishing law-next, the equivalent pre-row error preserves law-next and the row. | Advance on failed query; alter the existing `"id" not in claimed` refusal leg. |
| **F16 — WORLD after claim** | Obtain the overdue row, inject a named WORLD failure only in this negative-control leg. Row survives, no poison filing; next real claim uses law-next under the selected advance rule. | Treat WORLD as poison; synchronize memory by an unsupported rollback assertion. |
| **F17 — poison after claim** | Malformed fixture row follows the incumbent durable quarantine/removal contract; obtaining it consumes one turn. Next valid priority row progresses. | Remove poison handling or double-advance. |
| **F18 — fallback** | Overdue-next with no eligible overdue row claims the priority row through the real law fallback and advances exactly once. Its next phase is law. | No fallback; advance once per SQL statement. |
| **F19 — advisory skip/headroom** | A separately owned holder takes the exact channel key: beat skips it without consuming a turn and can handle a different free channel. Zero headroom also preserves phase. Release/recovery supplies a real positive claim. | Flip before successful lock/headroom entry; block unrelated free channel. |
| **F20 — external row lock** | A bounded external row-lock holder makes the selected overdue candidate unavailable. Record actual fallback/empty result, no duplicate landing, then release and recover. Do not infer next-oldest service when the head is skipped. | Remove row locking; call skipped work “completed.” |
| **F21 — restart** | Fresh processes each serving one claim repeat initial overdue-next. Older ordinary rows can precede the protected priority row throughout this finite schedule. A continuing-process control then reaches law-next. | Omit restart evidence or describe the restart schedule as global fairness. |
| **F22 — LEP coverage** | With oldest overdue LEP, next overdue normal and later tripwire rows, continuing claims observe LEP on overdue, tripwire on law, normal on overdue, tripwire on law. | Heads `(3,2,3)` or another omitted lane; priority-only ordering. |
| **F23 — outer rollback** | Under a real outer transaction, obtain a row and advance memory, then roll back that transaction. The row returns to the queue; the continuing process retains the advanced phase. A subsequent real claim demonstrates that distinction. | Claim memory rolls back with SQL, or confuse the earlier claim with a committed report. |

Fault injection is confined to negative controls and is reported as injection. It is never evidence that an actual external failure was observed.

### 7.3 Exact cohort oracle

For F10/F11:

1. Fill the channel’s admission window through `submit_report`.
2. Enqueue O1–O6 in distinct transactions with unique timestamps.
3. Wait until all six are strictly overdue.
4. Enqueue E1–E6, all later than O6, with unique timestamps.
5. Wait for admission headroom using real time. Fixture validation must confirm the order, lanes, eligibility and available budget before release.
6. Start three fresh processes with the stated offsets; await all ready.
7. Release all three once per round. Each calls actual `drain_tick`, with the cohort’s courtesy bound of one row. Await all three completions before the next round.

Expected sets:

| Round | Claims across three processes |
|---|---|
| 1 | O1, O2, O3 |
| 2 | E1, E2, E3 |
| 3 | O4, O5, O6 |
| 4 | E4, E5, E6 |

PID ownership within a wave is not predetermined. Each child must produce one claim per round, twelve distinct rows must land exactly once, and the reports/events must match the fixture row identities.

These wave sets demonstrate local phases. They deliberately permit three global overdue claims followed by three global priority claims; they do not pretend to prove global alternation.

Do not guess timestamp tie-breaking. A fixture with non-distinct required timestamps fails setup. The production queries’ equal-timestamp order remains unspecified.

### 7.4 Flood and FIFO qualification

F07/F08 retain the original flood amounts, maximum windows and real waits. Both use three persistent processes against the same owned queue; record per-process calls and the complete aggregate report set.

Replace the general FIFO claim with:

> Overdue-arm claims select the oldest eligible overdue row at that serialized claim. Priority-arm claims follow the incumbent priority/age order. Later priority work may legitimately precede older ordinary work on a law turn.

The original normal target’s older-row check remains in F07, where its construction makes that assertion meaningful. It is not promoted to a general FIFO law.

For an overdue-arm oracle, save the eligible candidate set while holding the same channel advisory key used for that claim. Commit times or parent log order cannot substitute for that candidate observation.

No exact process receives an assumed share of execution time. If the scheduler starves a child, report the failed participation/setup condition; do not pass it using another child’s claims.

## 8. Evidence, omission and custody contract

Every future result must bind:

- Exact base, witness commit and source diff.
- Interpreter/dependency identities and imported product paths.
- Actual child PIDs, startup/readiness times and per-process claim ordinals.
- Fixture tenant/channel and row IDs, lane classification, unique enqueue times, eligibility and window state.
- Invocation, stdout/stderr, exit status, assertion results and elapsed time.
- Query/row/transaction observations necessary to distinguish claim from commit.
- Owned resource identity, creation, permitted sessions, pre/post state and cleanup result.

An omitted process, channel, priority lane, failed/empty path, restart case, source query or observation field is **incomplete evidence**, not a successful case with fewer observations.

Independent positive controls establish that the real product path works with the same owned fixture. Independent negative and omission controls must redden their named observations. Do not replace the actual scheduler with a fair fake to make any case green.

A setup/import/resource failure is not an intended behavioral red. Red-first acceptance requires the named assertions to fail with a working fixture and real product path.

## 9. Remaining bounded readiness facts

No unresolved founder choice was found for R196/R212.

The exact remaining execution prerequisites are:

1. **Owned isolated database setup:** creation identity, collision refusal, applicable schema/migration set, bounded cleanup and required table/fixture grants.
2. **Actual child runtime:** interpreter, psycopg/product dependency availability and import provenance.
3. **Connection roles/context:** setup privilege versus runtime session privilege and tenant-context evidence.
4. **D03 mounting cure:** exact mount/router definitions and the design-door mechanism for focus, continuous guidance and announcement.

The inspected incumbent `DamperTest` setup calls `db_util.start_db`, uses its DSN and performs broad cleanup. This read does not prove unique resource custody or authorize that helper here.

The smallest next source act is a bounded review of the exact public database helper/setup definitions and required fixture schema/role dependencies, followed by a separately scoped runtime assignment. No automatic “apply every migration,” shared-container cleanup, Docker/worker219 retry or held-SQL execution follows from this proposal.

For D03, the smallest next act is the named design handoff. Known accessibility harm must be cured and witnessed before a complete D03 claim.

## 10. Other retained obligations

Original and first-erratum obligations remain unless explicitly superseded above:

- App comment corrections remain named; app source was not reopened.
- Architecture map regeneration at witness and product tips remains owed; no generator was run.
- Instrument/bypass ceremony for the incumbent test change.
- Design review, fictional DRAFT/word seating and accessibility-matrix references without proof promotion.
- Applicable bound/journey/living-loop/oracle, clone, CI, landing and stranger reproduction obligations.
- Independent witness maker, different product maker and nonmaker checking.
- FD2’s inbound-ID propagation through U5, short-clock retention/sweep limits and replay controls.
- FD3’s actual resolvable capability, OV1 link and re-admission lineage.
- OV4’s separate episode/page rule.
- FD1b’s lawful durable schema, transaction coupling, multiprocess/restart/recovery evidence and mandatory before-Phase-1 trigger.

Old shard numbers, timings, schema/index results and counts remain historical. They must be recomputed at the actual candidate where required, without weakening held boundaries.

## 11. Source and record manifest

### Complete record reads

Paths below are relative to P.

| Record | Bytes | SHA256 |
|---|---:|---|
| `briefs/CODEX-FD1-SETTLEMENT-ERRATA-INVESTIGATOR-2026-10-02.md` | 5,905 | `98842b9b393ab1d3101b127521f7c1416533b85818ce7638476a252ba6db90d7` |
| `investigations/fd1-front-door-PLAN-INV-4790/PLAN.md` | 43,857 | `feecb9ccceb103b5775616ad0e7930ea2966c518a61af2a7ae10eb95830e8a62` |
| `investigations/fd1-front-door-PLAN-INV-4790/PLAN-ERRATA-1.md` | 44,875 | `ac769cdb524a51c54447c449bed1b10c1c52df530556bf5e8525a6f090d4b2ef` |
| `doors/fd1-front-door-PLAN-DOOR-4803/REPORT.md` | 26,262 | `47859212a87733855c505269ca11496a9ab33d32ab41c9976d11e0632ee846aa` |
| `doors/fd1-front-door-PLAN-DOOR-4803/ERRATA-1-RECHECK-REPORT.md` | 14,794 | `e130b4febcbbcf55b20fd3fbd865cca695351a038fc1fbaf037f25602a12f3c3` |
| `briefs/r17-FD1-front-door-PLAN-INVESTIGATOR-4790.md` | 4,722 | `11c06e985d52a56315106060221f981b6c15e98c8186aba24bd63c82da980026` |
| `briefs/r17-FD1-front-door-PLAN-DOOR-4803.md` | 9,356 | `437f8029f798debbb467029e46cc9f984734d05f439b7d26fb4b853dcc59aff8` |

### Bounded ordinary records

Whole-file identities identify the containing record, not an assertion that its entire contents were read.

| C-relative record | Read boundary | Whole-file bytes / SHA256 |
|---|---|---|
| `exchange/SETTLEMENT-2026-10-01.md` | Part V, lines 118–175; relevant FD dispositions | 35,207 / `ad682ef82e4c0f3d21e317887605ef679f86b9aacb404f6627593b854507eecc` |
| `exchange/HANDOFF-2026-10-01-usage-limit-stop.md` | THIRD STOP C item 12, line 171 | 150,886 / `60ce5ec467ac1582a78c387753fd0735e70afad8135c7f6ca1227be128c00b05` |
| `exchange/RULINGS_2026-09-30.md` | Whole R196, R198, R201, R209, R212 and R232/R233; metadata excluded from display | 189,381 / `d166ef12aead954e13e977318f7f67b63bf74a920291e91ad8a64ca9aa0d1986` |
| `exchange/PRESUMED_RULINGS.md` | Bounded FD search; whole relevant PR225 and PR278 entries | 738,639 / `19843d08995ea403cb88e1db3a709cc3ea5b7ea82dc0eea23fc180caf716e623` |
| `exchange/PROVISIONAL_SETTINGS.md` | Bounded FD/setting search; PS16 row | 32,626 / `83e5cb83ccfb96ee8c3eef0e08681e2a7612f395f281394833db645c614d1323` |

LF-inclusive span identities:

- Settlement 118–175: 7,332 bytes; `74702b88063eab746bba4fc0e5d6af3c345a2054f7abc415a976452bfcc39d78`.
- Handoff 171: 1,387 bytes; `f4727a6614c815b8ce47447db94bbb9832225bf8ab0e93c186329c6c30af038a`.
- R196 plus hand reading 450–452: 1,833 bytes; `86da8bd2d908bf66ccf9656ab8af0d646c6cea15ae0fdb33b1d29a19c8ab6688`.
- R212 496: 1,094 bytes; `5ecfd8b6b521fde199cd2784bf35cffc5d4677e88bf7b966ccefbc8e49d9996f`.
- R232/R233 953–1001: 6,512 bytes; `6415355b2733884eba66adc5615a1bd516a513e6e6c12996e49107417dbe48ab`.

### Fixed main source

`origin/main` was read as `f05c1bc6be77437b03643cf3e9b7aac83a8eb36b`. All product reads used `git -C C show origin/main:<path>`.

| Repository-relative path | Inspected spans | Blob bytes / SHA256 |
|---|---|---|
| `packages/spine/intake/damper.py` | 1–115, 124–143, 411–424, 478–546, 726–1021 | 78,102 / `27ccc8febd7da386d3a5915c40009f9c81243988927bc394c6cd2f7de51f9a7a` |
| `packages/spine/intake/intake.py` | Whole 1–177 | 9,666 / `a824b638ede717a63996de2ae8636d4e2e7bf4467bdc7edb4ad92898928b2844` |
| `packages/spine/intake/worker.py` | 1–188, including complete queue readers and tick | 13,178 / `d9e504c85decadd2af58825673c0deea66c1a9a0bb5f03bd3fda9571cab9be4c` |
| `packages/spine/tests/test_damper.py` | 1–216, 537–576, 1134–1200, 1288–1391, 1678–1731 | 122,065 / `dafaaf70255c20f5b8178a98652375b7038d0bd00d782399cb6b3db14afb678a` |
| `packages/spine/tests/test_tenancy_guard.py` | 194–262, 603–680 | 40,962 / `005fefe6b04d05d8cea69f28dc20860b6000abbec1e37277fd10f3169cc2b40b` |
| `web/index.html` | Whole 1–12 | 327 / `8a0d2b445a0d2fdc913182177e01c7638f58c5be49e3bfc500ec71682618e8c7` |
| `web/src/SafetyLine.tsx` | Whole 1–17 | 766 / `8a8ad2f2b62f504bd3ebe1d570de3d46c6bb4a310d1ea7713281c05543ccfa17` |
| `web/src/ReportPage.tsx` | Whole 1–239 | 8,878 / `4e7012b1d368474ae382bfda8479bac7535230438bf59b5a4e1a1e7436e78c51` |
| `3_Engineering.md` | Complete applicable E2.1/E2.2, E3.5–E3.8, E8.9/E8.11, E11.1 and E12.1 clauses with Check/Why | 261,483 / `e305f312586468e3c459ac0142d92be40b5b572e233cb4dd5fe34ce9b2d7a82e` |

Two large display batches were truncated. Their load-bearing omitted source spans were reread in smaller batches. An overbroad `alternat` register search also matched unrelated “alternative” prose; those matches are excluded from evidence, and the search was replaced with bounded FD/setting/alternation terms. No held source or runtime was opened.

## Stop

The finite successor specification is returned for preservation and a **different plan door**. Runtime custody, the D03 engineering cure and actual implementation/witness evidence remain owed. I do not accept this erratum and will not make or judge the FD1 witness/product it prescribes. All holds remain in force.