Private full-return preservation, 2026-10-16. Source WORK/5217/round6/FINAL-TEXT.md; SHA256 `c376b596d8ad42c979546c47935382e9ea077ab6b94105034925db251ecff233`. Following report is preserved verbatim. No publication or acceptance claim.

---

Maker 5217 round 6: two accepted ledger P1 findings have static repair candidates at `446a9a738d3b5cff270346e012a926fbf85ff184`. T2, off-cliff, PUBLIC TEST only. The ledger has 41 authored test methods, all UNRUN. Independent static re-review must precede any root-owned serial qualification. No observed RED/GREEN, completed mechanism, platform acceptance or concealed readiness is claimed.

P = `/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/isolated-grading-prototype`.
WORK = `/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16`.

Private branch `codex/grading-prototype` chronology:

- Frozen starting ledger: `e98867b755e084a590ba3ce51206905153561053`; original history and round-5 artifacts remain preserved.
- Tests-first: `1ef767b0118427ffb4fb2ee278b597d834392d46`, parent exactly the starting commit. Only tests/test_ledger.py changed: seven new methods and two explicitly root-adjudicated existing checker corrections.
- Implementation: `b90a0f4873a95ad5859acbfbc979e5bf067387c9`, parent exactly tests-first. Only ledger.py and the three permitted documents changed.
- Final failsafe: `446a9a738d3b5cff270346e012a926fbf85ff184`, parent exactly implementation. The concurrent close witness's two threads gained daemon=True and LEDGER-CONTRACT.md records that late change. Bounded joins/assertions still detect failure; a deadlocking mutant cannot keep the executor alive. No method or expectation was added after tests-first.
- Per-command hooks were disabled only for private local Git operations. No amend/reset/rebase/configuration/remote/push action occurred.

P1 transaction root cause: SQLite transactions belong to the shared connection. The old failed-BEGIN handler could roll back another invocation's reservation, and its owner could later commit a replacement transaction and return an unreserved permit.

The repair holds one per-instance RLock across every full public operation, including post-COMMIT issued-set bookkeeping. The transaction context also guards BEGIN through COMMIT/cleanup. Its began flag becomes true only after successful BEGIN; only that invocation may roll back. Same-thread reentrant public operations, transactions and close refuse before touching SQLite. Other-thread close waits for the full operation, then clears issued markers; already closed close is idempotent, and closed operations refuse. Unexpected exceptions also clean up only owned transactions. Separate instances retain SQLite serialization and the existing bounded busy timeout. Completion replay now also clears a known completed call's local issued marker.

The deterministic causal ownership witness hooks the real after-attempt INSERT/pre-COMMIT boundary. It attempts a nested snapshot; only if the old failed-BEGIN path erased the owner's transaction does the witness begin a replacement SQL transaction. The old outer COMMIT could commit that replacement and return a permit with no reservation. Fresh-connection assertions require exact permanent maxima, an uncertain call and no second permit. Events mark the actual boundary; no sleep or timing race chooses the counterexample. Separate methods charge failed BEGIN against an active external transaction, reentrant close, and event-controlled same-instance close/permit with bounded joins. Existing separate-connection witnesses remain intact. These schedules and outcomes are source-derived predictions, not executed results.

P1 publication root cause: polling applied the current UTC gate before reading durable publication, and applied monotone event time even to a published replay. The old code could return pending or private error instead of already published bytes.

poll now reads checked durable history first. Once publication is recorded, it returns exactly the committed, contract-validated bytes regardless of rollback below release or below later revocation time, without another publish event. Initial unpublished release still applies release UTC and monotone durable-event checks. Valid unpublished histories retain identical pending bytes across success/refusal/uncertainty/revocation. Corrupt/unavailable history refuses privately; it cannot export unchecked terminal bytes or falsely classify a prior publication as pending.

The replay witness checks the same instance, an instance opened before publication and a newly opened instance, including below-release times and rollback after later revocation, and requires exactly one publish row. Corruption after publication refuses at both rolled-back and later times. Closed-instance polling/completion also refuse. There are seven new methods: 34 prior + 7 new = 41, defined by indented def test_ declarations in tests/test_ledger.py. Every ledger method remains UNRUN.

Two existing checker changes are explicit E3.5 adjudications, not silent weakening:

- test_terminal_refusal_persisted_before_publish_and_same_on_restart: its post-publication poll at 150 now expects the identical payload, replacing pending. Root's brief expressly corrects this conflict with the approved retry rule.
- test_journal_is_append_only_and_schema_damage_fails_closed: poll at 150 after schema damage now expects private LedgerError, replacing pending. Root explicitly confirmed this additional correction during the interval because checked history is needed before distinguishing publication. The approved PUBLIC front-door transcript promise is unchanged; that separate layer remains unfinished.

The contract appends corrections to the historical round-5 claims. README and COMPONENT-STATUS receive dated append-only disclosures. Exactly five P-relative paths changed:

| Path under P | Bytes | SHA256 |
|---|---:|---|
| grading/ledger.py | 18726 | 52e01341050497f413c40061332c9ee66829af9621aad6df51322de9512cc401 |
| tests/test_ledger.py | 27332 | 5ad980ce81e0933e63ca451c8f66e51b6190f4de397e5fb2e78297e6736a51d4 |
| LEDGER-CONTRACT.md | 15637 | 30e7394be0b94294c6292d6a1f2e11f3351219b2db40e51b837c1459f7afc278 |
| README.md | 3329 | 7ef3afe78f07db7e887176a566a4914d5a1f71917347bde463a659fcd5a8670c |
| COMPONENT-STATUS.md | 7737 | f655e49579a49398253ec659c7af3f2bb38fd3a97b82e5aea95bf2cd4fc8c0a3 |

Static checks actually performed: exact brief/reviewer/report/manifest hashes, focused source/text reads, Git ancestry and change-scope inspection, test-method enumeration, scoped preservation diff and Git whitespace checks. The 16 earlier qualified implementation/test/initializer/fixture/parity paths have an empty starting-to-final diff; their exact pins carry forward from the hash-verified round-5 manifest. The independently qualified earlier 30+55 methods were neither changed nor repeated. Tests-first-to-final test diff contains only the disclosed daemon flags. Final private status remains only pre-existing `?? AUTHORIZATION.md`, untouched. No AST/compiler/import or behavioral execution occurred.

Verified inputs:

- WORK/5217/BRIEF-round6.md: `78817c8dbd44266b8aebc8db53df1c4bb2c4483ec51a7b12beb7d0450508fcdd`.
- WORK/5218/round6/FINAL-TEXT.md, read whole: `93d878eb9d9bf16965ff8cd4946c9b018e99bc2cf3ad9564db710cb238ddfcb5`.
- WORK/5217/round5/FINAL-TEXT.md, read whole: `fd33634c51d9bcd3af5748f7f66d465b0d11158966a4e89ba9023f53f21319aa`.
- WORK/5217/round5/ARTIFACT-MANIFEST.json: `6a847aee3e2aed5a1f046b2989dc1c1cf76761bbf415e4f839c0ae67c6230b95`.

Durable new artifacts:

- `/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/5217/round6/ARTIFACT-MANIFEST.json`: SHA256 `f63fa9ddd19d4fb67754244792bd63dfe9066a14d3f3a7c16dfdbd11aca32caf`.
- `/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/5217/round6/REPAIR.patch`: 26,522 bytes, SHA256 `23fc9f2e964a1a7494ac5bdb49d834c40616c07c4c56be31b7ef0748330d0f0f`; exact focused starting-to-final repair.
- `/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/5217/round6/FINAL-TEXT.md`: identical full text to this response, without a self-hash.

All existing limits remain: authenticated authority/evidence/custody, trusted initial clock and elapsed-time enforcement, roster-to-call-to-score provenance, runner/guest/real broker, independent signer/validator/exporter, canonical unsafe/missed-release denial, separate public pending front door through backend failure, and real-host/filesystem qualification. The private ledger's corrupt-history refusal does not implement that public front door. Concealed exposure policy remains UNSELECTED; platform acceptance remains not_assessed. No floor or paid-provider/host authority changed.

No runtime, module import, helper, SQLite creation, thread/process fixture, process probe, provider/network, secret/hidden material, spend, key creation, installation, host change, vault write, publication or subagent work occurred. Earlier artifacts are preserved.

Recorded stop: round-6 static maker repair delivered. Next is independent static re-review of this exact final commit, patch, causal tests and checker disclosures, then only root's separately authorized serial qualification. No runtime, concealed, paid or real-use firing is armed.
