# Independent Dispatch v3 recheck — 2026-09-14

**Verdict: ACCEPT the exact v3 Dispatch client and named shared cancellation dependency for the bounded review scope.** No material finding remains from my two earlier refusals. Those reports and their failing evidence remain unchanged. This is independent T0/off-cliff review evidence, not a door identity, full R6 qualification, enacted authority or landing approval.

I inspected the v2-to-v3 delta and independently reconstructed all three patch forms from hash-verified sources. The sole production delta from v2 separates initial revoked-visit focus into an effect depending on `visit`; the record/read focus effect now returns while revoked. The remaining delta adds three completed/refused/uncertain focus tests. No wording, server behavior, review parsing, or shared source changed from v2.

| Bound artifact | SHA-256 |
|---|---|
| Cumulative Dispatch patch | `cb06f245c94f776345d38063d988810919b758ae458781b31bfe844162b993b4` |
| v2-to-v3 delta | `7ad1a1666399b91ba161d7f4cbf7b20ce96070fe986d97d928c6733713ec7966` |
| Source manifest | `e87f0afd6fbdbb653fd5ac70145c073d3bf7ea6e04f496d367adb3c9be8a43d8` |
| Dispatch source | `2c40b27412911fa8b712a2ecf83d882d7fe1f99f362093b1bb39ed32df1a3287` |
| Separate shared dependency patch | `4fb2c8153a23a3af779c2edcf1bef94097af264f1a9be6c30e05a7a9f7dae0b8` |
| ReviewConfirm source | `d7ebbfc4fbdde88e6caa44e26a225686cff6bf57835517e6330957914017855c` |
| ReviewConfirm tests | `a03ae4c0bc8de859d2a560afbf8e8f21372aff8869369f96730209e6481a2a59` |

`verified-inputs.json` binds all eight runtime/test/support files and reconstructed patches. I also checked that the review parser, shared component/tests, CSS and reason helper are byte-identical to the v2 inputs I reviewed. This acceptance requires the named shared dependency; the cumulative Dispatch patch alone does not supply it.

The exact twelve-case independent probe from v2 was replayed unchanged, SHA `07170e5d16df24eec8a107e134ea2f4ea45bb57c55536173732abaa2e8896dc9`. Its previously failing late-result scenario now preserves focus on the unrelated console input and preserves its draft. Initial session-expiry focus remains correct. Preparation/action 401 sibling-send prevention, revocation before all three routes' body completion, rejection of a late first-A GET after A→B→A, no late-result refetch/requalification, cancellation focus with and without inputs, microsecond time equality and assignment identity checks continue to pass.

One bounded run passed **133 cases: 109 submitted Dispatch cases, 12 submitted shared-component cases, and 12 independent cases**. Strict isolated TypeScript exited 0. Raw output: `test-output.txt`, SHA `ea21c53e7554f0a0c9e2b8187a684738ad1422e1500be4fa1d42280b49def409`; complete input/output bindings are in `evidence-hashes.json`. The submitted tests emit existing React `act` warnings on identity-change cases; there were no failed cases or unhandled-error results. The independent focus probe passed without changing its assertions.

Commands, from the repository root, used the specified existing Node 22.23.2 and installed dependencies:

```text
/private/tmp/libration-node22-20260914-eydpgbgg/node-v22.23.2-darwin-arm64/bin/node web/node_modules/vitest/vitest.mjs run --configLoader native --config exchange/r6-dispatch-client-2026-09-14/v3/reviewer-one/vitest.config.mjs
/private/tmp/libration-node22-20260914-eydpgbgg/node-v22.23.2-darwin-arm64/bin/node web/node_modules/typescript/bin/tsc -p exchange/r6-dispatch-client-2026-09-14/v3/reviewer-one/web/tsconfig.json
```

The earlier reviews' Q6/backend basis and bounded D10 semantic classification carry forward only to these unchanged meanings. Initial D10 authority/guard enactment remains reserved. Visit tokens remain ephemeral UI isolation, not authenticated authority or durable operation receipts. Real navigation/remount reconciliation, actual browser/assistive-technology behavior, full application and shared-consumer integration, real backend concurrency, Linux/CI, the wording safeguard and full oracle are not established by these mocked-HTTP/jsdom checks. The parent is separately verifying actual browser/API composition.

I authored none of the candidate bytes and did not read maker rationale or peer reports for this recheck. No installation, network, Docker, protected-file scan, product/canon/gate/session edit, Git or remote action occurred; all deliberate writes are under `v3/reviewer-one/`. Recorded stop: bounded recheck complete, with both predecessor refusals retained and remaining integration/landing scope unclaimed.
