# Independent review two — campus focus/draft and console identity integration cures

Report-only T0/off-cliff. I authored neither subject. I inspected the runtime deltas, their maintained tests, approved Q6 design/control text and selected D10 boundary, then ran independently conceived probes on exact finite copies. I did not use maker test totals, the other reviewer’s current conclusion, or root’s browser conclusion as my verdict.

**A: no remaining material refusal found in the narrowly reviewed CampusSends v2 focus/draft cure. B: no remaining material refusal found in the narrowly reviewed five-target integration cure. Both receive bounded source-review approval, including their tested composition. This is not enactment, a formal door, a full oracle, a deployment decision or complete R6 acceptance. C1–C4 remain reserved and unratified.**

## Exact subjects and retained history

| Subject | SHA-256 |
|---|---|
| A narrow two-target focus-and-draft-only.patch | `78792514846d3ff829e57c79b0d22012a83db573a15b7dffd534a12429f8587d` |
| A cumulative twelve-target candidate.patch | `90b5689cb2e8a1bf304d851fdb03569b240d44574a2177621f546d7201248df5` |
| A own nine-target consumer-only.patch | `604098258a3a350826db733bab593f0ed15b58350ab542f30c51bd5255117ab7` |
| A source-manifest.json | `b86ee04ff9ce9300b66d9535f6119e8003c6929e1c398b913938e8e9323e2fed` |
| A CampusSends.tsx | `6a6fd1dacfd85e77d01c15366b3fc87e6d662bde9674b6dd2f13a374267bd2e1` |
| B five-target cure.patch | `0e80e158de0af0f4c3171c724eb7db5048c1d7f700caf27c2a9c494c5bb7614d` |
| B source-manifest.json | `126618e0a2a6936fd36bdcbf165be6e5693deb835954d2867475633bf65cab64` |
| B Dispatch.tsx | `fe013416c8c4ce088ba5420169317e78cb49685ceb638d5ff9fd43bb5279dcf4` |
| B Quarantine.tsx | `9cf3d2c808cb1ff002b64ba5ac92117949759085a860431e23e63292fba6ca90` |
| Composed 34-file predecessor manifest | `a049936b5da902b7dacc9fac1740a63221b682f98a63f901ad4a7fa0555f472e` |

I verified all twelve A candidate sources and their v1 predecessors, all five B sources and predecessors, and all 34 snapshot sources/copies. Both narrow patches reconstructed exactly at zero fuzz: A two targets and B five. Cumulative A patch hashes were checked; this run does not claim a fresh reconstruction of its twelve-target patch. The executable composition starts from the 34-file snapshot, overlays only A’s changed runtime and B’s five targets, and retains the latest notice/Dispatch/contact dependencies rather than replacing them with A’s older support copies. Every composed original source remained exact after testing.

Unchanged relevant dependencies are ReviewConfirm `ea36ea82e30dc681d9ece82eee894f2640a28f2b00cdce1d7a0ee96ed5e272e1`, actionResponse `f248f5ded7020663985728f51b8c0beda14b54635df64c200a9049f9a0a5653d`, shared CSS `f04a743e14ab2163ba16b7ee4e34e73fafbb64295b789cd11908c0b08f6dffe0`, ConsoleShell `c5f57548f16f6158fef708effd8a646ac12c2ccbcc292ddc584bf1e5c0a833a8`, and freezeReview `4181cc7610a39aa292fa7694471a66c53dc5722ca553db59fda6eed839b15e84`. This review adds no parser, server, shared-control or consequence amendment.

The historical reviewer-one v1 refusal remains unchanged at `exchange/r6-freeze-client-2026-09-14/reviewer-one/independent-review.md`, SHA `c63658ddff953c976eff32e0e5389698e3420c0277e1bc3d1f19c717b0a34177`. It correctly identified focus falling to BODY after a pending read removed an editor. My earlier, narrower v1 passing report, SHA `c4f46ac18933847949e090b5932f9022b812c855ac8661ce895f12bc4807e6f7`, did not cover or override that failure. Root’s earlier integration failures and maker evidence were not altered.

## Source assessment

A addresses the cause. The failed-read focus request captures the exact element inside the editor being removed, the current visit object and read serial. Its layout effect consumes that request once, checks disconnection and BODY focus, and gives explicit result/session requests priority. It does not seize focus from another draft. The parent retains only `{visit, act, raw reason}`; it never restores a reviewed authorization. Rendering checks exact visit and current act before exposing the draft. Revocation, a changed visit, a validated act change or verified success clears it. Old callback guards prevent a delayed read from clearing or focusing a new visit. The added nineteen maintained cases cover the actual removal/recovery mechanism, including reason preservation and identity/act boundaries; they do not weaken the prior refusal’s assertion.

B’s Dispatch change retains unconditional current401 revocation/redaction. Only the focus side effect becomes conditional on a removed element belonging to its own surface. Capturing the element before the branch changes and checking actual disconnection distinguishes a current foreground loss from a background401. Later body completion cannot repeat the transition focus because the captured request is consumed.

B’s Quarantine wrapper suppresses both the request and guarded contents while unseated. The key includes the supplied identity object; the strict Shell supplies all five verified identity fields, including tenant. Unmounting the prior inner view retires its `live` guard even when a response’s JSON body is still pending. A→B→A creates a fresh inner view rather than reviving A’s previous state. The old unsigned test expectation was substantively corrected: it previously expected a guarded row without a seat. The unchanged server route at `packages/spine/api/console_api.py:645` requires `Depends(require_operator)`, so preventing that client-side guarded read is consistent with existing access authority. The legacy action implementation is not qualified by these tests.

## Independent checks

Node22.23.2, Vitest4.1.10 and jsdom, mocked HTTP, fictional fixtures only. No sibling component is mocked in the two full ConsoleShell probes. The final exact probe has **11 passes in 1.65 seconds**:

- Four A cases: delayed malformed JSON while a final control owns focus; preserving exact NBSP/figure-space/raw reason without owning focus, followed by act-change clearing; a delayed old read after a handle-only identity change with unchanged sessionVersion; and a late preparation result after a public failure removed its pending review. Recovery never submitted a final act, and the next review required fresh preparation.
- Three B identity cases: delayed Quarantine JSON across unseated and tenant/display-name/operator changes, then a fresh return to A. Old context never appeared; no read occurred during the unseated interval.
- Two B focus cases: current preparation401 redacts before its JSON body resolves, recovering its actual removed status when appropriate and preserving an outside draft otherwise. Later body completion did not steal focus.
- Two composed cases: CampusSends failed-read recovery remains on Reload send posture after a background Dispatch401; and campus preparation401 immediately revokes Shell, removes an already-rendered Quarantine row before the error body resolves, and retains campus admission focus when a later Dispatch401 arrives.

The same final probe bytes were run on controlled predecessors. With only A reverted, three of its four selected cases fail: two BODY-focus losses and lost raw draft; the old-visit control passes. With only B reverted, six of seven selected cases fail: three first stop at the missing unseated admission, one at stolen outside focus, one at stolen campus recovery focus, and one at the guarded row remaining after campus revocation. The own-focus401 control passes. I do not claim those three early admission failures separately demonstrated every later JSON assertion; the late-body assertions pass on the cure, and the actual guarded-row retention is independently demonstrated by the composed case.

Strict TypeScript over the finite composed source/tests and my probes exits0, with no diagnostics. The first probe run had one harness error: an assumed ordinal for the Shell’s initial public reads delayed the very read needed to mount the editor. I preserved that source/capture and replaced the ordinal with explicit arming after the editor was ready. A subsequent typecheck found two unused declarations in my probe only; the preserved successor removes them and supplies a complete empty queue fixture. Both the final current run and predecessor runs use the same successor bytes. These corrections change no candidate source or assertion to obtain acceptance.

## Copy classification and acceptance limits

A introduces no product text. B introduces exactly **“a verified operator identity is required to read this record”**, appended to the existing guarded-read admission. I classify this as **D10 delegated routine factual access/recovery wording**: it describes the existing witnessed-operator requirement and the client’s lack of a verified identity, without inventing permission, claiming that a server cookie is absent, or promising privacy/completeness. It is maker-proposed wording independently reviewed here, not founder-authored or already enacted wording. The underlying reader class is unchanged. The selected boundary is the wording packet’s lines38–48, SHA `2ec9dda0a3a1a5e6c3e52f0b84558a6fdf78e1ed9ba7547acb6973dc8ce8bff9`.

Campus C1–C4 are unchanged, consequential, reserved and unratified. The exact approved Q6 review/final labels remain distinct from those proposed consequence/reason sentences. This code review neither approves their enactment nor makes a new claim about automatic release, resending, stopping messages already in flight, or lifting safety conditions.

The component ownership fixes are not durable reconciliation. Parent destruction/navigation can still lose attempt memory and draft state. Exact historical outer-review reconstruction remains unfinished. Quarantine retains its legacy timed action, incomplete exact review binding, interrupted readmission handling, response/outcome limitations and lack of its own current401 propagation to Shell. Dispatch401 also remains local to Dispatch; it does not revoke the Shell identity or automatically redact every sibling. The first composed test observes that remaining boundary rather than establishing global session-revocation completeness. Campus-origin401 does propagate and redact in the tested path. These are explicit remaining platform/composition obligations, not silently qualified by the narrow cures.

No native browser/assistive-technology/visual-contrast/reflow assertion is made from jsdom. I did not run root’s browser fixture, repeat the maker’s entire186/162 matrices, run the full oracle, touch any service, or exercise protected/parked resources. No gate, sealed amendment, copy enactment or landing was advanced.

## Reproducibility

All evidence below is in this report’s directory. `verification.json` binds the exact sources, authority documents, probe/config/runtime inputs, retained harness captures and results; its SHA is `3b297aa9e21ce045b87342073332a0475d14d5e1e69c6064e895f95bba489c4b`.

| Evidence | SHA-256 |
|---|---|
| source-verification.json | `9d479a66b248cf303454ba953f6d70e62ca6070e067be9977fae377005b7a12b` |
| reviewer-two.test.tsx | `315a355b6c3b69e197c94863d2457a2449efcd055a2bb980dc5b952109a99514` |
| current-tests.txt | `fa122bd711d538270218a51bc276bca32877878c77f701926620b9af20324416` |
| before-A-tests.txt | `5c7840ed8923e031c29adb5ff42d17b389815f02b74d31823bec51d9c8af6cc5` |
| before-B-tests.txt | `90c654313dcc2adbfbb9947189c44f77e3005f6780e75c830d95a430c4d379b1` |
| typecheck.txt (empty, exit0) | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |

The captured commands use the existing Node executable with `web/node_modules/vitest/vitest.mjs run --config <this directory>/current.config.mjs --configLoader runner`; predecessor configurations are `before-A.config.mjs` with `-t '^A:'` and `before-B.config.mjs` with `-t '^(B:|COMPOSE:)'`. TypeScript uses `web/node_modules/typescript/bin/tsc --project <this directory>/current/web/tsconfig.json`. Every file written for this review is inside this reviewer-two directory. No runtime service was created.

A bounded source-review verdict: SAFE TO LAND

B bounded source-review verdict: SAFE TO LAND
