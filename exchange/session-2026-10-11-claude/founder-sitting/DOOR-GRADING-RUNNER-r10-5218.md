# Full independent report

Source: /Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/5218/round10/FINAL-TEXT.md

Source SHA256: `2101e10d6e6c675ea93d26986feaf13e5482806079aa470b3d9fa967cbacc7cc`. Complete body preserved verbatim below; private continuity copy. The5230 stale runtime sentence is historical reporter context; actual release00:30:19IST is recorded in STATE.

---

Reviewer 5218 round 10: changes required before source clearance of the PUBLIC TEST runner at `6714f6d45c4ff25fb88d07942d21f1f70c979fab`. I found one P1 deadline defect and one P2 interruption/cleanup defect. These are repairs to the stated finite-fixture contract, not requests to solve the disclosed host-isolation or production-runner debts. All 20 authored runner methods remain UNRUN; runtime qualification and acceptance are unestablished.

T2, off-cliff, independent static review within the twenty-minute bound. I built none of this component. Root retains sole runtime ownership. No candidate source, prior component, canon or existing evidence was changed.

P = `/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/isolated-grading-prototype`.
WORK = `/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16`.

R10-F1 — P1: enforce the deadline at dispatch and final success admission.

Evidence: in [runner.py:172](/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/isolated-grading-prototype/grading/runner.py:172), the deadline is sampled before selector.select, but a returned ready event reaches _frame and actual Broker.dispatch/finish before the next time check at line198. A scheduling delay across select can therefore start a new fake send after the runner deadline. More decisively, [runner.py:208](/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/isolated-grading-prototype/grading/runner.py:208) is the last deadline check; private_observation and the transactional ledger.snapshot at lines211–212 run afterward without another check. The contract expressly says a slow trusted operation cannot cause late success and that success admission is bounded even though those operations are not preemptible.

Falsifiable consequence: let normal protocol/exit reach line208 just inside the wall bound, then let the final observation or a successful SQLite snapshot return after the bound. _pump returns normally, reason remains none, and run returns fixture_completed. A legitimate short SQLite lock wait within the existing busy timeout can cross that remaining interval; no arbitrary guest code, hostile provider or isolation escape is needed. Separately, a ready event delivered after the deadline can consume one actual fake send and permanent liability before line198 finally returns failed. The injected broker clock remains independent, so it does not repair either runner-clock gap.

Smallest cure: use a common deadline check immediately after the selector wait/before handling a new dispatch-bearing frame, and after the final trusted observation/snapshot before admitting _pump success. Preserve consumed ledger state on a late completion; do not refund or redispatch. Add focused witnesses that advance the parent monotonic-clock observation across each boundary: late readiness must cause zero sends, and late final evidence must return failed/deadline with actual existing accounting preserved. Also charge a slow dispatch/finish return to protect the existing line198 check. The current hang witness tests an idle loop deadline, not these synchronous-work boundaries. No runtime reproduction was executed here.

R10-F2 — P2: an interrupt while closing a pipe escapes cleanup and skips the remaining channels.

Evidence: [runner.py:125](/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/isolated-grading-prototype/grading/runner.py:125) closes stdin/stdout/stderr in _cleanup's finally block, outside its preceding BaseException handler. Each close catches only OSError. KeyboardInterrupt or SystemExit during a close therefore escapes _cleanup. The call at run line244 is itself in a finally block, outside the runtime interrupt handler at line241. Consequently run does not convert this cleanup interruption into failed/cleanup_unconfirmed, does not attempt the remaining closes, and skips recording the new Capture. Its outer finally still releases the active registry/lock. This contradicts the current claims that interruption always closes owned channels and cleanup uncertainty becomes failed evidence.

Falsifiable consequence: in an otherwise owned fixed-fixture run, inject one KeyboardInterrupt at the first pipe.close after the child reap. run propagates that exception; later pipe closes are skipped and private_capture still describes the previous/not_started trial rather than the owned interrupted cleanup. This is a parent lifecycle fault at an explicitly handled interrupt boundary, not a hypothetical arbitrary executable attack. Existing interruption tests raise from _pump or broker.finish and do not exercise this finally block.

Smallest cure: keep attempting every owned channel close even when one close is interrupted, record cleanup as unconfirmed, and ensure that a cleanup interruption reaches the fixed failed-result/Capture path after the final owned kill/reap attempt. Add a single-interrupt cleanup witness using the actual owned fixed process: verify remaining channels are closed, the process is reaped, the root is removed, capture records uncertainty, and no fixture_completed or raw exception escapes. No such injection was run here.

The remainder of the reviewed design is coherent within its declared limits. Intake accepts only one bounded regular guest.json config with closed fixture metadata, exact request/candidate/broker-plan bindings and the fixed guest source pin before root creation. It provides no executable candidate, command, archive extractor, arbitrary callback or install path. The launch arguments fix the current interpreter, isolated flags, reviewed entry, minimal environment, closed inherited descriptors and a newly owned session/root. The absence of copied secrets establishes supplied-channel separation only; the local process has host access, as the contract correctly states.

The parent constructs broker identities from the private binding rather than trusting guest counters, call/model references or pass flags. Closed two-frame parsing, bounded stdout/stderr capture and nonblocking pipe draining are present. Fake success, exit0, partial/extra/identity-confused output do not by themselves establish completion. Actual Broker/Ledger operations determine dispatch, observed usage and permanent accounting. Used/uncertain slots refuse resumed launch, and interruption after real dispatch preserves uncertainty. This runner does not fabricate a score or claim production understand_and_route/observer parity.

I traced cleanup against the exact fixed descendant fixture. Only descendant_hang forks; it stays in the owned group, and its parent installs TERM handling plus a finally that kills/waits for its child. Thus the ordinary descendant witness has a specific parent-reap mechanism, not merely an inference from leader exit. Runner._cleanup itself only waits for the leader and does not establish arbitrary group emptiness; the executable-fixture restriction and disclosed absence of escape containment remain essential. I found no additional source-reachable descendant escape in the fixed script and do not qualify general process-group containment. R10-F2 concerns the current owned-channel cleanup path independently of that future boundary.

Test source review: matching candidate/request/basis/plan pins are rebuilt for unsafe bundle mutations, so those vectors can reach the format checks rather than failing only at an earlier hash mismatch. A distinct ledger filename per prepare prevents prior revocation/completion from masking later vectors. The Boolean-bearing basis uses deterministic standard JSON, avoiding the earlier integer-wire serialization setup error by source inspection. The normal witness inspects actual send count, ledger completed state, private cleanup and root removal. Flood tests require output_limit and bounded capture. The descendant test checks the actual reported child pid for absence. The post-dispatch interrupt witness requires one real send, durable uncertain state and refusal to resume. These are useful assertions, but do not cover the two findings above and remain predictions until execution.

The exact chronology is preserved: start `6286d35b7f7b87e358ff8bc5fec77759e9798a68`; tests-first `53f8310630ca6713625d66507c9da994fa7102b5`; implementation `6714f6d45c4ff25fb88d07942d21f1f70c979fab`. Git shows the stated parent chain. The tests-first commit adds only RUNNER-CONTRACT.md and tests/test_runner.py and has neither runner.py nor guest_entry.py. Its 15 methods, the five later methods, matching-pin improvements and distinct-ledger correction are disclosed. Final count is 20. An import failure against the missing old module would not be causal RED evidence.

I read the whole approved plan/addendum, whole runner/guest/test/contract, whole maker manifest/patch/report and changed README/status appendices. Initial combined-output truncation was followed by separate complete reads. Relevant previously reviewed Broker/Ledger APIs and test construction were reused; no broad review or repeat execution of unchanged components occurred. The explicit scoped diff for all 22 frozen prior paths returned exit0 with empty output. Whitespace diff also returned exit0 with empty output. Candidate status remains only pre-existing untracked AUTHORIZATION.md, untouched.

Verified input SHA256 pins:

| Input under WORK | SHA256 |
|---|---|
| 5218/BRIEF-round10.md | `6f2488ce4c77feb07a4936438692d19e1694c255bde686b7f33ce42b196b5e7d` |
| 5203/PLAN.md | `601749132e2c8209aa35cc226cd269a7e7eecdc469f9afbfea0bf96abc692dd3` |
| 5203/PROPOSED-STAGED-AUTHORIZATION.md | `27e8d0355537003d67c70a4b2240cabca723ff70910b27bf766330477b15f7cb` |
| 5217/round9/ARTIFACT-MANIFEST.json | `829299301629f126e2aeaeecb98ad6a25536a60a1e3e251d192f9c833143f8b5` |
| 5217/round9/RUNNER.patch | `9fb84e8695560e3f2e230c8f68c324daee4ca14e452d99a7eb0bfa2a7e295fd8` |
| 5217/round9/FINAL-TEXT.md | `62497fd3e29ccdb2af257aef77ece9b326556d2a95dfbea7417ec801f9e3d4ba` |

Verified candidate SHA256 pins:

| Path under P | Bytes | SHA256 |
|---|---:|---|
| grading/runner.py | 13628 | `f912711c01f8f79ff5bb55353c492ad7ecb921cf2710e6ee6a9d1d141426f5ac` |
| grading/guest_entry.py | 2654 | `dc6d20a9aa85745594746a05f37c36143b815e95141f6d93941ec12752e0685e` |
| tests/test_runner.py | 17702 | `da8687a2496ff4ae18fc6461ce37f98a9cf8f4f9469cca4ad0f141cb815688d1` |
| RUNNER-CONTRACT.md | 10556 | `ca7a7bf1870c8dd3202ff93e37659b024ceb2a9bff59b1a9c346ec6f2c859b46` |
| README.md | 5819 | `9c567d39abd3824eb063d9e96b45c12e762ab8d044273b79028f57aa21cfe985` |
| COMPONENT-STATUS.md | 11144 | `b0afb2189d207096afbc81ba7dc259d7d657cb73ae016ac1f6a8bf2c20232ff6` |

Before runner qualification, ordinary implementation repair should address R10-F1/R10-F2 with focused source-reviewed witnesses. No founder policy fork is required. Root's later separately authorized sole interval should first establish the positive fixed-guest setup, then execute the repaired runner methods and the new causal witnesses, preserving setup errors separately from semantic failures. Relevant temporary-copy negative controls should remove the new deadline guards and interrupt-safe channel cleanup and must kill their named assertions without import/setup failures. Keep actual send/ledger/capture evidence; do not substitute mocked call counts or claim a normal child exit proves group cleanup. Earlier qualified component counts are not new runner evidence.

No project import, test, helper, AST execution, SQLite/fake-provider state machine, child/thread fixture, process/resource probe, Docker, network/browser/provider call, install, host action, hidden/secret access, spend, publication or subagent work occurred. Verification consisted of static reads, source/Git inspection and hashes. There is no unfinished requested static scope.

Source verdict: changes required, not sourceclear. Test status: 20 authored methods UNRUN. Acceptance: unestablished. Durable cross-process guest-start admission, actual host/VM/network/credential isolation, arbitrary candidate and production guest execution, trusted database observer, full basis-to-call-to-score provenance, authenticated clock/evidence/custody, real provider enforcement and release/signer/front-door work remain honest separate debts. Concealed exposure policy remains UNSELECTED and platform acceptance not_assessed.

Recorded stop: round-10 independent static review delivered; no runner runtime or publication armed. This complete identical report is saved at `/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/5218/round10/FINAL-TEXT.md`.
