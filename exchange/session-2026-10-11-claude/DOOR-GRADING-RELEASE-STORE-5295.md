5295 independent ordinary STATIC review: REFUSE the exact 5291 handback pending F1, with F2/F3 test cures also required before qualification. This is a source/interface verdict, not an observed runtime failure. I built none of the reviewed source, tests or design. All 28 authored methods remain UNRUN; runner25 remains owed. No C1–C18 integration pass, signing qualification or platform acceptance is established.

T2, off-cliff; delegated report-only reviewer. Root remains sole runtime executor and records the live gate. Only new artifacts under W/5295 were written. W is /Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16 and P is W/isolated-grading-prototype. No source fix, project import/compile/test/helper, SQL, cryptography, process/resource/provider/network/dependency/spend/host action, commit, publication, vault/hidden/environment-file access or subdelegation occurred. Standard-library text/AST/JSON/SHA256 inspection only; no runtime is armed.

F1 — P1: the supported storage API cannot implement the accepted release/audit transaction ordering.

5248 amendment §1 fixes owner lock -> G -> ReleaseStore BEGIN IMMEDIATE -> Ledger guard/transaction. Section 4 specifically requires beginning the ReleaseStore transaction, revalidating its history and inspecting Ledger.audit_snapshot while it remains open, then committing CUTOFF and RELEASE_DECIDED in that same transaction. The 5291 brief explicitly requires this ordering to remain feasible. The actual Ledger audit interface at grading/ledger.py:381–405 is a serialized operation with its own transaction, so it can be called after the release transaction opens.

ReleaseStore.decide_release at release_store.py:658–681 instead receives an audit hash already obtained by its caller. It first completes _observe and only then opens its decision transaction. It invokes no audit and offers no supported coordinator transaction/decision seam. Wrapping the call in ReleaseStore._tx cannot work: serialized line 133 rejects self._transaction, and _tx itself rejects a second transaction at line 246. Underscored SQL/_append access is explicitly outside the intended interface and would duplicate or bypass the checked decision path. CONTRACT.md's claim that the coordinator can preserve the full prescribed order through an external audit followed by this invocation is therefore not currently realizable through the supported API.

Holding G continuously around an earlier audit and this call does prevent ordinary cooperating coordinator operations from interleaving. That useful property does not make the frozen transaction order implemented or the present interface composable with it. This is not a demand to implement the full coordinator, provenance collector or signer in this storage unit. It is a specific storage-interface gap that forces release_store.py rework when the coordinator is added. Falsifiable consequence: a coordinator using only the present supported methods cannot place a real Ledger audit after ReleaseStore BEGIN and before the decision COMMIT; a context/reentry witness refuses before the decision. No runtime demonstration of that consequence was performed.

Smallest cure: add a narrow trusted-owner transaction/decision composition seam, keeping the connection, arbitrary SQL/events and public payload callbacks private. Reuse the existing checked decision implementation inside that seam, retain non-reentrancy and commit-before-return, and allow the coordinator to obtain/retain its audit in the required order. Add an instrumented ordering witness with literal BEGIN/audit/cutoff/decision/COMMIT order and a private unavailable-audit refusal path. Do not silently relax the adopted order. Re-review the changed source/API before any qualification.

F2 — P2: two COMMIT-denial witnesses never reach the transaction named by their claims.

At tests/test_release_store.py:185–204, the denial half installs an authorizer rejecting every COMMIT, then calls decide_release. The pre-observation at line 190 does not avoid another COMMIT: _observe at source lines 295–302 always enters and commits _tx, even when _append_tick changes no clock row. Thus denial occurs at that preliminary observation transaction, before cutoff/decision insertion. The assertions that one row remains and an error escaped do not prove the decision COMMIT was denied. The same masking occurs in test_terminal_commit_denied_exposes_nothing, lines 217–226: commit_terminal first calls _observe, whose COMMIT is rejected before terminal insertion. These tests can pass even if the target decision/terminal COMMIT-error path is broken.

The committed-but-lost decision half is different and correctly targeted: lines 196–199 inspect the last event kind and inject loss only after committing release_decided. It does reach the relevant boundary in the source trace; no observed pass is claimed.

Smallest cure: arm denial only after the target rows have actually been inserted, using an event-kind-conditioned hook or equivalent boundary control, and assert the target fault was reached exactly once. Retain a successful same-input control, exact absence/replay checks and distinct clock-COMMIT denial coverage. Add a terminal committed-but-response-lost/reopen witness if claiming that boundary separately. No assertion needs weakening.

F3 — P2: original-capacity exhaustion is masked by already-invalid replay capacity.

The second half of test_original_capacity_and_hash_mismatch_roll_back, lines 279–280, patches ORIGINALS_MAX to RESERVE_ORIGINALS + len(profile). Existing originals contain profile, plan and map. Their combined positive length exceeds len(profile), so _observe -> _load fails source line 343 before retain_originals reaches _retain's new-blob capacity guard at line 319. The unchanged events assertion does not establish rejection of the additional original or original-table rollback.

Smallest cure: measure all already-retained original bytes, choose a limit that admits that baseline while rejecting the additional distinct blob, and assert both that the retention boundary was reached and that originals/events are unchanged. Pair it with a fitting addition control. The independent wrong-hash half already reaches hash validation and remains useful.

The storage boundary is otherwise stated honestly. This private unit intentionally accepts coordinator-checked registration/audits/evidence/unsigned objects. It is not a public authenticated endpoint, independent aggregate-provenance checker, policy authority or cryptographic validator. Placeholder profile/plan/map originals in storage tests do not establish their real schemas. Unsigned aggregate wire-shape acceptance and 128-hex signature syntax must never be promoted to independent authorization, arithmetic/provenance or signature verification. Full observation mapping, audit ancestry plus allowed deltas, fixture/control provenance, exporter arithmetic, policy freshness and signer validation remain correctly deferred.

Within that boundary, the following source mechanisms are coherent on static inspection, subject to F1 and runtime qualification:

- The closed registration envelope validates exact key/type/pin syntax, request candidate correspondence, exact accepted-request digest and pending bytes, ordered times and unique execution identities. register replay compares exact retained registration bytes, so new caller-supplied matching external pins do not authorize re-pinning an existing authority. Registration originals for profile/plan/map remain required on every load.
- Exact SQLite table/trigger text, quick_check, contiguous rows, complete body/hash-chain validation, canonical internal framing and semantic replay are checked on each load. Originals are immutable content-addressed bytes in the same authority. Evidence replay reopens required audit/evidence/capture/observation/expectation/score/call originals; a hash without the blob cannot buy readiness. These are accidental-corruption/storage checks, not administrator authenticity or coherent antirollback proof.
- One start sequence consumes a registered map identity; duplicate/restart returns None. Revoke intent is authoritative before projection. Settled admission is strictly before R and cannot occur after decision; late accounting does not advance evidence_prefix_seq. PREPARED requires complete mapped rows and retained references; refusal needs no PREPARED. Aggregate requires the prepared exact unsigned bytes, complete settled membership and admitted current cutoff audit. Missing or unavailable audit cannot earn aggregate.
- Cutoff plus unique decision append in one transaction. The first undecided maximum tick after R selects release_withheld ahead of revoked; at R authoritative revoke selects revoked. Decision/signing/terminal identities are fixed; later revoke does not rewrite historical terminal. Exact terminals replay after restart/rollback, and signing_material/signing_intent return None after committed terminal.
- Limits are 4096 events/8 MiB body bytes, 600 KiB per event, 5 MiB per original and 64 MiB original bytes. Normal append/replay preserve 8 rows/3 MiB body and 2 MiB originals. Final framing measures both hex expansions. Prospective signed-terminal framing is checked before a decision; the fixed refusal path is preflighted at registration. Four reserved-path events fit within eight rows and at most 2400 KiB, below 3 MiB; the retained unsigned/preimage/signed bytes fit the 2 MiB reserve under the stated wire limits. Not every maximum-size wire object is promised to fit the tighter outer-event bound.
- The additive clock is one fixed-size checked registration-bound row with exact schema, monotonic/binding triggers, checksum, integer bounds and a maximum at least every event time. Successful read/command observations commit maxima before dependent work; later rollback cannot recreate an elapsed tick. Repeated polls consume no journal/original reserve. An unsuccessful observation COMMIT provides no claimed durable observation or response. Coherent administrator rollback and physical UTC are expressly unqualified.
- Advisory ownership precedes writable SQLite opening; an unsuccessful contender closes its own descriptor. RLock plus active-operation guard serialize calls and reject reentry. The transaction context rolls back only after its own successful BEGIN; failed BEGIN preserves an existing transaction. New identities/material/terminal bytes leave only after their context's COMMIT. Committed-but-lost outcomes require re-reading the same authority, never a replacement reference/database. Filesystem durability and actual lock behavior remain UNRUN.

All 28 authored tests were read whole and traced to the relevant source guards. The following is a static reachability assessment, not test results; names are shortened and line numbers refer to the final test file.

| Test / line | Static causal reach and literal evidence |
|---|---|
| registration replay / 89 | Exact original event rows unchanged; changed batch refuses. |
| registration schema/types / 96 | Boolean/null/float/overflow/unknown version/key and duplicate JSON key reach constructor validation. |
| empty/foreign store / 106 | Actually tests an existing zero-byte file only; foreign-schema case is not authored here. |
| event framing / 111 | Literal op=2, closed keys, exact start data and chained digest. |
| consumed start / 123 | One start row; retries/reopen return None; unregistered key refuses. |
| revoke authority / 131 | Reopen retains revoked; start refused; at-R reason revoked. |
| internal Boolean/null / 139 | Literal internal bytes; Boolean terminal reason reaches wire rejection. |
| settlement originals / 144 | Missing audit original refuses, retained originals settle at seq=3, conflict hash refuses. Empty execution evidence is storage-only and cannot prepare. |
| late settlement / 155 | At-R SETTLED refuses; accounting leaves prefix=0; later refusal. |
| direct refusal / 164 | Literal register/cutoff/decision rows, decision/auth=3, exact replay with no new row. |
| cutoff rollback / 174 | Injects after cutoff, before decision append; no surviving partial pair. |
| decision COMMIT / 185 | Denial masked by observation COMMIT (F2); committed-but-lost hook reaches decision. |
| signing/terminal replay / 206 | Intent=4, exact terminal bytes/reopen/rollback; changed terminal refuses; five events. |
| terminal COMMIT denial / 217 | Masked by observation COMMIT (F2). |
| poll/high-water / 228 | Exact pending, missed tick=201 survives reopen/rollback, no new start. |
| schema/hash/blob damage / 237 | Restored trigger after hash/blob mutation permits charged checked-history/original detection; missing trigger separately refuses. |
| semantic replay / 253 | Valid chained revoke with effective_revoked=false reaches semantic rejection. |
| nested hex/reserve / 263 | Oversized final frame reaches size guard; MAX_EVENTS=9 admits existing register then refuses new start; normal refusal completes. Does not independently exercise prospective decision-terminal preflight. |
| originals capacity/hash / 276 | Hash mismatch useful; addition-capacity half masked (F3). |
| owner/reentry / 283 | Contender error followed by owner pending; nested snapshot/close reject while owner start commits. In-process witness, not cross-process custody. |
| failed BEGIN / 297 | Existing explicit transaction remains active after refused snapshot. |
| fixed clock / 305 | One row, max=199, one event; SQL lowering/delete/rebinding errors; reopen and terminal replay. |
| clock COMMIT denial / 323 | Correctly charges observation; max remains100, later exact pending succeeds. |
| refusal precedence / 334 | Missed revoked choice refuses; release_withheld chosen at201 without PREPARED. |
| prepared aggregate / 368 | Mapped original-backed storage row prepares at4, decides at6, prefix=3; later revoke preserves bytes and prevents more signing material. Fixture is arithmetic shape only. |
| incomplete preparation / 382 | Empty execution mapping reaches readiness refusal; no decision; direct refusal survives. |
| missing capture / 391 | Removes referenced capture with restored schema; reopened authority refuses. |
| replay reserve / 400 | Existing second nonterminal event violates patched reserved row bound during replay. |

Chronology is disclosed correctly but not independently witnessed. Static AST comparison finds initial snapshot 21 methods, final 28 = those 21 plus seven supplements, no removed initial method, and one changed initial method: the committed-but-lost fault hook was narrowed to release_decided. All other initial test-method ASTs match. TESTS-FIRST.json says source_existed=false; the matching frozen snapshot/hash supports the claimed record, but I was not present at creation and do not certify wall-clock creation order or executed RED. The seven supplements are explicitly post-source witnesses, not relabeled preimplementation tests. F2 remains despite the disclosed hook correction.

Read extents and pins are saved in W/5295/READ-PINS.json. Both final source files were read whole: 741 source lines and 405 test lines. Also read whole: 5291 brief/final/contract/tests-first/static/pin artifacts; 5203 plan/staged authorization; prototype authorization; 5234 design; 5248 amendment; 5251 independent review and LEDGER-CONTRACT. Relevant reused helpers were inspected in contracts.py:1–170 and Ledger.audit_snapshot at ledger.py:370–413; no unrelated producer requalification is claimed. MAIN START_HERE, Vision, AGENTS and Codex adapter were loaded; constitution Card/pins/E2 were read, not its full body or full doctrine/history. Initial current-workspace doorway/Card reading was incidental and did not supply prototype evidence. No session status/resume instrument ran under this brief.

Observed pin output:

- CARD_SHA256: e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a
- VISION_SHA256: 512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21
- BRIEF_SHA256: fc516d45c3a312fd6c1e0137f4d672974be4850f8e4007f05f1ec7359fc28d5b
- MAKER_FINAL_SHA256: 689dbc3f290deda42147546d11a4e401ad9eb8c02c268f8279f00766fc754f1f
- CONTRACT_SHA256: df763fee08a30d4011ade8ec2ed949fc633c6d0c188f5e73b5a95f2914570def
- RELEASE_STORE_SHA256: 5e3f3a12be9a0c8878ff2545e4083a8905a99088b89a2a6c75234e69b0fa4d0d
- TEST_RELEASE_STORE_SHA256: 0dfa2041f2906ef907967178f4e6a0fbaef53f5f492f0e983c67fe0beaef1d2d
- RELEASE_DESIGN_SHA256: cd0749e8ee09b44ed687cbff83ad55ac9e27f8e0ba0901624950dac2309e1e94
- RELEASE_AMENDMENT_SHA256: 3e5c254e34e61c6e312a70b63675151277e43bd7bc40bd974e4e0112369865d1
- INITIAL_TESTS_SHA256: affdccea1f955af13af32eaa943db1b2cda4b189c7af4ce306de8727d1a7c533
- READ_PINS_SHA256: 2c1fd9a246146774ed286be073694b113816384f6af7f4844c1705bf36cccd64
- AST_METHODS_SHA256: e61d09d4b2e1f7e06786deae8e13547fbf5bfb098aac64c3ecee2a166ce29216

Owned artifacts: W/5295/READ-PINS.json, AST-METHODS.json, this FINAL-TEXT.md and ARTIFACT-HASHES.json. The manifest hashes the first three and intentionally omits its own self-digest. The saved complete FINAL-TEXT.md equals the complete returned report. The original registered BRIEF.md was read and untouched.

Next concrete action: root adjudicates F1 and commissions the narrow storage-interface and causal-test cures, preserving these exact reviewed bytes and failures. Changed files need independent source recheck before root's separately reviewed serial qualification. Coordinator/collector/exporter/signer/front-door integration, independent verifier vectors and runner25 qualification remain owed. Real custody/isolation/provider trust, physical clocks, filesystem durability and administrator rollback remain unqualified. Concealed assurance/disclosure/reuse remain unselected; platform acceptance stays not_assessed.

Recorded stop: bounded independent ordinary static review complete; no runtime or publication is armed.
