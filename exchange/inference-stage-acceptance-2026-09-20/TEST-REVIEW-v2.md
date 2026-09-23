# Acceptance tests: preserved v2 coverage review

2026-09-20. T0, off-cliff, static review only. This follows `TEST-REVIEW.md` (`b4520b442386866223092ec0fc0281e2cd532fe3b2848e772e89bf67a0d9c7db`), preserving its original review and subsequent reverse-membership coverage prerequisite. I authored none of these acceptance products, tests, relay, fixture or launcher. My authorship of unchanged older retained-pass helpers and fixture ancestry is disclosed in the predecessor report; this is not their independent reapproval.

**Disposition: the required test-preparation correction is satisfied. No material defect found in this exact successor delta.** The tests remain unexecuted. This review supports the separately reviewed bounded rehearsal, not a claim that either reverse-membership check has passed at runtime.

| Frozen input | SHA-256 |
| --- | --- |
| `tests/test_acceptance_v2.py` | `f75721a32a96e302c9284828d124b203a813b63b6326b32b7be32baa928ebe00` |
| `tests/PREPARATION-v2.json` | `512ae0cbf2e2701c87905e933599d2c17e9cceb3f26f03a572ab23efbea1cb02` |
| `tests/BINDINGS-v2.json` | `982adefd4105a14f8b7c9ab2ba24cd84aa028273d3334d96af9bddcbeeac6bfe` |
| `tests/test-coverage-v2.patch` | `d1e59718ff7df4002ed155fbedbbfc57694c6d2aa83f6672f71d11c4650f9206` |
| `tests/README-v2.md` | `5bd4ff802517bb4174014534bb2edfaa3be02edd5c65ef7a2a8438ee93c1f79d` |

I read the complete added subcases and their actual `sql_parts`, `sql_trio`, `counts`, transaction and source-trigger paths. The patch is exactly the whole-file diff. AST comparison shows only `test_ordinary_sql_structural_guards_and_null_negatives` changed; all other methods and helpers are identical. The new module contains 147 assertion calls, up from 142; no former assertion was removed.

Each new subcase first creates the coherent original run/event/association trio using the ordinary runner in one real typed owner. It then inserts just a second run or second event with the same acceptance UUID but a fresh member UUID. The existing association's trigger-owned `assembling_xid` is therefore this same top-level transaction. Its referenced original members remain coherent, so neither absent-association nor historical-birth rejection is the intended discriminator. At the real outer commit the tests require exactly `Result run reverse membership differs` or `Result event reverse membership differs`, matching `require_inference_result_complete` in source schema `95261408a27a1a53e74fdd4d53a35911298a9c94ff6b6f4a3168ec59af7f1558`.

After each failure, independent administrator reads require zero original trio rows and zero rows for the extra member UUID; the existing health snapshot must also remain unchanged. This prevents a coincidental rollback of only one extra row, a different earlier error or altered breaker state from satisfying the case. It does not replace constraints, callables, clocks, roles or the database result.

Preparation comparison confirms that only the acceptance test alias, its inventory digest and descriptive/provenance metadata changed. The selected 17 identities are unchanged and unique: the original nine composition tests plus the eight acceptance methods. All 37 whole modules, four actual empty initializers and the entire ordered 144-SQL recipe retain their scope; only one module's bytes differ. The module inventory digest is `bc908107be1954ad092927c03058c47d9384d88cbb1f42bdabe3629ce3344132`; the unchanged SQL digest is `21ee18b4857c92233e3439f22a54f484593936336ca28a8999b0896c8de3f590`.

As part of checking this successor and its disabled launcher selection, I independently read/hash-checked 416 structured reference occurrences representing 216 unique paths, with no digest or declared-byte mismatch. Only stdlib static parsing and file reads were used: no selected target import, SQL, Docker, network or runtime execution. All scope and limitations in the predecessor test review remain, including structural SQL testing versus wire authenticity, fictional U1 only, explicit relay/role boundaries and no descriptor-census or production-qualification claim.
