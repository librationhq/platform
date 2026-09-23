# Independent Quarantine client-v2 review two

15 September 2026. **NOT APPROVED for the frozen client-v2 candidate or its exact 70-source composition.** One remaining P2 wording defect is reproduced below. The original lane/generation cures pass the selected checks; those results do not override this refusal. I authored none of the candidate. T0/off-cliff, exchange-only review; no formal door, enactment or landing.

## P2 — A no-effect refusal still labels a proposed reason as recorded

`Quarantine.tsx:36` renders `review.proposal.recorded_reason` under **“Recorded reason”**. The server preparation computes this normalized proposal before any intake effect. The v2 historical renderer retains that same field and label for pending, uncertain, refused and completed attempts, without reading a recorded result for this display.

Actual independent DOM witness: enter a reason with outer spaces, prepare successfully, submit once, receive the existing genuine application 409 detail **“This attempt did not re-admit the report”**, then expand **Reviewed details**. The interface displays the supplied raw reason and a separate **Recorded reason** containing its stripped value. `RecordedReasonTruth.test.tsx` captures every displayed definition pair and fails its assertion against that unqualified recorded claim. Exactly one final request occurred. This is not a duplicate submission finding.

The native disclosure correctly makes the facts historical, but historical preparation is not evidence of storage. In this definite no-effect case there is no successful result; in an uncertain case storage is unestablished. The label therefore retains a misleading completed-state assertion. This was inherited from the earlier client, but remains in the newly reviewed historical display and must not be accepted merely because its lane label was corrected.

Recommended narrow cure: **“Proposed stored reason”** for this preparation-owned value wherever `ReviewFacts` displays it, including active review and historical details. Any actually recorded label must instead have a validated result as its basis. This changes factual attribution, not Python normalization, raw submission, approval consequences or authority. Root accepted this finding for a separate successor; I made no runtime edit.

## Exact reviewed bytes and composition

| Artifact | SHA-256 |
|---|---|
| Client-v2 67-target manifest | `ce1732a6f8002d351c5474e98ab3a69b2b52a7bd6128826735ed7ef3a94a7ac1` |
| `Quarantine.tsx` | `48bb57ad186a05c6f9b19498edbbbf65eda917a473fdeb11532a3c40bb493b85` |
| Two-target v2 delta | `79c43555fceb1738e084c23fe2714ce635495b4771cc0c6732ec09ccf4ba0430` |
| Client-v2 cumulative patch | `9a1266504594e02434b47e7c6921a21f2e058d0787d2a36d50fbf36f4b5fb2ae` |
| Root 70-source composition manifest | `1542910b541fc1d799b60017733365ea2488fffcde8bf1a6d9fbb3ef18e0f176` |
| Root cumulative patch, 66 changed targets | `3b59357974570f5d312754d723998467fdc94a0869150c9298a9ef39c62ae040` |
| Root ten-target Quarantine delta | `8d11437804c0e2e8c744cb9096246aaf1ada3e2c442f768440e44e7ee891b6ed` |
| Unchanged shared `ReviewConfirm.tsx` | `ea36ea82e30dc681d9ece82eee894f2640a28f2b00cdce1d7a0ee96ed5e272e1` |
| Unchanged CSS | `f04a743e14ab2163ba16b7ee4e34e73fafbb64295b789cd11908c0b08f6dffe0` |

I checked all 67 maker and 70 composition source hashes, all four parent-manifest hashes, and the actual original inputs used for reconstruction. The ten Quarantine targets and six unchanged Dispatch/Escalations row targets are disjoint. Only `Quarantine.tsx` and its new generation test differ from the earlier 69-source composition. Applying the two-target successor and 66-change cumulative patches to finite copies with zero fuzz/offset reconstructed all their target bytes; unchanged entries also match. Tests below execute the exact composed client sources in a reviewer-owned copy. No maker or product file changed.

## What the bounded cure establishes

**22 selected tests pass in three suites, 1.43 seconds**, followed by **one additional failing truth probe, 0.966 seconds**. Strict TypeScript passed. Five earlier independently authored methods were copied byte-for-byte and rerun, eight cases in seven new independent scenarios challenge the changed behavior, and ten maintained generation/history controls were selected. I did not repeat or borrow the maker's 647 or root's 685-case results.

- The exact original changed-lane/unknown-result method now passes: retained facts no longer call the old lane current. The previous refusal report and its failing capture remain unchanged; the new test result supersedes only that exact runtime predicate.
- Late preparation responses whose bodies are still decoding—both a definite 409 and malformed 200—cannot replace a fresh preparation, steal its focused status, or submit their commitment. The fresh commitment alone is sent.
- A current-visit preparation 401 still revokes immediately even after its read generation became obsolete, before decoding its body. An old A→B→A visit's late 401 cannot revoke the current visit, erase its draft or move focus.
- A submitted pending request survives a failed reread. Its later unknown result remains visible through empty-read recovery and details dismissal, blocks an empty-queue success claim, and remains locked when the target returns with uppercase UUID spelling. No extra final request is sent.
- Native reload preserves the same editable DOM input and exact draft while actions are disabled and the stale-data warning is present. A valid result restores readiness without moving the user's input focus. A sibling's late completed result invalidates another accepted review even when its visible target is unchanged; the old final stays disabled and Back preserves the exact reason.
- Maintained controls cover removed-descendant versus outside focus on failure, cancellation of an obsolete in-flight presentation, fresh preparation after invalidation, and native disclosure toggle without an act. Successful/uncertain outcome and actor/reference information remain outside the collapsed details.

The extra truth probe's first invocation was excluded by my finite config and reported **no test files**. I preserved that capture, added a dedicated reviewer config, and actually executed the one-case failure. It is not counted as a runtime failure or passing test. No test expectation was changed to manufacture acceptance.

## Independent copy classification

Selected D10 governs classification; its initial authority/safeguard enactment remains reserved. No copy here acquires founder authorship by review.

- **“Refreshing quarantine. These records may have changed.”** Routine truthful stale-data warning. Same-visit records remain visible during a new read while preparation/final readiness is disabled; successful data replacement or failure removes this warning appropriately.
- **“Reviewed details”** and **“Lane at review”**: routine disclosure and historical labels. The old lane is tied to the immutable reviewed snapshot, not presented as a current reread. The outcome remains visible without opening details. These labels do not cure an unrelated affirmative storage claim inside them.
- **“Acting as {display_name} ({handle}) · reason required”**: routine current proposed-actor attribution using the immutable accepted review. It removes premature past tense without altering who acts or what final approval does.
- **“Recorded reason”**, at the preparation-owned display above: **not acceptable as truthful routine copy on this predicate**. A familiar label is not exempt from factual review. The proposed successor label is routine clarification, subject to its exact review.

There are four added/changed user-facing formulations in this runtime delta, rather than the README's loose count of five; removing the historical consequence is a display change, not another new sentence. The existing future intake consequence remains only in active pre-confirmation review. Its presence is not a new D10 ratification of approval consequences or policy; existing Q6 action labels and their authority remain unchanged.

## Limits and frozen evidence

Supported ordinary mounted React schedules are tested here. This does not settle the separately disclosed interrupted-render/Suspense visit issue, durable attempt memory across whole application destruction, historical outer-review proof, sealed/overflow reversal, person-facing restoration, arbitrary semantic privacy of accepted strings, or full accessibility/usability/operational acceptance. No actual browser/API result is borrowed; root's native witness is separate. No PG service, provider, installation, product/canon/Git operation, protected scanner, full oracle or parked package was used. Q11/Q12 remain deferred; Q13 and reserved enactments remain unresolved.

- Reviewer `verification.json`: `7ac3e909707bcdc1921404c5d9fe6a760a21062f52743ec1da065f3fde1b9913`.
- Passing selected capture: `24f7b9e21557bfcc50664bc6aafd17f24d6ea1a7cd3fcf593312db2a996a7080`.
- Additional failing capture: `7f05198a577e131d00008bf29a2ac9253e98deef48720d497c2a2a0def865bc4`.
- New ownership probes: `0a37e2ca02b3fc2789289056daaf701ae748c8d8abb716c0bdb3f4a6d6fb5519`.
- New truth probe: `2187bba95e0a3a9349c26844180924667bc94c7e456e103770b99bf2ca3ed2c8`.
- Unchanged earlier five-method probe: `df791c6abd068626f92213d95c5cc4eb1a9db334420986c8f3f5e8f2b0340973`.
- Preserved original client refusal: `55ec14406fbd0361550de259255da8232157c4ae6e0228735097c5a04aa61cf6`.

Work stops at this refusal and its bounded passing findings; the exact successor needs its own recheck.
