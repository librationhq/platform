# Full maker report — finite runner repair

Source: /Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/5217/round10/FINAL-TEXT.md

Source SHA256: `7ab7077194f695abc6401f04c27d3830cefe4d15b23a0356f316d3214a8c8873`. Full body preserved verbatim below; private continuity copy.

---

Round 10 static repair is complete at `bf73e788baeb9a8a785c696115b9cd5a3421c05e` on `codex/grading-prototype`. T2, off-cliff. This is an unqualified source candidate: all 25 runner methods are UNRUN. The earlier 154 qualified component methods and the fixed guest remain unchanged. Independent focused review is the next gate; no runtime is armed.

Root accepted both findings in the full independent [5218 round10 review](/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/5218/round10/FINAL-TEXT.md), SHA256 `2101e10d6e6c675ea93d26986feaf13e5482806079aa470b3d9fa967cbacc7cc`. The governing [round10 brief](/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/5217/BRIEF-round10.md), read in full, is SHA256 `c3758226cdbb29b9bf2a3f3099ba4f20f17c8345648984344e6238e3233b71ed`. The existing RUNNER-CONTRACT and complete current runner source were read before repair.

The preserved starting commit is `6714f6d45c4ff25fb88d07942d21f1f70c979fab`. Tests-first commit `1ee2b79e08c344f28f4bea359678cf065368443a` is its direct child and changes only tests/test_runner.py, adding five methods. Implementation commit `bf73e788baeb9a8a785c696115b9cd5a3421c05e` is that commit’s direct child and changes runner.py plus append-only clarifications in RUNNER-CONTRACT.md, README.md and COMPONENT-STATUS.md. No test edits followed the tests-first commit. Original reports and source commits remain preserved. Both private commits declare the founder’s 2026-10-16 PUBLIC TEST basis and carry the required Codex session trailer.

R10-F1/P1 concerned two deadline-admission gaps. Selector readiness could arrive after the deadline and still start an actual fake send; final trusted observation and durable snapshot could return late and still admit success. The runner now checks the monotonic deadline immediately after readiness, before a decoded frame, immediately before actual dispatch, after dispatch, after finish, and after final trusted observation/snapshot. The existing after-frame guard remains. A late dispatch return fails before automatically finishing. An actual completed call remains completed even when its late evidence causes the runner trial to fail. There is no refund, retry or favorable rewrite of accounting.

R10-F2/P2 concerned an interrupt during an owned pipe close escaping the cleanup finally block, skipping later channels and fresh Capture. Each owned close is now attempted under a BaseException handler. A failed close gets one retry; remaining owned channels are still attempted, followed by a final bounded owned kill/reap attempt. Any close uncertainty retains failed/cleanup_unconfirmed even if the retry closes the descriptor. The run records a fresh Capture rather than allowing raw KeyboardInterrupt/SystemExit or success to escape. This preserves the narrow fixed-fixture process-group ownership model.

The five added methods use the actual fixed normal guest with actual Broker/Ledger in their authored runtime paths. They are causal test candidates, not executed evidence:

- Delayed stdout readiness advances the parent’s sampled monotonic clock only after actual selector readiness. It requires failed/deadline, zero actual sends and zero reserved calls. The old source could dispatch before its later guard.
- Delayed final private observation calls the real observation first, then advances the sampled clock. It requires failed/deadline while retaining the actual completed call and 22 units of actual TEST money usage.
- Delayed final snapshot calls the real snapshot first at the final evidence boundary, then advances the sampled clock. It requires failed/deadline with completed state and the actual 64-unit reservation retained.
- Delayed dispatch and delayed finish are separate actual operations. The dispatch case requires uncertain accounting without automatically finishing; the finish case requires completed accounting. Both require failed/deadline, one actual send and reservation retained.
- A single stdin-close interruption injects KeyboardInterrupt and SystemExit separately around the actual owned process’s pipe. It requires all channels attempted, the interrupted channel retried, all raw pipes closed, leader reaped, owned root removed, fresh fixed failure Capture and no raw exception text. A test-side finally closes raw owned pipes and waits for the owned leader even when the old implementation fails.

Monotonic offsets are explicit fault injection into the parent clock sample; no sleep is used as a race oracle. Pipe proxies inject one close failure and delegate actual file operations. No Broker/Ledger replacement or fabricated favorable accounting is used. The earlier 20 methods and expectations are unchanged. No checker correction, weakened assertion or E3.5 adjudication was needed. Five methods were added before implementation, zero afterward; final count is 25, ALL UNRUN.

Static checks completed: Git ancestry and scoped commit trees; empty tests-first-to-final test diff; text method count; Git whitespace check; exact SHA256 and byte sizes; and empty starting-to-final diff for all 23 frozen paths. Their current hashes also match the preserved round9 manifest. Those paths comprise the prior 22 component/code/test/fixture/contract paths plus grading/guest_entry.py. Prior qualification is 30 contracts + 55 observation/scoring + 41 ledger + 28 broker = 154, as recorded by root; this repair does not rerun or extend that evidence. No Python/project import, AST run, test, helper, SQLite creation, process launch, fake-provider operation, network, provider, install, host or publication action occurred.

Exact final pins, relative to [the private prototype](/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/isolated-grading-prototype):

| Path | Bytes | SHA256 |
|---|---:|---|
| grading/runner.py | 14723 | `a473d66677773aed13788a6d82db9f43656e5f2a196b5a3b239620b4b601dc27` |
| tests/test_runner.py | 23951 | `51fcebc850e9c3f28abfb69e7881f90cae0c9e49c897c461de188196eee9c94c` |
| RUNNER-CONTRACT.md | 13883 | `6a3764e5cb0ad934a848068a1701cbe4f6b4c9ed280862bc8f82bddcd04908b4` |
| README.md | 6606 | `55000a84b0546acaef41b7d706fda5ff771ed99108a38f085b130e4bdbe3fd03` |
| COMPONENT-STATUS.md | 12010 | `90f71125a6c6d3a92460ca98f7f0fc48751d23e84e3ff76f4ab6815107ff2316` |

Fixed guest remains 2654 bytes, SHA256 `dc6d20a9aa85745594746a05f37c36143b815e95141f6d93941ec12752e0685e`. The [focused repair patch](/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/5217/round10/REPAIR.patch) is 20466 bytes, SHA256 `05992812ae79530205757764dd4886ff0b4ff8d091e3e04f3fd4d847990c051c`. The [artifact manifest](/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/5217/round10/ARTIFACT-MANIFEST.json) is 10809 bytes, SHA256 `17b43ce57c08ba7e594b0964960777c5280b5068d1ea9b3bde53986a0ddc8cbc`; it lists all 23 frozen path pins. Its preserved prior-manifest input has SHA256 `829299301629f126e2aeaeecb98ad6a25536a60a1e3e251d192f9c833143f8b5`.

The private working tree reports only the pre-existing untracked AUTHORIZATION.md, untouched. No earlier qualified source, fixed guest, canon, vault, MAIN, hidden material or prior report was edited.

Remaining limits are unchanged. Trusted synchronous broker/SQLite/filesystem work is not preemptible; admission fails when a late operation returns, and owned cleanup time is separate from the child/protocol deadline. The local fixed Python fixture is not host isolation or arbitrary candidate execution. Process-group escape, durable cross-process guest admission, production guest setup, trusted database observation, basis-to-score provenance, real provider transport, authenticated clock/evidence/custody, and signer/exporter/front-door release remain unfinished or unqualified. This private component does not complete the public front-door transcript boundary. Concealed exposure policy remains UNSELECTED and platform acceptance remains not_assessed.

This exact report is saved as [FINAL-TEXT.md](/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/5217/round10/FINAL-TEXT.md). Work stops for independent focused source review and separately authorized root-only runtime qualification.
