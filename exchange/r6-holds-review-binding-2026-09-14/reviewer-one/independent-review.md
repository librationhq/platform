# Independent first review — three Holds server delta

14 September 2026. T0/off-cliff, report-only. **Bounded code verdict: APPROVE the eight-file delta with the controlling CONTRACT-PRECISION.md below.** No remaining material defect was found on a supported path. This is one independent code review and one D10 classification; it is not a door identity, landing/enactment approval, full-oracle result, UI acceptance, or approval of the unchanged predecessor. The reviewer authored none of these eight files. I reviewed the diff and source before relying on maker claims.

## Exact subject and controlling clarification

All paths below are relative to `/Users/deepankerseth/.codex/worktrees/c380/Libration AI Platform/`.

| Artifact under `exchange/r6-holds-review-binding-2026-09-14/` | SHA-256 |
|---|---|
| Own eight-file `own-delta.patch` | `0d4ae276d5a99db2518ae1c1c98fcd37940affce29424ef74efde83ebf50f485` |
| Composed 31-file `candidate.patch` | `88a5499af1e7a40be362a5c919051c22b7da0f2fe715ebdb2373fa9338a0a6d8` |
| `source-manifest.json` | `e13772753b8bdf15d76f1b46e3addb15adbdca1a835a1c4e92c5ca8c726288a2` |
| `README.md` | `7adabfe2a79bbeba2644a7aa9d9c7cdd7d8e5f2dc1222ff2f4e5ca34df56f3f1` |
| Original `CONTRACT.md` | `a6b983e83e06c671b36da576963cd66e91528580afafbbe7641ebc71266a4cb1` |
| Controlling `CONTRACT-PRECISION.md` | `2a2320c46f844aa3190c92ddd25b9c5a00b73632d9ffd991e3954993cb3efb1e` |

The code subject is API, new Holds helper, escalation, protect, notice lifecycle, new Holds tests, maintained Holds tests and maintained reason tests. Two overlap the 25-file predecessor; the other 23 predecessor files remain dependencies. I independently reconstructed both patches in separate reviewer-owned finite copies using `patch --batch --forward -p1 --fuzz=0`: all eight delta results and all 31 cumulative results matched the manifest. Both copy directories were removed. All 21 frozen actual approval originals and all 31 candidate source bindings remained unchanged. `_open` AST is identical to the actual original. This byte/composition verification does not transfer a predecessor code verdict.

## Findings resolved by precise evidence boundaries

**Client contract correction, resolved.** Original CONTRACT.md:69–73 prohibited reproducing Python stripping at all. That was too broad for exact raw/recorded relation validation. The controlling note:7–13 preserves raw transmission and validates the separately echoed stored representation with the existing finite Python 3.12 projection, without JavaScript `trim` substitution. Its initially incorrect stale field sentence is expressly corrected at :21–24: stale proposal/result contain only `reason`; no `recorded_reason` field is invented. No server change or new reason policy follows. The consumer and its parser tests remain unbuilt in this packet.

**Result-verifier claim correction, resolved; deliberate red diagnostic retained.** README.md:48–53 said an incorrect result rolls back without delimiting the checks. I injected a substituted return tuple after each real event-producing performer had executed: an older, already-present staging row with identical tenant/card/literal/payload. Both requests returned 200 naming the old row; each card had two staging rows. The diagnostic's expected rejection therefore failed for both acts. This shows the helper checks persisted content and reviewed outcome, not independent causal provenance against every substituted internal return.

I found no supported natural path that supplies that old tuple. Candidate `protect.py`:219–239 takes the immediately preceding INSERT RETURNING directly; `notify/lifecycle.py`:331–354 does the same and passes it straight through `resolve_notice`. There is no latest-row search. The helper at `console/holds_review.py`:182–222 checks that returned tuple against database content, actor/reason, target state and the reviewed queued-row count. A separate own probe changed the actual staged payload after the write; both acts then returned 500 and rolled back the state, stage and queued-delivery changes. The original maker's normal prior-row control is also consistent with the directly associated INSERT.

The controlling note:26–40 accurately narrows the universal claim, preserves the red evidence and retains the exact stores as dependencies. Extra runtime machinery solely to defeat an arbitrarily replaced trusted performer is not justified by this diagnostic. **This report does not recast the diagnostic as green or assert all 65 methods passed.**

## Code and concurrency assessment

- The HMAC has a separate Holds domain and binds all six public review fields except its own commitment, the exact five-field current actor, raw reason, stored representation where present, and hidden target state/identity projections. Final HTTP bodies supply no actor or alternate target. Each final rebuilds the review under locks and verifies before invoking its existing performer. UUID database identity and exact configured/public actor spelling remain separate.
- Discharge locks associated notices before its audience and compares fresh membership. Notice ending locks its notice, exact deliveries, then audience. Stale resolution locks the complete selected task set, then card, then rereads membership. Parent `FOR UPDATE` conflicts with the existing child FK key-share checks; fresh READ COMMITTED statements detect rows committed during a parent wait. The helper and direct stale performer refuse other isolation modes. Newly discovered children are not locked while their parent is already held. Supported one-way state transitions are preserved; an invented reopening/version mechanism is not claimed.
- Actual sources supporting those FK assumptions are `db/migrations/0003_cards_and_tuple.sql`:87–145 and the existing delivery schema; `0002_sealed_store.sql`:156–164 confirms staging has tenant/literal FKs but **no card FK**. The candidate acquires those literal and directory locks before same-cookie authentication. An own real-PG test blocked each event-producing final on its literal row, expired the cookie, then released the lock: both returned 401 with no action or stage. Changed-state refusal after waits also reauthenticates.
- The direct resolver now shares task-set/card ordering and keeps its transaction through the task UPDATE and last-task card predicate. `_open` is unchanged. Independent reruns witnessed both task-set serialization and the `_open`-first membership refusal; another own test held a different card and its task while this card resolved successfully, ruling out that accidental global lock in the exercised path.
- Preparation returns narrowly selected target context, not child identity/detail or another task's historical note. An own marker probe verified both absences while preserving legitimate notice-word unavailability and successful ending. Cross-campus predicates and flat refusal behavior remain covered by maintained tests. The test DSN uses the established fictional `postgres` harness plus tenant checks/predicates; this is **not** a new least-privilege deployment or RLS qualification. The eight-file delta changes no schema, grants, role, definer function, statespec transition or literal.
- The business stores retain their prior state changes, default return shapes, reason semantics and event payload meanings. Only queued delivery rows are suppressed; started attempts are not relabeled. Stale remains INTERNAL and records its named task row without an invented event. The result is a stage/task fact, not folding, receipt, contact, proof, permission to terminalize, or durable historical outer-review evidence.

## Actual independent execution

Command: `/private/tmp/libration-r6-py312-olh27u7l/bin/python -B exchange/r6-holds-review-binding-2026-09-14/reviewer-one/run_independent.py --worker 4289`.

The reviewer-owned runner was adapted from the inspected finite maker overlay, with a separately authored probe module and explicit selection. It used Python **3.12.14**, the existing local `pgvector/pgvector:pg18` image with `--pull=never`, worker4289, loopback9790, 1GB/2CPU/256PID limits, and label `r6-holds-independent-one`. Ownership and port were checked before starting; final label-checked container/volume cleanup confirmed absence. No model/provider/vendor call or full oracle ran. The inherited Starlette/httpx deprecation warning remains in the capture.

**65 test methods, 82.408 seconds: 64 passed; one deliberately stronger fault-containment method failed in two subtests.** Breakdown: five reviewer-authored methods (four passing, one diagnostic with two failed subtests); six unchanged maker concurrency/isolation methods rerun by this reviewer; 19 maintained Holds, 17 lifecycle and 18 stale-clock methods, all passing. The compatibility checks include real folding and the existing terminal/advisory-hold defect witness; the latter's passing assertion measures a known defect, not acceptance of that defect. No unchanged predecessor notice-review methods were independently reapproved here.

Evidence in this reviewer directory:

| File | SHA-256 |
|---|---|
| `independent-pg.txt` | `c09df309658f817261c116efb8b55368a3fee0bc44e28b5c75d9ec1b1cf171a7` |
| `independent_probes.py` | `40aef657c8d65c9bac8b179b31c66591c7447cf40a430bf1cdce17fb20076f9a` |
| `run_independent.py` | `2ce1bc04a6494572099c7e9b5f6364bdcd3097b58ad0af3b712f5d10a69c72af` |
| `binding-verification.json` | `679d102f3f6d94214e388a21762350e5ae41d4d276e155507fda8b0a6219e6c6` |

## Independent D10 copy classification

All five proposed additions in README.md:142–147 qualify as bounded routine factual refusals under the selected D10 class. This is **one** classification, not two, and confers no founder authorship or enactment.

| Exact sentence | Classification and factual limit |
|---|---|
| “This review cannot be used for this action. This attempt did not record the action. Review it again before confirming.” | Current review/attempt refusal and retry instruction. The checked path writes no act or rolls it back. It makes no claim about a prior unknown attempt. |
| “No open escalation task is readable for this action in this campus.” | Flat missing/already-resolved/inaccessible-task refusal at `escalation.py`:296–324; does not distinguish another campus's existence. |
| “The task set changed. Read the current tasks before resolving this escalation.” | Factual selected-state/membership mismatch at :295–322. Reading does not itself authorize resolution or bypass the final commitment. |
| “Escalation resolution requires one enclosing transaction.” | Internal helper precondition at :288–289. The supported direct performer opens and retains that transaction itself. |
| “Escalation resolution requires READ COMMITTED isolation.” | Internal helper's supported isolation requirement at :291–293. No new outward or human authority is granted; HTTP preparation refuses unsupported isolation earlier. |

The separate internal RuntimeError “The recorded Holds action could not be verified.” is a diagnostic on failed checked evidence; it is not returned as the normal operator detail by these routes. Its existence does not support the superseded universal rollback claim.

## Explicit limits and stop

R3 actual handoff/engagement must precede its R6 consumer. The terminal invariant defect, historical stale reconciliation, actual Holds UI, durable uncertain-outcome recovery, full outer-review history, full oracle, reserved enactment and independent door remain owed. This finite review neither repairs nor closes them. Only this reviewer directory was written; no maker/product/canon/Git/protected/vault/parked-package content was changed or accessed. Worker4289 is absent. **This review is complete and explicitly stopped.**

Access-wording precision before submission: the preceding boundary sentence combines distinct categories too broadly. Maker candidates and the finite relevant public product/schema sources were **read**, hashed where specified, and exercised through the fictional test overlay; they were not edited. No Git operation was performed. Protected paths, vault, hidden material and parked-package contents were neither read nor changed. All authored artifacts and reconstruction copies stayed within this reviewer directory.
