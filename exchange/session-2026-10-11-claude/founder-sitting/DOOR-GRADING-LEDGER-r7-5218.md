Private full-return preservation,2026-10-16. Source WORK/5218/round7/FINAL-TEXT.md; SHA256 `5d20213d19e36868e508f51b3e84eb0a4479f82429ef210f08a37ba66a1a4fa0`. Report follows verbatim; no publication/acceptance claim.

---

Independent reviewer 5218, round 7: **STATIC CLEAR for the repaired PUBLIC TEST ledger at 446a9a7 to proceed to separately authorized serial component qualification.** Both round-6 P1 findings are closed by source inspection. No new actionable finding remains within this repair scope. This is T2, off-cliff, independent static review; I built none of the implementation. All 41 ledger methods and behavioral predictions remain UNRUN. This is not runtime qualification, platform acceptance, concealed/paid readiness or whole-mechanism completion.

P is `/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/isolated-grading-prototype`. Source anchors refer to the exact final tree pinned below.

The transaction-ownership repair is coherent at P/grading/ledger.py:91–102 and :146–177. Every public operation holds the per-instance RLock for the entire method, including post-COMMIT issued-marker changes. Other-thread operations and close therefore cannot replace the connection transaction during that interval. Same-thread public reentry refuses before calling SQLite; `_tx` independently refuses transaction reentry before BEGIN or cleanup. Its began flag is set only after successful BEGIN, so a failed BEGIN cannot authorize rollback of an existing transaction. Owned exceptions roll back only an active owned transaction; rollback failure closes the connection and clears local issued state. Operation/transaction flags are cleared on their corresponding exit paths. Unexpected exceptions are cleaned up before propagation, while the known error family retains the fixed private refusal.

Close uses the same guard, refuses active same-thread reentry, waits behind other-thread operations, clears issued markers and remains idempotent after normal close. Closed public operations refuse. Issue_permit retains the operation guard through its own successful COMMIT and local issued registration; completion/reconciliation now clear a replayed completion's stale issued marker as well. Separate instances retain BEGIN IMMEDIATE database serialization and the bounded SQLite busy timeout. These are static ownership arguments, not observed thread or filesystem results.

The new deterministic ownership regression reaches the real after-attempt INSERT/pre-COMMIT point. Its nested snapshot exercises the public operation that formerly failed BEGIN and rolled back the outer transaction. A replacement SQL transaction is created only if ownership was actually destroyed. Against the old implementation, that path could return a permit after committing the replacement transaction; the fresh-connection assertions would then expose missing permanent maxima and missing uncertainty. Against the repaired source, reentry refuses without disturbing the owner. The witness uses API/SQL paths present in the old version, so its claimed old failure is causal rather than an unrelated missing-new-API error. The separate failed-BEGIN test charges preservation of a pre-existing transaction directly. Reentrant close and closed-instance tests cover the lifecycle refusal paths. The concurrent close witness has bounded waits/joins, daemon failsafes, explicit thread/error assertions and fresh durable-state checks. Thread signals and joins are qualification witnesses, not execution evidence.

The published-replay repair is coherent at P/grading/ledger.py:384–403. Poll validates request/time types and loads checked durable history first. A recorded publication returns the same contract-validated terminal bytes without applying a new release-time decision or appending another publish event. Thus rollback below release or below later revocation time cannot undo the recorded response. Unpublished valid history still yields the existing exact pending envelope before release; initial publication still applies the frozen release gate, monotone event time, terminal validation, revocation rule and commit-before-return. Corrupt history cannot be misclassified as unpublished or used to export unchecked bytes.

The replay regression checks the current instance, an instance opened before publication and a newly opened instance at times below release and below a later revocation event, then requires exactly one publish row. The corruption regression checks rolled-back and later times plus cold reopen. Existing valid unpublished success/incomplete/revoked/lost-answer transcript comparisons remain unchanged. The two checker corrections are authorized explicitly in the registered brief and disclosed append-only: post-publication time150 now expects identical payload; schema-damaged private time150 poll now expects LedgerError. The latter changes private backend classification, not the unfinished public front door's constant-pending promise. It neither permits unchecked terminal export nor silently weakens valid unpublished transcript equality.

All seven new methods were present in the tests-first commit. The only later test-file change is daemon=True on the concurrent close witness's two threads; no method or expected result was added after tests-first. Bounded joins and assertions remain, so daemon status is executor cleanup protection rather than a skipped failure. Final text enumeration is 41 ledger methods, defined by indented `def test_` declarations. It is not a pass count. The earlier independently qualified 30 contracts/basis and 55 observation/scoring methods were not repeated.

Read scope and static evidence:

- Read the whole registered brief, maker report/manifest and complete focused repair patch. Reread bounded patch sections after the initial combined output truncated. Read final ledger.py in full, all seven new tests and changed checker assertions, and all appended contract/README/status disclosures. Earlier reviewed unchanged ledger and admitted dependency context remains applicable; no broader re-review or source expansion was needed.
- Git established the exact ancestry: starting `e98867b755e084a590ba3ce51206905153561053` → tests-first `1ef767b0118427ffb4fb2ee278b597d834392d46` → implementation `b90a0f4873a95ad5859acbfbc979e5bf067387c9` → final `446a9a738d3b5cff270346e012a926fbf85ff184`. Tests-first changed only test_ledger.py. Its seven added method names and the tests-first-to-final daemon-only diff were inspected.
- Final scope is the five named paths: grading/ledger.py, tests/test_ledger.py, LEDGER-CONTRACT.md, README.md and COMPONENT-STATUS.md. The documentation appends explicitly superseding corrections. Scoped preservation diff for all 16 earlier qualified implementation/test/initializer/fixture/parity paths exited zero with no output. Git whitespace checking likewise exited zero. Private status remained only the parent's pre-existing untracked AUTHORIZATION.md, untouched.
- Actual checks were shell text reads, SHA256, Git ancestry/scope/preservation comparisons and method-name enumeration only. No import, AST/compiler execution, helper, test, SQLite creation, thread/process fixture or probe, Docker, network/provider, secret/hidden material, spend, installation, host change, commit, publication or subagent work occurred. No maker coordination occurred. Only new reviewer files in this round7 directory are authored.

All independently measured input digests matched their registered values:

| Input | SHA256 |
|---|---|
| Reviewer round-7 brief | `80dc0fd7dd2116167ecde53f37ca8d2de2c5cd08ebc92593a760700c7ad30e31` |
| Maker round-6 FINAL-TEXT | `c376b596d8ad42c979546c47935382e9ea077ab6b94105034925db251ecff233` |
| Maker round-6 manifest | `f63fa9ddd19d4fb67754244792bd63dfe9066a14d3f3a7c16dfdbd11aca32caf` |
| Focused REPAIR.patch | `23fc9f2e964a1a7494ac5bdb49d834c40616c07c4c56be31b7ef0748330d0f0f` |

All independently measured final artifact digests matched that manifest:

| Artifact under P | SHA256 |
|---|---|
| grading/ledger.py | `52e01341050497f413c40061332c9ee66829af9621aad6df51322de9512cc401` |
| tests/test_ledger.py | `5ad980ce81e0933e63ca451c8f66e51b6190f4de397e5fb2e78297e6736a51d4` |
| LEDGER-CONTRACT.md | `30e7394be0b94294c6292d6a1f2e11f3351219b2db40e51b837c1459f7afc278` |
| README.md | `7ef3afe78f07db7e887176a566a4914d5a1f71917347bde463a659fcd5a8670c` |
| COMPONENT-STATUS.md | `f655e49579a49398253ec659c7af3f2bb38fd3a97b82e5aea95bf2cd4fc8c0a3` |

Remaining qualification is concrete: root must execute the scoped ledger tests serially in a separately permitted interval, preserving any failure, timeout or incomplete result. This static clearance establishes no observed SQLite commit/rollback, concurrency, restart or filesystem durability result. Authenticated authority/evidence/custody, trusted initial clock and elapsed-time enforcement, call-to-basis-to-score provenance, real broker/runner/guest/host, independent signer/validator/exporter, canonical unsafe/missed-release denial and the separate public pending front door through backend failure remain open. Concealed exposure policy is unselected and platform acceptance remains not_assessed.

This complete text is saved in `WORK/5218/round7/FINAL-TEXT.md`, with WORK `/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16`. Its labeled output-file digest is recorded separately in REPORT-SHA256.txt to avoid a self-referential hash.

Recorded stop: round-7 independent static recheck complete; both round-6 P1s are closed at 446a9a7. Next action belongs to root's separately authorized sole executor. No runtime, concealed, paid or real-use firing is armed by this report.
