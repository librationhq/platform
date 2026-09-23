# Independent Dispatch v2 and shared cancellation recheck

Report-only T0/off-cliff. Reviewer `/root/r6_combined_review_two` authored neither Dispatch v2 nor the shared cure. I inspected the actual changes before the maker README. This review preserves the original refusal and does not act as a door identity, enactment, full oracle, or actual landing authorization.

## Frozen subject and reconstruction

| Artifact | SHA256 |
|---|---|
| Dispatch cumulative `candidate.patch` | `95d6f2774f30540f588e3da8afc65b43251dc821659e60d46448429567d049bd` |
| Dispatch `cure-only.patch` | `0e0d2c8e420b611e391464e7050559d26ced8451c2a3e3724a8cde5fdd37f08c` |
| Shared `shared-dependency.patch` | `4fb2c8153a23a3af779c2edcf1bef94097af264f1a9be6c30e05a7a9f7dae0b8` |
| Manifest | `3649b400f7322267cf89cb0ab9efd655e73059029eb40a853cd97067db0135ca` |
| New shared ReviewConfirm source | `d7ebbfc4fbdde88e6caa44e26a225686cff6bf57835517e6330957914017855c` |

Independent application checks and reconstruction succeeded under this reviewer directory. Both actual originals plus the cumulative Dispatch patch, and frozen v1 plus the cure delta, reproduce the three final Dispatch hashes. Applying the shared patch to verified v6 reproduces its two final hashes. CSS remains the exact v6 dependency. Actual product originals and all predecessor artifacts remain untouched. `source-verification.json` is `9126185341ba5abc4f4cadfe1149dbd1c172eaded9f28794bee5d4fa9d887ff3`.

The v1 refusal remains `../../reviewer-two/independent-review.md`, SHA256 `fe5165e11f446ad1fc667fee397e5fe3e5a3af928af24ec78ef6d98c1beb7c77`, and v1 patch remains `d0c281dc9e6f31bba7d692617a55efe60d5610f290e29da09adf3e7bc860b283`; both were rehashed unchanged. Approval does not transfer from any predecessor.

## Original findings are cured on the measured paths

The original four failing probes now pass against v2. Their privacy, no-controls, draft, focus and read assertions are unchanged. Only the 401 synchronization text changed from the fictional body detail “signed out” to the existing generic “no operator is signed in” admission. The original source and failure capture remain preserved. This is a terminal-response locator correction, not a weakened behavioral expectation.

The code addresses the causes: every final/preparation 401 revokes its captured immutable visit before body parsing, removing cached data/reviews/statuses and invalidating pending GETs. A foreground check now gates refresh and completion focus. Retained attempts store their exact visit rather than only operator/tenant UUIDs. A→B→A is a new object identity, so a callback from the first A does not reacquire the second A's foreground authority. Cross-visit attempts still settle internally and retain the campus/action/target lock, with neutral limitation text where the current actor can see that task.

The contradictory predecessor maker test that expected old-identity completion focus was replaced with preservation of the new draft, connected input, focus and read count across all five identity fields. That change repairs the witness's incorrect expected behavior. The separate 401 witnesses now require revocation instead of classifying the result as an ordinary edit-flow refusal.

## F4 — P2 material: old completion refocuses admission after the user begins recovery

One new race remains in `candidate/web/src/console/Dispatch.tsx:241–249`:

```tsx
useLayoutEffect(() => {
  if (visit.revoked) { sessionStatus.current?.focus(); return }
  // ...
}, [records, read.state, visit])
```

`finish` correctly decides the old request has no foreground authority, but still publishes its internally settled record (`:234`). Changing `records` reruns this effect. While the visit is revoked, the unconditional first branch moves focus back to admission, even though revocation was already announced and the user has since moved elsewhere.

Independent reproduction: begin a page acknowledgment and hold its final response; trigger a current assignment-preparation 401; observe correct redaction and initial admission focus; move to a sibling fictional sign-in recovery input and type a draft; then resolve the old page request successfully. The input stays connected and retains its value, there is no extra GET, and private data stays redacted—but focus jumps from the recovery input to the admission paragraph. This can interrupt sign-in/recovery keyboard input or other work elsewhere in the shell. It contradicts the declared rule that internal settlement of an old request cannot move foreground focus.

The capture records `reads:1`, `recoveryConnected:true`, the unchanged recovery value, and the admission as the active element. The test fails exactly at `expect(document.activeElement).toBe(recovery)`, with no setup error.

Required cure: focus admission when the visit transitions to revoked, or consume a one-shot revocation-focus request. Subsequent old-record settlement must not retrigger that focus. Preserve initial 401 focus/redaction, stale-callback isolation and the attempt lock. The defect is in Dispatch's parent effect, not the shared cancellation change. Root was notified immediately; this report refuses these exact v2 bytes and does not anticipate a further cure.

## Shared cancellation dependency and additional checks

The shared delta is narrow and coherent: `cancelOpening` requests restoration, then renders `opening=false`; the existing focus effect now observes `opening` and chooses the enabled opener or required edit field after the DOM has updated. It does not change labels, timers, authority, reason rules, final-act latches, receipt parsing or cancellation's late-response invalidation.

Independent probes passed for:

- Input-free Dispatch preparation cancellation: focus returns to the enabled native opener. Reissuing review and resolving the cancelled earlier response cannot replace the new in-flight review. The new response focuses its review heading, and no final POST occurs.
- The actual Contact `ResolveAct`, using the exact retention-cure source `7139dbe2ec7a534a490f09b8bda281b172f8947f8bd75879d518fd392d4c4961` with this new shared dependency: cancellation clears the required reason, restores its input focus, keeps the review opener disabled, ignores the late cancelled response and never calls completion.
- A→B→A followed by the first A's delayed preparation 401: the new visit's draft, connected input, focus and three-read count remain intact.

No material defect was found in the shared cancellation delta within these checks. That finding does not approve the combined Dispatch candidate while F4 remains. The Contact check is a bounded dependency compatibility probe, not a requalification of its whole suite or server integration.

## Executable evidence

Existing Node 22 / Vitest 4.1.10 / jsdom, no installation:

```sh
/private/tmp/libration-node22-20260914-eydpgbgg/node-v22.23.2-darwin-arm64/bin/node web/node_modules/vitest/vitest.mjs run --configLoader runner --config exchange/r6-dispatch-client-2026-09-14/v2/reviewer-two/vitest.config.mjs
```

`original-four.txt` records 4/4 passing, exit 0, duration 991 ms. Its SHA256 is `e6506e721854713d3c563ca0ba4e456e13a5b87ccfebce3a688a231c6c849e21`.

The expanded run `races.txt` records eight total cases: seven passing and F4 failing, exit 1, duration 1.11 s. These eight include the original four; they are not twelve independent cases. Capture SHA256: `2420e411ceeddd1264f573588fa5d520d27c24d3b18379b9d220ef4f01d7e3a6`.

Adapted original probe SHA256: `9da856f6ad07f419ec83e86341e09e95ab402c34a7c2f81a7680bc97cd54ebc3`. New race/dependency probe SHA256: `bc4a01093ce16b1bad74f3e69e9e3b753460a4d2c8569258b46b5a0347866d94`. Exact inputs and captures are bound in `probe-bindings.json`.

The maker's 118/118 and strict finite TypeScript exit 0 remain separately attributed maker evidence. I inspected the changed/new tests and captures; those results do not supersede this independent failure. The probe uses fictional HTTP envelopes, not a real authorization service, real people or browser/AT measurements.

## Wording and acceptance limits

Approved Q6 action labels/consequences and the v1 exact D10 inventory remain unchanged. The existing GET401 admission is reused in current preparation/final 401 states; no new explanation of why authentication failed or privacy guarantee is introduced. Applying the already reviewed neutral prior-attempt sentence to all old visits is truthful: the current view retains the no-repeat boundary while withholding the old visit's private status. The shared delta adds no product copy. New maker logic does not inherit founder authorship, and selected D10 authority is not an enacted guard/catalog amendment.

This remains a five-file Dispatch-plus-shared candidate review, not full R6, a full oracle, native browser/assistive-technology or backend integration qualification, door approval, enactment or actual landing. Durable same-intent reconciliation across parent loss/navigation/reload/devices and historical reconstruction of reviewed HMAC artifacts remain owed. The lane parser's array-container check is not complete arbitrary-row validation. No protected/parked paths, product/canon, Git metadata, external providers, installations or real data were advanced; only this reviewer directory was written. All finite processes have exited.

F4 remains a material refusal on the exact v2 combined subject:

NOT SAFE TO LAND
