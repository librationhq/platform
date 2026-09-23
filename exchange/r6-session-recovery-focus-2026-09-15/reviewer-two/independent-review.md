# Independent session-recovery focus implementation review

15 September 2026. **REFUSE the frozen implementation for the bounded recovery-focus contract: one P2 defect reproduced on both new transfer paths.** T0/off-cliff, report-only. I authored the preceding design review, but none of this runtime or its maintained tests; design agreement was not treated as implementation approval. No peer review was read. Earlier approvals/refusals remain intact.

## Finding — terminal sampling can revive relinquished focus ownership

`candidate/web/src/console/ConsoleShell.tsx:82–83,282–285,295–302` samples the active originating control before queuing a terminal React state. The layout effect later checks only that the remembered node disconnected and focus is on BODY. It does not observe an intervening departure. The analogous new password-retirement path samples at172 and consumes at139–142.

The independent React-owned reproduction resolves the pending WhoAmI body, lets its current continuation sample the focused reload control and queue the result, then focuses an outside input before React commits. A separate parent state update removes that outside input in the same upcoming commit. React removes its own nodes normally; Shell remains in the same tree position. The result focuses the verified identity label despite the user's intervening departure. The analogous410-body sequence focuses the campus-account link. Both falsify README's promise that moving outside relinquishes the claim even when the outside element subsequently disappears.

The final11-case run has **9 passes and2 failures**, with no cleanup errors. The failing expectations are that BODY remains BODY after removal of the unrelated outside control; instead the current implementation steals focus to its identity label or sign-in link. Surviving-outside and continuously-owned controls pass. This is specifically the **response-sampling-to-React-commit interval**, not the earlier outside-before-response cases that the maintained tests cover. It establishes an actual React DOM scheduling gap; it does not claim an independent native-browser reproduction or a caller-authentication failure.

Smallest coherent repair: locally cancel the remembered request when focus actually leaves its originating scope between sampling and consumption, while updating the owner for movement within a retained form. Scope-local focus/blur capture is sufficient; preserve generation checks and prevent ordinary node removal from being mistaken for an unrelated focus move. Do not change authority, drafts, child mounting, action latches or retries. Re-run both failure sequences with surviving-outside, still-owned and in-form-movement controls. No global focus framework is required.

## Independent checks and boundaries

All51 submitted source hashes and50 predecessor hashes were checked. The two-file focus delta reconstructed the exact candidate using zero fuzz/no offsets. The cumulative46-target patch reversed to its declared original hashes/absence and reapplied to exact final bytes, also zero fuzz/no offsets. This checks declared-original consistency, not a new inventory of actual product files. `source-verification.json` retains every finite source path/hash and patch output. Only ConsoleShell and the added18-test file differ from the preserved50-source Holds v3 composition.

Executed independently:18 maintained recovery tests passed;11 new focused tests yielded9pass/2fail; strict TypeScript over all51 copied sources plus final probes exited0. No whole94/705-case or comprehensive oracle rerun was performed. The new controls verify201/204/404 WhoAmI bodies cannot admit a seat, invalid200 recovery, same-form retry, obsolete decoded WhoAmI after replacement, StrictMode startup without autofocus, pending-campus-attempt retention across sibling401 and explicit recovery, late502 without retry/focus theft, and continued current public401 revocation. Observed read-only fields, focusable aria-disabled buttons and synchronous guards are compatible with these results. DOM `.focus()`/submission are not native Enter/Tab/assistive-technology qualification.

The initial8-case probe manually removed a React-owned node and produced a cleanup error alongside the failure; it is preserved and is not the controlling proof. A subsequent external-DOM10-case run cleanly produced9pass/1fail. The final React-owned11 supersedes both as the controlling reproduction. Initial wrong-directory probe creation and one nonexistent TypeScript config invocation were harness-only errors; exact history and logs are retained in `harness-notes.txt`. No candidate fixture or runtime was weakened or edited.

**D10:** “Reading operator session” is routine factual loading copy in its exact pending explicit-WhoAmI context. It grants no authority, outcome, deadline or action consequence. This independent classification does not enact D10 or approve consequential wording; the initial mechanism/enactment remains reserved. Public basis: `exchange/wording-enactment-2026-09-14/evidence-candidate/files/A43_PANEL_SENTENCES.md:598–642`, SHA256967dcde79ea274c7eca472f5ff2a526e4820c5e7b8b5687768d951abd4227d9b.

The source retains current-generation validation before/after WhoAmI decoding, login attempt invalidation after unmount, and no authority admission from login response alone. No further material defect was established within this bounded inspection. Those observations do not erase the focus refusal. Shared ReviewConfirm/actionResponse/consoleSession, campus/Holds and other children are unchanged dependencies, not newly approved by this report. Suppression-cause changes are not in this composition. Durable navigation reconciliation, historical complete-review proof, real auth/provider behavior and whole-platform qualification remain outside scope. No product/canon/Git/provider/protected/parked access or service operation occurred; work stops at this report.

## Exact subject and evidence

| Artifact | SHA256 |
| --- | --- |
| README.md | d8542edcdf78d813348d287c2d651fb0553186485f5dcceb6b466f06e95bd0fb |
| source-manifest.json | 81d7c107a105f198b10e215a21bf38542770ad1a6de5d74e3da940e3d8225c12 |
| focus-only.patch | 5a54855b4ff5eb87b5423214c40d876138cabac4db31086c613cd1fba55ee907 |
| candidate.patch | cb1ed20c96caad80053d3dc07bb6be6ff320bc6413ed7484a9e63863d3abdd6b |
| ConsoleShell.tsx | 8641e844e6a3b54d45958012e87b00d3727c484b78bfd03aefaf012f9a658e10 |
| SessionRecoveryFocus.test.tsx | 4b98723734db3e1f92068478fd5dd797a14b666fd2b3a6ab768d779c23b60428 |
| reviewer-two/probes/independent-session-focus.test.tsx | 307ef433491b784efb19262d0dca8e3fa56fcd62413a1b4e4ae5c5eb867d5dc6 |
| reviewer-two/independent-tests.txt | ca818d9a9fde0f2586cc6c68d09b17edbe3212d7746a405499998d57b14f5375 |
| reviewer-two/source-verification.json | 25e21be3ba55932faec6fc25bcb6c572928de485ef3117af45c354a01234b6ff |

Reproduce from this report's directory using the existing Node22 binary:

```
/private/tmp/libration-node22-20260914-eydpgbgg/node-v22.23.2-darwin-arm64/bin/node node_modules/vitest/vitest.mjs run --config independent.config.mjs --configLoader runner --reporter verbose
/private/tmp/libration-node22-20260914-eydpgbgg/node-v22.23.2-darwin-arm64/bin/node node_modules/typescript/bin/tsc --noEmit -p candidate/web/tsconfig.json
```

`verification.json` binds the final report, logs, probe, harness and source-verification record. This is a bounded independent refusal, never a landing or door-identity approval.
