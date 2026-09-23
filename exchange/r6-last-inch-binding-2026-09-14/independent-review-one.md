# Independent review one — R6 last-inch server binding

14 September 2026. Reviewer: `/root/r6_server_review_one`; maker:
`/root/r6_last_inch_binding`. I made none of the candidate. This is a T0,
off-cliff, report-only review of the seven files below and their finite
verification. No product, canon, index, ref or remote was changed. I did not
access protected files or parked campaign packages, run the full oracle, or
act as the `libration-door` identity.

**No unresolved material finding in this bounded server candidate.** The
candidate enforces the last-inch HTTP review precondition and preserves the
existing atomic closure claim. This verdict does not establish frontend
acceptance, the other R6 controls, full-oracle success, authority enactment or
permission to land.

## Exact subject

`candidate.patch` SHA-256:
`a63a7805fd770ec15f220c1f61188d22bc96afb7411fbb7cf2d8e36a6ad27493`.
`source-manifest.json` SHA-256:
`9bcc8ef393b17814dbff937a87c69cc504a553940ab32c6f3e6c247e0c81d207`.

All paths below are relative to the repository root. The candidate copies
remain under this packet's `files/`; they have not replaced these actual paths.

| Candidate path | Candidate SHA-256 |
|---|---|
| `packages/spine/api/console_api.py` | `997b8a4ceeb4c11ad069a0989d50f5fe8c9a797d459acfdb42ece708188aba4e` |
| `packages/spine/notify/restore_reach.py` | `ad7fdfdf28a7e31113da7c7afdbf82f2f6394fb0c4fd73b72c20a466c4281229` |
| `packages/spine/notify/restore_reach_review.py` | `b4464656ab671710313d5641b9be4b7a71019823e535b387f261b9f52fef4e99` |
| `packages/spine/tests/test_console_escalations.py` | `09584ee6767cc363e457dcd3dcc5ad70b8664c768a2c23ef9fac0c3054ff82a9` |
| `packages/spine/tests/test_full_loop_rehearsal.py` | `caf5e20e6500d0b32aa781d125ac0b4e099998ce607b31cd8e28fd23fff5cd47` |
| `packages/spine/tests/test_reason_visible.py` | `4bd014e166e2ebd47d88aa403e953d9408ce41288fa8119c7fdf9f554f41e879` |
| `packages/spine/tests/test_restore_reach_review.py` | `a683fcb673116f1e3d6f403069777d083717e70f707c606fa83e56420b4d045b` |

I verified all seven candidate hashes and each existing source hash against
the manifest after testing; the two new actual product paths remain absent.
`git apply --check` succeeds against that current source state. It does not
establish a clean main-base landing: some source worktree files already carry
separate, unlanded work.

## Review and evidence

I read the complete patch, new helper and regression module, the surrounding
resolve transaction and HTTP routes, existing session/WhoAmI and escalation
read contracts, existing resolve call sites and schema relationships, and the
approved R6 design addendum. I examined the maker's final test capture and
baseline failure, not just its summary.

The sole production HTTP call supplies the commitment, actual session actor,
server key and same-cookie reauthorization callback. `ResolveIn` makes the
commitment mandatory and forbids extra identity fields. The resolver's optional
review arguments preserve the direct internal function contract; supplying an
incomplete set refuses rather than silently skipping verification. The other
current direct calls are tests. I found no HTTP route that reaches the optional
no-review path or accepts a body/query actor as authority.

The commitment covers all existing public task fields, all five public actor
fields, the normalized proposed reason and the notice's card identity. The
HMAC has a distinct versioned domain; its key is the existing server session
key, not a new client capability or credential. Canonical JSON and constant-time
comparison avoid relying on counts, display order or an unkeyed digest of
person references. The response adds no person detail beyond the existing
authenticated escalation read and WhoAmI boundary.

The notice share lock precedes the task update lock; the task's notice
relationship is rechecked after locking. Operator and campus share locks then
hold current active identity and displayed seat context. They remain held
through verification, the existing `resolved_at IS NULL` compare-and-set and
event insertion. This is one real transaction on the required autocommit
connection. The relevant existing notice lifecycle and task-opening paths do
not introduce a reverse task-to-notice update-lock order in this scope.
Tenant predicates and the session-tenant assertion are explicit. A foreign
task and an absent task have the same flat miss, including on the new route.

The final candidate also reauthenticates the same request cookie after the
input locks, before it produces a usable current review or performs a close.
The maker found the initial entry-only expiry gap before freezing this
candidate; I inspected its correction and the actual lock-wait regression.
It uses the existing expiry rule and current key. It introduces no extra TTL
or token epoch: a newly issued valid cookie for the same unchanged principal
can use a still-current review. A reviewed actor change is refused. These are
the limits of the implemented identity binding, not a claim that every cookie
change must invalidate a review.

The maker's final capture establishes **40/40 tests passing in 67.757 seconds**:
12 new review tests, all 20 existing escalation tests, seven selected existing
reason/edge tests and one existing full-loop rehearsal. Its staging-failure
test actually raises from a PostgreSQL trigger and checks both unchanged task
and absent event before a successful retry. Its input-lock test attempts real
competing updates. Its expiry test observes an actual blocked backend, then
advances only the test clock; it includes a successful unexpired control.
The original endpoint's reason-only request returned 200 in the preserved
baseline failure. Earlier candidate captures do not substitute for the final
one.

I independently checked test inventory by AST: existing escalation methods
remain 20/20 with unchanged bodies; existing reason methods remain 22/22 with
unchanged bodies; the single full-loop method gains review acquisition while
retaining its checks. Shared helpers supply the newly required commitment.
Only seven of the 22 reason methods were selected in this bounded integration
run. The new test class does not inherit the old test population; there is no
duplicate inherited credit or new oracle-row claim.

My separately authored `reviewer-one-probe-v2.py` ran **2/2 real PostgreSQL
witnesses in 15.613 seconds**, using existing Python 3.14.3 and the pre-existing
`pgvector/pgvector:pg18` image:

1. Two distinct HTTP clients entered overlapping confirmations while the first
   held its verified inputs. Results were 200 and 409, with one task closure and
   exactly one staged event.
2. A valid replacement card/audience was attached to the notice after review.
   Every returned public task and actor field stayed equal, but the old
   commitment was refused without closing or staging. Renewed review produced
   a different commitment, and its successful close staged the replacement
   card identity exactly once.

The first version of my second witness omitted the replacement card's required
audience row and failed at the legitimate database foreign key, before testing
the candidate. That is a reviewer fixture error, not a product refusal. Its
source and capture are preserved. The concurrency witness passed in both
runs. The corrected version changes only that fixture preparation.

Worker 4261 and its loopback port were checked unused before each run. The
container used `--pull=never`, bounded memory/CPU/PIDs and a reviewer ownership
label. Cleanup checked that label, removed only this container and its owned
volume, then verified absence. No unrelated container was removed.

## Exact wording classification

I independently read the approved D10 packet's delegation boundary and its
explicit factual approval-refusal precedent. I accept this exact text as
**delegated factual refusal and recovery wording after that authority is
enacted**, with maker/reviewer attribution:

> This contact-task review cannot be used for this closure. This attempt did
> not close the task. Review it again before confirming.

It describes the current attempt's no-write/rollback result and the existing
recovery action. It does not claim that nobody else closed the task, that the
member was contacted, or that the member is safe; it changes no approval
consequence or authority. The stale-input, duplicate and rollback behavior
supports that distinction. The preparation route's exact validation sentence,
“Closing the last inch requires a visible reason.”, truthfully describes the
existing reason requirement and is also within bounded interface guidance.
Neither sentence is attributed to founder authorship. The maker's provisional
description of the refusal as “consequence” copy is broader than the actual
semantic class; this review does not ratify a new consequence.

Missing-key, autocommit and incomplete-precondition diagnostics are exceptional
internal validation messages. Current HTTP construction cannot reach those
branches with ordinary client-supplied values; this review grants no broader
permission to expose arbitrary internal diagnostics. Existing final-route
reason and already-closed wording is retained.

## Limits that must remain visible

The exact R6 addendum requires binding to the reviewed target/proposal and
preserving existing act evidence; it does not explicitly require a new stored
copy of the complete review. This candidate establishes the runtime
precondition and the existing atomic human closure claim. It **does not**
retain the complete reviewed notice/seat context or commitment for later
independent reconstruction. The transient HMAC is not a durable signature or
audit attestation. The staged event and eventual fold establish the recorded
claim under the existing mechanism, not comprehension of a screen or wire
proof of contact. No broader platform proof-acceptance claim follows from
these tests, and no new sealed event or storage mechanism is authorized by
this review.

Tests use the current elevated local database role. This does not qualify a
future least-privilege/RLS deployment, pooled tenant handling, production
contention, PostgreSQL hosting, real IdP operation or Python 3.12 CI. The
full-loop test still uses its existing gateway simulation. No frontend,
assistive-technology or browser claim is made here. The full oracle remains
unrun pending Q13; applicable reserved authority/design/copy enactment and
the actual landing ceremony remain separate requirements.

Evidence bindings:

- `reviewer-one-verification.json`:
  `cd3d9e768590cec4db8c51a007eff0f6d4a37332db959484eefcb59ac5758b10`.
- Final maker capture:
  `08a9b5135da22c9bb72cf36d8f1f019b39605e0eff95636b0591196270010ec6`.
- Baseline failure:
  `d593373416b3530d69808a5967946ff2629ff0145ad524df0df32a5652893bcc`.
- Reviewer v2 probe:
  `aa5f491d08f55a715b378a8e821a03506908de525548c4037868e0a955c83f9c`.
- Reviewer v2 capture:
  `bd06352b9d424de97012c2ea332bc52980892a942d02e3779b9018e742dc7be9`.

SAFE TO LAND
