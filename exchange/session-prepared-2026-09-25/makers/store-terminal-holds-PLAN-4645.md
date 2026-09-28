*Landed copy: 5 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

# Store terminal holds — source-only independent plan 4645

Date: 2026-09-28. Author: independent checker/planner 4645, GPT-6 Astra high. No subagents. **Report-only, T2, near terminal authority/person-risk; no implementation, admission, founder fork ruling or landing signature.** The smaller existing store law is independently implementable. The present evidence supports a bounded engineering plan, not a GREEN store witness or a concurrency proof.

## 1. Exact boundary, source and orientation

Assigned and sole checkout W3: `~/.codex/worktrees/records-part14/Libration AI Platform`. I preserved the previous `codex/preflight-word-docket-bypass-4645` branch and selected the new `codex/store-terminal-holds-plan` at the verified local `origin/main`. No fetch, remote operation, checkout elsewhere, new worktree, source edit, migration application or runtime fixture. The local branch selection required ordinary filesystem permission and was granted; no automatic approval rejection occurred in this task.

Exact source and local tracking ref, reproduced at final inspection:

```text
$ git -C '~/.codex/worktrees/records-part14/Libration AI Platform' rev-parse HEAD origin/main
ac26388c7d8173a6d0942dbbfb351a58ace913b3
ac26388c7d8173a6d0942dbbfb351a58ace913b3
$ git -C '~/.codex/worktrees/records-part14/Libration AI Platform' branch --show-current
codex/store-terminal-holds-plan
$ rg '^CARD_SHA256' 3_Engineering.md
CARD_SHA256 = "e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a"
$ shasum -a 256 1_Vision.md
512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21  1_Vision.md
$ git -C '~/.codex/worktrees/records-part14/Libration AI Platform' status --porcelain=v1
[empty]
$ git -C '~/.codex/worktrees/records-part14/Libration AI Platform' diff --stat
[empty]
```

Card §0 was read first. START_HERE, the Codex adapter and THE_HANDOFF §8 command/record discipline were consulted; THE_LAWS remain binding. No hold-close/vault, .env, sheets, sealed/founder investigative lanes, DOSSIER/ANSWERS or held verifier/legacy-helper exercises were used. All authored output is in this task's scratchpad report/artifacts. No source/canon/guard/ledger/admission bytes changed. The complete prior `doors/late-not-campus-REVIEW-4645.md` (161 lines, 31,043 bytes) was read as dependency context, not promoted to current-source proof. Its larger missing late-disposition obligations remain missing.

The source manifest checks 31 named files byte-for-byte against `git show ac26388c:<path>` and records SHA256, line and byte counts. It also hashes the brief and prior report. This is identity evidence, not a claim that every line of those 31 files was read. The targeted source ranges actually inspected are identified below and in the audit. The immutable source is local current main as specified, not the primary checkout's possibly stale files.

## 2. Acceptance and existing authority, with no silent reinterpretation

Whole `exchange/CAPABILITY_LEDGER.md:296` at this source:

> | R-S7b.store | refusal | The store itself refuses a terminal while an audience is owed (I1) or a notice is live (I5). It does not today, and `test_console_holds::Holds::test_TWO_OF_THE_FOUR_HOLDS_ARE_ADVISORY_AND_THE_STORE_LETS_A_CARD_PAST_THEM` pins the gap. Whether it is owed is map §5 item 7. Migrations' CHECKs are the hand's side (ruling 100), so a presumed ruling may supersede this row | — |  | n/a |  | RED |

Map §5 item 7 (`exchange/investigations/capability-map-INV-4526.md:638` onward) names the stale CHECK's pending-proof extension and the I1/I5 terminal CHECKs, with the old “migration with a ruling attached” formulation. It bears on AC-1 and S7b. This historical uncertainty is not a present requirement to wait for a new founder decision about migration engineering.

Exact current ruling 100 (`exchange/RULINGS_2026-09-25.md:5–6`) reserves changes to promises/refusals to people, real-world reach/data/money, governance, sealed set and never-line to the founder. Engineering *inside* those promises—including data shapes, refusal classes, lock strengths and migration CHECKs—is the hand's, recorded the same day as a reversible presumed ruling and never waiting. That authorizes an accountable hand to choose the implementation of this already owed refusal. It does not authorize me to write a presumption, change a promise, rule a held fork or admit this row.

A further relevant existing record must not be omitted: ruling 102 and **all five fields of PR-11** (`exchange/PRESUMED_RULINGS.md:354–366`). PR-11 asks the store to refuse an unserved audience seated at `resolved_pending_proof` and approval there, says the next migration extends 0003's CHECK, gives ruling 100/model agreement as reasoning, names a later migration as reversal cost, and gives the reversal clock. This is already a recorded engineering disposition. Its proposed SQL mechanism is imprecise: a row CHECK naming another base cannot inspect newly inserted audiences or a notice's changed state. Implementing its intended cross-table refusal with triggers is engineering; claiming a row-only CHECK accomplishes it is false.

Do **not** mechanically add pending-proof to every four-terminal list. The authoritative model deliberately permits a live emergency overlay at pending-proof and on a reterminalization back to pending-proof. Broadening the overlay CHECK would reject those legitimate states and change the state-dimension behavior. The stale extension in the map and the exact PR-11 seating/approval intent must be kept distinct. This first slice need not change 0115's stale CHECK or decide a wider terminal taxonomy.

The accountable hand's eventual record should name the implemented predicate and its exact scope, not say “the whole I1/I5 model is now in the database” or simply “all terminal CHECKs complete.” This report leaves the ledger **RED and unchanged**.

## 3. What is actually enforced today

### 3.1 The model and canon

`packages/spine/statespec/explore.py:34–83` makes the distinctions explicit:

- **I1:** `protect_complete` implies every seated audience is served or discharged. It is unconditional in base; it is not merely an entering-terminal test.
- **I5:** a base in `TERMINALS` implies obligations met, no in-flight notice and no stale/open escalation condition in the model.
- `TERMINALS` in `statespec/model.py` is exactly `resolved`, `closed_unverified`, `closed_not_campus`, `merged`.
- `NOTICE_IN_FLIGHT` is exactly `approved`, `dispatching`, `notice_active`.
- I3 forces `resolved_pending_proof` and `resolved` to have `verified_resolved` plus `protect_complete`.
- I6 forbids a live notice beside `protect_complete` in **ACTIVE**, while allowing the correction lifecycle in `reopened_for_correction`. It is a separate property.
- I7 binds `prior_terminal` to the reopened state; `merged` is not reopenable.

ARCHITECTURE §5.9, especially lines 1420–1530, supplies the promise: a discarded draft does not discharge a person-facing duty; serving means a dispatched notice reaching an honest lifecycle end, while discharge is a named human's per-audience determination and seal. Late not-campus G-1 additionally requires corrected final telling, disposition-human discharge, vendor ending, high-need/accepted last-inch disposition, reporter telling and proof. G-2 requires actual transfer/resolution of merge obligations, not deletion. G-4 preserves post-terminal correction, including wrong-verdict return. X-11 remains a separate per-terminal proof obligation. None of these larger obligations disappears because a tuple passes this narrower store check.

### 3.2 Present database

Read migration 0003, later targeted migration inventory, 0115 and 0116. Existing `spine.cards` CHECKs enforce overlay versus the four terminal bases, verified/protect requirements on the resolved path, the honest `closed_unverified` resolve value and prior-terminal discipline. Migration 0115 adds `stale_blocks_terminals` over the four terminals and the boolean `stale_pending` only. It does not inspect `escalation_tasks` and excludes pending-proof.

0003's own header explicitly leaves cross-table discharge/terminal-clean/guiding invariants to the orchestrator, proposing deferred triggers later. Audiences have a status vocabulary and the discharged-name/reason CHECK; notices have their state/approval/content requirements. The later user-defined trigger directly on notices found by the targeted inventory is 0106's signed-content immutability guard, not terminal cleanliness. The graph RI hardening reaches foreign keys; it does not constrain audience status or card/notice consistency. No I1/I5 cross-table card/audience/notice constraint was found in the current migration set, which ends at 0125.

A direct SQL `UPDATE spine.cards SET base='closed_not_campus'` over an otherwise lawful preterminal card with `stale_pending=false`, no live overlay, an unserved audience and/or a live notice satisfies the existing card row CHECKs. The same gap exists for child insertion/update after a terminal: no cross-table trigger revisits the card. **This is a source-derived admitted shape, not a direct SQL runtime reproduction in this review.** No claim of observed admission is made.

I5's full escalation meaning is already wider than the database boolean CHECK. `_real_state` uses `stale_pending OR EXISTS(open escalation_tasks)`. `_open` in `escalation.py:315–343` atomically inserts task, stages seal, and sets the boolean; resolution at 347–390 mutates a task then conditionally clears the boolean. A direct inconsistent task/flag write is outside the new audience/notice fence. Do not rename a full-I5 claim to make that residual disappear. The bounded ledger wording here concerns owed audiences/live notices, and the final evidence must state the residual separately.

### 3.3 The historical “gap test” is no longer a store probe

`test_console_holds.py:779–858` preserves its original name and history, but its appended 2026-09-24 correction and live assertions now expect **HTTP 409**. It seats an unserved audience and live notice, calls the normal early not-campus endpoint, checks both hold counts in the refusal, checks that the reason is not echoed, and checks that base and disposition staging are unchanged. This is the real-state engine cure. No CHECK was added. The test does not bypass the engine with an ordinary SQL terminal write and therefore cannot establish or invert the database property by itself.

Keep that existing test and all its assertions. Add separate store-level red-first witnesses. Append an accurate explanatory correction if touching its historical commentary; do not delete or rename it to pretend an independent store witness existed already.

## 4. Actual writer and lock inventory

I searched production Python/SQL under `packages`, `tools` and `scripts` for card/audience/notice INSERT/UPDATE/DELETE/TRUNCATE writes, and followed the actual terminal action call sites. This is a scoped source inventory; it is not a proof against arbitrary dynamically constructed SQL, migrations written in future, direct clients or privileged actors.

| Writer at current source | Actual behavior / present lock order | Consequence for this unit |
|---|---|---|
| `route/apply.py::_real_state`, `commit_action`, `_write` (81–115, 300–334, 391–420) | Own transaction, or nested savepoint; card `FOR NO KEY UPDATE` first, then ordinary audience/notice/open-task reads. Writes all five scalar axes by CAS and any appended audience slots; stages the action event in the same transaction. Refusals raised after the inner read-only transaction exits so an outer caller retains the lock. | Keep engine guard and CAS; DB fence is additional mandatory enforcement. The docstring's universal “every mover holds this lock” is too broad given draft/notice writers below. |
| `triage/ratify.py::dispose_not_campus` (380–437), console endpoint | Only implemented normal early not-campus performer. Initial base read, then engine rechecks expected base/whole tuple under lock and stages `report.dispositioned`. Endpoint already catches ValueError and IntegrityError. | No new late endpoint or action authority. Existing refusal remains; stable DB constraint errors must render without SQL/detail leakage. |
| `worker.py::_terminal` (1477–1576) | Active verified/protect-complete cards use `resolve_pending_proof`; then existing proof/export/verification path; `seal_proof`, `reterminalize` and `reopen_verdict_error` each enter `commit_action` with its card lock. Export/verification precedes the terminal write and is not one long card-locked transaction. | Store fence must work regardless of the earlier candidate scan/proof timing. Do not move proof/provider work under the lock or exercise held verifier issues in this slice. |
| `notify/correction.py::reopen_for_correction` (108–166) | Engine changes base/prior together, retains resolve/protect and stages human reopen. | Must remain usable to open legitimate correction lifecycle. |
| Model `late_not_campus`, `merge`, `close_unverified` | Declared actions; production call-site search found no full performers for these terminal acts. Generic engine can be invoked, but that does not build their full contracts. | Do not report missing performers as built because a DB predicate now accepts/rejects a row. Test final-state shapes without inventing performers. |
| `notify/draft.py::assess_and_draft`, `_estimate_and_guide` (57–194) | Assessment commits independently; slot-0 INSERT can be its own autocommit transaction; guiding CAS comes later, then composition in another transaction. No parent lock around the slot insertion today. | Concrete prerequisite: short parent-locked transaction around slot insertion and applicable protect-axis transition; avoid holding it across assessment/model work. Re-read lawful base/protect before seating; a lost race must refuse, not leave owed debt beneath a completed/terminal card. Keep existing snapshot/orphan limitation explicit. |
| `notify/compose.py::compose_notice` (494–560) | Transaction, assessment/template checks, inserts draft and seal. No parent lock. | A draft is not flight and must not be relabeled a duty ending. If the DB trigger touches a parent for this insertion, obtain parent first in the producer too. Preserve signed content guard. |
| `notify/compose.py::record_approval` (772–856) | **Notice lock first, then card lock**; checks live span, completed active protect, reopened correction-only status and discharged slot; approval INSERT + notice CAS + seal atomic. | Must coordinate its order with lifecycle, reassess, parent-first discharge/confession and new trigger. Do not “fix” only the comment or remove the existing notice CAS/approval atomicity. |
| `notify/lifecycle.py::_end_notice` (219–390) | Notice CAS first; possibly approval clear/delivery ending; audience served UPDATE; then `complete_protect` enters card-locking engine. Resolve/expire serve; rejected/withdrawn drafts do not; discharged slots never rewritten served. | Move parent lookup/lock before notice CAS and child updates, within same existing transaction. Re-read/reassert notice identity/state after parent lock. Preserve held-row suppression, reasons, actor, and all seals. |
| `notify/reassess.py::reassess_notice` (191–223) | Approved notice CAS to pending approval first, then card-locking completion; pins previous approval. | Same short parent-first order required; keep assessment work outside and keep baseline-approval CAS. |
| `protect.py::discharge_audience` (117 onward) | Already card first; audience CAS requires unserved and no in-flight notice; named reason/human + event and completion in one transaction. | Preserve; integrate with the DB's parent serialization convention and test against reordered approval/endings. Do not infer that this is G-1's same-disposition-human contract. |
| `notify/confession.py::compose_and_approve_confession` (439–583) | Outer transaction; engine takes card lock first and atomically changes completed active protect to guiding + appends owed slot. Reopened path uses frozen slot, preserves protect. Pre-track fallback INSERT still exists under retained parent lock. Then compose/approval nested. | Preserve atomic reopening and frozen audience semantics. No new outsiders ruling, extra audience, word change or type-helper work. Lock audit must include nested approval after the standardization. |
| `notify/send.py::run_send` (650–687), `_activate` (1049–1067) | Short notice-state transaction moves approved→dispatching with seal, then other work; `_activate` can be a standalone statement moving dispatching→active. No parent lock in those snippets. | These are live→live, but parent serialization must still be coherent if covered by the DB child triggers. Parent-first only around the database transitions, never around wire calls or lease heartbeats. Preserve delivery/lease semantics. |
| Notice instruction / correction id / expiry edits | `console_api.py:2008`, confession 581/1386 update content or metadata, not base/status/flight classification. | Do not acquire new parent locks for irrelevant payload-only edits merely because they use the same table. State/key trigger predicates should be explicit. Existing content law continues independently. |
| Other card writes | Intake inserts received; pipeline writes understanding/triage_review; `walk.py:218` performs model-derived understanding→triaged CAS; app overlay contact-attempted and triage handoff release; escalation boolean writes. | No additional actual terminal SQL writer found here. Card-side final consistency checks must nevertheless cover direct INSERT/UPDATE, not a whitelist of known methods. |

This is a shared transaction dependency, not a need for a general workflow framework. A only-card UPDATE trigger would still let later child writes violate the predicate. A Python helper alone would still leave ordinary SQL unchecked. A deferred read-only check on each table without serialization can let two transactions each see a lawful old half and both commit an unlawful combined state. A parent `FOR NO KEY UPDATE` does not make ordinary child FK insertion wait merely because it references the parent: the existing foreign key is not the required mutual-exclusion protocol.

## 5. Recommended smallest faithful useful cut

### 5.1 Named contract at transaction commit

Implement a **stored-state invariant**, never a new terminal performer:

1. For any card with `protect='protect_complete'`, no audience with the same tenant/card identity may remain `unserved` (exact I1).
2. For any of the existing four `TERMINALS`, no such audience may remain unserved and no notice may be in `approved`, `dispatching` or `notice_active` (the audience/notice portion of I5).
3. To implement the already recorded PR-11 intent, `resolved_pending_proof` also admits no in-flight notice. I1 plus existing I3 already excludes its unserved audience. **This does not add pending-proof to overlay or stale terminal CHECKs.**
4. Trigger every relevant parent and child mutation, in either order, and validate the final transaction state. A terminal INSERT followed by owed child INSERT is as invalid as a terminal UPDATE. Child status reset to unserved and notice state change into flight after a terminal must refuse too. A reparenting/key change must validate both old and new parents rather than escape via identity movement.

The first slice does not claim new enforcement of full I6, open escalation rows independent of their flag, service/discharge provenance, G-1/G-2, shield membership, task transfer, X-11, reporter telling or real-world delivery. Keep those as explicit dependencies rather than silently calling them satisfied. A simpler four-terminal-only check would satisfy less than the already explicit I1/PR-11 law and could not claim this complete recommended cut.

### 5.2 Database mechanism and serialization

Use **one new append-only migration**, numbered by the landing hand after the actual then-current migration tip (0125 here; do not reserve 0126 blindly). Do not edit 0003/0115 or put a table-reading function in a CHECK and call it a cross-table constraint. Use deferrable constraint triggers checking final current rows, plus mandatory parent serialization at child mutation time.

Recommended concrete bounded mechanism: a small internal card-row revision column (for example `holds_revision bigint NOT NULL DEFAULT 0`, name chosen by maker) which child state/key mutation triggers increment on the affected parent(s). This is a serialization write, not a business state, authority grant, person identifier, event, proof counter or optimistic API token. It need not enter exports or UIs. It removes the hidden assumption that a parent row merely locked, but not changed, invalidates an older transaction snapshot. All relevant parent/child writes then contend on an actual common parent tuple version. Direct terminal writers already UPDATE that tuple; child INSERT/UPDATE/DELETE of relevant identity/status/state must also touch it. Parent final-state trigger includes these revision changes. Avoid recursion: the final checker reads only and never writes children or bumps revision.

This one-column mechanism is a proposal to be proven, **not tested PostgreSQL implementation supplied by this report**. A maker may offer a smaller no-column mechanism, but must establish its snapshot behavior and supported isolation boundary. Merely saying “FOR UPDATE” or “we use READ COMMITTED” is not evidence. If choosing to refuse unsupported isolation levels, enforce that at the DB fence itself and document it; the engine alone does not impose such a boundary today. `notify/dispatch.py:215` already has its own READ COMMITTED requirement, but that does not constrain arbitrary ordinary SQL to these tables. Do not borrow that local fence as a global database guarantee.

Required details of the recommended mechanism:

- Before a relevant child modification, serialize its parent; for changes of parent identity, process old/new keys in a deterministic order, deduplicated. An existing child UPDATE obtains a child row lock as part of executing the statement; DB-trigger parent serialization alone therefore cannot promise a universal deadlock-free order. The production parent-first refactor below supplies the normal-path order; unusual direct multi-card statements may receive an ordinary transaction abort. They may never commit an invalid state.
- A fresh lookup for notice→card is not authority. In production, read identity, acquire the parent lock, then re-read/lock the notice and reassert tenant/card identity and expected state before mutation. If identity moved, refuse/retry the whole short transaction, not write under the wrong parent lock.
- Deferred checker rereads **final** card, audiences and notices. Do not check the saved NEW row image as if it were the final state: the transaction may legitimately reopen/complete/discharge before commit. Cover both old and new parents for child key movement. Missing/hidden parent on a would-be child write must fail closed, not be treated as zero duties; ordinary FK semantics remain in force.
- Use explicit tenant + card predicates, invoker security, fixed/schema-qualified SQL, and existing privileges. Do not add SECURITY DEFINER, disable RLS, widen a grant, change tenants' visibility or echo human reasons/notice contents in errors. Child tenant and parent tenant must agree; the existing card FK alone names card_id, so cross-table lookup cannot simply trust the child tenant. Audit historical tenant mismatch and test missing/wrong tenant contexts.
- Stable constraint identity and a suitable integrity SQLSTATE (e.g. check_violation) should support safe error handling and precise tests. Transaction failure must roll back state, revision and staged events together. The ordinary not-campus API already catches IntegrityError; ensure its `_a_refusal` mapping returns a value-free hold message for the new names, not a DB tuple or context dump. Test the outermost commit boundary, not only the nested engine savepoint.
- Keep the existing immediate scalar CHECKs, FKs, signed content immutability, engine guards and CAS predicates. A deferred cross-table check complements these. It does not make immediate scalar CHECKs deferrable.
- Do not silently assume the graph RI hardener covers new user triggers. Declare/catalog-test whatever ENABLE ALWAYS posture the new triggers use. Even ALWAYS is not hostile-owner protection; see §9. No destructive replication-role exercise is proposed here.
- Verify behavior under READ COMMITTED and an older REPEATABLE READ snapshot, plus SERIALIZABLE where supported. If a snapshot transaction must abort on serialization, that is a lawful refusal with full rollback, not a failed invariant. The door must show which SQLSTATE/outcome actually occurs. Do not claim higher isolation safety from reasoning alone.

I prefer the explicit small parent serialization write to an undocumented isolation limitation or a new general lock service. No new lock table, task framework, provider transaction, cross-card workflow or event vocabulary is needed. Counter overflow, trigger return values, column grants/SELECT-star consumers and trigger recursion must be checked during implementation; an exhaustion error must fail closed rather than wrap. No runtime validation of those details occurred here.

### 5.3 Narrow writer prerequisites, and cut order

Refactor only the short state-changing transactions identified above to **parent first → notice/other child → audience → final checks**, with deterministic child ordering where multiple existing notices/audiences are touched. No transaction may acquire a notice, then wait for the card while an ordinary peer holds that card and waits for the same notice. Keep existing methods and named refusals; this needs at most a small shared parent-lock routine, not a new service layer.

At minimum, coordinate `record_approval`, `_end_notice`, reassessment's approved exit and initial audience seating. Composition and send state transitions join the same convention when their relevant child writes invoke the DB parent touch. Audit existing parent-first engine, discharge and confession callers and retain their semantics. Do not broaden provider-facing work into the locked regions. Confession's newly inserted notice belongs to its already-held card transaction; reentrant use is fine but must be tested, not assumed from a comment.

A realistic delivery can be two independently checked commits in one unit: (A) bounded writer-order/atomic-seat prerequisite with ordinary lifecycle concurrency tests and no enforcement claim; (B) red-first direct-store witnesses followed by migration and upgrade tests. If delivered separately, (A) is useful but **R-S7b.store remains RED**. Do not land a partial card-only trigger and label it the completed refusal. Source-level prerequisites should precede enabling the DB fence in an upgrade; the migration itself must still be safe against ordinary SQL that never calls Python.

## 6. Proposed touched files, including the bounded reasons

These are proposed edits only; all remain unchanged now.

| File or bounded family | Intended change |
|---|---|
| New `db/migrations/<next>_...sql` | New parent revision (if chosen), child serialization/consistency functions/triggers, final-state deferred checks, explicit trigger posture, existing-row audit and migration ledger entry. No rewrite of old migrations. |
| `packages/spine/notify/compose.py` | Parent-first short compose/approval transaction order; preserve approval artifact, snapshot binding, CAS, rejected/discharged/reopened checks. |
| `packages/spine/notify/lifecycle.py` | Parent-first before notice ending; preserve served/discharged distinction, held-row disposal and seal atomicity. |
| `packages/spine/notify/reassess.py` | Parent-first around only the approved exit/completion transaction; preserve baseline-approval CAS. |
| `packages/spine/notify/draft.py` | Atomic parent-locked slot and applicable protect transition, rechecking current span; no model/provider call under lock. Preserve assessment history and explicit failure on lost terminal race. |
| `packages/spine/notify/send.py` | Parent-first around only notice state transitions covered by trigger; no lease/type helper change, no send authorization change and no wire held under card lock. |
| A narrowly placed parent-lock helper, if duplication warrants it | Transaction-scoped cursor helper only; existing module placement or one small store helper chosen explicitly. No separate lock registry/framework. Must neither start a hidden transaction nor silently lose the lock before the child write. |
| `packages/spine/route/apply.py`, `protect.py`, `notify/confession.py`, `notify/correction.py` | Audit/reuse existing parent-first transactions. Edit only if integration or accurate comments require it; no model action or actor authority changes. Do not list these as necessarily rewritten when their current ordering already suffices. |
| `packages/spine/api/console_api.py` | New constraint names in existing safe refusal translation only if required; test deferred-commit exception boundary. No new terminal route. |
| New `packages/spine/tests/test_store_terminal_holds.py` | Direct-store invariant, same-transaction, reverse-child-write, tenant, upgrade and two-connection functional witnesses. Real fixture ownership/cleanup, no mocks as database proof. |
| Existing `test_console_holds.py`, `test_lifecycle.py` and relevant narrow draft/reassess/send tests | Keep every existing assertion; add/order-specific regression controls. Append historical clarification if needed. Fixture repairs only by explicit lawful setup, never disabling triggers or changing expected truthful behavior. |
| `db/apply_harness.py` only if its established catalog gate needs an additive check | Verify new triggers/column/function posture without weakening RLS, sealed-store or existing gate logic. Full fresh apply stays required. Do not entangle a new destructive security harness. |

No required changes to canon, model action vocabulary, generated transition table, guard allowlists, capsule/proof helpers, lexicon, high-need task schema, work-order ports, reporter capability contract, capability ledger or its status. The accountable hand's same-day implementation rationale is a separate record act; this planner does not author or approve it.

## 7. Upgrade ordering and historical rows

1. Before coding the fixture, record the ordinary pre-witness in §8, exact source, predicted layer/outcomes and rollback/cleanup ownership. The test must be able to distinguish engine refusal from DB refusal.
2. Establish parent-first production transactions and their genuine functional tests. No blanket retrier around external sends and no global lock.
3. New migration runs in one controlled transaction. Acquire the needed locks on cards/audiences/notices in a documented consistent order **before** the historical audit/enforcement installation, so a writer cannot create a violation between audit and trigger activation. The actual lock mode/downtime budget must be stated by the maker; do not claim an online upgrade without evidence. No external deployment here.
4. Inspect existing rows for exact I1, four-terminal audience/live conditions, PR-11 pending-proof flight and tenant/parent inconsistency. Run with visibility sufficient to audit the whole fictional database; no RLS-limited “zero violations” accepted as global proof. Report counts/identifiers appropriate to the fictional fixture, never sensitive contents. This report has not queried any stored rows, so there is no present claim that existing data is clean.
5. **Invalid history aborts the migration with a named diagnosis.** It must not serve/discharge audiences, withdraw notices, rewrite terminal bases, invent human names/reasons or delete proof. Reconciliation is a separate disclosed act using truthful available machinery or a real authority decision where needed. An append-only migration does not make a false data repair lawful.
6. Install the new column/functions/triggers atomically, explicitly name final predicate and posture, and record the new migration normally. A trigger's existence does not retroactively validate old rows; the explicit audit is indispensable. Preserve old file hashes and existing constraints.
7. Witness fresh full ordered migration application; a valid pre-migration fixture upgrades and remains valid; deliberately invalid **fictional ordinary tuple** at prior schema makes the new migration fail atomically without leaving a half-enabled fence or changed data. Historical invalid fixtures must be built against the prior schema, not by disabling final triggers. Reapplying after an authorized truthful repair is a new measured act, not a test helper hiding the original failure.
8. Restoration/application order and any function restore grants remain the existing harness's responsibility. New trigger posture needs explicit catalog evidence after fresh apply; do not assume the old RI event trigger installs it. No grant broadening.

## 8. Meaningful pre-witness, red-first functional tests and independent door

### Pre-witness, stated now before any acquired fixture

**Ordinary property:** an ordinary SQL client permitted to update its own fictional tenant's cards cannot COMMIT a terminal with stored unserved audience or in-flight notice, and cannot introduce those child states beneath an already terminal card. The refusal is at the database transaction boundary, independent of `commit_action` or a UI warning. Existing legitimate endings/reopen/return remain usable and truthful.

**Predicted old-source contrast (not executed here):** current early not-campus endpoint with debt/live notice returns engine 409; direct SQL terminal update with identical held children and otherwise legal scalar fields commits because the database lacks the cross-table fence. Likewise direct child mutation after a clean terminal can violate the predicate. A final-state assertion plus named SQLSTATE/constraint and staging rollback distinguishes future database refusal from another guard, missing privilege, malformed fixture or connection failure.

**Fixture ownership plan only:** future maker/checker use their assigned unique SPINE_TEST_WORKER before imports, record own-container absence before start, register cleanup before acquisition, capture the actual anonymous volume after start, run only their fixture process, and verify container AND captured volume absent afterward. The existing helper's start performs removal, so absence must precede invoking it. I acquired nothing and did not call it. No Docker command, migration, test or runtime process was needed for this source-only plan.

### Red-first test families

Each future test asserts the intended final property on old source and should fail for the actual missing fence; do not write a “green gap test” asserting that unsafe admission is good. Preserve old-source logs/exit status and then run identical witness code on final source. Use savepoints/owned throwaway fixture as appropriate and explicitly distinguish statement execution from outer COMMIT.

1. **Each terminal, each independent cause:** four existing terminal bases × audience-only and live-notice-only, with all other scalar preconditions legal. Include each of approved/dispatching/notice_active. A combined case alone can let one arm be missing. Test direct card INSERT/UPDATE and no staged terminal seal surviving failure.
2. **Reverse mutation direction:** clean terminal followed by new unserved audience; served→unserved reset; draft→approved; direct insertion of in-flight notice with a lawful approval/reference setup. Existing notice checks must not be the reason the fixture goes red. Identity movement checks old and new parents. Counts above one defeat singleton/vacuous logic.
3. **I1 and PR-11 independent legs:** nonterminal completed protect cannot acquire an unserved slot; pending-proof cannot acquire owed slot or live notice. Active confession that reopens protect to guiding and seats the slot in one transaction succeeds. Do not prohibit live notices on reopened/protect-complete/frozen served slots.
4. **Transaction-final semantics:** child ending/discharge and lawful terminal in one transaction succeed; terminal plus reopened correction plus legitimate child updates in a final lawful state is evaluated as such where existing immediate scalar CHECKs permit the sequence; an invalid final state fails even if a saved intermediate row looked lawful. Explicit `SET CONSTRAINTS ... IMMEDIATE` is a stronger early-check request, not a bypass. Nested savepoint success must not be misreported as outer commit success.
5. **No false service:** withdraw/reject every draft leaves audience unserved, card guiding and terminal refused; withdraw_approved ends flight but does not serve the audience; resolve/expire of a dispatched notice serves it; a previously discharged slot stays discharged. Multiple notices/slots: only final obligation/flight clearing allows completion. Zero-audience determination remains an actual named operator path for protect completion, not a trigger-invented assertion that nobody was affected.
6. **Legitimate terminal/reopen controls:** clean early disposition; clean scalar shapes for resolved/closed_unverified/merged; named reopen from each REOPENABLE state; frozen-slot correction while protect remains complete; return to each prior terminal only after all correction notices are terminal; return to pending-proof with live overlay permitted; wrong-not-campus verdict return to triaged is nonterminal and may retain holds as model allows. Merged remains non-reopenable through the normal API. Do not construct a fake late/merge performer to claim full G-1/G-2 success.
7. **Other laws remain:** live overlay/stale boolean still block the four terminals; verified/protect requirements and prior-terminal CHECKs unchanged; pending-proof overlay allowed; ordinary node/tenant/shield surface access unchanged. Open-task/flag mismatch is separately reported as outside the new I1/notice fence, not accepted as complete-I5 proof.
8. **Two-connection ordinary concurrency, both acquisition orders:** terminal versus new audience, terminal versus approval/live notice, protect completion versus audience_added, approval versus discharge, approval versus reject/end, reassessment versus completion, last two obligations ending at once. Use events/barriers around actual lock acquisition, bounded timeouts and collect both connections' results; no sleeps offered as ordering proof. Witness the final committed invariant and no orphan approval/event. Expected loser may wait then refuse/re-read or serialize-abort; an unexplained deadlock on the normal parent-first paths is a defect, not a green concurrency witness.
9. **Isolation and rollback:** older snapshot before competing child write, READ COMMITTED and REPEATABLE READ at least; verify either complete invariant or genuine transaction abort, never a stale successful commit. Test affected parent writes/CAS and rollback of revision + staged rows. If SERIALIZABLE is supported, record its actual abort behavior separately. This is a functional two-client test, not a hostile security/infrastructure fault harness.
10. **Tenant and privilege controls:** actual `spine_app` role with correct tenant, absent tenant, wrong tenant and ordinary matching/mismatching parent identities; same-tenant bad tuple must fail for the new invariant, not simply for permission. Fixture-owner ordinary SQL should also meet the trigger unless using capabilities explicitly outside the threat boundary. No new grants or role manipulation attacks required.
11. **Migration controls:** prior valid/invalid data and fresh ordered apply as §7. Catalog confirms correct trigger tables/events/deferral/posture and unchanged old constraints; behavioral tests remain primary. No unit test that merely reproduces the implementation string substitutes for a real transaction witness.
12. **API/worker error behavior:** new named IntegrityError at the actual commit boundary yields the existing value-free 409/hold behavior on affected normal paths; no response says success before commit. Worker per-card handling must keep honest held state on failure. No sensitive DB detail/SQL context in UI. Existing engine 409 remains independently tested.

### Door obligations

A checker who did not implement the unit must read its full account and final diff, reproduce the direct-store old-source red and final-source green, independently choose ordinary reverse-write and both-order concurrency controls, inspect all shared writers/locks and transaction scopes, test historical upgrade refusal, and preserve every error/limitation. Exact source and fixture resource ownership must accompany results. Check all prior tests retained; no convenient skip, trigger disable, privileged fixture repair, role/grant expansion or changed terminal vocabulary. Full fresh DB apply and required suite/gates belong to the implementation landing, not to this read-only plan. This task ran none and supplies no green stand-in.

Existing relevant tests to retain include console holds' last-two-obligations concurrency, `test_lifecycle`'s approval/discharge both-order controls, draft-disposal and confession/reopened controls, statespec pending-proof/reopen tests, and terminal organ's return-to-pending-proof and wrong-verdict controls. Their existence is source evidence only here; none was rerun. Held verifier behavior is not to be exercised or repaired merely to obtain this fence's evidence.

## 9. What this would prove, and what it would still not prove

If implemented and independently witnessed as above, the narrow claim is: **with the installed schema/triggers in effect, ordinary tenant-scoped transactions cannot commit the named inconsistent card/audience/notice tuple.** The claim covers direct ordinary SQL as well as application writers and includes the tested isolation/concurrency envelope. Today that is a proposal; concurrency and upgrade outcomes remain unmeasured.

It is not hostile owner/superuser protection. An owner/superuser can change/drop/disable schema machinery or rewrite functions; no claim that a trigger defeats that actor is made. Existing `db/apply_harness.py` explicitly states its tripwire ceiling, and ENABLE ALWAYS does not remove it. I did not run hostile, destructive, replication-mode or security fault tests.

There is also a **non-privileged semantic ceiling**, not just an owner bypass: the existing `spine_app` grants permit same-tenant INSERT/UPDATE. A stored-state check does not authenticate whether a writer falsely wrote `served`, or supplied a discharged name/reason without a matching honest sealed act. The current discharge row CHECK binds field presence, not an independently verified actor ceremony. It cannot prove someone was told, that the named human made the act, or that a corrected final update happened. Ordinary product methods and their seals retain those obligations; additional provenance enforcement would be another explicitly scoped design, not a silent claim of this one. Deleting/reparenting duties must not be called transfer; actual normal-role DELETE is absent, but update/provenance ceilings remain.

Likewise, passing the stored tuple says nothing about vendor cancellation, accepted last-inch transfers, real high-need reach, reporter telling/appeal, shielded access or per-terminal export validity. The late preflight remains facts-only. The larger late-not-campus review's missing obligations, shared type-helper hold, proof hold and founder-reserved promise questions remain exactly where they were. They do not prevent implementing this already owed refusal, and implementing it does not discharge them.

## 10. Commands, artifacts, errors and release

Raw exact argv/cwd/exit/stdout/stderr for 21 final source-audit commands:

`makers/store-terminal-holds-PLAN-4645-artifacts/source-audit.jsonl`

85,604 bytes; SHA256 `167e6c1293a8a61739be777d56247fea0851742324caf573a86e6cdcc2a5ce73`.

Identity manifest:

`makers/store-terminal-holds-PLAN-4645-artifacts/manifest.json` — 33 records, including 31 repository files verified against exact source and the brief/prior report. The audit includes source identity, clean status, all local branch refs (read-only), pins, complete ledger row, map/ruling/PR-11 excerpts, canon/model, the actual historical test assertions, production write inventory and DB constraints/role/harness excerpts. The source audit was saved outside the checkout. No command therein mutates a repository or starts a fixture.

Additional source reads in this review used `sed` ranges named in the report and scoped `rg` searches. Whole prior report and brief were read. The tool transcript also records the earlier orientation/branch selection and targeted reads. Errors/limits are retained rather than silently converted into evidence:

- An early broad ledger/ruling read was truncated and included unrelated neighboring ledger rows; exact R-S7b.store and the relevant authority were reread separately. No conclusion uses the missing truncated text or unrelated row.
- A guessed `packages/spine/statespec/invariants.py` path did not exist. Actual invariant definitions were located in `statespec/explore.py` and read in full.
- A multi-read output truncated part of the walk/correction excerpts. The relevant actual write/reopen snippets were reread separately. The broad migration search's noisy tail was replaced by a precise trigger/table inventory; no absence claim rests on a truncated search.
- Guessed `tools/db.py`, `scripts/migrate.py`, and `db/README.md` paths were absent (rg exit 2). `evals/run_evals.py` correctly identifies `db/apply_harness.py`; its relevant opening/guard contract was then read. No missing file was created.
- One dependent `&&` chain stopped at a no-match file-name query under evals (exit 1), producing no downstream reads; those reads were rerun independently. Another chain stopped at a no-match ruling-100 heading in the wrong dated rulings file; the correct 2026-09-25 source was found and read. The production-writer/db_util command ended exit 1 only at its final no-match tools/scripts filename search; its preceding source outputs were present. These are lookup errors, not test failures.
- No tests, build, oracle, DB apply, browser, external provider, held exercise, network/git operation or process fault injection ran. No DB container/volume/port was acquired, so there is no cleanup success claim about a resource I never owned.

**Release:** W3 is clean on `codex/store-terminal-holds-plan` at `ac26388c7d8173a6d0942dbbfb351a58ace913b3`, with prior refs preserved. No process holds it. It is released for the parent's next assignment. The explicit stop is this completed source-only plan and hand-back; no autonomous implementation is armed. R-S7b.store and all admission/canon metadata remain unchanged.
