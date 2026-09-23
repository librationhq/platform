# Holds v3 — cancelled preparation ownership

15 September 2026. T0/off-cliff delegated maker successor, exchange only. V2 and
all prior source/report bytes are preserved. This is a bounded cure awaiting two
independent rechecks, not approval, enactment, full R6 or a full-oracle result.

The v2 independent probe reproduced a specific P2: prepare A remains pending;
the operator cancels, prepares B and sees its enabled final control; A's late409
or malformed200 calls the parent's requireRead, disabling B despite the shared
component correctly discarding A's own snapshot. The probe fails2 cases and passes
its valid-old200 control on the exact v2 runtime. Its original file is copied
byte-for-byte under probes/, and the original failure output is retained. The
executed copy changes only three relative imports, never its test logic.

The only runtime change is Holds.tsx. Its private HoldEditor computes its existing
revision once and owns a preparation serial. Cancel, revision/ready changes,
every newer opening and unmount invalidate that serial; A→B→A cannot reactivate
an older request. Parent preparation receives a captured owns() predicate and
checks it both before and after asynchronous body decoding, before any recovery
state mutation. The shared ReviewConfirm, strict parser, final attempt latches,
raw reason wire, session helper and server/API remain unchanged.

Preparation ownership is distinct from session authority. A401 for the current
identity/session/card visit still revokes before decoding, even after the
preparation was cancelled. Cancellation is not permission to keep acting after
an authentication failure. The existing current() check continues to reject old
identity/generation/card callbacks. Current404/409 and mismatched snapshots still
require a fresh Holds read; old cancelled/superseded ones cannot block a newer
review or mutate its draft/focus. Final request reconciliation is untouched.

No user-facing wording changed. V2's temporal/projection copy and outstanding
classification/enactment requirements are preserved exactly; this is not a new
copy ratification or policy delegation.

## Frozen subjects

| Subject | SHA-256 |
|---|---|
| Holds.tsx runtime | 7d353a74b756226545df90da54159aa9e0b9a9ddec0d4c1704877ca92837fe2b |
| ownership-only.patch — three targets against v2 | 80c29792e3dbe0653de382b8f31ef9691c233fd3df064c691f1d9f13a8f553a6 |
| candidate.patch — cumulative50 targets against actual originals | 4faffd83229e77518ed843c3df4685f3035cf25f7c96ae5dd43ae4cd8b26e092 |
| source-manifest.json | 621120b65227df8a10b6b5bb273d086753f6169671e318031c32f2d774823d7f |
| verification.json | 5b0d3edb4d0bc8575e9f80fea14779be56936f37b40ccc83764865e090b1bc10 |

The predecessor manifest is
`18ed55b7e51b5e134ab29d7998d684f044bcc4a542e5f9ad28b156f8562bc633`.
Three successor targets comprise one runtime source and two test sources. The
other47 source targets are unchanged v2 dependencies, including the exact frozen
session-v2 Shell and CampusSends runtime overrides. Both patches reconstruct at
zero fuzz with exact final hashes. The manifest verifies v2 bytes, every actual
original and all copied candidates; `prepare.py --verify` writes nothing.

## Actual bounded evidence

Final **138/138 cases in six explicitly selected files**, Node22.23.2,
Vitest4.1.10/jsdom, 7.42 seconds. Strict TypeScript exits0 with zero diagnostics.

| File | Cases |
|---|---:|
| CancelledPreparationProbe.test.tsx | 3 |
| HoldsPreparationOwnership.test.tsx | 17 |
| HoldsRecovery.test.tsx | 20 |
| HoldsRemovalProbe.test.tsx | 2 |
| HoldsReview.test.tsx | 36 |
| SessionPropagationMatrix.test.tsx | 60 |

The three independent methods are red2/green1 on v2 and green3 here. The17 new
maker cases cover cancelled404/409/malformed responses for all three acts, body
completion after cancellation, draft A→B→A, a newer pending/unknown final after
editor unmount and same-visit401 revocation. The existing118 cases cover current
reload requirements, retained temporal facts, raw drafts, unknown latches,
successful-read-removal focus and the exact composed Shell session boundary.
No existing test expectation changed. The unchanged parser101/shared confirmation
suites and the broader705 session suite were not repeated or newly claimed.

From candidate/web, using existing dependencies only:

```text
/private/tmp/libration-node22-20260914-eydpgbgg/node-v22.23.2-darwin-arm64/bin/node node_modules/vitest/vitest.mjs run --configLoader runner --reporter verbose
/private/tmp/libration-node22-20260914-eydpgbgg/node-v22.23.2-darwin-arm64/bin/node node_modules/typescript/bin/tsc --noEmit --pretty false
```

These are DOM/mock checks. Root owns actual browser/API/PG requalification.
No product/canon/Git/API/schema/PG/browser/service/provider/protected-scanner or
full-oracle action occurred here. Earlier limits remain: navigation/remount
reconciliation, historical outer-review proof, R3 handoff, complete-platform
terminal enforcement and reserved enactment are still owed. The cancelled-read
cure does not claim cancellation of server work or final requests.

Recorded stop: source and evidence are frozen for two independent rechecks and
root integration. No maker verdict or enactment is armed.
