# RA1 independent source and witness review

## Verdict

**REFUSED at source scope: two P1 correctness findings.** Both concern the existing living-audience observer. They require finite repairs and independent controls before this candidate can be accepted.

This is a static review, not a completed ordinary door or landing verdict. No product code was executed, imported or changed.

## Basis and identities

I authored neither RA1’s product nor its witnesses. This review follows the authenticated 9636-byte RA1 brief, SHA256 `8af15862ac9f7d3dc0a082dd81e486c97a4f124e24e7e745ade0a0c26608a247`.

Fixed source bases:

- Cached `origin/main`: `f05c1bc6be77437b03643cf3e9b7aac83a8eb36b`; verified locally, without a remote-freshness claim.
- r17 base: `d3c31be4c45adb9e415cb00cef0437f7988480dd`.
- Independent witness tip: `c4d5334049d494272eccb7bae709cf3d25056b1f`.
- Builder tip: `767a9d419ae8dfb4b1f623baa3d1c6da863add77`.

I authenticated all nine builder-tip blobs:

| Repository-relative path | Bytes | SHA256 |
|---|---:|---|
| `ARCHITECTURE_MAP.md` | 91325 | `152bd9d8120b4eb7d08018a8c7828729c363722ab8f82f1bf76a527165c4e7f1` |
| `db/migrations/0129_the_living_audience_is_compared.sql` | 3331 | `2e48d63ef33dc031d3a3c8eaeb0553d98ff4e47dddf8e3fc237f63ca78272254` |
| `packages/spine/criteria/people.py` | 69579 | `f026b4424a87c7eb7ed4e4bebc135ce84646dcb91d2b12572835ef6e09b72322` |
| `packages/spine/notify/audience_delta.py` | 34216 | `466b7b6359dca9aa03ac8e3dd42850aa32aa980ef30a559efaffa90c5d98531d` |
| `packages/spine/notify/draft.py` | 17717 | `f4c08f430ae8c5e67eecc0cbf8e850f756bf9328e7b4eb9bb9d1e1f2173f478f` |
| `packages/spine/notify/living_audience.py` | 12712 | `fa6d200e4637b7b9dbb2ae4d7e197180e30f1b778f8678bd4442d3a1594ca269` |
| `packages/spine/notify/living_candidate.py` | 24249 | `c471016bb363f0eb10f81c6aaf4124fc813d181dab554446a86f9bf82a1df808` |
| `packages/spine/tests/test_living_audience.py` | 32359 | `8fc2fbf599cd59aa4afc9157588fd4e3476ed24d7896f72c6eaa6dc8f3088ed1` |
| `packages/spine/worker.py` | 143939 | `ec29eafb052ceb15253cb1c706d7547fdbce0e73d6042b68cd3008278b4a2dad` |

The complete witness file is byte-identical at the witness and builder tips. The production connection is real: `worker.py:1787–1788` invokes `_sweep`, whose `1884–1887` invokes the observer independently of the Understanding seam.

I read the complete new observer, migration and seven-witness file; the product delta and needed admitted function context; the complete erratum, plan recheck, witness report and builder report; and the controlling ruling/settlement clauses. Standing-door obligations were read as historical process requirements. Other standing-brief batch displays were incomplete and supply no conclusion below.

Review clock: **2026-10-02 18:50:32 UTC**.

## Blocking findings

All product line references below identify the fixed builder tip.

### RA1-F1 — P1: withdrawal read skew can manufacture a departure and park

**Evidence**

- `living_audience.py:167–173` derives B through `_signed_audience` before acquiring C.
- `notify/send.py:477–486` excludes revoked declarations from B’s live members.
- `living_candidate.py:477–508` subsequently acquires C inside a separate read-only repeatable-read transaction.
- `criteria/people.py:549–563` excludes revoked declarations from C.
- `living_audience.py:182–185,202–209` checks approval/snapshot identity and later notice/card/approval identity. These checks do not establish a common withdrawal observation.
- `living_audience.py:187–190` treats the resulting set difference as a departure and evaluates its magnitude.

**Falsifiable counterexample**

1. A standing notice has four approved, still-owed people. X has only a declaration reason.
2. B’s read completes while X’s declaration is live: B contains X.
3. X’s revocation commits before C’s repeatable-read snapshot begins.
4. C contains the other three people. No institutional membership changed.
5. The observer computes `added=0, dropped=1, owed=4`.
6. `1*20 > 4` parks the observation.

This is a false departure caused by inconsistent observations of the same withdrawal. `open_task` at `escalation.py:328–342` can create the park task and set `stale_pending`; migration 0115 makes that axis block terminal states. A named human can therefore inherit a false task and blocked closure. With B20/C19, the same interleaving instead records a false within-guard departure.

No measured occurrence or outward delivery effect is claimed.

**Scope**

This is a current observer bug. It does not depend on implementing the later departure queue, addition ride or people view. A withdrawal committed before both reads is correctly excluded from both sets; that existing behavior does not cure the intervening-commit case.

**Smallest principled remedy and required witness**

Make B and C use a coherent withdrawal observation, or detect an intervening withdrawal and refuse/retry before recording. The existing candidate API owns an idle autocommit connection and its own transaction, so simply wrapping that call in another transaction would violate its contract.

An independent control should commit a declaration-only withdrawal between the real B and C reads and assert:

- no manufactured departure seal;
- no manufactured park or stale task;
- a subsequent coherent observation excludes X from both sets;
- genuine institutional departures still record and park when required.

### RA1-F2 — P1: delta-only deduplication suppresses a newly required park

**Evidence**

- `living_audience.py:188–190` computes the guard against `owed = len(approved)`.
- `_digest` at `89–91` binds only approval identity and added/dropped identities.
- The digest comparison at `213–214` returns `unchanged` before classification and `open_task` at `222–224`.

**Falsifiable counterexample**

1. B contains 20 people, including declaration-only X. C contains those 20 plus newcomer Y.
2. The observer records Y as `added=1, dropped=0`, within guard: `1*20 == 20`.
3. X subsequently revokes before the next observation. B now has 19 people and C has 20.
4. The added/dropped identities remain exactly `{Y}` and `{}`.
5. The guard now requires parking: `1*20 > 19`.
6. The digest remains identical, so the observer returns `unchanged` and opens no task.

The newcomer’s observation crosses the observer’s selected magnitude boundary without reaching the named human. This is a current failure under RA1’s implemented “approved and still owed” baseline and R178’s per-direction guard.

**Witness gap**

`test_living_audience.py:181–199` tests the pure 20-versus-19 boundary. It does not test its temporal composition with the observer’s digest.

W1’s withdrawal at `639–648` happens **after** a parked delta and expects no further seal. It cannot detect the within-guard-to-over-guard transition above.

**Smallest principled remedy and required witness**

Idempotency must distinguish a newly required park from a genuinely unchanged handled observation. Bind or durably compare the relevant guard decision, while preserving the intended suppression of an unchanged already-parked and subsequently answered delta.

Hashing the baseline count alone is not a sufficient specification: it would also change W1’s already-parked withdrawal behavior. The correction must state both obligations explicitly.

An independent control should exercise the exact B20/C21 → B19/C20 sequence and require one newly parked observation/task. Retain controls proving that repeated observations do not duplicate the task and that an unchanged already-parked/answered delta does not reopen it.

## Supported static behavior

Within the inspected scope:

- The observer checks tenant context and the fictional enclosure before listing notices or reading their audiences.
- Missing seeds, changed criteria, unavailable baseline/candidate and moved notice identity produce named unobservable outcomes.
- Superseded institutional membership reasons remain available to B; revoked declarations are excluded. C uses the signed graph context, recorded seeds and moving impact window.
- New seeds are shape-validated before `seal_assessment` enters its write transaction.
- The record transaction uses parent-first card/notice locking. Digest update, task/axis changes and staged observation commit together or roll back together.
- The digest is compared under the notice lock. The existing same-observation concurrency witness tests duplicate suppression.
- The observation payload carries counts and notice/approval/task identifiers, with the named system actor. Added/dropped person references remain outside that payload and the observer’s returned report.
- The observer applies no audience change and sends nothing.
- The 250 ms lock timeout is a lock-wait mechanism. It does not establish an unconditional end-to-end human-response deadline; the documented deadlock-timeout dependency remains.
- Migration 0126’s live-notice/terminal invariant supports the active-card assumption. Its presence in source is not proof of application in a deployment.

These supported properties do not negate F1 or F2.

## Witness and historical-evidence limits

The seven witnesses cover the journey, arithmetic boundaries, absent seeds, same-candidate concurrency, human-resolution contention, enclosure and invalid seeds. They do not cover the two transitions identified above.

The historical records report seven green witnesses and sixteen sabotage controls. I authenticated and read those reports but did not reproduce their runs or inspect private raw captures.

Their qualifications remain material:

- Only W1’s declared first red is behavioral. The other declared first reds include missing-module, missing-key and signature/schema setup failures.
- The builder reports σ3 also reddened an existing E* witness; its S2 independence claim therefore does not hold.
- Whole-E* sabotage coverage was not established by the reported subset.
- Concurrency bite rates and deployed deadlock configuration were not measured.
- The full oracle remained the orchestrator’s obligation.

Current ordinary-door runtime remains unperformed. The witnesses reference held app/verifier paths and use DB/container setup; reading those references grants no permission to execute them. No runtime dispatch follows from this verdict.

## Authority and retained follow-ons

**PR291’s bounded source-review premise stands.** The explicit brief admits these fixed public sources and read-only dependency checks. No Q36/Q37 synchronization or external act is needed to establish the two source defects. The review is useful because it prevents carrying incorrect observer behavior into the proposed integration.

That authority does not grant ordinary-door execution, composition, migration renumbering, landing or status promotion.

The following remain separately owned:

- PR194’s missing producers, including RA-2 and FB-1.
- PR199’s observed departure handling and coupled AU-2 audience computation.
- PR205’s access-logged people view, addition policy, ride/task outcome and visible operator explanation.
- PR210’s retention performers and keyed audience digest before real-campus use.
- R225/R226’s prospective bounded authority, entry checks and recovery contracts.
- PR207/208’s runtime ceremony, independent checkers and landing evidence.

R175 permits recording a within-guard addition while sending nothing; it does not make the addition ride complete. The counts-only observer does not complete these follow-ons or authorize activation. F1/F2 need ordinary engineering cures, not another founder policy question.

## Closure and disclosure

No files were written, no product modules imported, no tests run, and no Git or external state mutated. I accessed no private scratch pointers or held definitions. No harness refusal occurred.

Required historical brief displays exposed some account-bearing pointers and attribution metadata before filtering; one batch was truncated. Those identifiers were excluded from evidence and this handback, and none of the pointers was followed. Subsequent relevant reads were bounded and filtered.

**Full-door acceptance remains owed. Source acceptance is blocked by RA1-F1 and RA1-F2.**

REFUSED