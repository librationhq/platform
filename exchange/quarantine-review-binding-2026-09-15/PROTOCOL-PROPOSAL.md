# Quarantine re-admission: proposed exact review protocol

15 September 2026. T0/off-cliff, delegated report-only preparation. **No implementation has been made.** Root must settle this coupled server/client contract before a maker changes candidate code. This is neither a door nor enactment of the reserved R6/design/wording/guard changes. The four parked campaign packages and Q11/Q12/Q13 are outside this work.

## Recommendation

Retain the existing named-human re-entry through `readmit_quarantined` and `submit_report`. Add one authenticated preparation route, one opaque exact-state commitment on the existing final route, a verified branch-specific result, and the already-used native `ReviewConfirm`/session/parent-attempt behavior. Reuse the current redacted projection; do not expose reporter contact or content to let an operator inspect the underlying report.

The important implementation choice is transactional: the final route must keep its exact-state checks, the existing performer, result verification, and post-wait same-cookie reauthentication inside one outer transaction. Intake can drain other queued reports while this request waits. Authentication only before that work is insufficient. A failed final check must roll back the entire re-entry and any opportunistic drain work, not merely hide its reply.

The second-best staging choice is to prepare only the client against a fixed mock while a different maker completes the server. That can produce useful interface evidence but cannot qualify the act. A reason-only final request or a frontend-only artifact comparison falls short of Q6; it is not a credible complete alternative. No new general approval engine, session service, durable operation framework, or new quarantine event vocabulary is needed to prepare this bounded act.

## Bound sources and current behavior

`source-verification.json` mechanically verifies every candidate byte in the supplied **61-file client composition** and **31-file server composition**, plus the named actual dependencies below. Reading a source is not running its tests. No database, browser, server, provider or oracle was started for this investigation.

| Evidence | What the source establishes |
|---|---|
| Client composition `Quarantine.tsx:162–280` | One legacy `ReadmitAct`: required visible reason, 900 ms timer, pointer/Space hold, Enter suppressed. It sends `{reason}` only. Every failed response/transport becomes a retryable local refusal. An undecodable/malformed successful body still calls `onReadmitted('')`; a later GET is not proof of this act. |
| `Quarantine.tsx:382–458` | Full current seat and exact visit gate the guarded GET; current 401 invokes the common revocation callback before JSON. Only the outer `quarantined` array is checked. Successful rereads unmount rows. The parent stores only a single overflow boolean, with no per-target pending/unknown record. |
| Server composition `console_api.py:654–692,715–855` | GET and final POST require `require_operator`. `ReadmitIn` forbids extra body fields, limits reason to 2,000 Python characters and rejects control characters; the handler rejects invisible reasons. Operator handle comes from the cookie, not the body. Missing/cross-campus row is flat 404; conflicting/unusable row is 409; current final route has no reviewed-state or reviewed-actor precondition. |
| Actual `console/quarantine_read.py:171–308` | The read returns eight fields: quarantine id, verbatim machine reason, quarantine timestamp, source, readmittable, and claimed channel/tier/lane. `readmittable` means the intake source marker matches, not that full payload validation has passed. Lane is recomputed from text; payload/contact/text are used in-process as necessary and are not returned. |
| Actual `intake/damper.py:1242–1386` | Autocommit connection is required. In one transaction, compare-and-set `reconciled_at IS NULL`, store stripped operator/reason, re-enter intake, and on admitted output stage `quarantine.readmitted`. Failure rolls the row update back. A second committed re-admission refuses; it is not an idempotent success receipt. The original row and payload remain. |
| `intake/damper.py:736–901,926–1018` | `submit_report` validates, takes a tenant/channel advisory lock, opportunistically drains existing overflow, applies existing capacity/burst/priority rules, then admits or queues this report. All these writes use the same connection/transaction hierarchy. It is not a dry run. |
| Actual `intake/intake.py:145–177`; `store/envelope.py:16–39` | Admitted branch creates the card/report/envelope and stages `report.received` within caller transactions. These selected paths do not make an external send. No new service call is proposed. |
| Actual `api/session.py:313–350,501–577,830–838` | Live cookie verification/seat lookup; five-field `WhoAmI`; exact seat display is `campus + ' · ' + display_name`. Logout clears the browser cookie; it is not server-side cancellation of a previously submitted request or revocation of a copied stateless token. |
| Server composition `notify/notice_action_review.py:25–47` | Existing `locked_actor` locks the operator and tenant display rows, then reauthenticates the exact cookie and requires exact full identity equality and a current binding key. Reuse this mechanism, with Quarantine's refusal text. |
| Actual `test_console_quarantine.py` | Named existing witnesses cover admitted/overflowed outcomes, privacy projection, source-shape refusal, cap, provenance clock, lexicon, no session, actor injection, visible reason, duplicate attempt, cross-campus miss, rollback, and the explicitly missing overflow reversal event. They have not been rerun in this investigation. |

The source comments contain historical statements that are not carried forward as current proof. In particular, the button's `sealed` word is not established by a successful HTTP reply: admitted re-entry **stages** its reversal event for later folding; overflowed re-entry stages no reversal event. Migration 0102 §4 and `test_an_OVERFLOWED_re_entry_SEALS_NOTHING_and_the_LIMIT_IS_DECLARED` expressly leave that branch incomplete. The new interface must not inherit this unconditional seal claim.

## Proposed wire contract

### 1. Read the existing queue

Keep authenticated `GET /api/console/quarantine` and its current eight-field redacted row contract. No raw payload, reporter reference, report text, raw payload digest, per-row content-open route, or new operator-directory fields. The queue is an operational record for a witnessed seat, not a public read.

This packet does **not** establish full runtime validation of all rows in this legacy GET. The new review and result parsers must validate their own complete shapes. An array-shaped legacy read containing malformed rows remains a separate explicit limitation until a bounded read parser is qualified; TypeScript declarations and server Pydantic models do not prove arbitrary network JSON safe.

### 2. Prepare without acting

`POST /api/console/quarantine/{quarantine_id}/readmit-review`

Body: `{reason: string}`. Same plain-line, visible-character and 2,000-character contract as final. `extra=forbid`; no body-supplied actor, tenant, proposed payload, timestamp, priority or outcome. UUID paths accept valid upper/lowercase spelling and resolve to the same database key.

Proposed exact response:

```text
{
  format: "quarantine-readmit-review/v1",
  target: {
    quarantine_id, reason, quarantined_at, source, readmittable,
    claimed_channel, claimed_tier, claimed_lane
  },
  actor: {operator_id, handle, display_name, tenant_id, seat},
  proposal: {reason, recorded_reason},
  commitment: <64 lowercase hex characters>
}
```

`target` is the existing projection of the locked current row, with `readmittable === true` and source `spine.intake_overflow`. The **machine's reason** and **operator's reason** are separate fields and separate visible labels. `proposal.reason` preserves the exact validated input; `recorded_reason` equals Python `reason.strip()` and is the value the existing performer records. The client must check this relationship using the known Python strip character set, not JavaScript `trim()` or a coercion. It must show the recorded value and preserve the raw proposal; neither may change underneath confirmation.

Prepare opens a short transaction, proves the configured tenant, reads the row under a lock, refuses missing/already reconciled/non-report/no-payload-object records, and derives the current redacted projection using the existing projection logic. It may run the existing side-effect-free input validation on the same effective payload/provenance, to avoid knowingly offering an unusable report. It must **never** call `submit_report` as a preview. Every domain refusal reached after a possible lock wait must first perform current authentication, so an expired seat does not receive private conflict details.

Reuse `locked_actor` after the business-row wait, then HMAC the canonical public review plus the private inputs below. Release every lock before returning the preparation response. There is no lock across human review and no extra timer, expiry extension or standing authorization.

Private binding inputs:

- Logical configured tenant and quarantine UUID; exact stored `staging_row` including payload/provenance and source marker; original machine reason and quarantine timestamp; current reconciliation columns. The opaque keyed commitment never discloses these hidden inputs or an unkeyed report-content hash.
- The complete live five-field actor and active-directory requirement already supplied by `locked_actor`.
- Current intake policy inputs that can change the meaning of this review: existing `ADMISSION`, `BURST`, and `TRIPWIRE_VERSION`, together with the derived projected lane. This is invalidation on policy change, not permission to set or change those policies. The code/format still requires qualification on release; this list is not a proof against arbitrary unversioned program changes.
- Domain/version discriminator `libration/quarantine-readmit-review/v1\0`, plus the exact raw and recorded reason.

Do not bind transient queue counts as a promised disposition. The existing consequence is that cap/lexicon/validation decide again at final; a review is not a reserved capacity slot. `paged_at` has no consumer/eligibility role in this selected act and need not invalidate a review merely because a pager observed the row.

### 3. Confirm the exact reviewed act

Existing `POST /api/console/quarantine/{quarantine_id}/readmit` now requires `{reason, review_commitment}` with `extra=forbid` and strict commitment syntax. A missing commitment is 422; there is no legacy HTTP bypass. Direct internal performer calls remain an explicitly separate API, not a means for the browser to omit review.

Recommended composition:

1. Resolve the incoming cookie as today. Open the configured autocommit connection and one **outer transaction**, requiring READ COMMITTED for the stated post-wait snapshot behavior.
2. Lock the target quarantine row, obtain its actual post-wait state and full hidden inputs, derive the fresh public review, and run `locked_actor`/same-cookie authentication. Verify HMAC with constant-time comparison before the performer.
3. Call the existing `readmit_quarantined` with the authenticated handle and exact raw reason. Its CAS, normalization, `submit_report`, opportunistic drains and staging semantics remain unchanged. Its current `conn.autocommit` requirement is still true for this route-owned connection, but the surrounding transaction now owns final commit. Update the affected explanatory comment honestly; do not claim nested calls commit independently. A `False`-autocommit connection must still refuse as before.
4. Verify the actual result against the row and destination records in this **same transaction**, as below. Then re-run same-cookie authentication and full actor/key equality after the performer's possible channel, row, FK or other waits. Operator/tenant locks from `locked_actor` remain held. An expired/disabled/changed/key-rotated identity must abort all work. A domain refusal after a wait must also pass current authentication before its detail is released; rollback happens regardless.
5. Exit the outer transaction before returning the success response. HTTP loss or serialization/transport failure after commit is still an unknown outcome to the client.

No new quarantine/channel advisory namespace is necessary to stop duplicate re-entry: the existing row CAS serializes this one subject. Do not invert the intake channel lock or acquire arbitrary other quarantine rows. The compatibility tests must deliberately exercise two different quarantines sharing a channel and the existing opportunistic drain; reasoning alone does not establish absence of a cycle. Deadlock/serialization/world failures remain failures with no automatic consequential retry.

The row lock prevents payload/metadata replacement during this final act. A hidden payload change between prepare and confirm refuses even if the eight public fields are unchanged. Reconciliation and actor changes also refuse. An unrelated quarantine or queue-pressure change does not create a fabricated stale-artifact refusal.

Proposed stale-review detail, for two independent D10 classifications:

> This review cannot be used for this re-admission. This attempt did not re-admit the report. Review it again before confirming.

It does not identify which hidden field differed, claim that nobody else acted, or imply the person was contacted. Existing flat 404, witnessed-session 401, plain-line/visible-reason 422, and actual safe domain 409 meanings remain. This route has no established 403 branch to add speculatively.

### 4. Verify and return what actually happened

Return a discriminated result after verifying actual persisted output, without inventing a folded-event receipt:

```text
common = {
  format: "quarantine-readmit-result/v1",
  quarantine_id,
  actor: <the same five-field reviewed actor>,
  reason: <exact raw reason>, recorded_reason: <Python stripped reason>,
  readmitted_by: <actual stored handle>, readmitted_at: <actual stored timestamp>
}
admitted = {...common, disposition: "admitted", card_id, report_id}
overflow = {...common, disposition: "overflowed", overflow_id}
```

The existing result fields are retained; added actor/reason/format fields make its caller relation explicit. Return only the branch's actual IDs. Do not accept both branches' IDs, a missing target/actor, a generic truthy success, or a disposition by itself. The client verifies every field, the exact reviewed actor/proposal/target, UUID syntax, and a valid Gregorian timestamp with the existing microsecond-aware timestamp utility where equivalence is tested.

Inside the server transaction, compare the result with actual `staging_quarantine` reconciliation columns, original hidden payload and source, and the actual admitted report/card or overflow row returned by this invocation. Verify the existing provenance fallback and actual branch payload relation without returning the payload. If an internal performer result is malformed, contradictory or points to another tenant/destination, fail and roll back before commit. Do not turn an unverifiable producer result into 200 by echoing requested values.

For admitted output, the verified target report must belong to its returned card and campus and contain the actual re-entry values. Add the narrow `with_record=True` performer option already used by the Holds approach: default direct-caller output stays unchanged, while the reviewed route receives a private receipt from **RETURNING on this invocation's exact `quarantine.readmitted` INSERT**. Verify that exact staging id, tenant, returned card, literal, machine reason/original timestamp, operator/recorded reason, report id and human actor payload against the actual staging row. No latest-event query or current-pointer guess can supply this receipt. Keep it private in this wire version; the proposed public result does not claim a folded/sealed event. The actual card/report and original arrival staging remain subject to their existing atomicity controls.

For overflow output, verify the actual inserted overflow payload and campus using this invocation's returned overflow id; there is no reversal event receipt on that branch and none may be invented. The overflow can later drain away; this response is the result at commit, not a durable future queue-state guarantee. Every verification read/receipt/FK wait must happen **before** the final same-cookie/identity/key check. A verification or authentication failure then still rolls back all writes, including any opportunistic drain, within the same outer transaction.

This bounded receipt proves the route's recorded row/destination result, not a sealed/folded chain or completed human response. No new event literal, migration, outbox, protected payload export or enduring result lookup is proposed here.

## Client behavior and ownership

- Use frozen `ReviewConfirm` unchanged. Exact Q6 labels: **Review re-admission**, **Re-admit this report**, **Back to edit**, **Cancel review**. Native Enter/Space/click activate explicit controls. Opening review, completing the field, incidental form submission, focus movement and elapsed time never finalize. Preserve the required reason; replace the timer and obsolete duration witnesses, preserving their old sources as evidence.
- Show the exact current projected machine record, current recomputed lane identified as the current claim, named signer (`display_name`, `handle`, `seat`), raw/recorded reason, and existing meaningful consequence near final confirmation. No reporter words/contact. Raw operator/tenant UUIDs need not become visual clutter; they remain bound values. Exact quarantine reference is useful for distinguishing two destroyed records.
- Parse the review strictly. If the prepared projection no longer matches the displayed queue target, invalidate it and reload that row/queue before offering a new review; do not leave conflicting old summary and new target beside one another. Compare timestamp instants without dropping microseconds and UUID identity without treating case as a new database object. An actor/proposal/read-generation change invalidates the review; same full identity returning in a later visit is still a new visit.
- Parent-owned attempt records, keyed by normalized campus UUID plus normalized quarantine UUID, survive row removal, reread failure, sibling completion, logout and A→B→A visits. Synchronously latch before the final POST. Pending/unknown/completed attempts cannot become a new final request on a row remount or UUID case change. A new session does not itself reconcile the prior attempt.
- Keep exact submitted actor/proposal in the original record while pending. Late results settle only that record. Only the foreground exact five-field identity **and session visit/generation** may trigger a current reread, actor-bearing presentation, or focus change. No old callback may erase a new operator's draft or revoke a new session. Retained same-campus unresolved locks still prevent retry when a different operator cannot see the prior reason; use minimal neutral blocked-status copy rather than leaking it.
- Current 401 from GET, prepare or final revokes locally and propagates to the Shell **before JSON parsing**, irrespective of body shape. Redact cached operational/actor/reason details and all actionable controls. A stale 401 cannot revoke the replacement session. No successful queue reread supplies identity. A browser logout does not mean an already sent request was cancelled.
- Use the frozen `isActionRefusal` with this adapter's `[401,404,409,422]` set. A declared application detail string, or structurally valid nonempty FastAPI/Pydantic issues at 422, can establish a refused attempt. Render generic validation text, never raw error arrays/input metadata. Malformed body, arbitrary array, undecodable/empty response, unknown status or transport failure is **unknown**, not a retryable refusal. The 401 privacy action remains immediate even when its body cannot establish an action outcome.
- Known refusal requires a new review after Back/Cancel. Unknown remains locked after either. Never infer own success from disappearance, an empty open list, matching actor/reason, a later 409, or sibling completion. Preserve exactly one outcome presentation: inline while it owns a mounted review, retained parent result when that row disappears. Result focus is one-shot and belongs to the submitted foreground act; unrelated input focus must survive background reads/results.
- Add an explicit routine **Reload quarantine** read control if needed to recover a failed/stale preparation and inspect current records. It performs only the guarded GET, keeps the result/attempt latch, and is never a retry of the act. Preserve stable reload focus once this surface has materialized. Initial load remains the existing materialize-when-arrives behavior. A failed read cannot erase a retained pending/unknown result or falsely claim an empty quarantine.

Parent memory is **not durable reconciliation**. A whole application/browser unmount loses it. This packet does not add a durable operation identifier or receipt lookup, and cannot claim to close that program-wide obligation. The existing server CAS prevents a second committed admission of this row; it does not establish the outcome of this operator's lost request, nor independently authorize a new request. A durable result/reconciliation extension would need its own concrete contract and qualification; it must not be smuggled in as a status label.

## Copy treatment

Q6 selected the two exact action labels and common leave controls; its design explicitly withdraws timer authorization and allows a seal only when evidence exists. Keep the existing label **Why this should not have been destroyed, in your words** and the meaningful consequence **It goes back through the real intake door.** / **the cap and the lexicon decide again — it does not jump the queue**. Remove only the obsolete hold slogan and unsupported unconditional `sealed` suffix. Do not attribute maker wording to A43/A44 or rewrite the machine's verbatim reason.

Candidate routine statuses, subject to two independent exact D10 truth/classification reviews:

| Candidate | Predicate/meaning |
|---|---|
| Reload quarantine | Guarded read only; no new request to re-admit. |
| The re-admission review could not be verified. Review it again before confirming. | Invalid/mismatched preparation, with final unavailable. |
| The re-admission review is unavailable. | Preparation failure without safe detail; no effect claimed. |
| The proposal changed. Return to editing and review it again. | Existing shared-adapter wording, exact material invalidation. |
| The re-admission is awaiting a result. | One submitted final request still pending. |
| The re-admission result could not be verified. This attempt will not be repeated here. | No qualified final result; mounted-parent attempt remains locked. |
| A previous request for this report still needs its recorded outcome checked. | Same target pending/unknown survives a remount or identity change; no prior private reason disclosed. |
| Re-admission recorded. | Only after exact branch result and caller relation validate; followed by target, actor and actual admitted/overflowed disposition. |
| Queued at re-admission; current processing status has not been checked. | Retained historical overflow receipt; it must not imply the row is still queued after a later drain. |
| Actor / Machine reason / Your reason / Recorded reason / Source / Current lane / Quarantined at | Neutral labels for existing permitted values; no claim about the reporter's submission time. |

Existing overflow wording asserts current waiting and a future queue guarantee. It may describe an immediate result but is unsuitable as an indefinitely retained receipt after other requests drain the queue. Prefer the narrow historical status above; do not silently continue saying it is waiting now. The exact final rendered review/result and removal of unsupported proof wording still require the same two reviewers. Any genuinely changed approval consequence or person-facing notification meaning returns to the reserved lane; this investigation grants neither.

## Discriminating acceptance cases before a candidate can be accepted

Server:

1. Prepare does not mutate quarantine, reports, cards, envelopes, overflow, content keys or event staging, including with a backlog that `submit_report` would drain. Prepared body includes no hidden payload/contact/content/hash. Two different hidden payloads with the same public projection produce different commitments.
2. Final binds all eight visible fields, exact hidden payload/provenance, actor (including same UUID changed handle/display/campus), reason/raw-strip relation and selected policy inputs. Change each between prepare/final; refusal leaves all business state unchanged. Unrelated row and queue-pressure changes must not fabricate a stale-review refusal.
3. Real admitted and cap/burst overflow branches preserve their original differences, timing/provenance rules and priority. Valid uppercase path/config UUID identity works. Plain-line, Unicode visible/strip/length, actor injection, absent/cross-campus, non-report, no-payload and invalid-arrival controls remain.
4. Race two finals from the same or different prepared actor against one row: exactly one re-entry/record, one refusal. Winner rollback lets a separately current correctly reviewed attempt succeed. No success receipt inferred from a losing CAS.
5. Hold the target row, channel advisory lock, actor directory row, tenant display row and a relevant intake FK in separate schedules. Expire/disable/change/key-rotate the caller while waiting. No stale identity result/private detail escapes; final failure rolls back the target and any opportunistically drained reports. Include two different quarantines on one channel and actual pre-existing overflow to challenge lock ordering.
6. Inject an arrival/staging/receipt-verification failure after the CAS and after opportunistic drain; all affected writes roll back. A malformed producer result or wrong destination is not returned as success. A normal outer route transaction commits; caller-owned non-autocommit direct invocation still refuses. Explicitly qualify nested transaction semantics rather than borrowing comments.
7. Authenticated 401/404/409/422 response details retain their meaning; an already reconciled conflict may name only its existing lawful operator/time detail after fresh authentication. No private error is emitted after an expired-wait schedule. Preserve the overflow no-reversal-event witness as an unresolved limit, not a new acceptance success.

Client/components plus selected Shell compatibility:

1. Enter in the reason does nothing; native opener Enter/Space makes only the preparation request; a distinct final control makes one final request. Back/Cancel and cancelled delayed preparation make none. Double activation before rerender cannot duplicate the final.
2. Strict malformed/extra/array-coerced review/result fields; contradictory raw/recorded reason; invalid dates and microsecond-different timestamps; wrong target/actor/campus; wrong or mixed disposition IDs all refuse review or retain unknown final. Enumerate every final status/body pair that previously permitted a second request.
3. Pending/unknown A while sibling B completes and triggers reread; A omitted then reintroduced; same UUID different casing; failed/malformed reread; identity and full session generation A→B→A. A never becomes an eligible second final. Old callbacks never clear another draft, expose the previous private reason, revoke the new session or steal focus.
4. Current GET/prepare/final 401 with deferred body decoder: Shell and guarded siblings redact before body resolution. No hidden live control; old-generation 401 is ignored; explicit fresh session recovery remains possible. Public reads elsewhere do not requalify this act.
5. Single status/target/signer remains intelligible after row removal, failed reread and known refusal. Focus after actual native confirmation/Back/Cancel/Reload is coherent, with no focus reclaim after the person moves to another input. Parent overflow history does not claim current waiting after later drain.
6. Existing machine-voice, source claims, emergency attention, no raw-person-data, calm-vs-unreadable and non-report display controls remain. Replace obsolete timer expectations with meaningful native/immutable-review witnesses, preserving original source and genuine predecessor failures. Full row-schema/privacy qualification remains separately named if not implemented.

Finite component/TypeScript and actual PostgreSQL evidence, two independent maker-distinct reviews, then root's native browser/API check would establish only this bounded candidate. Reserved guard/oracle/enactment and durable reconciliation, person-facing restoration messaging, overflow reversal proof, and whole-platform completion remain owed independently.

## Proposed candidate scope after root agrees

Expected local changes: `web/src/console/Quarantine.tsx`, one small `quarantineReview.ts`, focused tests/fixtures; `packages/spine/api/console_api.py`, one `console/quarantine_review.py`, and the narrow optional performer receipt hook in `intake/damper.py`. Reuse frozen `ReviewConfirm`, `consoleSession`, `actionResponse`, actor/timestamp helpers and CSS unchanged. Any extracted Python-strip helper requires root coordination rather than altering a dependency by surprise.

All source preparation stays under this exchange packet. No product, canon, migration, guard, Git or remote edit is implied. Root's immediate choice is whether to adopt the outer-transaction/post-wait-auth and exact branch-result contract above, or amend it before the server and client makers separate. The packet deliberately has no implementation patch yet.
