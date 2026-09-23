# Independent Dispatch v2 cure review — 2026-09-14

**Verdict: original two findings cured; REFUSE v2 bounded acceptance because an additional focus defect remains.** The original refusal under `../../reviewer-one/independent-review.md` is preserved. This review supplies no door identity, full R6 qualification or landing approval. I authored none of the candidate bytes. All review work was T0/off-cliff and confined to this reviewer directory.

## Exact scope

I inspected the complete cure and shared-component diffs before reading any maker rationale or peer report, checked every manifest source/dependency hash, and independently reconstructed all three patch forms byte-for-byte:

| Artifact | SHA-256 |
|---|---|
| Cumulative Dispatch patch | `95d6f2774f30540f588e3da8afc65b43251dc821659e60d46448429567d049bd` |
| Dispatch cure-only patch | `0e0d2c8e420b611e391464e7050559d26ced8451c2a3e3724a8cde5fdd37f08c` |
| Separate shared-dependency patch | `4fb2c8153a23a3af779c2edcf1bef94097af264f1a9be6c30e05a7a9f7dae0b8` |
| Source manifest | `3649b400f7322267cf89cb0ab9efd655e73059029eb40a853cd97067db0135ca` |
| New ReviewConfirm source | `d7ebbfc4fbdde88e6caa44e26a225686cff6bf57835517e6330957914017855c` |
| New ReviewConfirm tests | `a03ae4c0bc8de859d2a560afbf8e8f21372aff8869369f96730209e6481a2a59` |

`verified-inputs.json` additionally binds the three Dispatch files, unchanged shell CSS, reason helper and tokens. The prior review's Q6 and backend contract basis still applies. There is no new server authority in a JavaScript visit token.

## Cure results

The original P1 reproductions now pass: preparation and final 401s remove cached contacts and the already-open sibling final control, and activating a retained detached DOM reference produces no final request. I adjusted the old probe only to await the intentionally reused flat session admission and to assert disconnection instead of the inert detached node's `disabled` property. The exact original probe remains in `original-probe.txt`; these changes preserve the behavioral requirement and do not excuse another request.

Current GET, preparation and final 401s revoke before waiting for their JSON bodies. Revocation invalidates reads already in flight and is not undone by a late successful action or a same-value seat rerender. Distinct immutable visit objects prevent an old A callback from acquiring the later A visit's authority after A→B→A. Independently delayed GET-body resolution preserved the newer visit's cached contact, draft and focus. Pending/unknown latches remain internal across visits; stale results do not create a current-visit success claim or authorize a repeat.

The original P2 cancellation failure now passes. The shared change waits for the restored enabled opener before focusing it; when cancellation clears a required proposal, it focuses the editing field instead. Both input-free modes are covered by submitted tests, and my page and reassignment probes pass. Late cancelled preparation remains incapable of opening a final confirmation.

## Remaining P2 — late settlement reclaims focus after revocation

`v2/candidate/web/src/console/Dispatch.tsx:241–249` focuses `sessionStatus` whenever the effect reruns while `visit.revoked`; the dependencies include `records`. An old in-flight action may still settle internally through `publish()` at lines 228–234. After the initial session-expiry admission, an operator can move to another console control; that old result then moves focus back to Dispatch without a new user action or authority transition.

My independent reproduction starts a page acknowledgment, completes an assignment acknowledgment whose reread returns 401, focuses and types into an unrelated console input, and then resolves the old page acknowledgment. The input value survives but focus moves to the admission. Initial revocation focus is appropriate; repeated focus caused by internal record settlement is not. Bind that focus to the revocation transition and prevent old settlement from stealing subsequently moved focus.

Provenance: my initial independent run completed before this scenario was raised. Before I wrote a final verdict, the maker relayed another reviewer's new focus finding. I did not read that review; I added the separate independent reproduction above and confirmed the failure. The initial green run is not presented as covering this later case.

## Evidence and limits

One complete bounded run passed **129 cases: 118 submitted Dispatch/shared cases plus 11 independent cases**. Strict isolated TypeScript exited 0. Its log is `test-output.txt`, SHA `da80b3b9606a4bbba662f27d872ef741fd46b9354da35159d67dc2fa7b4b9965`. After adding the focus scenario, an independent-only run recorded **11 passed / 1 failed** in `focus-followup-output.txt`, SHA `207bcc8c16eb44047cba8214e2e6f1073b33ffb6b9eabbf229539a6ebf7e0f55`. The current twelve-case probe SHA is `07170e5d16df24eec8a107e134ea2f4ea45bb57c55536173732abaa2e8896dc9`; the initial eleven-case source is preserved byte-identically in `initial-eleven-probes.txt`. Initial and follow-up hashes are retained separately.

Both runs used the specified Node 22.23.2, existing dependencies, mocked HTTP/jsdom and an isolated native-loaded Vitest config. The commands are the prior review's commands with the config and TypeScript paths changed to this v2 reviewer directory. No installation, network, Docker, protected-file scan, full oracle, product/canon/gate/session or Git mutation occurred.

The cure adds no new product wording: it reuses the existing session admission and previously classified routine retained-attempt message. That reuse remains truthful and does not grant D10 enactment; Q6 labels and consequences retain their separate authority. Test changes replacing old-identity focus expectations and ordinary-local-401 expectations are supported by the corrected invalidation boundary, with the predecessor retained.

Real navigation/remount reconciliation, real browser/assistive-technology operation, complete application integration, backend concurrency, Linux/CI, the wording safeguard and full oracle remain outside this evidence. The shared source change also needs to be carried explicitly by every integrated consumer rather than assumed from a Dispatch-only patch. Recorded stop: v2 remains refused for the focus defect; a separately frozen follow-up may be reviewed without rewriting this history.
