# Correction origin: recognizable human review — proposal, 2026-09-15

Report-only, T0/off-cliff investigation. No runtime, schema, policy, sealed record, gate or product source was changed. This is a proposed interface for root's engineering agreement, not an independent approval or enactment. The 45-source correction packet and current client inputs remain frozen. Their earlier technical approvals do not establish this missing human review.

## Recommendation and its boundary

Show the exact source references **and recognizable source wording when that wording is currently available through the existing notice projection**. Put it beside the proposed correction wording, with the source approval time and notice state. Show the exact source obligation and the obligation this notice will use. Do not fetch an old approval's body merely because its identifier was captured or its words once went outward.

The six identifiers alone are useful for distinguishing two notices, two approvals, two assessments, and two obligation slots. They prevent a same-count or same-text substitution from looking like the same target. They are not enough to establish that an operator recognized the guidance being corrected. An identifier-only implementation would be a provenance display, not complete human review.

This recommendation qualifies only an already-existing **draft/pending correction notice's console approval review**. C1c currently calls C1a and immediately approving C1b internally. This proposal neither inserts a second approval ceremony nor changes whose reason/name C1b records. Human review before that separate consequential path remains unfinished; exposing these fields in CaseRoom after C1b has approved cannot retroactively supply it.

## Measured existing boundary

The exact source paths and hashes are in `source-bindings.json`; line references below are to those files, not guessed current product equivalents.

1. `notify/compose.py:285–328` reads the actual notice's card, audience index and lineage; a correction artifact includes its version and the four captured source identities plus `anchor_card_id` and `anchor_audience_idx`. Its `snapshot_id` names the distinct correction assessment. Lines 332–346 version the hash without changing the thirteen legacy hash fields.
2. `notify/approval_review.py:51–70` binds the **complete private artifact** in the existing blinded v1 review. Lines 22–31 project only nine public fields. Lines 73–91 return that projection. A private commitment is neither a display nor proof of comprehension.
3. Current `noticeReview.ts:112–145` expects exactly those nine fields and rejects any extra key. Its current `CaseRoom.tsx:414–445` shows target terms, actor/reason, correction wording and audience count, but no source notice/approval/assessment/obligation or anchor relation.
4. `notice_action_review.py:87–123` takes the target notice/lineage and parent locks, correction freeze scopes where applicable, then locks/rechecks the whole actor and same cookie. Its outer HMAC binds the public review, full actor, raw reason and hidden parent/freeze inputs. It has no current source-notice input. `console_api.py:1581–1679` preserves GET as a non-final artifact read and requires both inner and outer commitments on final approval.
5. `correction_origin.py:137–151` validates captured provenance for C1b: current source audience mapping, exact source artifact/hash/snapshot/context, and the captured approval or exact approved-side withdrawal evidence. Generic `rendering_artifact` and console approval do not call this validator. Merely displaying source history must not be reported as adding these missing generic-path eligibility checks.
6. `confession.py:187–251` approves during C1b; `:941–957` shows C1c invoking C1a then C1b without a user-visible pause. `console_api.py:2267–2292` deliberately accepts no fresh reason or approver for `/confessions`; `:2312–2319` separately records the unresolved expiry-setting-by-another-operator question. No answer to that question is invented here.

## What the current operator can recognize, and why

The existing notice read is the applicable finite content projection, not the full private approval artifact or report record.

| Current source fact | Existing path | What it permits here |
|---|---|---|
| Exact currently referenced approved wording | `notice_read.py:316–327` joins approvals only through `n.approval_id`; `:423–442` passes its artifact to `send.signed_words` | Reuse these exact words when this current approval is the captured approval. Never re-render them or replace them with an inferred summary. |
| Source approval time | Same join; `:522–525`; `CaseRoom.tsx:175–194` | Show the full validated timestamp, rather than only the existing time-of-day display, to distinguish source records. |
| Source state, urgency, owner and expiry | `notice_read.py:267–285,532–535` | State is useful context. Owner/reason/urgency/expiry are already displayed but need not be copied into this new comparison merely for completeness. |
| Current unsigned/source-column wording | `_words:443–459` after no current approval | It describes today's source notice columns. It is **not** the captured historical approval's wording. Do not put it in the proposed “captured approval” comparison. |
| Correction-event reference and readable literal/time | `notice_read.py:324–325,527–531` | Existing linkage only. It does not independently prove the event, the harm, the source approval relationship or reach. No additional event payload is exposed. |
| Report title/raw report/person details | Not part of this notice read | Do not manufacture a title from the report or join raw report, membership, endpoint, dependency trace or delivery rows for recognition. |

`CaseRoom` currently renders source notice IDs and a card's notices; it has no verified per-notice deep-link contract. A later consumer may add a local link to an actually rendered source article, but must not invent a route or imply that following a link supplies the missing historical authority. Approval IDs and audience indexes are references, not friendly titles.

The access basis is narrow. `approval_review.safe_view:22–31` explicitly denies that identity grants dependency evidence. The current notice reader's header (`notice_read.py:17–41,84–94`) describes the tenant-scoped, person-detail-free projection and D-086's signed-words rule. `console_api.py:896–924` implements that existing read without a `require_operator` dependency under the declared T0 posture; it is not a new source of action authority. This proposal's richer preparation stays authenticated and reuses only the currently visible content branch. It does not widen that public endpoint.

Migration `0015_console_read_path.sql` separately makes report identity ungranted and elevated report content NULL. It grants no general historical-approval capability. Neither the inspected notice query nor `_words` reads a report's shield level, a per-notice privacy status, or a historical-access entitlement. Therefore:

- It is false to say this notice reader dynamically rechecks all possible shield changes. It does not.
- It is also false to treat an old outward signature as permanent historical-content access. The current notice projection follows the current pointer.
- A cleared/replaced pointer must not cause a direct fetch of captured historical words in the new review. Existing no-content/refusal results remain real limits.
- If an applicable current access rule is added or changed, the new context must consume its result and bind that result before confirmation. A guessed default “still public” is not allowed. Session/actor change or revocation clears the client's private context as today.

`templates.py:44–75,99–117` grounds the intended person-free body in ratified selection/slots and names its residual: the type/PII checks cannot prove that a graph label contains no personal name. This proposal inherits the current lawful projection; it does not call every historical string safe merely because `signed_words` returns it. The latter is only a field reader (`send.py:722–744`), not an access-control or content-audit mechanism.

## Exact proposed public contract

No endpoint is added. Keep the existing request and final result keys. Version the changed public projection explicitly; do not change the private v1 review/history format to achieve a UI version bump.

`POST /api/console/notices/{notice_id}/approval-review` still accepts exactly `{reason: string}`. The reason is the exact decoded string/codepoints; no claim is made about JSON escape bytes. Existing plain-line/2,000-codepoint limits and raw approval storage survive.

Successful preparation:

```ts
type Origin = {
  source_notice_id: string;       // UUID
  source_approval_id: string;     // UUID
  source_snapshot_id: string;     // UUID
  source_audience_idx: number;    // exact signed SQL integer
  anchor_card_id: string;         // UUID
  anchor_audience_idx: number;    // exact signed SQL integer
}
type SourceContext =
  | {
      kind: 'current_captured_approval';
      notice_state: string;       // exact existing notice-state enum
      approved_at: string;        // validated existing timestamp
      words: {
        source: 'signed_artifact'; body: string;
        refusal: null; instruction: string | null;
      };
    }
  | {
      kind: 'unavailable';
      reason: 'captured_approval_not_current' | 'source_words_unavailable';
    };
type ApprovalActionReviewV2 = {
  format: 'notice-approval-action-review/v2';
  approval: {
    format: 'notice-approval-review/v1'; // underlying blinded history, unchanged
    view_format: 'notice-approval-view/v2';
    // All eleven existing NoticeTerms keys, approver_ref and commitment remain.
    // view retains all nine existing keys and adds exactly:
    view: ExistingNineFieldView & { correction_origin: Origin | null };
    // commitment: existing blinded full-artifact commitment
  };
  correction_source: SourceContext | null;
  actor: ExactExistingFiveFieldWhoAmI;
  reason: string;
  commitment: string; // outer keyed concurrency precondition
}
```

The code block uses named existing types to avoid repeating their definitions; it does not authorize omitted runtime keys. The exact outer six keys are `format, approval, correction_source, actor, reason, commitment`. The inner response has its existing keys plus `view_format`; its view has exactly ten keys. All union branches reject unknown keys and wrong types.

Rules:

- An ordinary notice has `correction_origin=null` and `correction_source=null`. A correction requires a complete, typed, recognized-version origin from the actual artifact. No optional-origin compatibility fallback for a new correction approval.
- Origin fields are exactly the six artifact values, never taken from the client, a latest-source query, count, rendered-text equality, slot zero, or newest notice. `anchor_card_id` and `anchor_audience_idx` must equal the current notice terms. Existing target card supplies the source card scope only because the captured relationship is same-card and the stored snapshot/notice predicates establish it.
- The correction assessment is the existing `view.snapshot_id`, distinct from `source_snapshot_id`. The existing recipient count remains the proposed correction audience's count. It is not a count of proven harm, people previously reached, or ratified outsiders.
- `current_captured_approval` is available only when the current same-tenant/card source notice still references **that exact captured approval**, and the currently allowed signed-words projection returns a real string. Validate the captured artifact/hash and exact snapshot relationship using the existing helpers; never project the private artifact wholesale. `approved_at` comes from that exact current approval. A JSON array, number or object is not wording.
- The unavailable union is an explicit display limit, not proof that a source notice or approval never existed. Do not expose a different approval's body under the captured approval's label. A source with a different/cleared pointer uses `captured_approval_not_current`; a current captured approval with no admitted signed body uses `source_words_unavailable`. Missing/cross-tenant source relations are a flat preparation refusal, not an enumeration response.
- `withdrawn` alone does not determine availability. An ended source retaining the captured pointer can provide current signed words; an approved-side withdrawal that cleared the pointer cannot. No assumption is made from the state name alone.
- Index validation is signed SQL range `[-2147483648,2147483647]`, safe integer and not boolean/string. Current `noticeReview.terms` rejects negative indexes; extending this consumer must correct that existing type mismatch with a maintained negative-index control. Do not invent nonnegative source/target indexes.
- Database UUID target comparisons use UUID identity. Full five-field configured actor identity stays exact. Current `parseReview` uses raw string equality for returned target/tenant strings; an equivalent uppercase UUID must not fail or be used to normalize the actor. This needs a finite compatibility probe, not a changed WhoAmI contract.

`GET .../approval-review` may return the new `view_format` and ten-key view as its explicitly non-final artifact read. It must not be used to enable final approval; recognizable current source context and full actor/reason belong to the authenticated POST preparation. No new content is fetched for the GET. The final POST requires the v2 outer commitment and cannot accept an old nine-field/outer-v1 review as a complete new correction review.

`POST .../approve` stays `{reason, review_commitment, action_commitment}`; it rebuilds the same v2 preparation under locks, compares the outer commitment, and uses the existing v1 inner commitment in `record_approval`. Success stays `{approval_id, state:'approved', approved_by}` from the actual result. This records approval, not delivery, human comprehension or a second-person witness. It does not add a durable outer-review receipt or recover an uncertain request.

`POST .../reject-review` and `POST .../reject` stay unchanged. Refusal must remain available without a correction assessment, recognizable source wording, origin projection, historical source permission or a renderer. No origin requirement is added to refusal.

## Locks, versioning and actual eligibility

The new current-source context is a material review input. Reading it once outside the lock, or rechecking it before the existing final wait, is insufficient. Never add a source row wait after `locked_actor` or acquire a new contested source child under the parent.

Proposed finite approval-specific order (to be established by actual two-connection tests before acceptance): identify the target card/lineage without trusting it; take both existing lineage scopes in their established ordinary→corrective order for a correction; identify the derived correction snapshot/source; lock the known target and source notices in UUID order; freshly re-read and require the discovered identities/mappings still match; then take the existing parent NO KEY UPDATE, correction freeze scopes, directory/other existing write dependencies, and finally same-cookie reauthentication. If a waited read discovers a different source notice, refuse; do not lock an undisplayed replacement underneath already held rows.

This order follows the concrete current orders: `approval_lock.py:17–50`; correction capture's both-lineages→source notice→source audience→parent (`correction_origin.py:34–64`); Holds discharge's sorted notices→audience→parent and notice-ending's notice→deliveries→audience→parent (`holds_review.py:49–88,140–148`). The projection needs no audience lock merely to show immutable source and target indexes. Any subsequent eligibility work reading a mutable audience must add its existing ordered child lock before the parent. No generic action framework, table lock, new advisory-key family, definer, grant or schema is proposed.

Keep READ COMMITTED explicit. Existing source eligibility, mutation ordering and all post-lock authorization paths need actual witnesses; the source inspection is not a deadlock proof. Verify failure paths also run the current authorization check after waits and translate current-session failure to 401, not an accidental source-conflict 409. Target, source, actual rendering/access result, full actor, raw reason, key and the existing hidden parent/freeze inputs all enter the outer keyed commitment. Immutable source content is read through the protected current association. Retain hidden source identity/state/selection inputs even if displayed words happen to match.

The private v1 artifact/history and its opening remain unchanged. Public `view_format`, source display context and the outer v2 format are bound in the outer HMAC. They are **not newly persisted in the sealed approval history**. The existing approval artifact retains the six origin/anchor fields, and the existing private v1 review remains reconstructible where its retained opening exists. No claim is made that an old sealed record proves which screen/version/context a human saw.

New correction assessment, target/anchor/words/proposal/actor changes, key rotation, and freeze/parent input changes invalidate the final comparison. A source approval-pointer/state/selection/context change also invalidates v2 even if recipient count or wording stays equal. This requires binding the actual current source dependencies, not the public count alone. A lawful source withdrawal **before** preparation may be represented as unavailable history; a withdrawal **after** preparation requires fresh review. No review/session lifetime is extended.

There is a separate existing eligibility gap: generic approval does not re-run C1b's current captured-source/ended-anchor qualifications. The meaningful display cannot conceal that gap. Before claiming a complete correction approval flow, implement or explicitly confine the supported caller to the existing C1b qualifications under the above ordered locks, without introducing a new policy. This proposal does not decide that an unavailable source body invalidates an otherwise lawful stored correction, nor that a changed source approval becomes eligible merely after another review. The actor's ability to recognize exact historical guidance when its current content projection is unavailable remains an honest incomplete journey.

## Applicability and unfinished journeys

| Case | Proposed display / unchanged behavior | Limit |
|---|---|---|
| Ordinary notice approval | Nine existing facts, `correction_origin=null`, no source panel | Existing approval/refusal behavior remains. |
| Active source, incomplete protect, originated correction | Currently referenced captured source words beside proposed correction; show distinct source/target indexes if they differ | New unserved target was C1b's existing incomplete-protect behavior. Do not call it an ended-obligation reuse. |
| Reopened correction with completed protect | Same captured source relationship; show same source/target index when actual artifact says so | Do not infer that it is ended/served/discharged merely from equality. Actual C1b predicates remain the eligibility basis; no protect reset or fabricated service. |
| Source resolved/expired/withdrawn, captured pointer retained | Current captured signed words and actual source state/time | Ended is not recalled, delivered, read, or fixed. |
| Valid capture followed by approved-side withdrawal clearing pointer | Exact references plus explicit unavailable captured wording; no historical body lookup | Candidate C1b can validate real withdrawal evidence. This display alone cannot complete exact historical wording recognition. |
| C1a starts after pointer-clearing withdrawal | Existing narrow refusal remains | Needs exact historical selection/provenance/access path. No latest-approval inference. |
| Replacement source approval | Never display replacement words as the captured approval; a changed context stales review | C1b's existing source-mismatch refusal is not weakened. Generic approval eligibility still needs its explicit cure. |
| New approval over legacy correction assessment without origin | Existing compose refusal; no invented origin or null-as-ordinary branch | Old approved artifacts/history are not rewritten. Historical current notice read may remain readable without claiming originated review. |
| Direct C1b with null correction event | Storage compatibility remains as 0087 permits | No manufactured sealed correction event or assertion that a human reviewed this new UI. |
| C1c automatic constructor/approval | No new per-case sign-off or changed recorded approver/reason | A real pre-act review of source/anchor and expiry, preserving its lease/multi-transaction behavior, is a separate implementation arc. Review cannot mint C1a/C1b rows just to obtain IDs. |
| Merged survivor, prior not-campus G4, outsiders, freeze two-human case | Existing explicit exclusions/refusals remain | This projection supplies no transfer provenance, reporter action, expansion authority or second witness. |

## Candidate presentation and copy

The proposed correction body, proposed audience count, acting full identity, raw reason and native final control remain visible. Put the recognizable comparison ahead of secondary UUID references; do not hide the whole distinction inside a generic audience disclosure. Reuse native ReviewConfirm cancellation and retained-attempt behavior. No timer, new checkbox or phrase-to-type.

Provisional exact strings (not ratified by this report):

- Heading: **Correction source and proposed notice**.
- Available source heading: **Source wording from the currently referenced captured approval**.
- Comparison heading: **Proposed correction wording**.
- Facts: **Source notice**, **Captured source approval**, **Captured source assessment**, **Source obligation**, **Obligation used by this notice**, **Correction audience assessment**, **Source notice state at review**, **Source approval recorded at**.
- Derived relation, only after exact scope/index checks: **The source and this notice use the same recorded obligation.** / **The source and this notice use different recorded obligations.**
- Unavailable current pointer: **The captured approval is not the source notice's current approval. Its historical wording is not shown in this review.**
- Unavailable words: **The source notice's current captured approval has no readable signed wording in this review.**
- Evidence limit: **These references identify the source records and the obligation used by this notice. They do not establish that harm occurred or that anyone was reached.**
- If a review is retained after request submission: **Source facts and proposal reviewed before this request**. Its values remain historical review context, never a live reread or evidence that a proposed change occurred.

These are factual/contextual candidates for two independent truth/classification reviews and the applicable wording authority. No D10 blanket approval is inferred. Preserve the selected labels **Review notice approval / Approve this notice**, **Review notice refusal / Refuse this notice**, **Back to edit**, **Cancel review**. New source wording is rendered text, never interpreted HTML or a machine-generated friendly summary. Exact source context is redacted on identity/session change alongside the rest of the review.

## Small alternatives

1. **First recommendation:** exact reference projection plus the currently authorized, matching captured-approval body/time/state comparison above. It earns recognition where that existing content projection is available, needs a finite extra source-lock protocol, and honestly leaves unavailable historical cases unqualified for full human recognition.
2. **Smaller interim reference-only projection:** no new source-content lookup or lock. It exposes the provenance relationship but cannot be accepted as the whole human-review cure. Useful only if explicitly labelled an intermediate dependency.
3. **Richer historical comparison:** retrieve captured old approval words even after pointer clearing. Do not implement from outward/public history alone. First identify a current authorized historical-source selection and privacy projection, its version/epoch, and its withdrawal/access semantics. This is the coupled C1a-after-withdrawal prerequisite, not a reason to add a permissive fallback now.

## Bounded implementation and acceptance plan

Potential server owners: `notify/approval_review.py` (pure ten-key safe view/version), `notify/notice_action_review.py` (current-source context and outer-v2 binding), `approval_lock.py` or a narrow notice-specific helper (known source/target ordering), and only the approval-specific `console_api.py` adapters necessary to carry the representation. Reuse `correction_origin` validation helpers where their exact predicates apply; do not broaden their eligibility silently. Preserve all composed correction and Quarantine deltas. No `notice_read.py` query change is needed to reuse its projection policy; do not overwrite the independent suppression-cause cure.

Potential client owners: `noticeReview.ts`, `CaseRoom.tsx`, their existing finite fixtures/tests and `ApprovalReview.test.tsx`. Shared ReviewConfirm/session code should remain unchanged. The current frozen Quarantine-only wording successor does not change these bytes. A later maker must bind the exact then-current parent manifests and preserve the unrelated client70/server36 and correction45 work.

Before acceptance, maintained red→green controls must cover:

1. Same nine original facts but different source approval/assessment/obligation and same/different actual target anchors: distinct displayed references and opaque commitments, no count-based equality.
2. Recognizable exact source/correction bodies; same text under a different approval still distinguished by ID/time. No invented titles, private traces, membership refs, endpoints, raw report data, sample suppression flags, private openings or hashes in any response/error.
3. Current matching approval, resolved/expired/withdrawn matching pointer, real pointer-clearing withdrawal before/after review, replacement approval with identical text/count, missing signed words and legacy no-origin; no historical-body fallback. Exact current access failure must not become stale cached content.
4. Source mutation first and final first, both target/source UUID sort orders, correction capture/constructor, approval/reassessment, Holds discharge and notice ending. All locks before last current authorization; actor rename/disable, same-cookie expiry during each new wait, key rotation, foreign tenant and uppercase-equivalent UUIDs.
5. Negative/sparse SQL indexes; booleans, string indexes, arrays/objects, out-of-range/unsafe numbers, malformed UUIDs, unknown versions, missing/extra keys, false ordinary/null shape, different actor spelling, and timestamp normalization preserving microseconds. Freeze copied review values against later mutation.
6. Preparation/GET write nothing; stale final writes no approval/notice/event; actual final row/result association and whole rollback remain. Refusal still works with no assessment/origin/source words and fails 401 on a current-session loss.
7. Native review/cancel/Enter/Space/pointer behavior, source lookup without hidden final activation, source/body context at confirmation, identity redaction, pending/unknown latches and late callbacks. Never infer request success from an empty refreshed source/notice row.
8. Existing private v1 opening reconstruction and exact legacy artifact hashes remain; tests explicitly do not claim the outer v2 context became durable historical proof.

No PG, browser, network, full oracle or runtime acceptance test was run for this investigation. `inspection-evidence.json` is limited to measured input hashes and a pure execution of the existing nine-key `safe_view` function with fictional dictionaries: two distinct origins remain invisible to that projection. It is not a server binding, concurrency, privacy-policy or human-comprehension test. Root settles this protocol before any runtime implementation.
