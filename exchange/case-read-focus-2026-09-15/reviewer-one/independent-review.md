# Case-read focus — independent reviewer one

15 September 2026. T0/off-cliff, exchange-only review. **Bounded APPROVE of the two-target focus delta for the supported CaseRoom/ConsoleShell flow.** No introduced material defect was established. This is not an all-green concurrency verdict: two extended host-wrapper probes remain red for the inherited render-time visit mutation described below. The new maker is another agent; I authored earlier CaseRoom notice-client work and do not reapprove that ancestry here.

## Delta and supported behavior

The new `materializedVisit` is assigned only in a layout effect after a section ref exists. Its value can retain the already-committed section/button for the same visit while the existing reload clears data/error; it does not authorize a read/action or store notice content. New visits still fail this exact-object comparison until their own surface commits. The button's `aria-busy` is derived from the existing current read state. Data, malformed-response refusal, actor/card/session checks, competing-action retention, reload requests and all backend code are unchanged. See [CaseRoom.tsx:570](</Users/deepankerseth/.codex/worktrees/c380/Libration AI Platform/exchange/case-read-focus-2026-09-15/candidate/web/src/console/CaseRoom.tsx:570>) and [CaseRoom.tsx:651](</Users/deepankerseth/.codex/worktrees/c380/Libration AI Platform/exchange/case-read-focus-2026-09-15/candidate/web/src/console/CaseRoom.tsx:651>).

Three new independent controls pass: a same-value actor object/unrelated parent commit preserves the pending button and section while clearing old action controls; explicit public reread after local401 preserves focus and the revocation warning without restoring approval/refusal controls; React StrictMode's cleaned-up initial read cannot use a late401 to revoke the later focused reread. These inspect real React/jsdom DOM identity, focus, busy state and mocked GET/action counts. They establish neither native keyboard dispatch nor assistive-technology output.

No product sentence changes: the lexicon is byte-identical. `aria-busy` describes the current pending read, stays compatible with deliberate repeated activation and supplies no new authority or consequence. No new D10 prose classification is required by this delta. Native browser/API composition remains root's separate responsibility.

## Inherited concurrency limitation — measured, not attributed to this maker

I additionally mounted the actual component under a deliberately constructed ancestor `startTransition`/`Suspense` host. A renders and commits; a transition renders card B and then suspends in a later sibling; B never commits or starts a GET; an urgent parent update abandons B and returns to A. This is actual React scheduling under a new test host, not a claim that the current ConsoleShell contains that host.

After this sequence, a deliberate reload replaces A's formerly focused button and leaves focus on BODY on both predecessor and candidate. The same-card suspension control fails on the predecessor's ordinary reload bug but passes with this cure. More decisively, a second probe starts with A's initial GET still pending and **never displays a section or clicks Reload**: after the uncommitted B render is abandoned, A's returned data is discarded on both versions. The same-card control passes both. Therefore the latent loss exists independently of the new materialization ref.

The causal source is the inherited render-time assignment to `visitRef` at [CaseRoom.tsx:552](</Users/deepankerseth/.codex/worktrees/c380/Libration AI Platform/exchange/case-read-focus-2026-09-15/candidate/web/src/console/CaseRoom.tsx:552>), consumed by `current(origin)` at line572 and the read continuation at line632. An abandoned B render changes that shared ref despite A remaining the committed tree. A's response may then fail `current(A)`. On a later A render the new object also differs from A's committed presence marker. The new layout effect does not write during the abandoned render, so its narrow commit-time claim holds; it does not make the inherited visit protocol concurrency-safe.

**Disposition:** retain this as an inherited protocol limitation, without assigning a current-platform blocking severity absent reachability evidence. The exact CaseRoom and ConsoleShell sources contain none of `startTransition`, `Suspense`, `useTransition` or `useDeferredValue`; root reports the current native entry mounts ConsoleShell directly. That finite observation does not prove that every other form of interrupted rendering is impossible. I did not establish an equivalent interruption through the supported host. Before adopting a suspending/transitioning wrapper, or if such reachability is established, the visit/authority protocol needs its own cure and review. This approval must not be cited as general concurrent-render safety or resolution of that inherited flaw.

The unchanged probes and all red outputs are retained in [client-probes.txt](</Users/deepankerseth/.codex/worktrees/c380/Libration AI Platform/exchange/case-read-focus-2026-09-15/reviewer-one/client-probes.txt>), [candidate-initial-control.txt](</Users/deepankerseth/.codex/worktrees/c380/Libration AI Platform/exchange/case-read-focus-2026-09-15/reviewer-one/candidate-initial-control.txt>) and [predecessor-concurrent-controls.txt](</Users/deepankerseth/.codex/worktrees/c380/Libration AI Platform/exchange/case-read-focus-2026-09-15/reviewer-one/predecessor-concurrent-controls.txt>). No assertion was weakened to turn those observations green.

## Exact verification and limits

- All60 submitted hashes, recorded actual-original/predecessor hashes and the predecessor manifest match. Own2 and cumulative56 patches reconstruct every submitted byte with zero fuzz/offset in owned copies. Exactly one inherited runtime file changes and one test is added; the other58 inherited sources, all four backend sources, parser and lexicon remain identical.
- Candidate run one: **4 pass/1 fail**. Candidate initial-response controls: **1 pass/1 fail**, with five other tests intentionally unselected. Across the two runs, **5 of7 unique independent probes pass; the2 failures are the extended different-card host cases above**. The exact predecessor matrix runs4 selected controls:1 pass/3 fail, with3 unselected tests. The same initial-response loss is red on both versions.
- Strict TypeScript exits0 under actual Node22.23.2, including the new probes. Maker310 tests and its predecessor13fail/10pass evidence were read as maker claims, not repeated or renamed independent evidence. No PG, browser, API server, provider, install, protected scanner or full oracle ran for this review.

| Frozen subject | SHA256 |
|---|---|
| README | `c06ac2d99f8f7ef6a3b39efb64af384b7cb731f4e4b0d48564157bd039839faf` |
| Source manifest | `6dfc13885d2c01e6457a41f26afe3b6bbcf74687715214b90e9165d9ed6c7328` |
| Own2 delta | `fea9824721f4b593c8c05ef0b7d6eb7a5e7a201b82ebd2bef01c517f3e40b393` |
| Cumulative56 patch | `23ac1239e7a118e9d0d84a4f7fbe19e855d8a73de9f3796f54f76bc9fb20dae4` |
| CaseRoom runtime | `170e7364f5d7deebd36f5247c0c07a2f6c31e44a7049141c2fd0e9a82cd5adf7` |
| Maker test | `dd5f81adb1b996f2133591c9d480fe37b9ac7fb9421984ade6e577316c11f692` |

No claim is made about the later composition with the separate three-read correction, whole-platform accessibility, durable outcome reconciliation, arbitrary load, full qualification or reserved enactment/door/landing. Product/canon/Git and protected/parked material remain untouched. This review's writes and finite copied runtimes are confined to `exchange/case-read-focus-2026-09-15/reviewer-one/`.
