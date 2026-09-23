# Independent console-read-failure review two

15 September 2026. Delegated T0/off-cliff; report-only. I authored none of this candidate. Scope: Dispatch, Quarantine and Escalations successful-read decoding/rejection, truthful error wording, preserved read/session lifetimes, and exact parent composition. No material refusal found within that scope.

## Exact subject

- Manifest: `6fb95a9013e9f540880bf4a3b8eec4bfa07e36cb8a7ca3c326cff554e83fc72d`.
- Own8-target patch: `a72860f2f6a294153c9fd411d6c2fe74e05c721213ac78d72b4dd6f4853b21d2`.
- Cumulative56-target patch: `7d1df5c6c56b89a982429bec92f4e0cd2d9bd16a88a44676989a81c221841772`.
- Parent manifest: `feead8950e182df806b5e02f94f6f006dc73545dc8c54fcdf43335c452c4f52d`.
- Dispatch: `a172b8a57354c1408efa26e29c4a50a41fc9b11dcb71727648d903f3b9350ed6`.
- Quarantine: `912854168eb810ff2185c940fcfa3bd1563487f852848b137fc769ee15b1ca5f`.
- Escalations: `edeb1ce3bb5a20c482374874187444dd0b46bf4eb9aac8e247d70f745ca05491`.
- Lexicon: `971d86bec0aa29c897c895955170c5604b320c98f1a019bd228b07c23b81ad1c`.

Read actual narrow changes before maker reasoning. Independently verified all60 submitted source hashes, the exact parent manifest and both patch reconstructions using zero fuzz/no offsets in owned copies. Reverified the60 candidates after tests. Exactly eight targets differ, including one new test; the52 others, all four backend files and CaseRoom, remain unchanged. Full file bindings and reconstruction output are retained locally.

## Source assessment

All three successful-read JSON rejection paths now resolve to null, which their existing invalid-container branch refuses. No decoder exception message is displayed through that route. A populated but wrong-shaped response receives the same factual verification-failure sentence rather than an absence statement. Existing non-success status handling and declared error reasons remain unchanged.

The added catch does not qualify a read, unblock an action, substitute an empty successful list or manufacture a response. Dispatch retains its post-decode `live/current(visit)` check. Quarantine retains its post-decode `live/current()` guard, and Escalations retains its effect lifetime and scope-bound update. The extra promise continuation is contained by those same identity boundaries. Current401 handling occurs before successful-body decoding and retains revocation; late decoding cannot revive an old session.

These are **partial outer-container checks**, not complete row validation. A successful empty list is still treated by existing code as a usable read, including Dispatch's existing assignment preparation control. This review does not turn that condition into proof of complete row schemas, absence of all private fields, real-world reach, or completed duties. No such claim is required to establish this narrower rejection cure.

## Independent executed evidence

Existing Node22.23.2/Vitest4.1.10 and local workspace dependencies only; owned copies/configs/cache, no installs or services.

- Nine maker cases plus15 independently authored methods: **24 pass**, zero fail.
- Seven specifically selected maintained wrong-shape cases: **7 pass**;252 unrelated methods intentionally not selected, not counted as passes.
- Strict TypeScript over56 submitted client sources plus one independent probe: exit0.

The15 own methods run five discriminating checks on each surface: deferred decoder failure with deliberately outside focus; A→B→A identity visits with an old body rejection arriving last; unmount during body decoding; current401 with a body promise that never resolves; and a503 declared error reason. They establish that decoder text does not leak, current error paths add no action controls, outside focus survives, old failures cannot replace new data or revoke the new visit, unmounted reads remain inert, current401 revokes once without reading its body, and declared HTTP reasons remain distinct.

For a negative control, copied the exact four predecessor runtime files into an owned baseline and ran the three unchanged current-decoder methods. **All three fail** on the expected sentence: each predecessor renders `DECODER-FICTIONAL-PRIVATE-BODY` from the rejected JSON promise. Those are preserved predecessor failures, not current candidate failures. The corresponding current tests pass, so the checks discriminate the actual changed path rather than merely exercising generic UI.

`verification.json` SHA `554cf0c115ea31db5d0c48272d10ea58562bd34b3444cf11b9eca5e3cf4cd038` binds the probes, copied predecessor sources, captures and source/reconstruction evidence. Own probe SHA `edec95ed964b11d632777c8c04d15f05f8aade78971fd6073ef55c5ee37e22f7`; current24 capture `cd3ae1041e512004b827d5a5141e74e5764ea5bbaec208e67fac6652e0dd6374`; maintained7 capture `240512b5a9040c731531b6db5cb98c8d907b1d15d4b69ca72d0d09618cd64720`; preserved predecessor failure capture `c8ae574897ed380b6ee8bbc79ff9b7e0cfc3df8b50e32b56f0a5863c8405a47c`.

## Independent D10 classification

Exact new string **`the response could not be verified`**, used on all three invalid-successful-read branches, qualifies as a **routine factual implementation-limit candidate** under the selected boundary at `/Users/deepankerseth/Work/libration-campaign/BUILDOUT-WORDING-DECISION-2026-09-14.md:38–48`. It describes failed decoding/validation without asserting a missing record, completed work, successful delivery, human attention, safety or access authority. It changes no outward instruction, approval consequence, recipient, data purpose, threshold or legal/privacy assurance.

The predicate-specific existing unreadable headings remain. The replacement is not attributed to the founder's historical A43/A44 absence words; comments explicitly identify the change instead of borrowing their ratification. It is root-authored and independently classified here. Selected D10 delegation does not enact its initial reserved authority/guard amendment, exempt a file or waive an oracle/landing condition.

## Limits and disposition

No native browser/API, PostgreSQL, benchmark, complete visual/accessibility or full oracle evidence is credited here. Root's535-suite claim is not my test count. No full row-validation/privacy proof, private-body guarantee for unchanged server-declared errors, new action-protocol acceptance or broader Quarantine authority work is supplied. The independently pending CaseRoom reload-focus cure is absent from these bytes and remains a composition dependency. Prior read-error refusals and corrections remain intact; this report does not supersede their distinct scopes or qualify the complete platform. No product/canon/Git/protected/parked/provider resource was changed or accessed beyond the assigned finite public source evidence. Initial enactment, formal door, deployment and all reserved acts remain separate.

Within the exact bounded decoder/absence-wording correction reviewed above:

SAFE TO LAND
