# Independent Dispatch client review — 2026-09-14

**Verdict: REFUSE the frozen client candidate for bounded adapter acceptance.** Two findings below remain. This is a T0, off-cliff, report-only review by `/root/approval_code_review_one`, which authored none of the candidate or its submitted tests. No door identity, implementation approval, full R6 qualification or landing approval is supplied.

The reviewed patch is `d0c281dc9e6f31bba7d692617a55efe60d5610f290e29da09adf3e7bc860b283`; `source-manifest.json` is `ee02294817764a1213a45f31265c2cb581eca290bc2875c0411944d712e789c2`. I independently checked all seven proposed/dependency/support digests, checked the three original entries, and reconstructed the complete unified patch byte-for-byte. The resulting source hashes are retained in `verified-inputs.json`. Any subsequent cure needs a separate review of its own bytes; this refusal is not erased by that review.

## Findings

**P1 — An observed review/action 401 does not invalidate the cached lane or sibling confirmations.** `dispatchReview.ts:156–167` converts a preparation 401 into an ordinary local refusal. `Dispatch.tsx:135–137` similarly classifies a final-action 401 without notifying the lane. The only 401 invalidator is in the lane GET at `Dispatch.tsx:228–240`. With an already successful lane read and a sibling assignment review open, either a page-review 401 or a final page-action 401 leaves the cached contact visible and the sibling final button enabled. My independent probes then activated that surviving button and observed one additional mocked final assignment POST, when none should remain available after the observed session invalidation.

This establishes a client redaction/invalidation failure, not a server authorization bypass. It does not require stale seat props to change: the response itself supplies the invalidator. Route every relevant 401 to the same lane/session invalidation boundary, immediately hide previously authorized data and reviews, invalidate in-flight preparation responses, and preserve unresolved-attempt latches without exposing their prior actor/context. Requalification must be explicit and current; unrelated business refusals must retain their distinct behavior. Add regressions for preparation and final 401, including an already-open sibling and late responses.

**P2 — Cancelling preparation loses keyboard focus on acts without an input.** The frozen `ReviewConfirm.tsx:104–110` cancels by focusing only `editFocusRef`. Page acknowledgment and own assignment acknowledgment pass an empty `firstInput` ref (`Dispatch.tsx:97,145–154,159`). When the operator focuses and activates Cancel review while preparation is pending, cancellation removes that button and leaves focus on `document.body`; the restored page opener does not receive focus. This is inherited from the frozen shared component but is exercised by these new adapters. Restore focus to the appropriate available opener or editing field after cancellation, and cover both input-free acts. The late preparation result correctly stays cancelled in my probe.

## What checked successfully

The five exact Q6 opening/final labels are used with distinct native `type="button"` controls. The source contains no authorization timer or input-submit handler; opening focuses the review heading, not the final button. Visible reasons remain confined to on-behalf closure and reassignment. The on-behalf review names the absent assignee and attributes the act to the operator. The reviewed relative deadline agrees with the backend's post-lock assignment time.

The parser checks the finite review shape, complete actor fields, expected proposal, relevant target scalars, current assignment identity/state, assignee activity and commitment form. Completion requires each backend result shape and matching actor/known subject rather than HTTP success alone. It distinguishes filling an unassigned placeholder from minting a replacement assignment. Independent probes confirmed placeholder identity enforcement, rejection of reused old reassignment identity, equivalent nonzero-offset timestamps, and rejection of a one-microsecond difference. Submitted tests also cover malformed successful responses and Gregorian date boundaries.

The in-memory attempt ledger preserves pending/unknown attempts through sibling completion/reread, including row removal and failed rereads. Identity changes immediately hide cached rows, and the submitted GET-401 redaction test passes. Neither row disappearance nor a reread failure is promoted to success. The 401 finding above is the missing path around these otherwise useful boundaries.

## Verification and provenance

Using the specified Node 22.23.2 binary and existing `web/node_modules`, I ran the copied submitted tests plus five independent cases in this directory. `test-output-native.txt` records **94 cases: all 89 submitted cases passed; two independent cases passed and three failed**. The strengthened, independent-only replay in `probe-output.txt` records **five cases: two passed, three failed**; its soft assertions additionally establish that both surviving sibling buttons remained enabled and submitted a final request. No product/dependency bytes were changed between these runs. The isolated TypeScript check passed with empty `type-output.txt`.

The first launch failed before tests because Vite's bundled config loader attempted to create `/Users/deepankerseth/node_modules/.vite-temp`, which the sandbox refused. Its output remains in `test-output.txt`. I used `--configLoader native` for the actual runs; no escalation, installation, network or Docker call was needed. All deliberate writes are under this reviewer directory.

Commands, from the repository root:

```text
/private/tmp/libration-node22-20260914-eydpgbgg/node-v22.23.2-darwin-arm64/bin/node web/node_modules/vitest/vitest.mjs run --configLoader native --config exchange/r6-dispatch-client-2026-09-14/reviewer-one/vitest.config.mjs
/private/tmp/libration-node22-20260914-eydpgbgg/node-v22.23.2-darwin-arm64/bin/node web/node_modules/vitest/vitest.mjs run independent.test.tsx --configLoader native --config exchange/r6-dispatch-client-2026-09-14/reviewer-one/vitest.config.mjs
/private/tmp/libration-node22-20260914-eydpgbgg/node-v22.23.2-darwin-arm64/bin/node web/node_modules/typescript/bin/tsc -p exchange/r6-dispatch-client-2026-09-14/reviewer-one/web/tsconfig.json
```

Evidence SHA-256:

| File under reviewer-one | SHA-256 |
|---|---|
| `web/src/console/independent.test.tsx` | `ea54e79ccda28e4093ab8a7ee86ca119b08b6ebb17d5629e2a636f62c8ded94b` |
| `probe-output.txt` | `3240c24da85e57587340f640ea6f796bd1f066d593c40e1b54d826fe0969bb20` |
| `test-output-native.txt` | `6e23671d44be23202d8c9f84a329581c160ffd6be1b5f777a3b32d6e6814d103` |

## Authority, source bounds and remaining scope

I read the named Q6 control-copy and design addendum (hashes `be3b45296e778e5b0f603959070d2a5883e8f9c61e32bede90ecb594a54b6d54` and `1b6823a48bf159ce35ac6f0955bcd5383ae711fe2cb8abca025f5e1ef6a0be58`), the full three-file client patch, its preparation script only to locate exact frozen dependencies, the shared component, support files, original Dispatch source/tests, and the two named backend files. The backend review helper hash is `b8ea6450c588752b3a319fb124d266e6f04fe6d7121b13141607d4b2c872518e`; the cumulative API file hash is `6a8923a4c1bf53a1a50091a6211fbbdd1ff68ad60a426704ae465ac810b87b02`. I also consulted the existing assignment-store staging/acknowledgment references, installed test configuration, and public repository entry instructions. I did not read peer findings or client maker reasoning before reaching my findings.

For D10 I consulted the public off-tree wording decision and the proposed A43 addendum at `exchange/wording-enactment-2026-09-14/evidence-candidate/files/A43_PANEL_SENTENCES.md:598`, with A44's pointer at line 708. Against that selected boundary, the newly added neutral review-field labels, loading/refusal/recovery messages, and descriptions of exact server-established results are routine interface wording. They introduce no new recipient/access class, permission, safety promise, delivery claim or policy threshold. The Q6 act labels are separately selected reserved wording; retained consequence sentences are not newly ratified by this report. This is semantic classification of the exact reviewed sources, not an enacted D10 catalog/guard entry or a claim that the client passes the full wording safeguard. The initial authority/guard enactment remains reserved.

The tests are mocked HTTP/jsdom checks. They establish neither real browser keyboard/assistive-technology operation nor visual contrast/reflow, real server concurrency, durable reconciliation after navigation/remount, complete application integration, Linux/CI behavior, or a full oracle result. Durable navigation reconciliation was explicitly excluded from this bounded adapter request and remains owed. No real services, protected material, parked packages, product/canon/gate/session files, Git state or remotes were changed. Recorded stop: frozen candidate refused; await a separately identified cure for review.
