# Independent fixture-isolation successor review

T0/off-cliff, prospective T2; source only. I authored neither this successor nor its product/test predecessors. This supplements `SOURCE-REVIEW.md` (`378af6a4d68542bc9c263780f909169789915049052582067ed38f61d105f6f3`), preserving its finding and scope.

**F1 is corrected by the exact v2 test delta.** The changed-source method now uses a fixed distinct `later` string for each subcase, both in the actual report/graph mutation and in that subcase's prompt exclusion assertion. A graph label committed by the preceding subcase may therefore appear when honestly captured, while the current subcase's post-capture marker remains excluded. The exact graph-node exclusion, parser leaf-set checks, stale machine-tail refusals, state/history assertions and ten method identities remain. No product target or assertion outcome is replaced. Every other method/helper AST is identical; the only changed nested functions are within that one method.

| Exact successor | SHA-256 |
| --- | --- |
| `test_pass_orchestration_v2.py` | `cfbc3153fbcdad46ac0d97ce41fb38be98001e791ec24c9f5ba93f7585b4fb6a` |
| `PREPARATION-v2.json` | `3d81db48dcd36da8bc249edcf9a4ddca9754e2098a12438813083831671952f6` |
| `fixture-isolation-v2.patch` | `9ef3648bf137755d2f77a54d5800a5412ef331090228e815f2efefb7133b0560` |
| `README-v2.md` | `5eb2129b530d53d9bf926d075be6ec360790f3fb6118eb16801d640e53e3084f` |

All 220 successor binding records matched actual bytes. Only the test entry changes in the 65-module map; eleven empty packages, ten IDs, fixture, product sources and 139 ordered SQL inputs are unchanged. Preparation changes otherwise bind the predecessor and disclose this correction.

The test-source correction is approved. **This is not execution readiness:** root separately reported the retained-pass schema's actual pre-child syntax failure, and this preparation still selects that original schema. Its reviewed correction and coherent rebinding must precede the orchestration rehearsal. Existing runtime/instrument, source-qualification, model/authority and cleanup limits from the original review remain. No target import, SQL or test execution occurred in this review.
