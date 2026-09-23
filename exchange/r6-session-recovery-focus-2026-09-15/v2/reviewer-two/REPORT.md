# Independent review: session recovery focus v2

15 September 2026. **Bounded technical verdict: APPROVE the v2 focus-departure correction.** No blocking defect was found in the reviewed change. This is report-only T0/off-cliff exchange work, not formal `libration-door` approval, enactment, complete accessibility acceptance, or a full R6/platform verdict.

I authored none of this Shell/SignIn change. I have authored unchanged Holds dependencies in the wider composition; this report does not independently approve that earlier work. I read the subject source/diff, its manifest and bounded maker scope, and the explicitly assigned prior probe; I did not use the other v2 review's reasoning or verdict. Model/effort actually served are not independently established by this report.

## Exact subject and reconstruction

- `source-manifest.json`: `41600fa4cfbf908fe8f49b4591327aef545d97788f9d8231d161319ed192b7ff`.
- `ConsoleShell.tsx`: `1632baaed0d6d45c2a682eeb2233c8c05860cf6fccc5999cf5e267ef15009779`.
- Two-target `focus-departure.patch`: `4fd56c0a32f9af39168dd7a9118efa5b9f36d98197dd54ec6d98f58cb20f3089`.
- Cumulative 52-source / 47-changed-target `candidate.patch`: `1b10ed9fcfe6e4ea01ea4d66f4feb296d1ed0200c5336798efad831093f15f5f`.

All 52 submitted source hashes were independently checked before copying and again after verification. Both the cumulative patch against the exact measured actual originals and the two-target patch against the exact predecessor reconstruct all 52 candidate sources, using `/usr/bin/patch --fuzz=0` with no offsets. The original product sources were read only by the manifest's finite named paths. Evidence is in `source-verification.json`, `reconstruction.json`, and the two `reconstruct-*.txt` captures.

## Reasoning and focused checks

`ConsoleShell.tsx:287` samples the focused descendant only in the initiating recovery button or SignIn section. `:311` now cancels that claim when its actual owner blurs out of that scope, including a null `relatedTarget`; movement within scope follows the next focused element. It does not revive a cancelled claim if focus subsequently returns before the same commit. `:301` still requires the matching generation, removal of the current owned element, and focus lost to BODY before recovering. A connected owner or another surviving focused control wins.

The SignIn retirement path uses the same local rule (`:191`) for its existing 410 replacement (`:139`). Continuous button/handle/password movement reaches the existing campus-account link only when the final owner is removed. Moving to the surviving SignIn heading preserves that heading. These probes use actual DOM `focus()`/`blur()` events and React-owned outside-node removal; they do not directly invoke either blur handler.

Current guarded-child 401s use the Shell scope (`:293`). The new probes queue that refusal, verify the old focused control remains connected, then move focus before commit. Same-Shell movement to another removed control recovers to Reload operator session. Null blur, outside departure followed by return, and removal of an outside control do not reclaim focus. An existing surviving Shell control retains focus. The refused response body is never read and no automatic WhoAmI retry is made.

The generation checks remain before and after WhoAmI parsing and before publication (`:76–98`); only exact status 200 with the validated five-field identity can seat an operator. Revocation is conditional on the captured generation (`:99`). SignIn retains its synchronous submission latch and attempt checks after waits (`:136–184`). Replayed tests exercise obsolete startup results, StrictMode, departed login/410 completions, fresh-session late child callbacks, and current child401 propagation. The correction introduces no child key or conditional remount. The exact prior pending-freeze test and session matrix demonstrate preserved unresolved-attempt latches through explicit session recovery and late results; no blind second submission is invited.

## Executed evidence

Existing Node **22.23.2**, Vitest **4.1.10**, installed dependencies only; jsdom, `--configLoader runner`. No browser, API, database, provider or service was started for this review.

| Suite | Cases passed |
|---|---:|
| New independent `continuous-focus.test.tsx` | 19 |
| Exact prior `independent-session-focus.test.tsx` replay | 11 |
| Maintained `SessionRecoveryFocus.test.tsx` | 18 |
| Maintained `SessionRecoveryCommitGap.test.tsx` | 9 |
| Maintained `ConsoleShell.test.tsx` | 16 |
| Maintained `SessionPropagationMatrix.test.tsx` | 60 |
| Maintained `ShellSessionBoundaries.test.tsx` | 3 |
| **One combined candidate run** | **136 / 136** |

`verification-tests.txt` records 7 passing files, 136 passing cases, 7.85 seconds reported by Vitest. The 19 new cases include three completion paths × four focus movements, five current-child401 movements, a surviving-heading case, and a subsequent explicit recovery case. No test totals count repeated runs as new coverage.

The same final 19-case probe was independently run against exact predecessor Shell `8641e844e6a3b54d45958012e87b00d3727c484b78bfd03aefaf012f9a658e10`, with all other dependencies unchanged. **13 failed / 6 passed** (`baseline-tests.txt`). `vitest.baseline.config.mjs` substitutes only that saved Shell module. The failing cases detect the removed/departed-focus problem; continuous and surviving-focus controls pass. This red control is not a new candidate failure.

The exact prior 11-case replay remains byte-identical at SHA-256 `307ef433491b784efb19262d0dca8e3fa56fcd62413a1b4e4ae5c5eb867d5dc6`. Strict TypeScript completed with exit 0 for all copied sources plus both probes (`typecheck-final.txt`). `compare-text.cjs` independently compares all string/template literals and JSX text nodes between predecessor and successor; `text-comparison.json` confirms no text change. This comparison does not ratify prior text or the initial reserved mechanism.

Reproduce within this reviewer directory using the recorded existing Node executable:

```text
node node_modules/vitest/vitest.mjs run --config vitest.config.mjs --configLoader runner --reporter verbose
node node_modules/vitest/vitest.mjs run --config vitest.baseline.config.mjs --configLoader runner --reporter verbose
node node_modules/typescript/bin/tsc -p tsconfig.json
node compare-text.cjs
```

The second command is expected to fail against the preserved v1 runtime. Configuration and source hashes are bound in `evidence-manifest.json`.

## Preserved harness correction and limits

The first independent probe run was **18 passed / 1 failed** (`novel-tests.txt`). Its last assertion sampled `document.activeElement` before awaiting the destination query because of JavaScript argument evaluation order. The initial probe is preserved in `probe-history/continuous-focus-initial.tsx`. The corrected probe first awaits the identity node, then samples focus. Runtime sources and test expectations were not changed; the final combined run above uses this corrected ordering. The initial TypeScript output is also preserved.

These checks qualify the local response/React-commit focus correction and its selected session integrations. They do not establish all native browser or assistive-technology focus behavior, cross-document/shadow-root behavior, SSO/provider behavior, visual acceptance, durable reconciliation after browser navigation, full oracle results, or reserved authority/enactment. The root owns the separate real-browser/API qualification. Existing consequence wording and the original “Reading operator session” mechanism remain under their own authority/review records; this v2 adds no words. Previous reports and all subject bytes remain untouched.
