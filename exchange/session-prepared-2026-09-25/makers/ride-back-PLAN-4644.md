*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

# PLAN 4644 — G-LS-1 governed reporter ride-back, before implementation

## 1. Decision requested and status

Read-only planning at `ac26388c7d8173a6d0942dbbfb351a58ace913b3`, clean `codex/entrance-resolve-road`, managed checkout `~/.codex/worktrees/records-part14/Libration AI Platform`. No source edits, migrations, tests, probes, branches, commits, installs, network or database resources in this follow-up. No agents spawned. Original records branch remains preserved. The prior unchanged-source blocker report was saved first as `entrance-road-MAKER-4644.md` (SHA-256 `4dda2517ce0f6afcc377496abdd3702166763288d993a90e26f5fec0367d9e92`).

**Recommend a connected governed-ask unit, not a positive-only endpoint.** The public contract already authorizes the opaque token, twelve questions, YES/NO semantics, inability answer, 72-hour nonresponse, promotion, human-approved governed sends and attestation restraint. Real implementation must join the close → draft → human approval → beat → delivered capability → reply → terminal path. It must not forge an ordinary impact audience to reach just the reporter.

**Two separate issues must not be collapsed:**

1. **Negative event vocabulary is an implementation gap with existing authority.** D-058's ratified public merger explicitly names `response_received` and `negative_received` descending into `verification.*` at build; F-009 and ruling 90 authorize a negative answer. These names were never minted. A new migration and synchronized nonsealed model/fold code can realize the already-ruled vocabulary; this needs release from this brief's “already-minted vocabulary only” constraint, not automatically a new founder promise. Old migration 0002 is untouched. Until that scope is accepted, no negative event is emitted under a substitute name.
2. **Negative recovery from an active `work_done` card is a real graph question.** A timely NO happens before a terminal; current correction reopen accepts only terminal bases, and the resolve graph has no `work_done → in_progress` edge. The sources require negative evidence not to average away and to split scope or reopen, but the inspected graph provides no active-card rework transition. Do not invent it. §9 states the narrow decision and interim safe state.

Planning is T0 off-cliff. Implementation would be **T2 cliff-adjacent**, with T3 boundaries for approved person-facing sends/replies, authentication/privacy, graph/proof changes, even though all witnesses use fictional people and fake adapters. Each connected unit needs its own explicit scope and independent maker/checker handoff. Real sends remain unpermitted.

## 2. Exact authority and what is already settled

| Promise | Existing authority | Implementation consequence |
|---|---|---|
| Skeleton is localized entrance opener / reporter ride-back | ruling 76, `exchange/RULINGS_2026-09-24.md:573–596` | `access.entrance`; do not substitute utility attestation |
| Ask reporter on their channel, bounded approved send, no silent verification | `ARCHITECTURE.md:362–375` | reporter-only immutable recipient binding, own approval, answer/window gate |
| Opaque per-ask URL and explicit Yes/No | `FORKS.md:402–459` F-009 ruled (A), and `exchange/RULINGS_2026-09-02.md:5` | additive ask identity, GET page + POST answer; never parse bare SMS YES (currently a START synonym) |
| Actual wording | ruling 90 :1038–1064; `exchange/SEATED_SENTENCES_2026-09-24.md` §§1,4 | new ratified template release, byte-equal text, record-filled slots only |
| Merged verification contract has authority | merger header :3–7; `DECISIONS.md:3024–3032`, D-058 item20 | contracts of record, not an unratified draft despite filename |
| 72 hours and closed set of six attestation reasons | `db/migrations/0005_releases.sql:248–261`; merger Part III :246–280 | read data, no new numeric window or reason |
| Localized reporter default must promote if others affected | merger :250–257, :284–305 | classify from actual population, never shrink a wider incident to make G-LS-2 green |
| Zero unresolved negative responses; split scope or reopen | merger :268–280; F-009 option A | NO is negative evidence, not silence and not confirmation |
| Three approval locks, exact signed recipient set and words | `ARCHITECTURE.md` §5.6 at :560–660; AC-2 | type token from persisted approval, schema FK/state guard, live epoch immediately before adapter |
| Current send-class table is orthogonal | migration 0085 :1–20 | do not add “reporter_ride_back” as one more severity/topic class |
| Consent/quiet hours/current address | `ARCHITECTURE.md:676–684`; current send `_consent_why`, `plan_channels`; ruling F-011, Sept-02 item7 | current suppression and current endpoint at mint AND drive; no borrowed emergency bypass |
| Elevated reporter subflows inherit shield | `ARCHITECTURE.md:103–155`; merger :257–259 | ordinary operator cannot see reporter token, identity or answer; shield-cleared approval requires the named officer/backup |
| Shield seats are genuinely unavailable | existing G-A16-b row; ruling75 cited there | do not invent or grant shield-cleared operator authority; elevated lane stays visibly unavailable until seats exist |
| Sealed words are not send permission | seated register “How a build uses it”; ruling90 | software/fake rehearsal only; no real-use authorization inferred |
| E* and floor are separate | doctrine §2 and dated admission; GROUNDWORK AC-1; merged floors AC-1/2 | one CLI story can be E* candidate, never the full repeated/scenario/lock-matrix floor |

No restricted founder/sealed lane or vault was opened. Their authority is read only through the sanctioned public merger and explicit permitted records. The seated register says a founder-lane question wins if already held there; that restricted cross-check remains for the accountable hand, not for this worker to bypass. No speculative prose fork is raised over this pointer.

## 3. Concrete data and module design

### 3.1 Reuse the governor; do not falsify an audience

The existing send stack is not generic: `compose_notice` needs an audience index; rendering/approval selects the newest impact snapshot of the notice's ordinary or harm-correction lineage; dispatch's `current_epoch` repeats that lineage lookup; delivery projections require a notice FK. A reporter-only ask cannot safely be inserted as a new ordinary impact snapshot: it could supersede the guidance population, change whose notice an operator signs, and manufacture or discharge a protect obligation. The confession-lineage bug documented in `compose.py` is precisely the warning.

**Recommended engineering shape:** add a closed typed subject `verification_ask` to the existing governed dispatch machinery, with its own immutable exact-recipient snapshot, while sharing the approval token, epoch/freeze/cap validator, outbox leasing, consent resolver, channel scheduling, adapter Protocols, delivery-state mover and ambiguity recovery. The subject resolver is a closed branch over `notice` and `verification_ask`; it is not a user callback or a generic arbitrary endpoint/body sender. Keep ordinary notice reads and lifecycle semantics unchanged.

Connected changes expected in `verification.py` (or a focused new `verification_ask.py`), `worker.py`, `api/app.py`, `api/console_api.py`, `notify/templates.py`, `notify/compose.py`, `notify/token.py`, `notify/dispatch.py`, `notify/send.py`, a restricted console reader, new migration(s), and `statespec/model.py` / `store/fold.py` only for admitted vocabulary and any separately ruled edge. These are connected flow changes; splitting them into independently unusable scaffolding is not a completion claim.

### 3.2 Additive storage, proposed exact responsibilities

- **Ratified ask template rows:** immutable release-scoped kind/leaf/text/declared slots/authority cite. Reuse `spine.releases.kind='verification'` rather than widen the release kind solely for convenience. Do not overload the existing unique `(urgency,harm_correction)` notice-template selector. One guarded template module remains the production reader, with its existing source-scan witnesses extended by addition, not disabled.
- **`verification_asks`:** tenant/card/report reference, opaque ask id, exact work-completion staging/event reference, exact claim/routing authority reference and leaf, map/template release, immutable safe slot values, exact single-recipient commitment/reference and channel basis, approver/approval reference, stage, sent/start/deadline, invalidation/completion metadata. Unique `(tenant,card,completion-ref,report-ref)` prevents duplicate beats creating duplicate asks. The payload binds report identity privately; public page never accepts a card id or reporter id from the client.
- **`verification_responses`:** immutable `(tenant,ask)` final answer row for YES or NO only, answer timestamp, source=`capability_holder`, event ref. Unique ask guarantees same answer retry is a read-back, conflicting retry a refusal. “Cannot tell” creates neither response row nor proof event and does not consume the capability.
- **Delivery generalization:** add a tenant-coherent `ask_id` subject FK and an exclusive-subject check to the existing per-channel projection (`notice_id XOR ask_id`), preserving the existing honesty ceiling and immutable endpoint/token identity. Existing notices remain notice-subject rows. Alternatively a separate ask-delivery table would require a second state machine; do not choose it merely to evade auditing the shared mover. This migration is connected to every query currently assuming non-null notice_id and must be reviewed as such.
- **Outbox:** typed payload carrying ask id and approval/token reference, never inline reporter contact, arbitrary content or callback. Existing outbox storage is generic JSON, but `_notice_of` currently refuses non-notice payloads, so adding the second validated subject is an explicit code change, not a way around that refusal.
- **Approvals:** reuse `spine.approvals` and case `approval_tokens`, which are card/tenant scoped and not inherently notice-only. Ask's immutable signed artifact includes recipient commitment, approved content/question/polarity, exact completion/claim refs, channel/expiry and class. No addition-policy audience growth for a single reporter. A changed plan is a new draft/approval, never a mutable approved row.
- **RLS and privilege:** every tenant table ENABLE + FORCE RLS with `spine.current_tenant()`, composite FKs, and explicit tenant predicates/session assertion. Ordinary `spine_console_reader` gains no base-table/report/contact/token grant. Expose a narrow definer projection over already-authorized aggregate/status/words only, with no private recipient columns. A dedicated least-privilege ask action/worker role may hold only the required lookup/write/stage grants; reuse existing connected role for migration administration, not as proof RLS works. Tests must actually SET LOCAL ROLE to a nonsuperuser for isolation assertions. Do not grant BYPASSRLS or SELECT ALL TABLES. Any necessary grants are a reviewed new capability, never hidden beneath “RLS already exists.”

**Reversal:** later additive migration disables new ask scheduling/selection and refuses new approvals, preserving sent asks, replies, approval artifacts and all proof events for read/verification. Revert application dispatch entry safely after outstanding leases are accounted for; never delete literal rows already used or rewrite old migrations/logs. A blanket drop-table down migration is not a lawful reversal of sent history.

## 4. Actual public flow and phase of approval

1. A report arrives through existing intake; the U-pass and graph choose the leaf and exact place, then work order is assigned/acknowledged/closed through existing routes. Work close seals the session's human and moves only to `work_done`.
2. A **worker beat** observes that actual completion fact, reads the authoritative leaf (latest ratification wins; otherwise routed leaf with its choosing run), and resolves the localized reporter eligibility. It creates exactly one **draft** ask, with no authorization and no send. No direct helper called by an end-to-end test to manufacture it.
3. Operator sees proposed safe question, place, class, one-recipient scope, channel and current availability, completion provenance and expiry/window conditions through a restricted console read. Drafting is not approval. The ordinary authenticated operator can approve only a default-shield card; elevated cards require a real shield-cleared seat once seated. Approval is a POST such as `/api/console/verification-asks/{ask_id}/approve`, with visible reason only and no actor/recipient/body override. Proposed route name is implementation detail, not existing API.
4. The next beat arms the ask and the shared governor calls **`load_token`** on the send path, checks row/schema approval, re-derives the exact artifact, freezes/cap/epoch and subject's current completion/claim/recipient state, then dispatches through declared fake or future real adapter. The current main's G-A2-b gap is not an excuse to omit the type lock from this new class. Main's remaining AC-2 debts remain separate.
5. The carrying SMS uses the exact seated sentence with place and an opaque `/n/{token}` link. The GET resolver discriminates the capability's stored subject (notice versus ask) without client-supplied type/id and without exposing whether a random token belonged to another campus. Existing notice GET stays its current behavior; ask GET does not answer, record reach, or confirm a fix.
6. Ask page displays one seated question and the three buttons. POST `/n/{token}` (proposed new method) accepts only `yes`, `no`, `cannot_tell`; client cannot name card, tenant, actor, class, report or completion. A shareable capability proves possession, not authenticated campus membership. Preserve intake's `unverified` tier; do not upgrade it because the address matched a roster.
7. YES with a current unconsumed ask and no unresolved negative can atomically insert response + stage its human-capability act + invoke existing `resolve_verified`. Protect independently completes by existing notice lifecycle. Terminal beat proves and seals the ending under the unchanged proof machinery.
8. NO handling and active-card recovery require §9's scoped resolution. Nothing silently maps it to `verification.confirmed` or `verification.unobtainable`.
9. No answer at expiry selects honest nonresponse. Worker invokes existing `close_unverified` only when protect/notice/emergency/stale guards permit. If an in-flight notice holds it, keep the due obligation and retry on later beats (ARCHITECTURE's deferred trigger), not “expired task done” before the card can close. Ask approval/retry must never reset the 72h clock once started.

### Channel/contact provenance and limits

The current web report accepts a self-asserted contact, not a member session (`api/app.py:128–141`); SMS carries an endpoint and an EXISTS provenance flag, not member identity (:759–775). Therefore a test must not magically use reporter_ref as a guaranteed membership key. Eligibility must keep endpoint/channel provenance separate from identity. For the first fictional web story use an exact unambiguous current contact mapping and explicitly disclose the contact remains self-asserted; do not fuzzy-match a phone or select an arbitrary member when multiple rows match. A missing/ambiguous channel or contact is an unavailable plan requiring visible handling, not permission to send to a guessed endpoint. SMS-origin reporter uses that channel; an email contact must not acquire an SMS ask solely because the roster has a phone. This is narrower than claiming all intake channels have a complete return capability.

## 5. Twelve seated questions and safe place filling

Copy all twelve verbatim into the ratified release, with complete mapping equality to the twelve reporter defaults in 0005. Do not hardcode a special entrance-only question while claiming class completion.

| Leaf | Question |
|---|---|
| access.entrance | You reported a door or entrance that could not be used. Can it be used now? |
| access.wayfinding | You reported a sign, map, or marking that was missing or wrong. Can you find the way now? |
| utility.lighting | You reported lighting that was out or failing. Is the light working now? |
| utility.hot_water | You reported hot water that was missing. Does hot water run there now? |
| condition.water_intrusion | You reported water coming in where it should not. Is it dry there now? |
| condition.surface_obstruction | You reported something blocking a path, stair, or floor. Is the way clear now? |
| condition.environmental | You reported heat, cold, air, or noise that made a space hard to use. Is the space usable now? |
| condition.pest | You reported pests. Is the space free of them now? |
| service.custodial | You reported an area that needed cleaning. Is it clean now? |
| service.waste | You reported waste that was not collected or was overflowing. Has it been dealt with? |
| service.grounds | You reported a problem with the grounds outdoors. Has it been put right? |
| service.food_operations | You reported a problem with food service there. Is it running as it should now? |

Lead, carrying SMS, answers and closing line are exact register §1. The “after an answer” thank-you is rendered after a persisted YES/NO only. **Cannot tell seals nothing**: leave the window running, show the same seated question/controls; do not falsely show “That is recorded against your report.” No new courtesy prose is needed for that path. §4 console class phrases/headlines are exact register text; substitute a privacy-safe actor label/reference, never raw reporter contact. If the current console actor field would disclose the reporter, this new subflow must not reuse it unfiltered.

`{place}` follows `notify/templates.py::_place`: exactly one resolved entity in a ratified graph release, NAMEABLE allowlist, hypothesis quarantine excluded, existing slot/person-data guards and HTML escaping. Never derive a place from raw report prose, name a person or concatenate multiple candidate locations. Freeze resolved safe slots in the approved ask artifact; a later graph/claim change invalidates the ask rather than silently changing the page that approval covered. New privacy projection is not a blanket expansion of existing console privileges.

## 6. Authorization, token, answer and window invariants

- **Single recipient:** commitment binds the private report reference/endpoint provenance and one eligible recipient; protected details are not put into approval summaries or event payload values. A sample expansion creates a different class and approval, never changes this token's subject.
- **Approval at the right phase:** closed work and current attributable leaf first; persisted draft next; named human approval of exact question/place/scope next; live worker fence last. No upfront standing permission for arbitrary future wording or completion epochs.
- **Token:** UUID-style opaque random capability follows F-009; scoped to one immutable ask, tenant and work epoch, with no contact/id encoded in URL. One token can be reused on retries of the same ask; a genuinely new work epoch has a new token. Never expose it on ordinary operator routes, ledger actor refs, logs or exporter payloads; no Referrer, no-store, nosniff headers inherit existing page pattern. Unknown/cross-campus/inactive tokens fail uniformly. Token guessing/crypto probes are not part of this plan.
- **GET is not consent or response:** no GET side effect can consume an ask, confirm read, or imply the reporter answered. POST is explicit. No answer text parser or SMS consent interception.
- **Answer atomicity:** lock card then ask in consistent order, recheck current work/claim/reopen/approval scope/deadline, then insert response and stage event(s) in same transaction as any state move. Duplicate YES/NO returns the prior truthful result with no second event; conflicting second answer refuses rather than edits history. Cannot-tell leaves no durable response/event, can be followed by a real answer before expiry. Simultaneous answers serialize to one final response.
- **Window:** `nonresponse_hours=72` comes from 0005 and is not a new choice. Proposal starts response window at the first genuine governed send attempt/accept that establishes the ask, not draft creation or approval wait, and never extends it on retry/channel fallback. **Source bound:** F-009 says response within 72h, but inspected records do not pin whether the origin is provider attempt or accepted send (nor treatment of permanently ambiguous accept). Before code parent must settle this as an explicit engineering interpretation or identify an exact existing rule; do not silently claim that origin is ratified. No “confirmed delivery” claim follows an SMS accept. Approved send expiry must be checked independently; the default seven-day ordinary-notice seed must not leak into this 72-hour ask.
- **Consent/quiet:** use current per-channel suppression and live contact at both mint and drive, via the shared consent policy. An ask is a request to verify completed work, not automatically an urgent emergency because the original incident was urgent. **Source bound:** inherited incident urgency could bypass STOP through current `_consent_why`; no inspected source explicitly assigns ask urgency. Recommend routine follow-up treatment with no emergency exemption, but mark that as parent-accepted interpretation, not hidden ratification. Campus quiet hours and freeze still apply; silence and delay are not refusal by the reporter.
- **Invalidation:** changed authoritative claim, work-completion epoch, superseding correction, merge/shred, unsafe shield change, withdrawn/revoked authorization, or terminal/reopened card invalidates unsent asks and makes replies stale. The precise check includes references, not only `(active,work_done)`, because a different story can arrive at the same tuple. No mutation of old ask identity or reply. Changed plan requires new approval; never resurrect a consumed/expired token.

## 7. Askability and attestation restraint

Create one eligibility reader used by drafting, approval, sending and `attest_verification`, under the card lock where a move is possible. It reads authoritative class and population, known recipient/channel, live suppression and contact, current shield/authorization and pending/answered ask state. It reports positive availability, recorded unavailability or unknown — unknown is never “nobody can be asked.”

- Mapped reporter class + a lawful reachable reporter: attestation refuses even if operator supplies a recognized code and convenient override prose. A pending or sent ask, cannot-tell or silence cannot justify downgrading.
- More people than reporter/localized scope: mandatory promotion to affected_sample. Until sample implementation lands, visible unsupported/pending capability, no automatic operator attestation and no reporter-only completion. A one-person fictional tenant for G-LS-2 must still have real impact assessment and evidence that it is genuinely localized.
- Six codes stay the closed ratified set. Technical/instrumented classes keep their floor path. For a person-facing weakening, code+evidence+actor+old/new remain necessary, and actual observed availability must not contradict it.
- Missing contact or recorded suppression may establish channel unavailability, but cannot establish “no sample population.” “Reporter declined” is not cannot-tell, silence, delivery failure, or STOP on only one channel. A safety/privacy-risk judgment remains a named qualified human's evidenced assertion; do not invent a model that decides it.
- Safety-adjacent/contractor two-leg attestation evidence remains an existing gap; this arc must not imply it is solved merely by adding the ask guard.
- A historical unresolved NO blocks later attestation/YES for the same failed work epoch. Retiring that negative requires the actual reviewed rework/scope decision in §9, not a new clock or another token.

## 8. Proof, races, crash recovery and clone expectations

**Existing minted words:** `verification.class_selected`, `verification.ride_back_sent`, `verification.sample_sent` (unused by this reporter unit), `verification.confirmed`, `verification.unobtainable`. Selection must carry attributable class/leaf/source; send records only actual attempt/accepted-channel facts with explicit fake-wire provenance; confirmed means the fix held; unobtainable is the guarded nonresponse closure. Approval/delivery machinery retains its own already-minted truthful events. No existing literal is relabelled to carry failure.

**Already-authorized words awaiting mint:** `verification.response_received` and `verification.negative_received`, explicitly named by D-058 merger. New migration inserts them and updates `statespec/model.py::CLOSED_LITERALS`; producer/fold attribution and source classifier must synchronize in the same connected change. Current `store/fold.py:158–175` seats class_selected/confirmed as human-only and explicitly says new machine producers require reseating with evidence. Prefer an explicitly named human approval selecting the class and the token-holder's human response confirming it for the reporter unit, so no silent weakening to system attribution is needed. If automatic class-selection events are retained, the mixed-actor change is explicit and independently tested, never deletion of the human guard.

No sealed file needs changing for literal admission: new migration, state model, fold and ordinary witnesses are outside the sealed list. This is not permission to alter the oracle or its required gates. The published verifier remains unchanged; any required verifier format change would be a new stop, not an unannounced cure.

**Race/crash classes:** duplicate worker drafts (unique completion/report key); approval vs claim change (card/ask locks); approval revocation/freeze/cap movement between claim and drive (shared live fence); STOP/current address change during quiet-hour defer (live consent); concurrent YES/NO/cannot-tell (one immutable response); reply vs expiry/invalidation (same row locks and one clock comparison); stage insert failure (domain move rolls back); worker crash around provider boundary (sending/ambiguous, no fabricated receipt); retry reuses client ref/token, no new answer clock. Current dispatch documents no generic expired-claim reaper and no failing-item dead-letter ceiling; this unit must either reuse a properly implemented shared recovery or explicitly ship still held as incomplete. Do not invent a retry limit, pager identity or falsely call this crash-complete because send is idempotent.

All test resources use existing dependencies and db_util worker4644 only; fresh clone applies all migrations in order; no dependency installation or schema bootstrap side channel. Test-local TSA from existing helper and fake seams remain declared. Register cleanup before DB/temp/client acquisition. Run on available local platform with version outputs; Linux/native CI claims require parent evidence. Do not infer production readiness from a local fake accept or local TSA.

## 9. Narrow unresolved items and recommended handling

### N1 — NO at active/work_done: what is the lawful recovery transition?

Specific conflict: F-009's chosen token option says negative reopens through correction; D-058 says credible negative splits scope or reopens; current `statespec/model.py:321–328` only reopens terminal bases; resolve forward graph :447–466 has no rework edge. `close_unverified` means unavailable confirmation and cannot honestly absorb an explicit failure response. This is not the same problem as minting an already-named negative event.

**First recommendation for a founder graph decision:** define the active negative's explicit rework transition and its new completion epoch/assignment/work-order effects, keeping old close/negative evidence append-only, and name the scope-split route when the negative concerns only part. The smallest likely state shape is work_done back to in_progress, but it is **a proposal only**, not an implementation instruction; graph changes are a cliff and require his accepted path.

**Second recommendation:** retain `(active,work_done)`, persist/seal the negative, show an unresolved-negative task to the named operator and mechanically block verification/nonresponse terminal until an already-lawful or newly ruled correction/split resolves it. This can honestly record the reporter's answer without inventing a state edge, but it is an interim blocked recovery capability and not full G-LS-1/G-LS-2 completion for negative legs. The task's producer/event/kind and resolution semantics must be scoped, not inserted as arbitrary new escalation kinds.

Never use `verification.confirmed{answer:no}`, `unobtainable{negative:true}`, a raw SQL resolve UPDATE, or operator attestation to finish the story.

### N2 — Existing decisions to accept as engineering interpretations, not new missing numbers

The 72-hour number and token mechanism are ruled. The exact origin (attempt vs accept) and follow-up urgency need a bounded interpretation as described in §6; parent should accept the default or produce an existing source before maker writes it. No new window number or generic policy forum is needed. Similarly same-answer retry returns previous result, conflicting retry refuses, and per-work-epoch invalidation are conservative implementation choices implementing immutable evidence, not new promises.

### N3 — Known scoped dependencies, not surprise founder questions

Shield seats are already WAITS-FOUNDER (G-A16-b); do not ask to invent them. Samples are a separate missing capability mandated by promotion; reporter-only implementation must refuse to masquerade as it. Main's type-lock/policy-floor/claim-recovery debts are named prerequisites or retained limits, not reasons to bypass governance. No per-leaf wording is newly owed under ruling90.

## 10. Failure-first public-boundary witness plan

Write these failure classes before the code; public tests start with real reports and worker work, use only ordinary routes thereafter, and end with read-back/refusal/export. Existing-source fixtures are allowed only before first POST. A missing entry first fails as a precise missing route/ask, not as a weakened assertion. No sabotages or cryptographic fault injection prescribed.

| Class | Red-first public-boundary story | Artifact / decisive assertion |
|---|---|---|
| Real trigger/idempotence | fresh report→beat→assign/ack→console close→beat twice | exactly one draft ask tied to actual completion; before close none; close alone no verification |
| Three locks | draft with no approval; unauthenticated/body-actor approval; revoke/freeze between approval/drive | 401/422/409 or held boundary, zero fake-adapter calls; named persisted human and approved words on success |
| Exact recipient scope | one reporter plus unrelated resident; then true wider impacted scope | only intended reporter gets ask; widened scope refuses/promotes, never sends reporter class as full verification |
| Template/12 variants | table-driven fresh localized story for each default; ambiguous/non-nameable place | exact seated page question/polarity, safe slot or refused draft; no raw report/contact on page |
| Token privacy | own tenant token and ordinary unrelated/cross-tenant request; body naming another card | flat refusal/no state change; no token, endpoint, reporter details on ordinary console/read/export fields introduced by unit |
| Consent and held delivery | lawful draft/approval then STOP/suppression/contact removal while deferred | no call to that channel; live reason; no fabricated decline or confirmation |
| YES ending | fresh entrance story, approve→beat wire link→GET→POST yes→notice resolve→beat | reporter class/answer/close/terminal in untouched export; separate published CLI GREEN pinned to independent producer head |
| NO | actual sent link→POST no before terminal | negative recorded once, no confirmed/unobtainable, no resolved terminal; recovery only after N1 decision |
| Cannot tell | actual sent link→cannot_tell→read→later yes | no response/event for cannot-tell, unchanged deadline, no false recorded message; later lawful yes can complete |
| Duplicate and late reply | simultaneous same/different answer; expiry; changed claim/work; terminal/reopen | at most one response and one confirming move, stale/conflicting refuse, history unchanged |
| Silence/protect hold | no response through 72h; guidance still in flight then ends | no early close; later beat guarded closed_unverified and unobtainable, never confirmed |
| Attestation restraint | reachable person with each attempted weakening; separate genuinely unavailable fixture | route refuses convenience downgrade; only evidence-supported lawful floor path works; cannot-tell/timeout not decline |
| Crash recovery | ordinary fake adapter records attempt then raises declared ambiguity; subsequent beat | honest ambiguous state, durable pending work, no extra ask/clock/token; no claim stronger than observed |
| RLS/reduced role | route reader and nonsuperuser connection over own/foreign fixtures | cross-tenant invisible, ordinary reader denied raw contact/token columns; success not dependent on superuser fixture |
| Elevation | default card retro-elevates before approval or send/reply | no ordinary-operator disclosure or unauthorized send; unavailable shield route visible, no seat invented |

Tests should group boundary properties into a few end-to-end methods rather than decorate helpers. G-LS-2 remains the final fresh-tenant story with no manual state transitions or campus re-anchor. Any expected-red addition is committed before its implementing product code per doctrine; source fix is not made until parent accepts bounded scope.

## 11. Smallest honest implementation units and independent ownership

1. **Prerequisite decision/source release:** parent accepts use of D-058's already-named literal additions and scopes N1; settles clock/urgency interpretation. Independent reviewer verifies source mapping. No product edit until this step.
2. **One complete reporter ask path:** additive schema/templates, eligibility, actual close-driven worker draft, restricted human approval, typed shared dispatch, member token GET/POST, response/window gates, attestation restraint, restricted reader and source/model literal synchronization. Include boundary witnesses. Do not split this into a “done” table-only or endpoint-only landing; if split for review, each cut stays explicitly incomplete/unreachable until connected.
3. **Negative recovery/scope prerequisite:** if N1 cannot be implemented in unit2, negative evidence/refusal is honest interim capability and G-LS-1 stays qualified. Sample promotion is refused/visible until the sample unit; shield branch remains blocked until named seats exist. No full GREEN headline over these limits.
4. **G-LS-2 joined evidence:** its own new module, fresh tenant, existing U/model and wire seams, one authority from first beat, console work close, delivered reporter token, protect via lifecycle, resolved plus unchanged CLI. No changes to old witnesses to make it pass. Propose exact final method to E* by dated doctrine append only after actual artifact exists and a different checker signs.

Maker owns code/new tests; a different checker owns independent boundary and source review, including the no-new-unapproved-lane question and privacy/RLS read. A separate bypass reviewer is appropriate where actor guards/closed literal classification or shared send gates change; no maker self-signs. Parent owns full oracle/CI and formal records/ledger changes.

Focused verification depends on the actual diff: new ask/road module; existing `test_verification`, `test_notice_page`, `test_notice_templates`, `test_notify_dispatch`, `test_epoch_hold`, `test_console_dispatch`, relevant notify-send/actor/state/RLS suites touched by shared flow. Required architecture-map regeneration/check and deterministic landing/diff checks. Full oracle checks sealed literals, migration apply, structural census/RLS, model refinement, actor attribution, UI/API schema where changed, and existing notice journeys. Do not edit sealed gates or soften old tests. No new test is claimed SIGNAL/S2 without the separate doctrine experiment, and no existing test deletion is part of this plan.

## 12. Completion language and stop

Functional ask behavior, E* admission, AC-1/AC-2/AC-7 floors, platform reproduction and real-use permission are separate. A local positive fake story is not the eight-scenario/30-run AC-1 floor, the AC-2 matrices, assistive-technology completion, deployed pilot, real provider delivery or authenticated membership proof.

Measured planning checkpoint `2026-09-27 23:20:38 UTC` (`2026-09-28 04:50:38 IST`). Costs unavailable from this harness; no estimate invented. Planning source statements anchored to exact base above. Parent receives the source-grounded summary and this file. **Stop at plan handback; no implementation started or armed until parent scopes it.**

## 13. Parent-requested refinement — ruling100 and a concrete negative rework proposal

Appended after §12; qualifies §9's first recommendation, which called this a “founder graph decision” too readily. **Missing code is not a founder fork.** The exact delegation text is in `exchange/RULINGS_2026-09-25.md:5–9`, not Sept-24: ruling100 assigns data shapes, refusal classes, lock strengths and migration CHECKs to the hand inside existing promises; ruling101 gives engineering collisions their recorded process. The already-promised ability to answer NO and get failed work addressed does not become a new promise merely because the model lacks an implementation. The parent should first classify the concrete graph proposal below under that ruling, with its source reconciliation, and escalate only if it changes/refuses the promised outcome or the explicit canonical boundary cannot be reconciled. No maker presumes either classification silently.

**Exact canonical boundary, stronger than source absence:**

- `ARCHITECTURE.md:1442` defines `resolved/resolved_pending_proof/closed_unverified/closed_not_campus → reopened_for_correction` specifically for **“harm/error discovered post-terminal”**, a **“correction-only state”**.
- `ARCHITECTURE.md:1470–1473` calls the executable generated transition table **“the authoritative enumeration”**, and :1476–1485 gives the resolve projection as **“owner_assigned → acknowledged → in_progress → work_done → verified_resolved | closed_unverified”**.
- H-5 at :1567–1570 says **“one machine-checkable transition model … prose defers to the model.”** Thus the safe implementation cannot simply invoke the existing terminal-only `reopen_for_correction` on an active card, nor hand-write an UPDATE alongside the model. It needs a named refinement-model extension which explains why it realizes the existing F-009/D-058 negative promise rather than broadening the post-terminal correction state.
- `statespec/TRANSITIONS.generated.md:26,39–40` reflects that same boundary. These are generated/model files outside the sealed set; the constitution/AGENTS/oracle need no edit to add a lawful modeled action. The canonical model's change must be explicit in the work manifest and generated-table diff, not an incidental store cure.

### Concrete first proposal: active repair retry, not post-terminal correction reopen

**Proposed new internal action** `verification_rework` (name provisional):

- Guard: base=`active`, resolve=`work_done`; a current ask bound to the newest genuine `done` close has a newly accepted NO; ask not expired, superseded or consumed; no competing newer repair epoch; lock card→ask→work lease in deterministic order. An existing unresolved-negative marker prevents double entry. The action is not allowed on terminal bases and does not widen `REOPENABLE`.
- Atomic effect: persist immutable response, stage `verification.response_received` and already-authorized `verification.negative_received`, mark that completion attempt disproven, invalidate every remaining token/approval for that completion, and move **only resolve** `work_done → in_progress`. Keep base active; protect, overlay, prior-terminal history, audience obligations, assignment acceptance and previously served guidance remain exactly as read. No earlier `workorder.closed` event/row is rewritten. The new modeled action refines to negative_received, or is internal with the surrounding act's negative seal using the engine's checked `rides=` mechanism; exactly one negative seal either way.
- Actual next work: the old work order is already closed and its per-card lease released. Existing `worker._draft_work_orders` :1127–1132 includes active/in_progress and no live order, so the next beat can draft a **new work order** through `OwnStore` and the existing lease. Add explicit predecessor/failed-completion linkage in the new packet or ask's remediation metadata; do not silently treat it as an unrelated original incident. Existing acknowledged assignee remains the assignee unless a human uses the existing reassign route. No new approval authority or external send is granted by this internal draft.
- Human completion: the actual replacement order is read, worked, and closed through existing console close. That close invokes the existing `in_progress → work_done` action and supplies a new immutable work-completion reference. Only that new reference permits a new ask; a fresh human approval binds its exact question/recipient/window, and a future reporter YES verifies this new attempt. The older negative remains in history, resolved **by reference to the later verified remediation**, never deleted or overwritten by a later timestamp. A second NO starts another explicitly linked repair attempt, with clocks/history preserved rather than laundering the original age.
- Terminal restraint: while rework is in progress the existing model already cannot enter resolved or closed_unverified. After replacement work closes, eligibility additionally requires no unresolved negatives outside the just-completed remediation scope before any YES, attestation or terminal call. Old-token replies cannot revive the failed attempt. Nonresponse to a *later* repair is not proof the earlier negative was resolved; do not falsely present “we could not confirm with anyone” over an unresolved known failure.
- Guidance/protect: preserving protect is not permission to pretend previously issued guidance is correct. The operator must use existing correction/confession routes when the failed fix makes prior guidance materially wrong or harmful; those sends retain fresh approval and the ordinary/harm lineage laws. This proposal does not automatically label every “no” harmful, discharge audiences, or reopen a completed protect axis. If existing routes cannot lawfully deliver a needed correction while active/protect_complete, that concrete connected path must be proved and scoped before claiming complete negative recovery; no new protect transition is smuggled into `verification_rework`.
- Approval consequences: no reuse of failed ask approval, no re-send under its old epoch, no expanded recipient scope, no model-authored wording, no automatic operator attestation, no new external work tracker. New ask after new completion is an ordinary fresh named-human approval. A reporter response remains capability-possession evidence, not authenticated identity or a disciplinary judgment against the maintainer.
- Proof/refinement consequences: add the model action and generated transition table in the same change, with invariants proving overlay/protect commutation and no direct terminal shortcut. New literal rows remain the separately authorized schema realization of D-058. Ordinary approval/delivery/actor witnesses must still hold. This is a T2/T3 graph/proof-sensitive engineering proposal, not a T0 test edit.

**Why this can be ruling100 engineering:** it implements the already-ruled NO→repair obligation, preserves all person-facing choices and refusals, and deliberately does not widen the canon's terminal-only `reopened_for_correction` state. **Why a recorded reconciliation is owed:** the new backward resolve action is absent from the explicit canonical projection/authoritative enumeration; a hand must state that model extension as the refinement of D-058/F-009 and subject it to independent review. If the parent finds those sources insufficient to change the enumeration, the precise question is that single modeled active rework transition, not whether negative answers or the ride-back itself are authorized.

### Smallest alternative: record and visibly hold, explicitly incomplete

Keep active/work_done; store/seal the negative once; invalidate that ask; block confirmation, attestation and nonresponse termination for that epoch; show the failed-completion obligation to the named operator. **This is not a complete repair path:** `_draft_work_orders` excludes work_done, and existing `workorder.store::_work_done` only walks acknowledged→in_progress→work_done. Merely adding a visible hold does not produce a replacement work order. Directly calling the draft helper or closing the same historical order is not an alternative. This option may be a useful additive interim landing if scoped honestly, but G-LS-1's negative recovery remains incomplete and it cannot support a full completion claim. It does not satisfy the founder's request by indefinitely parking known failed work.

**Recommendation, revised:** parent should evaluate the first proposal as engineering inside F-009/D-058 under ruling100, record the graph-source reconciliation, and scope its review; do not escalate solely because code is absent. Use the second only as an explicit interim evidence boundary, never as a completed workaround. No product edits made.
*Landed copy, appended section: one additional occurrence of the build machine's account name in a home-directory path is written as `~` here. The original copy and its original one-occurrence disclosure remain a byte-prefix; nothing else in the appended report differs from the agent's text.*


## 14. Accepted independent-review corrections — PR-26, appended 2026-09-28

This append governs conflicting recommendations in §§1–13; all previous text remains as history. Basis: complete independent `doors/ride-back-REVIEW-4647.md`, verdict **REVISE, narrowly**, and the parent's accepted **PR-26, “Reporter ride-back and linked active repair realize existing promises”**, at `~/Work/.libration-platform-worktrees/claude-continuation-20260923/exchange/PRESUMED_RULINGS.md:536`. The review and this plan are evidence and planning, not SAFE, product GREEN, oracle evidence or real-send authorization.

### 14.1 Current failure versus a genuinely new repair's silence

The blanket hold suggested in §§7,9,13 against unverified closure after *any historical NO* is withdrawn. A current valid NO disproves its own completion, consumes that ask once, records negative evidence, invalidates that attempt's sibling tokens/approvals and enters active repair. It cannot later be redescribed as silence, unavailable confirmation, attestation or success.

A **genuinely new linked replacement work order**, actually completed through a valid existing completion source, can supply a fresh completion reference, exact approval, token and accepted-ask clock. A new YES confirms only the supported remediation scope by explicit predecessor/repair/confirmation links. A new NO enters another linked repair; neither age nor prior failed evidence disappears. **Silence following that newly completed repair and its freshly accepted 72-hour ask can end `closed_unverified`** under existing protect, overlay, stale, scope and proof-finalization guards. Its proof keeps (a) the prior negative, (b) the subsequent repair assertion, and (c) the absence of confirmation. It does not mark the old negative confirmed-remedied, emit confirmed, or say the later fix succeeded. Creating a token alone or re-closing an old order is not a new repair. A single overloaded `unresolved_negative` Boolean is inadequate: distinguish historic failure, current repair obligation and affirmative remediation evidence.

This follows the already-ruled nonresponse ending, as accepted in PR-26. Treating every historically negative card as permanently barred from unverified closure would be a new person-facing refusal policy, not this plan.

### 14.2 Preserve accepted assignment; retain machine-done authority

The §13 suggestion to use the existing reassign route for preserved acknowledged work is withdrawn. `assign/store.py:523–530` explicitly excludes acknowledged assignments; the CAS permits only assigned/unacknowledged rows. Retain the accepted assignee across repair. If that person is unavailable, surface the inability; do not fabricate a new acknowledgment, reset age, or promise an accepted-work transfer this route cannot perform. An expanded transfer capability is outside this scoped unit.

Each replacement order needs explicit predecessor/failed-completion/supported-scope references. The existing closed-order generation is an idempotency discriminator, not proof that the new order repairs the old failure. A canceled, lease-released or abandoned order does not qualify as completed remediation.

The initial G-LS-2 witness deliberately closes through the authenticated human console route. That does **not** create a universal human-only completion rule. Ruling115 (`exchange/RULINGS_2026-09-25.md:54–55`) preserves a named `system_job`'s done; `workorder/store.py:729–768` seals `human_asserted: false` for that case. Eligibility accepts valid attributable completion provenance under this existing authority, while the first story remains the human-console witness. No source in this unit silently removes machine-done.

### 14.3 One precise negative action and exactly one negative seal

Choose **non-INTERNAL** `verification_rework`, mapped in REFINEMENT to `verification.negative_received`. The accepted reply transaction locks the current card/ask/completion, inserts the immutable response and stages `verification.response_received`; `commit_action` performs active/work_done → active/in_progress and stages **exactly one** `verification.negative_received` in that same outer transaction. The caller does not pre-stage the negative and does not pass `rides=`. No INTERNAL+rides alternative remains in the selected design: `_seal_word` at `route/apply.py:348–366` refuses it.

The edge changes resolve only, preserving protect, overlay, base, acknowledged assignment and all history. Next beat can select active/in_progress with no live order and create the actual linked replacement under the existing per-card lease. New migration admits D-058's already-authorized response/negative words, with synchronized nonsealed model/refinement/generated-table/fold attribution. No old migration or sealed gate changes; no confirmed/unobtainable substitute for NO. The actor is a durable nonsecret capability-holder reference, never the bearer token or raw contact. A rollback witness must show that response, negative, state move and completion invalidation cannot partially commit.

Shared eligibility must guard every actual consumer: reporter YES/NO, attestation, worker nonresponse and terminal entry under the card lock. The existing pure tuple model does not itself prove ask/window/epoch readiness; expose or explicitly abstract those persistent facts in the model/refinement and prove the transaction strengthening. An isolated route guard is insufficient.

### 14.4 Precise routine and response-clock contract

PR-26 settles the previously open interpretation: **routine follow-up, with no inherited emergency exemption**, per-channel consent and campus quiet hours. Do not pass the original incident's urgent/safety-adjacent flags as an opt-out override for the verification request. Genuine harm correction remains its separate governed class. SMS STOP does not invent an all-channel ban, and per-channel consent does not authorize guessing a different return channel.

The unchanged `nonresponse_hours=72` starts at the **earliest durable actual governed provider acceptance** for the immutable ask. Draft, approval, quiet defer, freeze, failed attempt and an unproven acceptance do not start it. Acceptance is not delivery or read. Record first attempt and ambiguous outcomes separately. Retries do not reset or extend the origin. Recovery establishes the earliest evidenced acceptance or leaves the ask honestly pending/unavailable; ambiguity is neither fabricated acceptance nor permission to restart the clock on whichever later event is convenient. The previous “attempt/accept” wording is superseded by this implementable contract.

Cannot-tell continues to seal nothing, consume nothing and leave the window running. It does not receive the false “That is recorded against your report” confirmation. YES/NO after actual persistence use the seated closing line.

### 14.5 The actual type-lock prerequisite and hard source-work hold

The independent review's production caller finding was repeated on this unchanged base:

```
packages/spine/notify/token.py:243:def issue_token(conn, *, tenant_id: str, approval_id: str, kind: str,
packages/spine/notify/token.py:333:def load_token(conn, *, tenant_id: str, token_id: str) -> ApprovalToken:
```

The ordinary `packages/**/*.py` non-test search found definitions only. Existing dispatch therefore does not already provide a production issue/load path. Empty token sets comparing equal are not lock1. The concrete prerequisite is persisted named-human approval → case-token issuance from that approval → exact subject/outbox token association → actual `load_token` → typed dispatch boundary → current authorization/epoch fence **at each real delivery call**. Missing, revoked, wrong-kind, wrong-subject or mismatched token refuses; a loop over an empty token set must not pass. The schema's approval-before-send condition and artifact/recipient/completion checks are separate locks, not replaced by a loaded Python object. Case and addition-policy semantics remain distinct.

**Production source work stays pending completion of the shared G-A2-b design/source prerequisite and the parent's subsequent bounded assignment. No maker begins code from this append or the message commissioning it.** This read-only task does not quietly move that prerequisite into a half-implemented new ask path. Shared governor and delivery generalization need ordinary and bypass review, full affected regressions, an explicit reversible cut and parent-owned oracle/CI evidence.

### 14.6 Protect-complete confession is built; its connected witness is owed

The earlier conditional concern about an absent protect-reopening edge is narrowed. `statespec/model.py:539–551` permits `audience_added` on active + guiding/protect_complete, creating an unserved slot and moving protect to guiding. `notify/confession.py:470–503` invokes it under the card lock with its actual checked `rides="impact.assessed"`; its off-span refusal sends terminal correction to the existing reopen route. Thus an active/protect_complete card has a modeled confession path. This is a connected behavioral witness requirement, not a new founder question about a missing protect edge.

A NO itself does not assert guidance harm, choose harmed people, authorize a confession or send anything. If prior guidance is materially wrong/harmful, the named human uses the existing correction/confession path with fresh approval, lineage, reach, consent and ordering rules. The repair edge itself does not discharge, transfer or silently narrow any protect obligation.

### 14.7 Bounded capability and revised witness set

The scoped flow includes all twelve already-seated reporter questions and a genuine localized reporter scope. Mandatory promotion for wider affected populations remains; reporter YES cannot certify a sample class. General samples and generalized scope splits are not delivered by this plan. Elevated/shield paths remain unavailable pending the genuinely named seats and their authority; neither an invented seat nor courtesy attestation fills them. Full verification-class capability is not claimed.

Before any joined GREEN, independent behavioral coverage must include initial YES, current NO, two consecutive NO→repair cycles, later repaired YES, later repaired silence→closed_unverified with preserved provenance, rejected stale token, actual replacement order/close, preservation of acknowledged assignment, live lease conflict, wider-scope promotion, protect-complete confession, cannot-tell, deferred-protect nonresponse, nonempty production issue/load token path, per-delivery epoch invalidation, and truthful actors. Ordinary functional fake-wire tests suffice; this append prescribes no cyber or cryptographic probes.

A bounded fictional rehearsal, formal E* admission, G-LS-2 joined evidence, AC-1 eight-scenario/repetition floor, AC-2 lock/race matrices, AC-7 assistive-technology completion, platform reproduction and real-provider/real-use permission remain separate claims. Existing shared-send/recovery, sample or shield gaps stay explicit; no plan/review/admission wording erases them.

### 14.8 Preservation, reads and stop

All prior plan text preserved. The prior blocker report is untouched. No source, tests, migration, model, ledger, branch or commit changed; `git status --short` in the assigned checkout remains empty. Read the complete review4647 and accepted PR-26; a fixed-line read overshot into adjacent PR-27, which was not used as authority or acted upon. Relevant assignment/model/confession/engine/token source was read to confirm the corrections. No runtime tests, database, provider, network or extra verification probes performed; no agents spawned.

Observed check time `2026-09-27 23:44:26 UTC` = `2026-09-28 05:14:26 IST`. Costs unavailable; none estimated. **Explicit stop: return corrected plan to parent; production source work awaits the completed shared G-A2-b prerequisite and a fresh bounded scope.**
