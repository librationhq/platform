Saved verbatim by root at 2026-10-21T12:46:17.883351+00:00; private source record; all target tests UNRUN.

# 5776 — client corrections prepared for independent review

Root maker, T2 off-cliff STATIC. Registration2026-10-21 12:35:14 UTC. This small, tightly coupled correction uses the root's existing5765 implementation context; root does not independently sign its own cure. Original5774 judgment and all predecessor bytes remain unchanged.

Three changed source leaves are pinned in SOURCE-LEAVES.json against their exact5765 preimages. HoldsCommands retains the pending operation in selected recovery and response expectations even when no command ID is known. The existing wire still serializes only card and optional command ID: this does not widen the closed request shape. A matching external final ACK now invokes the existing projection-change callback, so the selected Holds reader is asked to refresh as on the local-final path. Holds' projection catch renders only the existing fixed unavailable text or the existing fixed timeout text, never an arbitrary parser/transport exception message.

HoldsCommandRecovery.test.tsx adds one prospective real-context/real-wire selected recovery witness: an ID-less contact-attempt marker receives an incompatible handoff-confirm receipt, must retain the original marker, publish no accepted result or NEW, and make no mutation; a later explicit read accepts a compatible receipt. Both requests assert the closed card-only wire body. The original global mismatch cases remain. This is test source, not a test result.

PRODUCTION-RELEASE.json was frozen at12:37:31.519476UTC:3070bytes, SHA2569068fcbdb0b51c5622bf0380c4bf6d15ebad06fff39adf08ff81bc4b0fc33c6d. It pins two changed production files and six exact5765 production references. Public exports, transport schema, context storage, timing values and NEW flag usage are unchanged. The existing generic unavailable sentence now covers malformed bodies and stream failures; this is a disclosed change of display conditions. All product copy remains draft/unseated; no final wording is ratified here.

5777 separately owns the two legacy test leaves and is preparing malformed-JSON/errored-stream sentinels and the actual-shell lost-execute/global-ACK/projection-retirement witness. Its source is not included or presumed correct in this report. Current COMPOSITION-MANIFEST is a119-path reference overlay of these three replacements over5775, retaining backend and legacy limitations explicitly.

Actual verification: input size/SHA256 identities; original preimages unchanged; exact diff inspection; all three forward and reverse source strings reconstructed byte-for-byte as inert data. SOURCE-DELTA.patch and its inverse are relative to5765, not public main. No candidate/test/helper import or execution, compiler, TypeScript parser, target runtime, process probe, DB/browser/native/resource/network/provider/host/public action occurred. All tests and compilation remain UNRUN. A source check cannot establish React scheduling or a successful runtime regression result.

Independent5774 review of the complete correction and5777 witnesses remains owed. Backend findings, explicit-NEW producer/consumer contract, legacy server-channel compatibility, installation/migration qualification, runtime evidence, copy/number seating and platform acceptance remain open. The5760 execution decision is still pending; no preflight or next stage is armed by this source change.

PREPARED — UNREVIEWED — TESTS UNRUN
