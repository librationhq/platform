Preserved full return from WORK/5217/round8/FINAL-TEXT.md. SHA256 `aafeca94c46f8b80d07a29017382d4b2742d682bcb55ca2b2556081592dc4edc`. Body verbatim, including append-only correction where present; no new runtime assertion.

---

Maker 5217 round 8: a bounded PUBLIC TEST fake-broker source candidate is prepared at `6286d35b7f7b87e358ff8bc5fec77759e9798a68`. T2, off-cliff, static only. Its 28 authored methods remain UNRUN. Previously qualified contracts30, supplied-projection observation/scoring55 and ledger41 source/test/fixture bytes remain unchanged and were not repeated. Independent static review and root-owned serial qualification are next; this is not a qualified broker, real transport, full mechanism or platform acceptance.

P = `/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/isolated-grading-prototype`.
WORK = `/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16`.

Private branch `codex/grading-prototype` chronology:

- Start: `14f1d07c8cbfe9bbc0de75cbbeba69edcb5ef550`.
- Tests-first: `522302219da95f24a400a572a6cad81595e251aa`, parent exactly start; only BROKER-CONTRACT.md and tests/test_broker.py, with 21 methods. Its tree contains no grading/broker.py.
- Implementation: `6286d35b7f7b87e358ff8bc5fec77759e9798a68`, parent exactly tests-first.
- Seven methods were added during static review: changed evidence versus independent retained observation; completed replay; fake script/pin/type boundary; exact wall-budget explicit reconciliation; forged within-bound usage versus retained evidence; real SQLite completion-COMMIT denial; and identical pending transcripts across broker outcomes. The expiry/rollback test was corrected before any execution to charge those conditions on an unrevoked ledger and test revocation separately. No earlier qualified test changed.
- Per-command hooks were disabled only for private Git operations; no amend/reset/rebase/configuration/remote/push action occurred.

This component deliberately uses a finite fake transport state machine. Exact owned TestClock/TestProvider classes are injected by the builder; arbitrary callables and subclasses are refused. There is no network, provider callback, worker, wait loop, subprocess, sleeping or real elapsed-time enforcement. Simulated time advances through explicit builder calls. Cancellation marks owned finite fake state; no background Python work exists to leak or require interruption. A real runner's elapsed budgets and bounded transport cleanup remain separate obligations.

The frozen broker binding has the exact ledger-plan digest, request digest, fixed TEST-fake/TEST-model/TEST-v1, and call/trial/step/prompt-SHA256 rows matching every approved ledger slot. It inspects the existing immutable ledger plan through a private owned adapter without editing frozen code. Frames are bounded strict UTF8 JSON with closed keys, exact request/call/trial/step/model/provider and a TEST-prefixed ASCII prompt. Duplicate keys, extra usage/pass/cost/served-model/time/URL fields, wrong identities or prompt pins refuse before reservation or a fake send. No candidate-selected destination/path/callback exists.

dispatch calls the actual qualified Ledger.issue_permit. It never accepts an uploaded permit. The internal returned permit is checked against the exact request/slot/maxima/model, and fake send occurs only after the ledger call returns from COMMIT. Each attempt permanently consumes its maximum liability. Duplicate submissions return replayed without another send. Unknown calls block other slots through the ledger, including after broker restart or changed prompt/request. A returned permit alone is not evidence of transport send.

The fake transport separately retains actual fictional send status, prompt/response bytes and hashes, requested/served model/version, simulated duration and usage. Input/output token units equal ASCII byte counts; money_microunits equals their sum. These are explicitly fictional units, not actual tokenization or provider pricing. Broker checks returned response digest and metadata against the separately recomputed retained observation, exact lengths, pinned identities, fixed served model and all slot ceilings. Only then does Ledger.complete commit the bounded observation-derived evidence. Raw prompts, responses and exception strings never enter ledger evidence or private result/error bytes. Evidence references use a bounded TEST prefix and digest of the entire checked observation.

Before-known-send exceptions, lost/tampered answers, unqualified model, excessive usage, deadline timeout and failed completion commit remain unknown with liability retained. No automatic retry, inferred not_sent or refund exists. Explicit reconcile queries the fake record for the same call/request and an externally supplied evidence digest; callers cannot upload usage records. Independently recorded not_sent supplies explicit zeros and still consumes the slot. A restarted broker may reconcile retained fake records but cannot finish a prior local send or redispatch. Provider restart that loses the in-memory fake log cannot establish not_sent or completion; the ledger remains uncertain.

finish polls only the owned finite fake state. Before a simulated due time it returns in_flight. At the reserved wall boundary it cancels locally and returns unknown. A late answer does not auto-complete; beyond-budget evidence cannot be clamped down. Exact-bound completed evidence can reconcile explicitly. No assertion about real-provider cancellation or interrupting arbitrary Python is made.

Private observation returns an immutable checked record with request/call/trial/step, observed prompt/response digests and model metadata plus privately held PUBLIC TEST prompt/response. A future collector can map its broker columns into the qualified observation schema only after independently binding real trial context, committed pipeline claims/effects and candidate/basis identity. Broker does not call score/evaluate, construct fake stored claims or consume candidate pass bits. Complete call-to-basis-to-score provenance is still missing.

The internal API is:

- TestClock(utc_seconds, elapsed_ms=0), advance(ms), set_utc(seconds).
- TestProvider(script_raw, expected_sha256=..., clock=...), with private fake evidence/exchange inspection and bounded close/cancel.
- Broker(ledger, binding_raw, expected_sha256=..., provider=..., clock=...).
- dispatch(frame_raw), finish(call_ref), reconcile(call_ref, expected_evidence_sha256=...), private_observation(call_ref), close().

Results are closed private completed/in_flight/unknown/replayed envelopes; invalid operations raise fixed BrokerError(public_test_broker_refused). They are not public grading-pending or release responses. The qualified ledger and unfinished separate public front door still own release behavior. Script/binding pins and exact classes check correspondence, not authenticated authority or custody.

The 28 methods exercise actual Ledger plus fake side-effect records: a fresh connection sees exact committed maxima before send; permit COMMIT denial yields zero sends; concurrent/duplicate submissions send once; wrong frame/identity/model/prompt/candidate claims refuse early; independent usage/hash/model checks prevent false completion; lost intent/answer and completion-COMMIT faults preserve uncertainty; restart never retries; explicit not_sent retains maxima; simulated timeout/late completion cancels finite owned state; evidence pins and retained record must agree; private observation is immutable; and public pending transcripts match across completed/unknown/timeout broker outcomes. All outcomes remain source predictions, not measured results.

Exactly five P-relative paths changed:

| Path under P | Bytes | SHA256 |
|---|---:|---|
| grading/broker.py | 15262 | 05a028995f9298783826ec70976b75913ab5aa4b5ab7283ba269d0bbb7301120 |
| tests/test_broker.py | 22594 | e8428b2debad661ddd431c2d30b1b49f29b56954165750a66799854eb30216f3 |
| BROKER-CONTRACT.md | 11244 | 65fc5220eb15321a196f700f7c02330010caf56ad59ba22ac7433d6581371ff2 |
| README.md | 4985 | 47a691dfa5830fff1c54b8ae82d69ac981a94111caf8cac28816e79c5875519e |
| COMPONENT-STATUS.md | 9749 | f6eb063c19c6ce0a20362bb111483f5f26c49e9b1f32cc4f0dbc66144e78c9a0 |

README/status changes are dated append-only qualification and scope disclosures. No new fixture file was needed; public fake helpers live in test_broker.py. An explicit starting-to-final preservation diff is empty for all 19 frozen paths: six prior implementation/initializer files, six prior test/initializer files, five fixtures, SOURCE-PARITY.md and LEDGER-CONTRACT.md. Their exact pins are listed in the manifest. Final Git status remains only pre-existing `?? AUTHORIZATION.md`, untouched. Existing maker/reviewer/qualification artifacts remain preserved.

Actual static checks: named SHA256/size measurements; Git ancestry, tests-first tree, scope and whitespace checks; stdlib AST parsing of the two new Python files without project import; and JSON-as-data domain inspection of the three named public fixtures. AST found zero broker test methods and 28 BrokerTests methods. The Boolean-bearing basis correctly fails integer-wire domain and is serialized by deterministic stdlib JSON in setup; receipt/witness are integer-wire-compatible. No project runtime, test, SQLite database, fake-provider state-machine execution, thread/process fixture, helper, network/provider, key, secret/hidden access, spend, installation, host change, publication or subagent work occurred.

Verified input pins, read whole with focused rereads after combined output truncation:

- WORK/5217/BRIEF-round8.md SHA256: `e9e967b5046659d784faf621e394dbfe1418150a84d7a0ea5ea8de1b0b9af790`.
- WORK/5203/PLAN.md SHA256: `601749132e2c8209aa35cc226cd269a7e7eecdc469f9afbfea0bf96abc692dd3`.
- WORK/5203/PROPOSED-STAGED-AUTHORIZATION.md SHA256: `27e8d0355537003d67c70a4b2240cabca723ff70910b27bf766330477b15f7cb`.
- WORK/5215/root-interval-1/FINAL-TEXT.md SHA256: `127d01601c555b31990cb5d3497cad723cb778ee61f4b848132cc3fd36e443ed`.

That qualification records six causal baseline failures/zero errors and all41 final ledger methods passing; it is separate from the preserved round9 setup errors. No ledger qualification claim was inferred merely from a title or source read.

New durable artifacts:

- `/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/5217/round8/ARTIFACT-MANIFEST.json`, SHA256 `22dad54d36b20a302fe4fd8caf12cce08e35819ad1491ff9c2890b7a13d24dc5`.
- `/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/5217/round8/BROKER.patch`, 54,376 bytes, SHA256 `41f56ed7d6d35769e208084e64233620ec73c559a43cc8b7b2dc8613d7e69b78`.
- `/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/5217/round8/FINAL-TEXT.md`, this identical full response without a self-hash.

Remaining limits: broker binding is re-supplied on restart and not durable in the ledger; fake provider observation storage is in-memory, not restart-proof; a privileged builder can re-pin fixture configuration. Authenticated clock/provider/evidence/approval/custody, real tokens/prices/elapsed cancellation, stable public ledger adapter, actual runner/guest/host/filesystem qualification, trusted collector and full scoring provenance, independent signer/exporter/validator, unsafe-release denial and complete public pending/error boundary remain unfinished. This coherent fake protocol unit selects no concealed one/two-release policy; mechanism/platform acceptance remains not_assessed.

Recorded stop: round-8 static fake-broker candidate delivered. Independent 5218 review must precede root's separately authorized qualification. No next-component runtime, concealed, paid or real-use firing is armed.
