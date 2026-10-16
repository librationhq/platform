Private full-return preservation,2026-10-16. Source WORK/5217/round7/FINAL-TEXT.md; SHA256 `e41e63581036273c47578f81433b9a47e8a357c4c665d8fd4d991edc9d1b2bef`. Report follows verbatim.

---

Maker 5217 round 7: the authorized test-setup correction is committed at `14f1d07c8cbfe9bbc0de75cbbeba69edcb5ef550`, parent `446a9a738d3b5cff270346e012a926fbf85ff184`, on private branch `codex/grading-prototype`. T2, off-cliff, static only. Production ledger/contracts and fixtures are unchanged. The ledger remains UNQUALIFIED; its final 41-method invocation and this correction are UNRUN.

P = `/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/isolated-grading-prototype`.
WORK = `/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16`.

The qualifier's preserved round9 result is six shared setup errors, zero assertion failures and zero causal ledger observations. No selected test body or Ledger constructor was reached. The setup I authored passed the Boolean-bearing public basis to the intentionally integer-only receipt-wire canonical_json function. Independent qualification exposed this value-domain mismatch. Those errors remain errors; this source correction does not turn them into causal REDs or establish either ledger revision's behavior.

Root explicitly adjudicated the E3.5 checker correction in BRIEF-round7.md. Exactly two test serialization sites change: shared setUp and the noncanonical-request rebinding vector. Both now use `json.dumps(self.b,sort_keys=True,separators=(',',':'),ensure_ascii=True,allow_nan=False).encode('ascii')`. This deterministic JSON preserves true/false as exact Boolean labels and retains every field. The basis digest continues to be SHA256 of those exact accepted bytes. No Boolean-to-integer coercion, fixture edit, schema change, ledger change or production canonical_json relaxation occurs.

I traced every remaining canonical_json call by its actual value domain. Initial/conflicting requests contain string fields. The valid frozen plan contains strings and nonnegative integers. Fake evidence and the impossible-completion journal event contain strings and nonnegative integer usage. Refusal, receipt and existing witness wire data contain strings/nonnegative integer counters and their arrays/maps. Those encoders remain unchanged. Invalid plan-type vectors already use json.dumps so invalid values reach ledger admission. The qualified basis test's existing json.dumps path and the basis loader's exact Boolean requirements support this distinct serialization domain.

Method count remains 41, defined by indented def test_ declarations in tests/test_ledger.py: zero methods added or removed, and no assertion or expected result dropped or relaxed. The only executable-source diff is the two basis encoders plus an explanatory comment. LEDGER-CONTRACT.md, README.md and COMPONENT-STATUS.md receive append-only failure/correction disclosures.

Exactly four P-relative paths changed:

| Path under P | Bytes | SHA256 |
|---|---:|---|
| tests/test_ledger.py | 27580 | 42db70bb68ecb17de1c397509361cce85b17658af68c6743d9ce9d6b26470fdf |
| LEDGER-CONTRACT.md | 17971 | 10660f27382b06f4351d6bfdd529deaa4d2affb35604bb364a07f3edc55acde5 |
| README.md | 3902 | b6a38f97dae271056241f498ef6618783f1f61d53f889c6c8271e753e51ccfc0 |
| COMPONENT-STATUS.md | 8541 | d97943fce7085437f470a7db221d1b82a7f0f46696eb6392844b58f96b7ac2e5 |

Preservation: an explicit scoped diff from 446a9a7 for grading/ledger.py and all 16 earlier qualified source/test/initializer/fixture/parity paths exited zero with no output. Current ledger.py SHA256 remains `52e01341050497f413c40061332c9ee66829af9621aad6df51322de9512cc401`. The earlier qualified 30+55 methods were not changed or repeated. No round9 capture, export, command plan or report was written or replaced; the original 446 history and previous maker artifacts remain. Final status is only pre-existing `?? AUTHORIZATION.md`, untouched.

Static checks actually performed: whole brief/qualifier report/command plan/metadata/stderr reads; focused contract/basis/test-source inspection; enumeration and domain tracing of canonical_json sites; Git ancestry, exact diff/scope and whitespace checks; named file hashes and method count. No import, AST/compiler, helper, test, SQLite/thread/process fixture, process probe, provider/network, secret/hidden access, spend, installation, host change, publication or subagent work occurred. Per-command hooks were disabled only for the private commit; no amend/reset/rebase/configuration change occurred.

Verified input pins:

- WORK/5217/BRIEF-round7.md SHA256: `13462a988ec82c6fa4231e6adc655cecf02b6f498e29b19f9137e3e37d02ce5b`.
- WORK/5215/round9/FINAL-TEXT.md SHA256: `d4308ff86ed00d55c31143ee12260da660bf07fa870a98e49130704f8fc50ec8`.
- WORK/5215/round9/COMMAND-PLAN.json SHA256: `c74e770f5729418a67970a52eb58ccda73fa7d2f705906dff7e71b7383959c0d`.
- WORK/5215/round9/baseline-test.json SHA256: `bff302ccd9577b32c2bcb71799a8e152fc524206615863e0508e09a12cb2ba08`.
- WORK/5215/round9/baseline-test.stderr.txt SHA256: `6cbde552c75362017fa80f1de52cd006d7a00afae53199a301c9d88181bdf460`.

New durable artifacts:

- `/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/5217/round7/ARTIFACT-MANIFEST.json`, SHA256 `97e8e4565adcced7db492afc95ad0d4c21ceaa6262927d34fe5e9f14b1c2f0fe`.
- `/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/5217/round7/SETUP.patch`, 8,919 bytes, SHA256 `9af1a373d04d076adde2871d8410874d524e5cdd8f45cf8e6428a8940e6d8059`.
- `/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/5217/round7/FINAL-TEXT.md`, identical complete text to this response, without a self-hash.

All prior integration limits remain: authenticated authority/evidence/custody, initial clock and elapsed-time enforcement, roster-to-call-to-score binding, independent signer/validator/exporter and unsafe-release denial, separate public pending front door, runner/guest/real broker and host/filesystem qualification. Concealed reuse policy remains UNSELECTED and platform acceptance not_assessed.

Recorded stop: test-setup source correction delivered, not qualification. Independent 5218 recheck must precede fresh 5215 positive exports/command plan and separately authorized serial execution. No runtime, concealed, paid or real-use firing is armed.
