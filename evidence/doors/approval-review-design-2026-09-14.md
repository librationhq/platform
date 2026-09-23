# Independent design review: reviewed notice approval integrity

Prepared 2026-09-14 against `eb18e296d91b619dfa7359eb26694c789e6d84c7` in `/Users/deepankerseth/.codex/worktrees/c380/Libration AI Platform`.

This is a read-only design analysis, not an approving code review of a cure. I made none of the product code and have reviewed no future diff. Source references below name symbols as well as the measured lines at this commit. No tests, gate, migration, merge, or provider action was run. No parked package was opened or advanced, and no vault, hidden cases, founder sheets, or secrets were read. The report itself is T0, off-cliff; the proposed product implementation is at least T2 because it affects the inputs to permanent approvals, and any actual proof-writing action has cliff 5 implications.

`START_HERE.md`, the whole `exchange/THE_HANDOFF.md`, the Codex adapter, the Card/cliff rules, and the session instrument were read. Role: delegated, report-only. The checkout was clean on arrival and at the last status measurement. The instrument could not authenticate GitHub or fetch checkpoint refs; I did not infer live PR status. Pins were printed by the instrument:

```text
OK      CARD_SHA256 = e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a
OK      1_Vision.md sha256 = 19c6fc0a82a088af9187140b6eb7cd487ab3a40eaf833ab08d9e736ec1838ac0
```

## Conclusion

Use an authenticated, read-only approval-review response containing one canonical review and a versioned commitment to it. Render the sign panel from that response and submit its commitment with the reason. The server must independently derive the newest snapshot in the notice's own lineage, rebuild the current review while holding the transaction's locks, refuse a mismatch, and insert the approval, update the notice, and stage its event in that same transaction.

A digest checked only at the HTTP edge does not close this defect. Nor does moving existing reads into an ordinary READ COMMITTED transaction without locks: every statement can still see a different committed state. The notice row must be stable, and selection of the newest snapshot must serialize with insertion of another snapshot in the same lineage.

The confession freeze commit window is a separate, explicitly disclosed problem. Its complete cure would coordinate with the freeze writers and choose whether an in-progress approval may delay a kill switch. Do not claim that ordinary content/snapshot locking closes it, and do not silently fold that safeguard decision into this product cure.

## Evidence and failure boundaries

1. **The HTTP approval does not identify what was reviewed.** `api/console_api.py::ApproveIn` (1638–1653) accepts only `reason`; `console_approve_notice` (1656–1728) derives the approver from `require_operator` and passes reason and notice identity to `record_approval`. `web/src/console/CaseRoom.tsx::SignNotice`'s commit (413–425) posts only `{ reason }`. Its draft well displays `n.words.body` (508–519), while its consequence row displays `n.recipient_count` and `n.expiry` (524–545). The parent-provided FIRST/SECOND reproduction is consistent with this code; I did not rerun it and do not claim an independent runtime reproduction.

2. **The approval's transaction starts after its inputs have been read.** `notify/compose.py::record_approval` reads notice/state/lineage at 589–599, confession freeze at 627–633, newest same-lineage snapshot at 698–706, and builds the artifact at 719–721. Only the INSERT, notice CAS, and staged event are inside `conn.transaction()` (733–780). The current CAS checks the state only. An instruction update can win after the artifact is built but before the CAS, and the permanent approval can then disagree with the notice. Existing wire checks can refuse the send; that does not make the already inserted approval honest.

3. **Artifact generation itself can mix two notice versions.** `compose.py::rendering_artifact` reads template selection and instruction at 269–278, then `templates.py::render_body` performs a second notice/template read (510–523). Without a stable notice row, artifact `instruction`/selection can describe one state and `rendered_body` another. The immutable template store helps, but the notice's pre-approval selection/instruction are mutable.

4. **The public case-room read is also assembled from separate snapshots.** `_NOTICES`, `NEWEST_SNAPSHOT`, and `_words` are separate reads in `console/notice_read.py::read_notices` (392–409 and 418–444). `_words` re-renders unsigned notice columns at 348–352. The API connection uses `autocommit=True` (`console_api.py::_conn`, 314–315). Merely adding a commitment computed after those reads would certify an object that was never displayed as one coherent review.

5. **Shared SQL is not temporal identity.** `compose.py::NEWEST_SNAPSHOT` (108–112) orders by `created_at DESC, snapshot_id DESC`, filters tenant/card/`harm_correction`, and is reused by both read and approval. That prevents divergent query definitions but cannot make two requests see the same row. Preserve this derivation and lineage filter. The existing tie-break uses transaction time plus UUID; it is deterministic, not a monotonic seal order (`record_approval`'s 656–668 disclosure). Fixing that ordering definition is not necessary to refuse a stale review against the current defined ordering, and should not be silently claimed here.

## What the review must bind

The persisted rendering artifact currently binds the following through `compose.py::artifact_hash` (328–344): snapshot identity, recipient count, criteria version, criteria trace, restrained sample and suppression state, k threshold, template release/id/slots, instruction, rendered body, and link rule. `record_approval` additionally stores `token.py::snapshot_commitment`, the criteria/graph/membership/threshold commitment. A count and body alone are insufficient: a same-count different recipient set, changed criteria, or different hidden threshold context must not ride the old review.

The request's review commitment should include:

- A format/version discriminator and normalized tenant, card, notice and audience identity. The existing artifact does not include tenant or notice identity, so its hash alone is not a notice-scoped review credential.
- The whole canonical artifact, including exact rendered body and raw instruction even where an older template does not render that instruction.
- The selected snapshot's full existing snapshot commitment, not only a count or sample. Continue deriving that snapshot on the server; a client may echo an opaque digest, never choose a snapshot to approve.
- The displayed action context: owner, expiry including null, urgency, lineage, correction provenance, and approvable lifecycle state. These are shown around the action and some affect how it operates, but are not currently fields of `artifact_hash`. A change to them between display and signature must be a stale review, even if the body did not change.

The actor is still the current witnessed session operator, not a body field. The reason is the operator's submitted text, validated by the existing plain-line and visible-character checks. The review digest is an optimistic concurrency precondition, not proof that a human looked at pixels and not a substitute for authentication. It need not create a durable preview row or become a bearer capability.

If new reviewed metadata is stored in `approvals.artifact`, its hash must actually cover it. Adding keys that `artifact_hash` ignores is not sealed proof. A versioned extension can retain the exact old hash behavior for historical artifacts, cover the new review context for newly created ones, and refuse unsupported versions. Do not mutate existing approvals or retroactively label them as having been reviewed through the new protocol.

A content commitment may intentionally accept an edit that later restores the exact same complete review value. If the desired rule is instead that *any intervening edit*, even a byte-identical restoration, invalidates the review, that needs a monotonic revision/generation and is a stronger scope than comparison of what the person saw.

## Authenticated review surface and UI

`console_api.py::console_card_notices` (884–908) has no `require_operator` dependency. It currently returns body and counts, not the artifact's k-thresholded reason references and criteria trace. Do not silently add that richer data to this public read.

A dedicated notice approval-review endpoint should require the same witnessed operator dependency as approval, enforce tenant-scoped flat misses, and return the restrained canonical artifact plus the display context and commitment. No full recipient list, endpoints, capability tokens, raw inclusion traces, or snapshot-store dump is needed. If a richer audience-view feature or access-log claim is introduced, its purpose/access requirements in `ARCHITECTURE.md` §5.6 must be treated explicitly; this proposal is not permission to invent a full-list surface.

The review GET should be coherent and read-only in business state: no draft, approval, snapshot, event, or durable preview creation. A short consistent read transaction or the same narrowly scoped locking helper can build it. If using REPEATABLE READ for the GET, set the isolation before the first statement in a new transaction and do not assume a nested `conn.transaction()` changes the outer transaction's isolation. A read-only consistent snapshot can go stale immediately after completion; that is expected, and the POST comparison is the cure.

The sign panel must render from the exact review object whose commitment it submits. Do not display public `n.words.body` or `n.recipient_count` while submitting a digest fetched separately. A review without a lawful body or without a same-lineage assessment must offer no approval. On stale conflict, show the server's refusal, clear the pending confirmation, fetch/display the new review, and require another explicit user action. Do not automatically retry with the fresh commitment or silently retain an armed confirmation after the review changes. Cancel pending behavior on notice/review identity change, navigation, and component unmount.

The user's untimed, accessible confirmation choice is compatible with this protocol. Review integrity does not depend on a 900 ms hold and can be implemented independently of that UI change. Existing `CaseRoom.tsx` has the hold at `HOLD_MS` (367) and the timer (443–446). This analysis did not amend any sealed DESIGN/canon text or decide which exact wording the founder must amend; that documentation boundary does not prevent preparing or verifying the independent review-binding cure. A fresh code reviewer must check the final UI against the user's explicit choice and the recorded scope.

## Smallest transaction design and writer inventory

Use one transaction-scoped coordination protocol for approval and the canonical snapshot insert writer, then a notice row lock for mutable notice fields. A per-tenant/card/lineage advisory transaction lock is a candidate with a smaller footprint than locking the whole card row. The key must be namespaced and normalized. Its correctness is cooperative: every supported snapshot writer must take it. A database trigger could extend it to arbitrary SQL, but that would require a new migration and a separately declared scope; do not describe Python cooperation as a database-wide exclusion guarantee.

Recommended approval order: open the transaction; establish tenant context; acquire the lineage coordination lock; lock and re-read the notice with `FOR UPDATE`; validate that its card/lineage still match the lock key (retry with a fresh key or refuse if they changed); derive newest same-lineage snapshot; build the complete review and snapshot digest; compare the required submitted commitment; perform relevant state/freeze checks; INSERT approval, state/pointer CAS, and event; commit. No rendering input read outside this transaction may be reused as authoritative. A mismatch raises a typed conflict before the immutable INSERT. Keep the CAS and row-count check as a belt.

The relevant production paths found by source and caller inspection are:

| Writer/caller | Concrete source | Implication |
|---|---|---|
| Operator approval | `api/console_api.py::console_approve_notice` → `notify/compose.py::record_approval` | Mandatory review precondition at the HTTP edge; current actor derivation survives. |
| Operator instruction | `console_api.py::console_set_notice_instruction`, 1957–1965 | UPDATE + guarded render already share a transaction; notice `FOR UPDATE` on approval conflicts with this UPDATE and prevents split artifacts. |
| Notice creation/selection | `compose.py::compose_notice`, INSERT at 532 | Creates initial content and metadata; templates stay behind `templates.py`'s only reader. No second template-store reader in the new review code. |
| Snapshot insertion | `criteria/people.py::seal_assessment`, transaction at 1190, INSERT at 1202 | Canonical production INSERT; acquire lineage coordination before insertion. Snapshot rows are immutable afterward. |
| Ordinary snapshot callers | `notify/draft.py::_assess` → `seal_assessment` at 200; `assess_and_draft` and `notify/reassess.py::reassess_notice` call `_assess` | A lock only in the HTTP approve route would not serialize either writer. Preserve current reassess semantics. |
| Confession snapshot caller | `notify/confession.py::mint_correction_audience` → `seal_assessment(...harm_correction=True)`, 223–226 | Uses a different lineage on the same card; the protocol must keep ordinary and confession selection distinct. |
| Confession approval | `confession.py::compose_and_approve_confession`, 409–563 | Calls `record_approval` inside an outer transaction and asserts that the actual bound snapshot equals its own `confession_snapshot_id` (493–520). Keep this assertion. |
| Confession provenance and expiry | `confession.py`, correction key UPDATE at 486; `_authorize_under_the_lease`, expiry UPDATE at 1270 | Provenance is seated before approval; expiry is currently seated after C1b committed. Do not silently reinterpret this path as an ordinary live-review ceremony. |
| Lifecycle/reassessment | `notify/lifecycle.py::_move`, notice UPDATE at 179, optional pointer clear at 213; `reassess.py::reassess_notice`, state/pointer CAS at 200 | Compete for the notice row. Preserve state restrictions and baseline-approval CAS. |
| Dispatch/liveness | `notify/send.py`, notice UPDATEs at 602 and 976 | Existing state/pointer/frozen-content behavior must continue; postapproval wire verification is not a substitute for honest approval insertion. |
| Freeze | `notify/freeze.py::set_freeze`, global UPDATE at 83 and tenant upsert at 101 | Global row exists; tenant first throw inserts an absent row. See separate freeze boundary below. |

This is an inventory of production source writes inspected, not a proof that arbitrary external SQL cannot reach the tables. Existing migration triggers remain necessary and unchanged. `0106::forbid_notice_content_change_after_approval` (178–218) rejects later content moves and approval re-pointing, but it cannot fix a mismatched artifact inserted before the notice becomes approved.

### Lock pitfalls that must be tested

- A lock on the selected snapshot row cannot stop an INSERT of a newer row. A notice row lock cannot do that either.
- Avoid the shortcut of locking the parent card `FOR UPDATE` without examining FK lock acquisition. Impact snapshots, audiences, notices, and approvals reference the card (`0004`, `0006`). Transactions that already hold parent key-share locks and then upgrade can deadlock, especially nested confession composition. An advisory protocol avoids relying on those incidental FK locks.
- Keep lock order consistent: lineage coordination before notice rows, with deterministic ordering if an operation spans more than one. A caller that updates a notice first, then calls approval while another approval holds the lineage lock and waits for that notice, creates an inversion. Audit the actual outer callers, not only the helper.
- `conn.transaction()` inside C1b is a savepoint, not an independent commit. Transaction locks live to the outer commit. The top-level confession authorizer already uses a separate session-level correction lease (`confession.py::authorize_confession_send`, 999–1017) across several commits; preserve its idle/autocommit precondition and do not replace that lease with a transaction lock.
- Do not blindly run the approval act again after a deadlock/serialization exception. Read and show the current review again; the old user gesture must not become approval of a new review. Map expected contention failures honestly rather than returning an unexplained 500 or infinite retry.

## Confession authority and freeze boundary

The confession authorizer derives the original correcting human and reason, then mints an audience and calls `compose_and_approve_confession` (`confession.py::_authorize_under_the_lease`, 1245–1261). This is prior correction authority, not a new ordinary approval gesture. The function explicitly says C1c must use it because its exact confession-snapshot binding proof lives there (311–320). Preserve the correcting human, verbatim reason, exact-bound-snapshot assertion, safety floor, and rollback of notice/audience/approval/events on refusal. A generic optional `review=None` path must not accidentally reopen reason-only approval over HTTP. If the internal correction path needs a distinct mode, name it and retain its stronger authority/binding checks.

`freeze.py::_refuse_under_freeze` checks both switches with absent global = frozen and absent tenant = unfrozen (140–150). `compose_and_approve_confession` checks on entry, at `record_approval`, and immediately before its outer commit. Its own 532–560 comment records the residual: a freeze can commit after the last check but before confession commit. `FOR SHARE` on existing switch rows misses the first tenant insertion, and the comment explicitly objects to making the kill switch wait on a confession.

Moving approval's freeze read inside its transaction is necessary but does not close that final window. SERIALIZABLE is not a magic priority rule: overlapping operations can legally serialize with approval before freeze, and changing only one participant's isolation is not a complete protocol. Shared/exclusive advisory coordination can define a serial order but may make the freeze wait. Under the parent's explicit prohibition on changing safeguards, preserve the existing checks and report this residual unless the founder separately authorizes the concrete ordering design. Ordinary approval under a freeze remains lawful; the wire blocks sends. Do not add a blanket ordinary approval freeze refusal.

## Testable obligations for the cure

- FIRST review → SECOND instruction committed → FIRST approval request: 409, zero new approval and `notice.approved` rows, and no new approved state. A new visible review plus new user action can succeed and seals SECOND.
- Same body/count but different snapshot membership, criteria, graph or threshold commitment rejects the old review. Newest same-lineage stays server-derived; client snapshot IDs and client actor fields remain rejected. Opposite-lineage snapshot insertion must not replace the reviewed lineage.
- Any bound action-context change rejects; swapping a commitment between tenant/card/notice identities rejects even with identical body and audience shape.
- Concurrent instruction and approval, in both winning orders, produce either a coherent successful approval or a clean conflict; no stored artifact can contain FIRST instruction and SECOND body, and no successful signature disagrees with the columns it sealed.
- Concurrent same-lineage snapshot insertion and approval, in both winning orders, observe the agreed serialization point. If insertion wins, stale approval rejects. If approval wins, the later snapshot remains a later change governed by existing reassess/wire behavior; do not promise that the world stops changing after commit.
- Two approvals racing yield one winner and no permanent orphan approval for the loser. Force failure after INSERT and before CAS/event completion and prove rollback, including inside C1b's outer transaction.
- The review GET requires authentication, preserves flat cross-tenant/absent misses, writes no business rows, and exposes no full audience or private delivery addresses/tokens. The public card read's shape does not gain restrained references accidentally.
- UI assertions compare what was displayed with the exact object used for the POST. Stale 409 does not auto-resubmit, old confirmation does not survive review replacement, and the requested confirmation is usable by keyboard without timed holding.
- Existing confession floor, under-freeze refusals, prior correcting actor/reason, exact snapshot binding, and retry/lease obligations still pass. The freeze commit-window residual must remain visible if it remains unclosed.
- Historical artifacts retain their existing hash/wire behavior; new reviewed metadata is covered by the new hash format. A field removal, changed metadata, or unsupported review version fails verification.

Tests should use controlled concurrent transactions with barriers, not sleeps as evidence. Existing `test_console_approve.py` proves same-lineage count equality in an unmoving world (notably `test_...` around 294–347), and `test_notify_compose.py` already has an artifact-hook competition witness around 584–602; extend reachable mechanisms rather than claiming those sequential tests prove the new concurrency invariant.

## Limits and recorded stop

This review does not settle full assertion-ratification, complete audience-view/audit implementation, arbitrary privileged SQL, the existing definition of newest, or postapproval expiry policy. It does not amend gates, safeguards, sealed files, founder wording, or any parked package. It identifies a concrete content/snapshot cure and a separate freeze decision, with evidence sufficient for a maker to prepare tests and a fresh reviewer to judge the resulting diff.

Recorded stop: bounded design review complete. Next action belongs to the parent: choose and document the implementation boundary, prepare failing witnesses, and obtain an independent review of the actual cure. This document must not be relayed as approval to land that future code.

## Read-back corrections, same review

The source name in evidence item 1 is `CaseRoom.tsx::SignPanel`, not `SignNotice`; its name is at 395 and its cited commit/body lines remain correct. The lifecycle writer in the inventory is `notify/lifecycle.py::_end_notice` (159), not `_move`; its cited UPDATE lines remain correct. In the freeze inventory, the global UPDATE begins at 82 and its WHERE is at 83; the tenant upsert's `cur.execute` begins at 101 and its SQL at 102. The complete `_refuse_under_freeze` query is 136–144, not only 140–150. These are corrections to my source labels, not changed product findings.

The clean-tree statement in the orientation paragraph was measured before report creation. The final read-back found `?? packages/spine/tests/test_approval_review.py`, while HEAD remains the reviewed commit. This reviewer did not create or read that new test; the parent is independently preparing the cure. No claim in this report covers that file or any future diff. My only authored path is this off-tree report.
