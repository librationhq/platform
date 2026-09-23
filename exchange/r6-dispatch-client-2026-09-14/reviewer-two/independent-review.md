# Independent Dispatch client review — frozen first candidate

Report-only, T0/off-cliff. Reviewer `/root/r6_combined_review_two` authored none of the candidate. This review covers three proposed Dispatch client files and their exact two frozen shared dependencies, against the previously reviewed Dispatch server contract. It grants no door identity, actual landing, enactment, deployment, or full R6 acceptance.

## Subject and independent reconstruction

- `candidate.patch`: `d0c281dc9e6f31bba7d692617a55efe60d5610f290e29da09adf3e7bc860b283`.
- `source-manifest.json`: `ee02294817764a1213a45f31265c2cb581eca290bc2875c0411944d712e789c2`.
- Server cumulative contract anchor: `72a82c9637c112f73472ef0afbbcf3250bd1cc239947db87386bc9a1effb0dfc`; its four-file Dispatch delta was independently reviewed earlier. This client review does not repeat or expand that server verdict.
- `ReviewConfirm.tsx`: `3a7c67590b91255a1af4dd92a622af0475d8c07161b805ee9880224f2dc2d4b4`; `console-shell.css`: `f04a743e14ab2163ba16b7ee4e34e73fafbb64295b789cd11908c0b08f6dffe0`.

I inspected the patch and complete product sources before reading the maker's reasoning, then read the pertinent tests and maker claims. I reconstructed the patch against copies of the hash-verified actual originals under this reviewer directory, with Git discovery stopped above the temporary snapshot. `git apply --check --whitespace=error` and application to those copies passed. All three resulting candidate hashes and both dependencies match the manifest. `source-verification.json` records this; its SHA256 is `e524f3bc83d6db1ae41ecb9a4933deaf452dd8f99e0524de7c3affb7d0af98a4`. The actual product files were not edited.

The governing sources are the approved Q6 `design-addendum-candidate.md` and `control-copy-candidate.md` in `exchange/untimed-confirmation-preparation-2026-09-14/`, and the selected D10 boundary at `/Users/deepankerseth/Work/libration-campaign/BUILDOUT-WORDING-DECISION-2026-09-14.md:38`. I reread their exact requirements. Q6 requires identity changes to invalidate affected review, exact reviewed values, no duplicate intended act after uncertainty, and intelligible focus/status. D10 allows routine factual/interface wording but reserves authority, consequence, and privacy meaning.

## Material findings

### F1 — P1: preparation/final 401 does not revoke displayed private context

`Dispatch.tsx:131–139` classifies a final 401 as an ordinary refusal; `dispatchReview.ts:153–165` throws an ordinary preparation error. Neither invalidates the parent's qualified data or retained review. Only the lane GET handler at `Dispatch.tsx:230–232` clears qualification.

Independent probes exercise both paths after one successful lane read. A preparation 401 leaves the private contact reference and case context visible. A final 401 also leaves the complete reviewed actor, contact, exact target/timestamps and final review mounted; the assign form remains available. Both captured cases show `reads:1`, so no subsequent current admission result explains continued visibility. The actual endpoint has said the session is unauthorized, while the UI keeps the previously protected material on screen.

Cure required: propagate a current-visit authorization failure from every preparation/final/read path to the parent; synchronously invalidate private lane/review/status visibility and prevent stale callbacks from restoring it. Preserve the minimal attempt lock needed to prevent duplicate intended acts. Do not clear another identity's current view in response to an old visit's late 401. Refusal classification does not itself prove the private cache is safe to keep displayed.

### F2 — P2: a previous operator's successful callback erases the current operator's draft and focus

`Dispatch.tsx:211–216` conditionally chooses focus, but unconditionally calls `setReadState('loading')` and increments `acted` for every completed outcome. That launches the current identity's read effect, which clears its data and unmounts all forms.

The independent probe begins a page acknowledgment as one fictional operator, changes to another operator with a genuinely different UUID, allows the second operator's lane read to complete, types a card UUID into their assignment form and focuses that input. The old final response then completes. The capture shows a third read, `inputConnected:false`, `focused:"BODY"`, and an empty Dispatch surface while that read waits. The current operator's draft is destroyed by a callback belonging to the previous operator. The code's UUID check prevents one direct focus call but does not prevent this indirect disruption.

Cure required: scope callback-driven refreshes as carefully as private data and focus. Record the old attempt truth without unmounting, refetching, or moving focus in another visit. A previous result must not silently clear current work.

### F3 — P2: same UUIDs with changed identity fields re-expose and focus old identity status

The component correctly treats all five identity fields as significant at `Dispatch.tsx:186–196`, but `Attempt` stores only operator/tenant UUIDs; `finish` and `shownRecords` compare only those UUIDs (`:214`, `:246–247`). After a fresh lane read under changed handle/display/seat, old status is once again eligible for display and focus.

The independent probe changes handle, display name and seat while retaining UUIDs, focuses the new visit's assignment input, then resolves the old page action. The original signer is printed and focused in the new visit, with an additional lane reread. This does not falsely rename the actual signer; the defect is transferring an old visit's private status and focus into a context that the component itself defined as a different identity. The maker test beginning at `Dispatch.test.tsx:355` explicitly expects that old-name focus, so its passing result contradicts the declared five-field redaction boundary rather than establishing it.

Cure required: use a consistent exact identity/visit scope for asynchronous reads, review requests, attempt publication, refresh and focus. Keep cross-operator duplicate protection separate from permission to display actor-bearing history. An A→B→A return also needs a fresh visit scope so an older in-flight callback cannot regain foreground authority merely because field values match again.

Root received these findings and accepted them as material before this report was finalized. A versioned cure is being prepared by the maker. This report does not anticipate its outcome; the refusal on these bytes remains preserved.

## Independent executable evidence

Command, using existing dependencies and no installation:

```sh
/private/tmp/libration-node22-20260914-eydpgbgg/node-v22.23.2-darwin-arm64/bin/node web/node_modules/vitest/vitest.mjs run --configLoader native --config exchange/r6-dispatch-client-2026-09-14/reviewer-two/vitest.config.mjs
```

- Probe source: `snapshot/web/src/console/reviewer-two.test.tsx`; SHA256 `3bb6852364e4b87305316d8828a7d8c703b459c7cce99f9dd9d0d5f003bb244d`.
- Capture: `probes-v1.txt`; SHA256 `d70cebf61cb610af5f51f3a96cb46c2c996bfa5a71c424a9f4df944f14878b64`.
- Vitest 4.1.10 / jsdom on the existing Node 22 runtime: four executed cases, four assertion failures, exit 1, duration 788 ms. Both 401 variants, different-operator draft/focus loss, and changed-five-field identity status/focus are independently reproduced. There are no fixture setup errors or invented backend writes in this capture.

The tests use fictional mocked HTTP responses matching the actual reviewed server's envelopes. They establish client behavior, not real server integration, native browser behavior, assistive technology, or a production privacy event. The maker's 89/89 component result and strict TypeScript pass remain maker evidence; I did not rerun or claim that suite as mine. These focused failures add paths the passing maker suite missed or asserted in the wrong direction.

## What the source does establish within this slice

All five Q6 review/final label pairs are exact. The unchanged shared component supplies distinct native buttons, an untimed review, synchronous activation latch, explicit Back/Cancel, preserved reasons on Back, and cleared drafts on Cancel. This candidate preserves reason requirements only for on-behalf and reassignment. Minutes are strict integral 1–525600 with the existing default 30; a proposed deadline is relative to actual assignment, matching the server.

The adapter copies finite scalar intent fields, compares all five acting-identity fields when accepting a review, binds the exact returned commitment/proposal, compares equivalent UTC instants without losing microseconds, and rejects impossible Gregorian dates. Exact receipt key sets and identities prevent treating a malformed HTTP success as completion. Initial assignment preserves a reviewed placeholder UUID when one exists; fresh assignment can return a new UUID; reassignment requires a different UUID. Completion language describes the transaction result rather than physical work or folded evidence.

The parent ledger supplies a synchronous campus/action/target latch across sibling lane rereads and redacts another operator's attempt message when UUIDs differ. These are useful mechanisms, but the failures above prevent accepting their broader identity/redaction/focus claims. The initial lane read still validates only the two array containers; strict review/receipt validation should not be described as complete validation of arbitrary lane row data.

## D10 exact wording classification

These classifications are independent of maker labels and are not founder-authorship claims. New sentences are maker-proposed routine text; Q6 action labels and W5/W6 have their own explicit approval. The initial reserved delegation/guard enactment and landing conditions remain separate.

| Exact text or finite forms | Classification and behavioral basis |
|---|---|
| Acting as; Page; Subject; Contact and channel; Sent; Acknowledgment deadline; Stale mark; Acknowledged; Card; Current card state; Current resolve state; Resulting resolve state; Protect state; Emergency overlay; Prior terminal state; Stale pending; Current assignment; Current assignee; Assigned; Proposed assignee; Proposed seat active; Proposed acknowledgment deadline; Your reason; None; Yes; No | Delegated neutral labels/raw state presentations. They name the validated review fields and do not grant access or interpret physical safety. |
| `Within {minutes} minutes of assignment`; `by {display_name} ({handle})`; ` · reason required` | Delegated factual explanation/accessibility-equivalent attribution of existing timing and reason rules. Exact server review supplies the actor and proposal. |
| `Reading the current record for review.`; `Waiting for the action result.`; `Waiting for the result of {final action in lowercase} by {display_name} ({handle}).` | Delegated loading/pending status, not a success or promise that someone acted. The status may be true for the original request but must obey the corrected identity display scope. |
| `The action result could not be verified. This attempt will not be repeated here.`; `This action has an earlier attempt in this view. It cannot be repeated here.` | Delegated truthful mounted-view limitation/duplicate prevention; no durable guarantee across navigation, another tab/device or process loss. This text is not acceptance of that remaining gap. |
| `The review is unavailable. {existing application detail}`; `The review could not be verified. Reload it before approving.` | W6/W5 are expressly approved. Combining existing server refusal detail is routine explanation of an existing guard; it does not enlarge its authority. F1 still defeats the related privacy behavior. |
| `This attempt was refused. {existing string application detail, when present} Return to editing and review the current record before confirming again.` | Delegated attempt-specific refusal/recovery. The reviewed server's known refusal envelopes support a refused act; a 401 additionally requires redaction and should not leave the ordinary edit flow active. No claim that another actor did nothing is made. |
| `Page {id} acknowledged by {name} ({handle}).`; `Assignment {id} acknowledged by {name} ({handle}).`; `Assignment {id} acknowledged on behalf of {assignee} by {name} ({handle}).`; `Assignment {id} recorded by {name} ({handle}).`; `Case {card id} reassigned by {name} ({handle}). New assignment: {id}.` | Delegated factual result statements supported by exact validated API receipts. No independent proof seal, delivery, work completion, or new authority is claimed. F2/F3 concern where/when these otherwise accurate original-actor statements appear. |
| `The dispatch record is being reloaded.`; `The dispatch record could not be reloaded.`; `The dispatch record was reloaded.` | Delegated observed read status; never evidence that a separate uncertain attempt succeeded. Refresh must be confined to the correct visit. |

The five substantive consequences remain the existing sentences: “The page stops waiting.”, “The work clock starts.”, “The ack closes on their behalf.”, “One card lands on a named seat.”, and “The assignment passes to a new seat.” I checked these in the actual original. Consequence/policy meaning is reserved, so D10 is not authority to change it. Q6 explicitly changes the interaction and removes obsolete hold wording; it does not individually grant new consequence language. Existing reason/assignment/unsigned labels and evidence-limit wording retain their role; source formatting differences are not a new founder-authorship claim.

## Limits and verdict

This is not a complete R6 implementation, actual landing review, full oracle, real browser/AT qualification, or integration verdict. The shared dependencies were hash-verified and read, not newly authored or exhaustively requalified. Durable same-intent reconciliation across full-page reload/navigation, another tab/device and process loss remains an explicit acceptance gap. Other confirmation paths and the separate contact-retention cure are outside this candidate.

Only the permitted reviewer directory was written. No product/canon, Git index/ref/remote, protected material, parked campaign package, provider, purchase, or real data was advanced. No Docker or long-running process was started for this review.

F1–F3 require a versioned cure and recheck. The bounded verdict applies to exactly `d0c281dc9e6f31bba7d692617a55efe60d5610f290e29da09adf3e7bc860b283` with the named dependencies and is:

NOT SAFE TO LAND
