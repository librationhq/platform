Private full-return preservation,2026-10-16. Source WORK/5218/round8/FINAL-TEXT.md; SHA256 `5ef5f5fa890f4748590dc231fa8eda4546f3a93227f2e138ca2be9b7010efd56`. Report follows verbatim; no publication/acceptance claim.

---

Independent reviewer 5218, round 8: **STATIC CLEAR of the two test-setup encoder corrections at 14f1d07 for fresh qualification preparation.** No further static setup barrier was identified in this focused recheck. T2, off-cliff; I built none of the correction and performed no runtime. The ledger remains UNQUALIFIED; the corrected final 41-method invocation remains UNRUN. Fresh exports, command plan and separately authorized serial qualification are still owed.

P is `/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/isolated-grading-prototype`.

Qualifier 5215's preserved round9 report records six shared setup errors, zero assertion failures, zero causal ledger observations and no Ledger constructor reached. My earlier static review missed this setup domain mismatch. The correction does not relabel those errors as causal RED or establish either ledger revision's behavior.

Both changed sites now serialize the Boolean-bearing basis with deterministic stdlib JSON: sorted keys, compact separators, ensure_ascii=True and allow_nan=False. JSON preserves the exact true/false labels and every field; it does not coerce labels to integers or discard them. The basis loader admits this JSON domain and explicitly requires exact bool for adversarial/near_miss. Its existing qualified tests already use json.dumps for changed basis values. The production receipt-wire canonical_json intentionally rejects Boolean leaves and remains unchanged.

In shared setup and the noncanonical-request rebinding vector, basis_pin is recomputed from the exact new basis_raw bytes. The plan receives that digest, the Ledger constructor receives those same bytes, and terminal witness construction uses the updated basis_pin. Request digest remains bound to the exact accepted request bytes. No digest domain or fixture binding is guessed or borrowed from a different serialization.

All remaining canonical_json sites were traced against their supplied values: requests/conflict mutations are strings; valid plan values are strings and nonnegative integer limits/times/slots; fake evidence and the impossible-history vector use strings and nonnegative integer usage; refusal/receipt/witness wire data use the already qualified integer-only contract domain. Invalid plan-type vectors use ordinary JSON so the ledger can reject them. No additional basis-to-wire encoding call remains. This is source analysis, not an observed successful setup or test body.

The executable test diff contains exactly the two encoder replacements and an explanatory comment. No method, assertion or expected result changed, and text enumeration remains 41 methods. The three documentation changes append accurate failure/correction disclosures. Git confirms final `14f1d07c8cbfe9bbc0de75cbbeba69edcb5ef550` directly follows `446a9a738d3b5cff270346e012a926fbf85ff184`. Scoped preservation diff for ledger.py and all 16 earlier qualified source/test/fixture/parity paths exited zero with no output. Private status remains only the parent's pre-existing untracked AUTHORIZATION.md, untouched.

Read scope: whole registered brief, maker report, manifest, SETUP.patch and qualifier's full stop report; focused final setup/helper/rebinding and remaining encoder sites; admitted basis loader, qualified basis tests, public basis fixture excerpt and integer-only encoder. No broader ledger re-review was repeated. Checks were text reads, SHA256, Git ancestry/diff/preservation and method enumeration only. No import, AST/compiler execution, helper, test, SQLite/thread/process fixture or probe, network/provider, Docker, hidden material, secret, spending, installation, host change, publication or subagent work occurred. Only new round8 reviewer reports are authored.

Verified input pins:

| Input | SHA256 |
|---|---|
| Reviewer brief | `4879de32281bce9b94805776d6b8daefb48df63edddad431826370283eb1386a` |
| Maker round7 report | `e41e63581036273c47578f81433b9a47e8a357c4c665d8fd4d991edc9d1b2bef` |
| SETUP.patch | `9af1a373d04d076adde2871d8410874d524e5cdd8f45cf8e6428a8940e6d8059` |
| Maker manifest | `97e8e4565adcced7db492afc95ad0d4c21ceaa6262927d34fe5e9f14b1c2f0fe` |
| Qualifier round9 stop report | `d4308ff86ed00d55c31143ee12260da660bf07fa870a98e49130704f8fc50ec8` |

Measured final artifact pins match the manifest:

| Artifact under P | SHA256 |
|---|---|
| tests/test_ledger.py | `42db70bb68ecb17de1c397509361cce85b17658af68c6743d9ce9d6b26470fdf` |
| grading/ledger.py, unchanged | `52e01341050497f413c40061332c9ee66829af9621aad6df51322de9512cc401` |
| LEDGER-CONTRACT.md | `10660f27382b06f4351d6bfdd529deaa4d2affb35604bb364a07f3edc55acde5` |
| README.md | `b6a38f97dae271056241f498ef6618783f1f61d53f889c6c8271e753e51ccfc0` |
| COMPONENT-STATUS.md | `d97943fce7085437f470a7db221d1b82a7f0f46696eb6392844b58f96b7ac2e5` |

This complete text is saved at WORK/5218/round8/FINAL-TEXT.md, with WORK `/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16`; its labeled digest is recorded separately in REPORT-SHA256.txt.

Recorded stop: focused setup correction cleared statically. Root must obtain fresh qualification evidence under its sole executor ownership. Prior integration limits, concealed-policy holds and platform acceptance not_assessed remain unchanged. No runtime, concealed, paid or real-use firing is armed by this report.
