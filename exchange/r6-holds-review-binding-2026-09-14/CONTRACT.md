# Holds review binding — proposed contract

14 September 2026. T0, off-cliff, report-only preparation. This is a proposed
server/consumer contract for root agreement, not implemented source, an
independent verdict, enactment, or completion of the platform goal. No UI is
owned here. The existing reason requirements and human authority remain.

## Exact base and scope

The base is the 25-target composition at
`../r6-freeze-review-binding-2026-09-14/composition-v2/`:

- patch `311ff185c750d2a26f6f90155d6f3f15b843398242b12547c59beaae44b342fe`;
- manifest `2cd0f4a05434b9a9e8162ec507d540ace99589d44f4a063e2a26fecc82fbc32b`.

Both were locally rehashed. Each `candidate_path` in that manifest remains its
source of record. The proposed delta must preserve all 25 targets and the
manifest's 21 frozen actual approval originals. Root reports two bounded
reviews per constituent delta and 81 real PostgreSQL integration tests; those
are predecessor evidence, not tests run for this proposal.

Three current acts can acquire independent R6 bindings now: audience discharge,
notice resolution, and overdue-task resolution. Emergency handoff requires the
selected R3 engagement mechanism first. `/escalations/{task}/resolve` is the
already separate Contact act and is outside this delta.

## Common wire

All paths below have the existing `/api/console` prefix. Add only these three
non-committing POSTs:

| Preparation | Act discriminator | Existing final |
|---|---|---|
| `/cards/{card}/audiences/{idx}/discharge-review` | `audience_discharge` | `/cards/{card}/audiences/{idx}/discharge` |
| `/notices/{notice}/resolve-review` | `notice_resolve` | `/notices/{notice}/resolve` |
| `/stale/{task}/resolve-review` | `stale_resolve` | `/stale/{task}/resolve` |

Prepare body is exactly `{reason: string}`. Final body is exactly
`{reason: string, review_commitment: string}`; no client actor, target override,
normalized-reason substitution, or bypass when commitment is missing. UUIDs are
canonicalized at the boundary, including configured tenant UUIDs. The audience
index keeps the current integer route semantics; no invented positive-only
rule.

All three prepare responses have exactly:

```text
{
  format: "holds-action-review/v1",
  act: <the discriminator above>,
  actor: {operator_id, handle, display_name, tenant_id, seat},
  target: <one operation-specific object below>,
  proposal: <one operation-specific object below>,
  commitment: <64 lower-case hex characters>
}
```

The five actor strings come from the freshly locked current operator and campus
rows and must equal the same cookie's freshly authenticated WhoAmI. The HMAC
binds every public field, exact raw reason, normalized stored representation
where applicable, and the hidden state dependencies. It uses a distinct Holds
domain and the existing current server key. It is concurrency binding, not a
durable receipt, authorization lifetime, or new historical review proof.

Existing Pydantic reason limits/predicates remain: discharge and notice ending
have 1..2000 characters plus the current one-plain-line predicate; overdue
resolution has 1..512 characters and the existing visible-character store
predicate. The latter must not silently acquire a new plain-line policy. All
three retain exact raw request bytes. Discharge and notice ending additionally
echo `recorded_reason = reason.strip()` using the qualified Python 3.12 runtime;
the client validates the raw echo and displays the separately named stored
representation. It must not reproduce Python stripping in JavaScript. Stale
resolution records the raw reason unchanged.

## Discharge

```text
target = {
  audience: {card_id, audience_idx, status: "unserved"},
  in_flight: []
}
proposal = {
  reason, recorded_reason,
  audience_status: "discharged"
}
```

Eligibility remains the existing `discharge_audience`: a real same-campus
unserved slot and no notice in the statespec-derived `NOTICE_IN_FLIGHT` set.
No audience member identity, assessment, report text or new access class enters
this review. Hidden binding includes the full audience row and the exact set of
associated notice identities and current states, including inactive drafts.
Matching counts do not establish equal sets. A new associated notice invalidates
the review even if the visible in-flight set is still empty.

Lock every existing associated notice in UUID order, then the audience
`FOR UPDATE`, then re-read exact notice membership. Refuse if any member was not
in the locked set. The notice-to-audience FK prevents a subsequent insertion
from landing until the transaction ends. This preserves the current
notice-before-audience lifecycle order and avoids waiting on a newly discovered
notice while already holding its parent. Acquire directory locks and reauthenticate
only after these waits. Run the existing business CAS and event in that same
transaction. These are proposed mechanics requiring actual-PG race witnesses.

Proposed final response preserves the existing fields and adds factual evidence:

```text
{
  format: "holds-action-result/v1", act: "audience_discharge",
  card_id, audience_idx, status: "discharged", discharged_by,
  reason, recorded_reason,
  record: {kind: "event_staging", staging_id, at}
}
```

`discharged_by` is read from the actual written representation. `staging_id` and
`at` must come from this exact INSERT RETURNING, never a newest-row heuristic.
The response means the obligation was recorded as discharged and its event was
staged. It does not establish folding, human contact, future permanent exclusion
from sends, or permission to close the card.

## Notice ending

```text
target = {
  notice: {notice_id, card_id, audience_idx, state: "notice_active"},
  words: {source, body, refusal, instruction},
  audience: {card_id, audience_idx, status},
  queued_rows_to_withdraw: integer >= 0
}
proposal = {
  reason, recorded_reason,
  notice_state: "notice_resolved",
  audience_status: <"served" if currently unserved, otherwise current status>
}
```

`words` uses the existing `NoticeWords` shape and `_words` source selection:
signed artifact bytes where an approval exists, with existing explicit
unavailability otherwise. Its source enum remains `signed_artifact` or
`notice_columns`; body/refusal nullability remains the existing model. Word
unavailability does not become an additional eligibility gate for ending the
notice. No recipient identities or raw delivery detail are returned.

Lock the notice first, then its delivery rows in UUID order, then its audience.
The notice FK blocks new delivery rows while the notice's UPDATE lock is held.
The locked exact delivery identities/states, relevant row values and selected
notice/approval artifact are hidden HMAC inputs; the displayed count is never the
binding. The notice's existing immutable approval association supplies artifact
identity. Directory locks and same-cookie reauthentication follow all waits.
The existing `_end_notice` remains the performer: suppress only queued rows,
leave already-started attempts alone, mark an unserved audience served, and stage
the existing `notice.resolved` event atomically. No freeze or approval ceremony
is added to this ending act.

```text
{
  format: "holds-action-result/v1", act: "notice_resolve",
  notice_id, state: "notice_resolved", held_rows_withdrawn,
  resolved_by, reason, recorded_reason,
  audience: {card_id, audience_idx, status},
  record: {kind: "event_staging", staging_id, at}
}
```

The legacy `held_rows_withdrawn` result name remains for compatibility. It must
equal this request's actual updated queued-row count and the reviewed count.
Actual actor and stage identity come from the resolution's exact event INSERT
RETURNING. The audience result is read after the write under the same lock.
No new literal or sealed payload field is necessary. A resulting machine
`served` state is not proof anyone received or read the guidance; this act can
serve the obligation while cancelling all still-queued delivery rows.

## Overdue-task resolution

```text
target = {
  task: {task_id, card_id, kind, opened_at, resolved_at: null},
  open_tasks: [{task_id, kind, opened_at}, ...],
  stale_pending: boolean | null
}
proposal = {
  reason,
  task_resolved: true,
  stale_pending: boolean | null
}
```

`card_id` may be null because the current schema/endpoint permits campus tasks
without a card. For those, `open_tasks` contains the named task only and both
stale fields are null: no synthetic card or card consequence is invented. For
a card task, the open set contains every current open task on that card in
deterministic UUID order. Proposed stale state is false if this is the last open
task, otherwise the actual current card value preserved by the existing store.

Read the named task's card association; lock all existing tasks on that card in
UUID order, then the card `FOR UPDATE`; re-read exact membership and refuse on
an insertion or changed association during the wait. The card FK prevents later
task insertions until commit. Card-less tasks lock only their named row. Full
task records and the current card tuple remain hidden significant inputs.
Directory locks and same-cookie reauthentication follow all waits. Preserve the
task-before-card order of both `_open` and `resolve_stale_task`. Proposed lock
coverage needs two-task closure, concurrent new task, unique-conflict, terminal
writer, cross-campus and post-lock expiry witnesses before acceptance.

```text
{
  format: "holds-action-result/v1", act: "stale_resolve",
  resolved: true, task_id, card_id, resolved_by, reason, resolved_at,
  stale_pending: boolean | null,
  record: {kind: "escalation_task", task_id}
}
```

Read this task's actual persisted resolver, raw note, time and protected card
state after the business write. This statespec act is INTERNAL: its existing
named task row is its evidence, and no synthetic seal/event is added. Time keeps
the existing PostgreSQL `now()`/transaction-start meaning. Closing this task
does not establish the underlying incident is fixed or contact succeeded.

## Status and uncertain outcomes

Prepare 200 means review only; final 200 carries the verified result above.
Keep 401 for a missing, invalid or expired cookie, including expiry after any
lock wait. Return 409 for changed material state, identity/key mismatch with an
otherwise current session, ineligible current state, or reused commitment after
the act. Use the existing flat 404 shape for discharge/notice misses without
cross-campus distinctions; preserve the current stale endpoint's common 409 for
missing/already-answered task. Malformed body, extra actor/target fields, invalid
UUID/index or missing/invalid commitment is 422. Existing valid-reason refusal
semantics must remain attributable to their original predicate.

Proposed ordinary factual mismatch detail, subject to two independent D10
classifications: “This review cannot be used for this action. This attempt did
not record the action. Review it again before confirming.” The no-write claim
applies only to this rolled-back attempt; it says nothing about a prior uncertain
request. Unhandled 5xx, disconnect, timeout, malformed success or unmatched
receipt remains unknown to the client. A later empty Holds list is not proof of
which actor/request performed the act. Existing one-way CAS prevents a second
identical intended mutation, but no durable request identity/reconciliation
endpoint or historical full-actor/reason review proof is being invented here.
The UI must retain the pending/unknown attempt and avoid inviting a blind retry.

## Emergency handoff: sequence the missing R3 mechanism first

`triage/release.py::confirm_handoff` currently updates only the card's
`contact_attempted` overlay and stages `{by, reason, _actor}`. The member render
writer in `api/app.py::deflection_rendered` still makes that contact-attempt
state from rendering guidance. Its own comment discloses no re-engagement
performer and card-level dedup. Neither is the selected R3 actual-contact
generation.

Concrete prepared R3 artifacts exist: `HANDOFF-CONTRACT-CANDIDATE.md` clauses
1–10, its characterization script/data and evidence manifest, the combined R3
amendment candidate/package binding, and the separately prepared clause 10a
legacy disposition. They specify engagement identity, current input/review and
authority revisions, actual attempt/manual-contact references, accountable
human attestation, browser-independent manual confirmation, causal/idempotent
recording, merge/late-duty ordering, and coherent generation cutover. This
bounded read found no corresponding implemented engagement table, performer or
request identity in the current handoff route, triage release or member render
path. It does not claim a whole-repository absence scan.

Therefore no legacy-only handoff preparation endpoint or final JSON is proposed
as the destination. First compose the separately selected R3 implementation and
its exact generation/legacy contract. Then bind its public safe engagement
identity, current revision, actual contact/attestation basis, exact reason and
complete current actor through R6; use its durable operation identity and actual
receipt for repeated/uncertain submission. Clause 10a remains its distinct
migration-only act; it must not be encoded as handoff confirmation or generic
Holds cancellation. Prior packet labels describing decisions as pending are
historical and do not override root's instruction that R3/10a selection is
settled; selection is not implementation/enactment.

## Existing defects and limits that this contract must not conceal

1. **Two terminal prerequisites remain unenforced.**
   `route/apply.py::_guard_and_effect` constructs default audience/notice axes.
   `0003_cards_and_tuple.sql` explicitly defers the cross-table guards;
   `0115_the_clock_over_waiting.sql` adds only the stale row-local check.
   `test_console_holds.py::test_TWO_OF_THE_FOUR_HOLDS_ARE_ADVISORY_AND_THE_STORE_LETS_A_CARD_PAST_THEM`
   is a maintained concrete witness of a 200 terminal with an unserved slot and
   live notice still returned by Holds. Its prediction that a later 0124 would
   add those checks is stale: actual 0124 and composed 0125 have other purposes.
   Source was inspected here; this proposal has not yet rerun that PG witness.
   Full-platform terminal/merge/proof correctness remains an explicit dependency.
2. **Discharge does not permanently bar later notice creation.**
   `compose_notice` checks a sealed assessment and template, then inserts a
   notice without checking audience status. The FK proves the slot exists,
   not that it remains unserved. Discharge's current “never will be” prose
   therefore exceeds what this CAS establishes. This is a source-grounded
   claim awaiting a bounded actual-PG witness; no permanent-exclusion policy or
   writer change is silently bundled. Exact truthful copy and any separate
   required invariant cure belong in root's overall dependency work.
3. **Existing internal stale concurrency deserves its own measured scope.**
   The proposed route locks protect the reviewed task set and resulting card
   value. Current direct `_open` and `resolve_stale_task` do not take those set
   locks themselves. This proposal does not assert their mutual race is cured
   or that arbitrary privileged SQL follows this protocol. Measure the actual
   interleavings before claiming more or deciding whether a separate primitive
   correction is necessary.

Next step is root's ordinary engineering agreement on these exact shapes and
three-act/R3 sequence. No candidate source or schema was authored. After that
agreement: maintained red baseline, finite copied-source implementation,
bounded real PG verification, exact dependency/source manifests and patch,
then two independent reviews. No maker SAFE or door claim is made.

## Lock and source precision appended before root agreement

The membership rechecks above assume the supported PostgreSQL READ COMMITTED
HTTP transaction mode: each new statement sees rows that committed while a
previous statement waited. REPEATABLE READ would retain an older snapshot;
neither that mode nor arbitrary privileged writers are implicitly qualified.
The implementation must either establish the supported isolation mode or
explicitly refuse unsupported modes, and tests must demonstrate the selected
behavior rather than rely on a stale recheck.

The parent lock is deliberately `FOR UPDATE`: FK checks acquire key-share
locks on referenced rows, and a non-key-update lock would remain compatible
with those checks and would not fence child insertion. Existing lifecycle
non-key updates of another notice or delivery row can proceed until this
review locks that specific row; no claim is made that a parent lock alone
blocks all child updates. The complete dependency set is row-locked before
reauthentication. Tests must cover both sides of those compatibility rules and
the existing supported writer order, including an INSERT that started before
the parent lock and one that started after it.

“Full task records” above means the complete selected state/identity projection
needed for the action: task ID, card association, kind, opened time and resolved
time. Do not read other tasks' historical free-text notes or additional private
context merely to construct a version. The named unresolved task's reason is
the new exact proposal; its actual stored note is read only for this request's
result. The three current target lifecycles are one-way on their supported
performers. They have no general mutable row-version column; exact IDs,
immutable artifact references and selected state values are binding inputs,
not a claim to detect arbitrary direct-SQL edit-and-restore history. A future
supported reopening or mutable authority epoch must supply its own version
binding before it may reuse this contract.

The later-draft finding does not establish that drafting after discharge is
forbidden by current authority. It establishes only that the present CAS does
not prove a permanent “never will be” claim. Current obligation disposition and
future notice authority are distinct; no permanent ban is proposed.

## Root agreement and identity precision

Root agreed to the three-act sequence and wire shapes, with this controlling
correction before implementation: preserve the exact configured/public five-field
actor and cookie identity strings. Compare stored PostgreSQL UUIDs by UUID
identity; do not rewrite the configured actor/tenant spelling or WhoAmI. Path
UUIDs retain the existing boundary normalization. “Exact raw reason” means the
decoded string and its codepoints, not the JSON transport's escape spelling.
Uppercase equivalent tenant UUID and different-UUID rejection require explicit
tests. Candidate work remains in this packet only; no handoff wrapper or schema
change is authorized.

## Implemented preparation boundary

Root subsequently approved the measured direct stale-task correction. The task-set/parent/fresh-membership protocol is now shared by the direct `resolve_stale_task` and this review helper in the finite candidate; `_open` remains unchanged. Existing direct callers retain their default result and the store owns the enclosing transaction. This supersedes the earlier proposal's statement that only the route acquired those task-set locks. The original bad-state diagnostic and failing maintained regression are preserved; final compatibility passes103 methods. See README and the exact source manifest for the frozen candidate and remaining historical/UI limits.
