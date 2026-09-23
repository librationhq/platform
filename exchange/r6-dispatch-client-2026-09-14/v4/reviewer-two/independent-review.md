# Independent Dispatch v4 status and focus review

Report-only T0/off-cliff. Reviewer `/root/r6_combined_review_two` authored none of this candidate. I independently inspected its changes and tested the relevant boundaries; I did not rely on the maker's, root's browser, or the other reviewer's verdict. This report does not act as the door identity, enact authority, run the full oracle or authorize a landing.

## Exact subject and reconstruction

| Artifact | SHA256 |
|---|---|
| Dispatch cumulative patch | `0062b803c18db4e3369079ff96f9da5f993063ed3c3056a445c3e93e4dd8fed1` |
| Dispatch delta from v3 | `d590a66f959ecaac5b2dc2a6e220c0d4652f3211615a8f79a26a7baa28e13273` |
| Shared cumulative dependency patch from native v6 | `e3a628f4f36ab257a35f02df8744fe3cfc50fec98508181009a8c3d99918bf85` |
| Shared delta from Dispatch v3 dependency | `6bd86f82fdc0cb418712f8af40a12f32a868be55726c35ae5309e14205475435` |
| Manifest | `ebbd12da9e9c7fdfdae43ca918c9231c74092582cea5199a942b956de86a3f67` |
| Dispatch source | `7b69bd329b5e5d835d2db76e4a6e12b5b93fcb28b601f1878209639ddddac5e9` |
| Shared ReviewConfirm source | `ea36ea82e30dc681d9ece82eee894f2640a28f2b00cdce1d7a0ee96ed5e272e1` |
| Shared ReviewConfirm tests | `aa954bab043c1a85fe67cc4e441b2906209033a2c1b0de05be4235815c1e6421` |
| Unchanged wire helper | `e318eb6f5a24af807b3d387d6900aa445e4d7183e16d257543c42a74d466d49b` |
| Unchanged CSS | `f04a743e14ab2163ba16b7ee4e34e73fafbb64295b789cd11908c0b08f6dffe0` |

The packet README and verification digests independently match the assigned `3ea783d22f194a815be838a00c8c2b42f2cf27ba3c34f4abfc63291f933725a3` and `deeea1aecbe864b788ffa30921263b3bed0c7357c98b8f216a925dd78b30495e`. I read the actual deltas before the README, then examined the changed product blocks and shared/Dispatch tests.

Both independent reconstruction paths succeeded: verified actual originals plus cumulative Dispatch/shared patches, and verified v3 plus the two narrow deltas. Both reproduce all five final source/test targets. Checks and applications were confined to copies under this reviewer directory, with Git discovery stopped above those copies. Actual product and Git metadata were not modified. Support hashes also match. `source-verification.json` is `f55ea016385a5159d7c0c98a7bffb5c9a94603670aa8d8ee5c8e7a6d6e5c74db`.

## Assessment

No material defect was found in this bounded v4 review.

The new `inlineStatus` flag governs display ownership without changing the attempt's key, token, visit, result or eligibility. Beginning an action stores the attempt synchronously; the mounted review owns pending/refused/uncertain presentation. Cleanup releases presentation to the parent by the exact token. A recreated blocked control uses the neutral earlier-attempt explanation instead of echoing the retained outcome. Neither cleanup nor display promotion removes a lock or creates a send. Completion continues to use the parent's single retained result and existing current-visit reread/focus behavior.

`finish` preserves the prior foreground checks. A result that arrives after its original adapter has detached becomes parent-owned; an older visit's settlement remains internally retained without gaining current display or focus authority. Promotion itself does not set a focus token. The v3 split between one-time revocation focus and ordinary record updates remains intact.

The stored context is copied from the accepted review: the specific action label, target, acting name/handle and seat. It makes pending/unknown and detached-refusal statuses distinguishable after the original row disappears. The immutable helper and exact proposal/receipt checks remain unchanged; this context is presentation, not a new authorization artifact or success inference.

The shared focus change remains inside explicit Back/Cancel restoration. If the opener is disabled, it selects a connected edit node only when not disabled or under hidden/inert ancestry. If that edit is unavailable or did not receive focus, it selects the retained result status. The uncertainty latch remains engaged. This does not grant late responses permission to set the restoration flag, and it does not change native activation, reason rules or result classification.

## Independent execution

I reused the eight v3 probes byte-for-byte because the new ownership cleanup and shared effect could regress their identity, revocation and focus behavior. I added five independently authored cases focused on this delta:

- Back and Cancel, each with an edit input inside a hidden ancestor: exactly one retained unknown status receives focus; the opener remains disabled and a second act cannot occur.
- The same two controls with an inert ancestor, extending the maker's absent/disabled/disconnected reference cases.
- Two simultaneous page intents by the same operator: exactly one named pending status per target; one malformed result becomes unknown and retains its own context through Back; the other succeeds and removes the rows for a held reread; the unknown status is promoted once without taking the success focus. After focus moves to an independent draft, an empty reread preserves that focus and draft, keeps one unknown status, and cannot show false calm. A new operator sees only the neutral latch and cannot repeat the earlier action.

All **13/13 cases passed**, process exit 0, in Vitest 4.1.10/jsdom using the existing Node 22 executable; duration 1.07 s. Command:

```sh
/private/tmp/libration-node22-20260914-eydpgbgg/node-v22.23.2-darwin-arm64/bin/node web/node_modules/vitest/vitest.mjs run --configLoader runner --config exchange/r6-dispatch-client-2026-09-14/v4/reviewer-two/vitest.config.mjs
```

The unchanged eight include the original preparation/final401 privacy failures, different-operator and same-UUID changed-identity isolation, A→B→A stale401 handling, recovery-input focus after revocation, cancellation/reissue separation, and the actual Contact adapter's cleared-reason focus behavior. The Contact compatibility fixture uses source `7139dbe2ec7a534a490f09b8bda281b172f8947f8bd75879d518fd392d4c4961`; this narrow compatibility probe is not whole Contact/server qualification.

Capture: `probes.txt`, SHA256 `b7688c1f7933fd97dc14fc8b73aa73d73ed612b151091a67cf5f3ca28b6a0a80`. New source: `snapshot/web/src/console/reviewer-two-status.test.tsx`, SHA256 `fb25495f39b4aa63e5f9cb40bf9cf2a64e83cc5e0107ba50a159b192ef66529a`. The two reused probe hashes remain `9da856f6ad07f419ec83e86341e09e95ab402c34a7c2f81a7680bc97cd54ebc3` and `bc4a01093ce16b1bad74f3e69e9e3b753460a4d2c8569258b46b5a0347866d94`. `probe-bindings.json` binds them and the preserved earlier reports.

These counts establish fictional component DOM/focus behavior, not actual assistive-technology announcement counts. I inspected the maker's finite evidence and added tests, but its 140-case and 257-case composed passes and strict TypeScript results remain maker evidence. Root's real browser observations are not claimed as mine.

## Exact D10 classification

The new composed context is:

`{approved review label} · {reviewed target reference} · {reviewed display name} ({reviewed handle}) · {reviewed seat}`

Its status forms are:

- `{context} — Waiting for the action result.`
- `{context} — The action result could not be verified. This attempt will not be repeated here.`
- For a retained refusal, `{context} — This attempt was refused.{existing string detail when present} Return to editing and review the current record before confirming again.`

These are eligible **maker-proposed routine factual status/context and recovery wording** under the selected D10 boundary. The source uses accepted review fields, not current mutable seat props, and its existing exact status sentences do not assert delivery, physical work, safety or an independently folded proof. An approved review label is reused as the action's identifier; that does not mean a review itself authorized the action or that the newly composed status was individually founder-written.

`This action has an earlier attempt in this view. It cannot be repeated here.` remains the same truthful mounted-view limitation when used on a remounted current-visit control. It no longer duplicates the retained outcome. The original no-retry limit still lasts only for this parent lifetime. The shared patch adds no product wording. Existing Q6 final labels/consequences and the generic401 admission remain unchanged. No new privacy assurance, authority, threshold, recipient or approval consequence is introduced. D10 selection is not the reserved initial catalog/guard enactment, and this classification does not grant that enactment.

## Preserved history and limits

The v1 refusal (`fe5165e11f446ad1fc667fee397e5fe3e5a3af928af24ec78ef6d98c1beb7c77`), v2 refusal (`ad48d41710485c52b630c924817e8495b2cf523807191b34b6eabd807e08886f`) and bounded v3 recheck (`e3f56974af61bb514279823dcf7fb9f9d96a125658d3a9e6787778ca1eef5cad`) were rehashed unchanged. Their findings and limits remain historical evidence; this review is the disposition of v4 only.

This candidate requires both named Dispatch and shared patches. Its backend anchor remains the previously reviewed contract `72a82c9637c112f73472ef0afbbcf3250bd1cc239947db87386bc9a1effb0dfc`; this review is not a fresh server qualification. Durable reconciliation across parent loss/navigation/reload/other devices and historical reconstruction of exact HMAC-reviewed artifacts remain absent. The queue parser's array-container check is not arbitrary-row validation. Full R6 and full-platform acceptance, native browser/AT and visual qualification, full oracle, door, enactment and actual landing remain separate.

Only this reviewer directory was written. No product/canon, Git metadata, protected vault or parked campaign package was accessed or advanced; no provider, purchase, installation or real data was used. All finite test processes have exited. Within the explicitly bounded exact v4 client-plus-shared subject, with the limits above:

SAFE TO LAND

Read-boundary correction: the preceding closing sentence overstates “accessed.” Named actual product originals were read and hashed for the explicitly described reconstruction, and the candidate/support copies were read for review. No actual product/canon file or Git metadata was written. No protected vault or parked campaign package was accessed. This correction changes no test result, source binding or scoped verdict.

SAFE TO LAND
