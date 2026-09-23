# R6 last-inch review binding candidate

Report-only preparation, T0 / off-cliff. Nothing here has been applied to
product files, canon, index, a branch ref, or a remote. Maker evidence is not an
independent review or a landing door. The founder approved the exact R6 design
and control-label candidates; their reserved enactment and the complete landing
ceremony remain separate. No parked campaign package was accessed.

## Problem and resulting behavior

The existing authenticated resolve endpoint accepts a reason alone. A browser
can therefore show one task context or acting identity and later submit a close
against changed context or another currently signed-in actor. A timer does not
bind those facts. The unchanged implementation was driven with a valid fictional
operator and an unreviewed reason: it returned HTTP 200 and closed the task.

This seven-file candidate requires the server's review commitment on the HTTP
close. Review preparation changes no task or event. The final act reacquires
the same input locks, reconstructs current context and identity, checks the
commitment, and retains the existing resolved-at-is-null compare-and-set and
atomic event staging. Direct internal callers retain their current contract;
partial review arguments cannot silently disable the precondition. The HTTP
model cannot omit the commitment or supply an actor.

## HTTP contract coordinated with the client candidate

Authenticated `POST /api/console/escalations/{task_id}/resolve-review` accepts
`{reason}` and returns:

```text
{
  task: existing Escalation object (all ten existing fields),
  actor: existing WhoAmI object
         (operator_id, handle, display_name, tenant_id, seat),
  reason: trimmed proposed reason,
  commitment: lowercase 64-character HMAC
}
```

The existing final endpoint receives `{reason, review_commitment}`. Its success
body remains `task_id`, `notice_id`, `member_ref`, `reason` (opening reason),
`high_need`, `resolved_by`, and `resolved_at`. It does not return the proposed
closure reason. The recorded event retains that reason. Closure records a
human's claim; it is not delivery or proof of contact.

The client must display the returned task, actor and normalized reason, and
confirm those same values. A refresh cannot silently replace that review. The
separate client work lives under `exchange/r6-native-confirmation-2026-09-14/`.
This packet does not establish client or browser acceptance.

## Binding and concurrency

The domain-separated HMAC uses the existing session key and covers all returned
task fields, all five public actor fields, the normalized reason, and the
notice's card identity used for the event. No credential is returned or retained
in this packet, and no new key seating is introduced.

Lock order is notice, task, then the current operator and campus rows. The
initial task lookup supplies a notice-lock target only; the locked task's notice
relationship is rechecked. Notice context is held with a share lock and the task
with an update lock. Operator/campus share locks keep the displayed actor and
eligibility stable through the write. Both preparation and confirmation
reauthenticate the **same request cookie after input-lock waits**, then read the
current server key. No new lifetime or token is minted. An actual blocked
request with valid entry authentication and expiry before lock release is
refused with 401, without closing or staging an event. An unexpired request
through the same wait succeeds.

The commitment binds the current principal, context and key, **not a session
token epoch**. A new valid session for the same unchanged principal can use an
otherwise current review. R6 requires invalidation on acting-identity and
authority changes and preservation of existing lifetimes; no separate token
epoch rule exists on this path. The test makes this limit explicit. Sign-out
and sign-in UI transitions may still clear the local review. This packet does
not claim that every cookie change invalidates every commitment.

No new state eligibility rule was invented. An already closed task retains its
existing truthful 409 with the closing actor and time. Absent and cross-campus
targets share the same flat 404. Task/event atomicity, tenant assertion,
one-transaction-per-act, and internal callers' existing behavior remain. The
existing transaction-start `now()` timestamp semantics remain; the timestamp
does not claim a separately measured wall-clock time at wire receipt.

## Evidence

`candidate.patch` is reproducible with `prepare.py`; `source-manifest.json`
binds every source and candidate file. `git apply --check` passed. All actual
source files still match that manifest after testing. The new helper and test
remain absent from actual product paths.

`candidate-tests-final.txt`: **40/40 pass, 67.757 seconds**, using existing
Python 3.14.3, psycopg 3.3.4, FastAPI 0.141.1 and real local PostgreSQL from the
existing pgvector:pg18 image. This is twelve new review tests, twenty existing
escalation tests, seven existing reason/edge tests, and the existing full-loop
rehearsal. The latter exercises real HTTP/domain/database/fold paths but its
existing gateway fake remains a simulation, not vendor qualification.

The new tests cover unchanged/read-only review, altered task and notice facts,
reason/target/commitment mismatch, cookie actor change, live directory change,
key rotation, current authentication/expiry/disabled-seat refusal, required HTTP
commitment and actor-field refusal, cross-campus flat misses, real staging
failure rollback, existing duplicate-close behavior, actual contention against
held input locks, and actual lock-wait expiry with a successful control.

Existing test adaptations preserve their assertions and obtain the now-required
review before closing. Invalid/missing-target tests still hit the final endpoint,
even when review preparation itself refuses. Reason tests use a well-formed
dummy commitment so they continue testing reasons instead of failing merely on
a missing field. The new review model is included in those reason witnesses.

`baseline-tests.txt`: the unchanged original endpoint's unreviewed close returned
200 where the new contract requires 422. This expected one-test failure took
15.378 seconds and is preserved. The earlier nine-test and thirty-eight-test
green captures concern prior candidate stages; they do not substitute for the
forty-test final capture.

The finite overlay loads only the named Python candidates in memory; dependencies
and 124 migration files come from the existing worktree. Owned workers 4237 and
4238 were checked absent before use, bounded, loopback-only, `--pull=never`, and
removed with their owned volumes afterward. No other container was removed.
No full oracle or protected-file scanner was run. Q13 remains pending.

## Product copy and remaining limits

The new consequence sentence is a **candidate for exact copy review**, not a
claim of prior founder ratification:

> This contact-task review cannot be used for this closure. This attempt did not
> close the task. Review it again before confirming.

The preparation route also proposes the validation sentence “Closing the last
inch requires a visible reason.” Existing final-route reason and already-closed
sentences remain. Internal missing-key, autocommit, and incomplete-precondition
messages describe exceptional failures and have not received product-copy
acceptance.

This is the last-inch server slice of R6, not all fifteen consequential controls.
It adds no sensitive audience read, role system, schema migration, event literal,
outward action, or emergency authority. The commitment is a transient concurrency
precondition; no new immutable reviewed-view record is introduced. Existing
events prove the recorded claim and actor, not comprehension of a displayed view.

The tests use the current elevated local database role. They do not qualify
future least-privilege grants, pooled tenant handling, managed PostgreSQL,
deployment, performance under production contention, Python 3.12 CI, or real
identity/provider integration. Full oracle, independent acceptance, reserved
enactment, remaining R6 surfaces and the actual landing are still owed.
