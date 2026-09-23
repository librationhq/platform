# Correction review belongs before the actual acts

2026-09-15. Report-only, T0/off-cliff protocol investigation; no runtime, schema, API, UI, policy or sealed record changed. This supplement preserves and narrows the implementation priority of the original `../PROTOCOL-PROPOSAL.md` (`97221c6d66016517c92901f2767689ac712a4536d516f8b4d55d60701f8c2183`). Its source-access analysis and secondary draft-approval proposal remain evidence, not an implemented interface. Source paths and measured hashes for this supplement are in `source-bindings.json`.

## Finding and recommended sequence

The inspected console journey has **two human acts**: issue a correction, then authorize a confession with an explicit expiry after the correction is sealed. C1c performs C1a, C1b and arming without a browser review between them. An origin panel in CaseRoom after C1b approves would arrive too late. Implementing that panel first would improve a secondary internal draft path without completing the primary journey.

First settle and qualify the R3-owned causal receipt foundation. Then implement initial correction review and actual staging receipt, preserving the existing ability to record a correction even when a later confession is unavailable. Next implement a side-effect-free confession preparation and a separate untimed confirmation before C1a's first durable write, with phase-aware authorization, exact artifact comparison and recovery. Reuse the existing authority and stores. Do not insert a second approval ceremony between C1a and C1b, change the recorded approver, or introduce a fresh confession reason.

These are implementation phases within the complete correction journey, not separate definitions of completion. The full journey remains incomplete until historical source selection/access, terminal/reopen/merge duties and other explicitly named limitations below are qualified.

## Actual producer and transaction inventory

Line references are to the **server54 selected copies** for `console_api.py`, `confession.py`, `compose.py`, `correction_origin.py`, `people.py`, `notice_action_review.py` and `notice_read.py`; other paths identify the named unchanged public source. The selected server manifest is `exchange/console-server-composition-2026-09-15/source-manifest.json`, SHA `9a9ad34935f272c5988f5d2ce41dab6046140bf15490cd62da1be6281757ddae`.

| Entry or producer | Actual behavior | Consequence for human review |
|---|---|---|
| `console_api.py:2108–2206`, POST `/cards/{card_id}/corrections` | Accepts required raw reason, corrected event UUID, optional notice UUID and up to 500 harmed refs. Uses the witnessed session handle. Returns `staged`, derived `harm_correction`, `issued_by`; no staging ID. | Review belongs before this stage INSERT. Current endpoint has no review commitment or post-wait same-cookie check. |
| `notify/correction.py:31–97`, `issue_correction` | Checks source event and optional notice on this tenant/card, filters invisible refs, inserts `correction.issued` into staging and returns a boolean. Does not require a current approval, C1a membership, a completed correction anchor, or send eligibility. | Do not turn future confession prerequisites into permission to record a correction. Existing raw nonblank refs and reason are preserved, not rewritten. |
| `store/fold.py:317–323,431–479` | Successful folding inserts a new independently identified event and marks staging folded. Quarantine also marks staging folded. Existing staging has no causal event-ID link. | `folded=true` is not proof of successful sealing or identification of the intended event. A follow-up must use the new exact operational association, not newest/event-payload matching. |
| `console_api.py:2209–2323`, POST `/cards/{card_id}/confessions` | Accepts only sealed correction UUID and required expiry. Reads an actual approval afterward; returns notice ID, approved state, `approved_by` and current `authorized_by`. | Review belongs before this act starts. The actual setter and the original correcting author are distinct identities. No reason/approver input is added. |
| `confession.py:696–719,941–998`, C1c | Requires an IDLE autocommit connection; holds process and session-level event lease over C1a commit, C1b commit, then a separate expiry-plus-outbox transaction. | An outer HTTP transaction is incompatible with the existing lease contract. A late failure cannot automatically mean “nothing was recorded.” |
| `confession.py:73–184`, C1a | Resolves the named harmed refs against actual current memberships, borrows the captured source release/threshold context, creates a distinct correction assessment and stages its assessment event. | Preparation must share this computation without calling its irreversible seal merely to obtain an ID. Matching recipient counts do not bind the actual set. |
| `confession.py:187–251`, C1b | Locks/validates captured origin; reuses the exact ended anchor on reopened cards, or allocates a fresh unserved slot on the existing incomplete-protect path. Composes then records approval in the same transaction. | The draft is not a committed review stop on the successful C1b path. Failed C1b rolls its draft/approval back, but earlier C1a may already exist. |
| `notify/draft.py:56–59,128–131` and its inspected worker callers | `assess_and_draft` calls `compose_notice` without `harm_correction`; default is false. | Ordinary drafting is not a reachable correction-draft producer in this inventory. |
| `compose.py:403–407,551–577` | Direct `compose_notice(harm_correction=True)` can create a draft. | This remains an internal construction capability, not evidence of a current authoring UI. It must retain its own eligibility and review obligations if later exposed. |
| `notify/reassess.py:85–123,200–204` | Refuses `harm_correction` before assessment; the pending-approval CAS is for the permitted ordinary branch. | Reassessment does not provide the missing correction draft/pending journey. Its old comments about all approved endings being unavailable are stale; do not import those claims. |

The finite runtime call inventory in `inspection-evidence.json` covers the specifically named modules, not every repository file or dynamically loaded caller. The current selected `ConsoleShell`, `CaseRoom` and `Ledger` expose no correction/confession authoring requests in this inspected set. The model's abstract `notice_submit` edge is not an HTTP or worker producer. Direct C1b without `correction_event_id` remains lawful compatibility under migration 0087; this proposal does not manufacture an event for it.

## Shared receipt seam: one owner, one operational association

Root's 2026-09-15 coordination assigns `approval_code_review_one` the candidate 0128 foundation under `exchange/r3-receipt-engagement-2026-09-15/`. **The adopted design is a dependency, not yet an exact frozen API inspected here.** This packet adds no migration, association table, fold scheme or generic receipt service.

The agreed foundation is keyed by tenant and staging identity, with immutable tenant-coherent association to exactly one terminal outcome: actual sealed event or actual staging-quarantine row. Fold must obtain the actual `INSERT RETURNING` identity and create the association atomically. Its resolver distinguishes an existing unfolded pending staging row, exactly linked sealed, exactly linked quarantined, and otherwise unavailable. Old folded rows without a link are unavailable, never reconstructed by a heuristic. The foundation accepts an actual nullable card subject; the R3 pre-card receipt must not invent a card. The correction consumer, whose act is card-associated, additionally validates expected tenant/card/literal and actual actor on the linked event.

Current evidence for the seam is `0002_sealed_store.sql:109–122,156–164` plus `fold.py:431–479`: event and staging UUIDs are independent, event INSERT has no RETURNING, and quarantine and success both set folded. Identical payloads, `seq` proximity, last event, or latest notice cannot associate the intended act.

Correction issuance needs a small actual outcome receipt from `issue_correction`, preferably an optional private result preserving its current boolean return for existing internal callers. The HTTP result should identify its exact staging row and actual actor. It must not expose private payload or an unkeyed private-data hash. A shared operational link is not a cryptographic export proof of causality and not evidence that a human saw a screen. In particular the current canonical event envelope is not changed merely by adding a database association.

This foundation alone does **not** prevent a lost issuance response followed by a new duplicate POST. Before presenting recovery as complete, bind one intent to one actual staging result using the settled shared receipt/intent mechanism, or retain an explicit unresolved attempt and refuse to invite a blind new submission. Do not invent a second correction-only idempotency registry. Exact API/type names and any receipt-access policy await the foundation's frozen contract and root agreement.

## Slice 1: review and record the initial correction

The smallest useful consumer slice is the existing correction issuance act, its read-only preparation, native untimed review, and exact staged-outcome recovery. A correction is not a confession merely because a notice was selected. The initial screen identifies what the human says is wrong, who made that statement and whom the human named, without certifying that harm actually occurred.

Provisional protocol outline, **not a frozen endpoint/schema decision**:

```text
prepare correction (authenticated, read-only):
  input = existing CorrectionIn exactly
  output = versioned act + tenant/card/event/optional-notice target
           + exact five-field current actor
           + raw reason + raw supplied harmed refs
           + exact filtered refs which the existing writer will record
           + derived harm_correction boolean
           + permitted source context and its explicit availability
           + opaque keyed review commitment

final correction:
  input = same original proposal + review commitment
          + the agreed stable request/receipt identity, if the shared foundation supplies it
  output = exact actual staging outcome/receipt + actual issued_by
           + actual derived harm_correction; no sealed event claim
```

Keep raw decoded codepoints, including order/duplicates in the typed list, and use the existing visible-character predicate for the exact recorded projection. There is no Python `strip()` rewrite in `issue_correction`. Do not replace refs with names, accept caller-supplied actor fields, or recalculate the harmed set. The later C1a sorted/deduped membership assessment is a distinct transformation that its own review must bind. A list the user just supplied can be echoed for that same active request; this does not grant a general read of other people's historical correction payloads. Any newly accepted or returned malformed nested shape must fail strict parsing.

The corrected event's existing ledger projection supplies exact event identity, literal, actor and timestamp; payload values are not currently a safe public event projection. For an optional notice, reuse the original proposal's currently authorized source-wording rules. Show actual current approved wording only from the permitted current pointer, with its exact approval/time/state and source relationships. If no readable current approval exists, preserve explicit unavailable context; do not fetch old approval words, a report title, a graph-generated summary or audience details to make the preview look complete.

Issuance must still accept its existing lawful cases: no named harmed refs, no corrected notice, a notice without current approval, unavailable future memberships, a terminal card, or a currently frozen send path, provided the issuance act's own existing source and input predicates hold. These facts may limit the next journey but do not permit suppressing the institution's correction of its record. Do not claim any one of them was newly qualified for confession.

Lock current source/input dependencies in the existing supported child/parent and lineage order, including RI/result waits, before the last same-cookie current-operator check and exact comparison. Bind public source context plus hidden source versions/identities; same text/count under a replacement approval is not the same proposal. Keep database UUID comparisons semantic while the full configured WhoAmI and cookie identity remain exact. Preparation writes nothing. A final stale/conflict or reauthentication failure before this slice's only write must roll back the whole stage attempt.

### The source relationship cannot evaporate between the two human acts

Today's `correction.issued` payload names a notice but does not capture that notice's approval, snapshot or audience index. C1a reads those later (`confession.py:96–108`). Therefore reviewing source approval A at issuance, recording only its notice ID, and later capturing replacement approval B would silently change the source relationship. A later setter seeing B would not prove that the original correcting author chose B.

For a new reviewed correction, recommend a versioned durable source-context extension associated with the correction record: capture the exact available notice/approval/snapshot/index relationship that the initial review used, or explicit unavailability. Reuse the existing four-field origin vocabulary rather than storing duplicate private hashes. Existing notice identity stays in its existing payload key. Preserve old payloads and exact old hash meanings; validate recognized versions and reject false claims of reviewed origin, never synthesize one for legacy events. The exact representation, proof inclusion/export and the access to its context must be made concrete in the subsequent implementation packet. It is a **reserved sealed-payload/source-contract candidate**, not permission granted by this report.

An unavailable capture must not block initial issuance. Its later confession remains an explicitly unfinished historical-selection/meaningful-review branch; this supplement does not silently outlaw the existing branch or call an unrecognized historical notice fully reviewed. The current notice-only source reference is still useful for recording a correction. It is insufficient to prove a particular historical approval was reviewed.

## Slice 2: prepare confession before C1a, then confirm the existing act

This is an untimed review of the existing authorization to create the correction assessment, compose/approve using the sealed author's reason, set the required expiry and arm the existing delivery machinery. It is not a new approver input, second signature, or separate per-case approval class.

Extract a single side-effect-free plan from the existing C1a recipient construction, origin validation, C1b anchor selection and ratified template selection/rendering. Keep the guarded template renderer in `notify/templates.py`; `render_body:500–545` currently requires a persisted notice and checks ratified authority, so a preview must not bypass those checks with a second ad hoc string formatter. Reuse `select_and_fill:338–405` and its same slot validation/resolvers. The assessment must retain the borrowed source criteria/threshold context and actual membership evidence, not run an ordinary graph assessment. No assessment, notice, approval, stage or outbox row may be created solely to obtain review IDs.

Provisional fields for root's later interface agreement:

```text
prepare confession:
  input = existing {correction_event_id, expiry}, no reason/approver
  output = versioned act, exact tenant/card/correction event
           + exact current five-field expiry-setter identity
           + sealed correcting-author identity (only actual recorded fields)
           + exact proposed expiry and existing safety urgency
           + exact source relationship and permitted recognizable context
           + source obligation and proposed actual target-anchor relation
           + shared proposed correction wording and safe assessment projection
           + truthful currently known prior attempt records/limitations
           + opaque keyed commitment over full private plan and current dependencies

final confession:
  input = existing fields + the reviewed plan's commitment
          + shared attempt/receipt identity as agreed
  output = actual reached phase + exact actual associated records
           + actual approved_by + actual authorized_by
           + actual expiry/outbox result where established
```

Raw sealed reason and harmed refs stay the authority inputs; they are not replaced by the setter. Whether and how historical reason or named refs can be displayed must use an explicitly authorized purpose-bound projection. `console/ledger.py:57–62,104–128` currently exposes payload **keys**, not values; ordinary operator admission alone is not authority to reveal another correction's full payload. The safe assessment's public count is a display limit, while the private review binds the full exact member/evidence set. The preview must not report that count as proven harm, previous delivery, or ratified outsider expansion.

A useful comparison shows recognizable currently available source wording and the exact proposed correction wording, with source approval/time/state and secondary source/target identifiers. This gives a person something they can actually recognize; opaque IDs alone serve later audit. A proposed fresh anchor's index is provisional and must be compared with the actual allocation. On reopened cards, show the actual ended source obligation reused; do not infer eligibility from equal indexes. A source pointer cleared by valid withdrawal can remain valid captured provenance for C1b while its old wording is unavailable to the current source reader. Those two facts must not be collapsed.

The planned assessment, rendered words, source identities, anchor, proposal and authority must be the same inputs used by the real writes. Because the existing assessment/notice IDs are minted at INSERT, the implementation must choose one explicit pre-write binding technique: either reserve opaque prospective UUID values without persisting rows and have existing constructors accept/verify them, or use a canonical plan identity and verify the exact actual records against it at each INSERT boundary. Do not silently omit ID-bearing artifact fields or call a semantic subset the existing full artifact. Prefer the smallest technique supported by the shared receipt foundation and existing constructors after measurement; this report does not pick an uninspected new schema. Prospective IDs are never presented as records that exist.

### Current eligibility and all waits

The event lease still spans all phases on one idle autocommit connection. Canonicalize validated UUID identities before lease/comparison using the already prepared C1c cure; never normalize reason/handle strings. Rerun current eligibility and exact plan comparison under the real ordered lineage/source/anchor/parent/freeze/membership/template locks before C1a can commit. Existing source origin, G4 boundary, active/reopened state, protect state, ended-anchor predicates, current two-scope freeze policy and version/absence markers, prior notices/arming, expiry, template authority and all audience members/evidence are material inputs. Time-based membership freshness must be recomputed: a threshold crossing that changes the plan stales review, rather than freezing time to retain approval.

After every later phase's supported lock waits, reauthenticate the same cookie/current actor and verify the relevant still-current reviewed inputs **again before that phase writes**. A check made before the session advisory lease or only before C1a is insufficient. The operator callback must preserve direct internal APIs without pretending an internal author string is a console session. No new lease lifetime or session extension is allowed.

Do not lock newly discovered children underneath a held parent; a changed set requires refusal/review. READ COMMITTED is the supported premise unless another mode is separately qualified. The source/membership/template insertion and replacement races, ordinary/correction lineage interleavings and FK waits need real two-connection witnesses, not a counts-only fingerprint. This is a concrete extraction and locking investigation owed to implementation, not a proved deadlock schedule in this report.

### Partial outcomes and recovery are part of this act

| Last established durable phase | Truthful claim | Prohibited inference |
|---|---|---|
| Initial correction staged | Exact staging receipt exists | “Sealed correction” from stage ID/folded flag alone |
| Correction linked to actual sealed event | Exact operational stage→event association and actual event subject/actor/literal verified | Proof that the association itself was cryptographically exported, or that anyone was reached |
| C1a committed; later phase failed | Exact correction assessment exists, later result not established | “Nothing recorded” or silent new assessment on blind retry |
| C1b committed; arming absent | Exact approved notice/assessment exists; not established armed | Treating `approved` as a send, or an empty GET as outcome proof |
| Expiry and outbox committed | Exact chosen expiry and this actual dispatch item recorded | Delivery, provider acceptance, read, recall or terminal work established |
| Response/release/connection uncertain | Outcome needs reconciliation against the same attempt and actual records | A new confirmation that may repeat earlier intended work |

The existing double-arm rule reads every notice with the same correction event (`confession.py:899–939`). It permits an unarmed approved orphan and a fresh retry; `_arm_approved` explicitly excludes harm corrections. That is existing recovery behavior, not idempotent replay of the same assessment. The future UI must show/reconcile those records before a deliberate retry and bind them into the new review. Do not change it to automatic resend, silently recycle a different notice, or prohibit all retries as a substitute for recovery. Migration 0087 has no unique armed-event constraint; its existing supported-writer lease ceiling stays explicit.

Require actual `INSERT RETURNING` association for the new assessment, notice, approval, staging and outbox result the response claims. C1b already verifies its bound snapshot; keep that check. The shared fold association can reconcile each staged event, but it does not by itself identify which multi-transaction C1c attempt owns every row. If existing durable relations cannot identify that attempt without newest/count heuristics, prepare the smallest explicit continuation/receipt binding with the foundation owner. Do not claim root's 0128 association alone solves C1c recovery.

A structured outcome must distinguish pre-write refusal from partial completion. Current HTTP 409 catches any `ValueError` from C1c and can occur after C1a or C1b has committed; a future client cannot use the ordinary atomic-act rule that every recognized 409 means zero writes. Current-session failure remains 401 and must revoke the visit promptly; it must not erase a possibly partial attempt. A final error after arming, including lease release failure (`confession.py:745–757`), is unresolved until reconciled. Exact response keys/status taxonomy will be frozen only after the shared outcome seam and supported phase recovery are established.

## Identity, authority and applicability

`console_api.py:2212–2224` takes the confession's recorded author/reason from the sealed correction. Lines 2254–2261 explicitly leave §11-A39 unresolved: the current expiry setter can differ from that author. Preserve the existing admitted behavior while distinguishing **current operator setting expiry** from **author recorded on the correction and derived approval**. A current five-field setter does not create missing historical full identity for the author. A setter's review does not prove that the author reviewed later template wording. No author-only route restriction, identity substitution, second approval or new reason is proposed to “solve” this uncertainty.

| Case | Required treatment in the phased work |
|---|---|
| Initial typo/record correction, no harmed list or notice | Still recordable under existing issuance predicates; do not force a confession. |
| C1a active source/incomplete protect | Review actual captured source and distinct correction audience; fresh unserved anchor only where existing C1b permits it. |
| C1b reopened/completed protect | Review exact ended original obligation and distinct harmed assessment; no protect reset, fresh fabricated obligation or exemption. |
| Capture then lawful approved-side withdrawal | Existing immutable origin/actual withdrawal evidence may qualify C1b; current historical words can still be unavailable. No null-pointer guess. |
| C1a begins after pointer-clearing withdrawal | Exact historical-source selection/provenance/access remains unfinished. Do not choose latest approval or count delivery rows to invent it. |
| Replacement source approval | Never silently replace captured source; exact reviewed/current predicates must determine refusal, not identical text/count. |
| Legacy correction event without new reviewed-origin record | Preserve lawful historic meaning; do not certify new human review. Needs explicit legacy continuation treatment, not manufactured backfill. |
| Existing correction assessment without origin | Preserve the origin candidate's fail-closed new-construction boundary; do not downgrade it to ordinary. |
| Direct C1b with null event | Existing internal compatibility remains; no claim of this console ceremony or fabricated causal correction receipt. |
| Separate generic correction draft/pending approval | Original proposal remains a secondary consumer task, with full current eligibility validation; no extra CaseRoom approval inserted after normal C1b. |
| Prior not-campus G4, merge survivor/transfer, reopen producer, outsiders, reach expiry and retention | Existing explicit missing-work boundaries remain. Neither source projection nor initial naming supplies these duties or expansion authority. |
| Corrections under freeze | Existing two-human or ratified independent-channel fallback is still required; selected R6 grants no bypass. Initial record correction remains available. |

The Q6 design governs the interaction and binding but the selected label table contains **no correction-issuance or confession-authorization pair**. Therefore this investigation does not attribute new exact labels to the founder. Prepare two act-specific review/final pairs and precise consequences as later candidate copy; retain **Back to edit** and **Cancel review**. Do not describe a staged act as sealed, an armed notice as delivered, or the setter as its author. Retained review facts must be explicitly historical proposals after pending/refused/partial/success states. New consequential copy requires the applicable independent classification/wording process; this report supplies none.

## Ownership, acceptance and decision boundary

Foundation owner: candidate migration 0128, immutable operational association, actual fold result and resolver. Correction maker after root agreement: `notify/correction.py`, initial review helper/routes; then shared read-only C1 plan extraction in `notify/confession.py`, `criteria/people.py` and guarded `notify/templates.py` only as required, phase-specific adapter and tests. Origin/source payload version and any exact attempt binding are separately identified reserved candidates. Consumer owner: a real correction/confession authoring flow using the accepted ReviewConfirm/session/attempt patterns; then the secondary `noticeReview.ts`/CaseRoom extension if that draft path is supported. Do not edit independent `notice_read` query/cause work, invent a generic action framework or expose private event payloads through Ledger.

Before implementation acceptance, actual evidence must establish:

1. Preparation produces no snapshot/notice/approval/staging/outbox writes, including late render failure. Initial issuance remains available in its lawful no-notice/no-harmed/future-ineligible cases.
2. Actual source A→replacement B and capture→withdrawal interleavings distinguish recognition, eligibility and availability. No source context is guessed from IDs/counts or retrieved beyond the authorized projection. Malformed/cross-tenant/private-value canaries do not leak through normal/error responses.
3. Exact membership changes with equal count, sparse/negative anchor indexes, actual source/target identity, template change, threshold crossing, freeze ABA and post-wait identity/session failure invalidate the applicable review before its phase writes.
4. Each phase's actual returned records match the reviewed plan; a mismatched result rolls back that phase's state/event together. Multi-transaction partial outcomes remain visible rather than falsely collapsed to a no-op.
5. Correction staging→sealed and staging→quarantine association, subject/literal/actor mismatches, legacy folded rows and null-card unrelated receipts use the R3 foundation exactly. Lost responses reconcile the same intended act without a duplicate issuance or blind C1c retry.
6. Both connection orders, UUID-equivalent lease keys, supported direct callers, existing unarmed-orphan behavior, existing worker exclusion, expiry+outbox atomicity and late unlock failure are exercised on owned real PG with no provider calls.
7. Actual native authoring journey distinguishes the two acts, raw author reason and current setter, never requires a second reason or approval, survives session/card/identity changes and pending/unknown/partial reloads, and performs no final request merely from review/cancel/focus/Enter opening review.

Ordinary implementation decisions include extracting shared pure computations, strict field parsing, current-lock revalidation, actual result association, phase-aware responses and component composition. Root has already selected the shared causal foundation; no founder question is needed to avoid duplicate mechanisms. Genuine unresolved authority/access issues must remain named: §11-A39's different setter, authorized historical/person-reference disclosure and missing governed branches. Reserved schema, sealed payload, safeguard/source and exact wording enactment are not permissions conveyed by engineering agreement. Do not settle those foundations by a convenient restriction or an undisclosed permissive fallback.

No runtime or database acceptance tests were run for this supplement. `inspection-evidence.json` contains only finite hash verification and AST/text call-site observations against the named sources. It is not a whole-repository caller census, a privacy authorization, a model proof, a PG lock witness, a feature approval or a formal door verdict. Stop at this report pending the shared foundation's frozen API and root's implementation assignment.
