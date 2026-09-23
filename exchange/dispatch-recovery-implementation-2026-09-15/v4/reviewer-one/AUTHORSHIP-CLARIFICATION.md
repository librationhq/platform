# Authorship clarification — 2026-09-15

This appended correction preserves `REPORT.md` SHA `8069090df792d5b0ec1211aa927f997c8c2756cb2808ccb81a988ae0e5ce1d79` and all its evidence unchanged.

The opening assertion **“I authored none of this v4 delta”** is too broad. The admitted v4 test method `test_urn_snapshot_does_not_abort_unrelated_queued_and_receipt_recovery` originated in my v3 review probe. The original `v3/reviewer-one/urn_probe.py` and its v4 replay copy both hash to `40e8e5291ff3b07f3eafad2ecc60ed24b4e9cd42029551f3b61d595d316202df`. On this recheck, that method's AST is identical to the method beginning at line173 in the frozen v4 test source, SHA `bb59541611aba5d15a7d76f5dfafcf40c6b2668e9862e964d5084322e9480dd3`.

I authored none of the v4 runtime parser/catch-scope cure. The report is an independent runtime and exception-boundary recheck, with exact replay of my earlier finding and new independent controls. It must **not** be counted as a maker-of-none review of the whole two-target runtime-plus-test delta. The actual nine passing methods, source hashes, bounded diagnostic classification and remaining limitations are unchanged. No new runtime execution, source edit, or broader approval accompanies this correction.
