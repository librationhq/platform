# Independent review one — CaseRoom notice client v3

**REFUSED for F1 below.** This is an independent review of the seven-file CaseRoom/client/helper/test candidate, not a door or landing decision. Review subject: `candidate-v3.patch`, SHA256 `85f07916a949694c6ec458dd3a9d9defe74b01f46c8eb462b0c8ad9a79247f40`; source manifest `c6adca900b6082e0d3db55bf163fc10e8a36627e068429a83d964caf48dcc8e7`. The inspected CaseRoom is `5c159c62dfcea1c4719eb2e746589a121ed9409ab52307b978565e03dfe436fd`; helper `387f6c628031e70be5a9cf3d7176e115be13294bcc568b2949ea05dd1957b2e3` includes the two final scalar-enum cures. I independently hash-verified and copied the named seven candidate files and finite dependencies before executing probes.

I did not make the CaseRoom adapter or helper. I did author the earlier shared `ReviewConfirm` source: that exact independently approved `ea36ea82…` source is treated only as an external frozen dependency here. I provide **no new approval of my own shared implementation**. All writes and temporary copies in this review are confined to this reviewer directory. No product/canon/index/ref/remote, authority, server, protected material, parked package or live fixture was altered.

## F1 — P2: late definite refusal disappears when the public reload remounts its row

Source: copied `CaseRoom.tsx` lines 517–521 and 634–638, with the row remount at line 650 and detached focus request at lines 579–597.

1. Prepare and explicitly submit approval or refusal on a draft notice; hold the final response pending.
2. Activate **Reload case**. The public GET returns that same still-draft notice, so the prior `NoticeAction` unmounts and a new `NoticeActions` displays the retained pending record.
3. Let the original final request return a declared HTTP 409 application refusal with a visible explanation.
4. The retained record becomes `refused`. `NoticeActions` only renders its retained-status branch for `prior.kind !== 'refused'`, so it removes the pending status and replaces it with fresh forms. Meanwhile, the parent excludes every retained record with a currently approvable row, regardless of who now presents its result. **Neither location renders the refusal.** The detached completion requests focus for a status node which no longer exists.

Independently authored probes reproduce this for both approval and refusal: the DOM contains **zero** status nodes with the actual refusal explanation, where one named result is required. The paired absent-row cases pass and focus the named parent result; this isolates the defect to remounted-row ownership rather than the fake response or shared confirmation component. Exactly one final POST occurs in each case. There is no claim that a forbidden second final succeeded or that server authorization was bypassed.

Consequence: the operator never receives the actual reason the attempted action failed after an ordinary reload, and the promised detached-result focus destination is absent. The parent retains an internal record, but that alone does not satisfy Q6's intelligible refusal/result requirement. This is a current adapter defect, not the separately acknowledged global reconciliation gap.

Required cure: ensure that a remounted current-visit row or parent owns and renders the definite refusal, with its immutable action/notice/actor attribution and coherent result focus. Keep only one result presentation; preserve fresh-review requirements, cross-visit redaction and pending/unknown competing-intent locks. Explicit dismissal may be designed deliberately, but a pending request's later refusal must not be discarded merely because the public row exists. Recheck both actions with row retained/absent and avoid leaving a latent focus token that can move focus on a later unrelated read.

## Independent evidence

Runtime: `/private/tmp/libration-node22-20260914-eydpgbgg/node-v22.23.2-darwin-arm64/bin/node`, existing Vitest dependencies. Command from repository root:

```
/private/tmp/libration-node22-20260914-eydpgbgg/node-v22.23.2-darwin-arm64/bin/node web/node_modules/vitest/vitest.mjs run --configLoader native --config exchange/r6-notice-client-2026-09-14/reviewer-one/vitest.config.mjs
```

`probes-v3.txt`: **8 passed / 2 failed**, ten independently authored component cases. Both remounted-row refusal cases fail. Both absent-row refusal controls pass. Five distinct late-completion cases prove that changing each of operator UUID, handle, display name, tenant UUID or seat leaves the current sibling draft connected, unchanged and focused and causes no extra GET or old success disclosure. A reverse competing-intent witness presses refusal, approval and refusal in the same native event turn; only refusal sends, and the competing old approval remains invalid after the refusal response.

I reviewed the maker's changed read/display/approval/retention/adapter witnesses, including the two strict-enum successors, immutable raw reason and server-owned recorded reason, copied/frozen artifact, narrow completion envelopes, malformed success and A→B→A/401 cases. I did not relabel the maker's 127-case run as my independent test execution or rerun my own shared test suite as an approval. The read remains explicitly public; acting requires an authenticated POST review. Current-visit revocation cannot be cured by that public read, and old callbacks are scoped by exact visit-object identity. Those source boundaries and the passing independent cases do not cancel F1.

## Independent wording and authority classification

I read the exact Q6 control/design candidates and the selected D10 delegation boundary, including its reserved consequence/privacy/policy classes. I also read `COPY-AND-COVERAGE.md`, the seven-file source delta and the notice action wire contract. The following are my classifications, not the maker's claims or founder attribution:

| Copy/change | Classification and behavioral basis |
| --- | --- |
| Review notice approval / Approve this notice; Review notice refusal / Refuse this notice; Back to edit / Cancel review | Exact selected Q6 controls. Distinct preparation and final handlers preserve their meaning. Removal of duration/hold-weight language implements that selected amendment. |
| Audience summary; Notice owner: {owner_ref}. Criteria version: {criteria_version}.; This view does not show restricted audience details.; The review could not be verified. Reload it before approving.; The review is unavailable. | Exact selected W1–W3/W5/W6. Values come from the accepted server review; the restriction statement is uniform and reveals no hidden per-case flag. Q6's explicit POST opener replaces the automatic GET review panel; retiring its W4 control introduces no alternate approval route. |
| Notice, Card, State, Notice owner, Urgency, Safety adjacent, Harm correction, Expiry, Correction event, Acting operator, Seat, Your reason, Reason to be recorded; Yes, No, None recorded | D10 neutral factual field/value labels. Typed reviewed values are shown; the rejection's recorded reason is supplied by the server while final submission preserves raw reason. They grant no extra recipient access or policy. |
| Acting as {display_name} · reason required; the immutable “Notice approval/refusal · notice … · card … · reviewed actor …” context | D10 truthful identity/action context. It describes the reviewed operator rather than a completed signature. Visit changes redact old attribution, while current retained outcomes remain named where rendered. F1 is a rendering failure, not a consequential-copy authority conflict. |
| Approval/refusal review is being prepared; approval/refusal request is in progress; proposal-changed/review-again sentence; invalid-refusal-review sentence; unknown-action/no-repeat sentence; operator-session/sign-in sentence; previous-request-needs-outcome-check sentence | D10 routine status and recovery instructions. Preparation is separate from final; unknown stays locked; 401 supplies the session admission failure; the cross-visit message is intentionally generic. These establish neither human attention nor success. F1 must be cured before all outcomes are reliably communicated. |
| Notice approval recorded by … Approval does not establish delivery.; Notice refusal recorded by … | D10 factual result attribution/implementation limit, supported only by the declared exact success envelope and current reviewed handle. It adds no delivery, safety or physical-work claim. The approval response lacks a notice UUID, so the adapter relies on the route and existing server contract for that association; this review does not independently qualify backend transactions. |
| Reload case; case-read being refreshed/could not be refreshed/was refreshed | D10 existing-interface navigation and read status. It refreshes the case list and does not claim that a missing particular notice was proved or reconciled. |
| “your reason will be recorded under your name — nothing carries it to the drafter” replacing preemptive sealed wording | D10 factual tense/attribution correction. It preserves the inherited no-drafter-notification consequence and avoids claiming a recorded act before confirmation. No new notification policy is introduced. |
| Bound-audience count, exact expiry and “a to-be-reached count … never a delivery”; removal of “phones will ring” | Preserves the existing audience/evidence-limit meaning and removes an unsupported delivery promise under selected Q6's truthful-consequence requirement. It does not change who receives or approves. |
| A refusal ends this notice…; Nobody is reached. | Existing consequence text retained for the same draft/pending notice refusal. It concerns this act/notice, not the safety of people or unrelated past/future notices. The candidate does not broaden refusal eligibility. |
| Verbatim server detail; generic “the approval/refusal was refused ({status})”; backend-rendered words | Existing server-data/refusal presentation boundary and routine fallback. React renders text rather than HTML. The declared error statuses and recognized application body distinguish refusal from transport/server/malformed-response uncertainty. No relocation of newly consequential prose into a server is approved here. |

I find no new wording fork requiring a founder choice in this bounded candidate. That classification is subject to the already reserved enactment/catalog/safeguard sequence; it grants no act on those files. Existing historical attribution remains historical; this reviewer does not ratify new words in the founder's name.

## Limits

This review establishes only its named source examination and ten fake-fetch/jsdom cases. No real browser, native platform keyboard synthesis, screen-reader announcement, visual/reflow/contrast result, live API/database transaction, delivery, full ConsoleShell lifecycle, full oracle or landing is claimed. The outer action commitment is not yet persisted as historical proof, and durable outcome reconciliation beyond the mounted CaseRoom remains unfinished; neither is completed by this adapter. Shared approval is external and unchanged.

F1 is an actual refusal of this exact candidate, despite the passing bounded checks and acceptable routine-copy classification.

REFUSED
