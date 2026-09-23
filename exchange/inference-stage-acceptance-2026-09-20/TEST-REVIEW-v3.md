# Acceptance tests v3: frozen-output correction and exact selection

2026-09-20. T0/off-cliff independent static successor review. I authored neither these test corrections nor the selected acceptance products or launcher. The unchanged retained-pass/fixture ancestry authorship disclosed in earlier reviews remains; it is not independently reapproved here. No target import, SQL, Docker, network or runtime execution occurred.

**Disposition: no material defect found in the exact test correction and preparation rebind. Suitable for a separately reviewed bounded rerun; no runtime pass claimed.** The failed predecessor remains `rehearsal-v2/OUTCOME-run01.md`, SHA `fc066d462bb9f7f60e8d6307010d55a6279cc87d52dfcb624f9a65f4207bd88f`. Original source/test reports and v1/v2 artifacts remain preserved.

| Input | SHA-256 |
| --- | --- |
| `tests/test_acceptance_v3.py` | `6144d577f6e97653adf18bb69b2f16b136afd27585eaf4e43e8cd32576ae1cc9` |
| `tests/test-frozen-output-v3.patch` | `c531946bcf956e59e3cc88f0f10c6c7fe2dcbaf8b261c6936180621d2a031108` |
| `tests/README-v3.md` | `ed892f0729d01cca5919675862720c778d2b734c35c3955e2bb820845172db9e` |
| `tests/PREPARATION-v3.json` | `a5c0c0762c83625ec013484b9226ac571b1a34c1303d0b8df2a682a52435ac83` |
| `tests/BINDINGS-v3.json` | `02b29d15d564b327dd67b2e858ac4bcd39755c4870bd4e049e2a2041b794f717` |
| Selected `candidate02/schema.sql` | `2e79ea40d8c10c0e9e7693323a576c7d743b9d92330c57fc5d6fb752674b41bc` |
| `SOURCE-REVIEW-v2.md` | `f7c8bda359167f7fa6492f86b8bd9064288b9e3b16cb17343f31d68a63113c11` |

The actual failed test attempted ordinary assignment to frozen `U1Relevance.rationale`. I read the complete correction, its real selected contract and helper path. The successor now explicitly requires the actual Pydantic `ValidationError` with exactly `frozen_instance` at `rationale`. It does not disable freezing, use `object.__setattr__`, alter a product callable or reinterpret the earlier error as a product success.

It then constructs a separate `model_copy` output with different rationale, campus relevance and confidence, and a separately replaced receipt retaining the identical original owned completion. The unchanged record helper forwards that original completion. Actual persistence must match original owned bytes for both retained scalar fields and differ from the alternate confidence, while the alternate rationale must not appear in the stored trio. This adds a meaningful retained-field discriminator beyond prose that would already be withheld. The copy is an intentionally distinct local representation, not a second provider response, a new authority token or a claim that `model_copy(update=...)` validates updates.

The original completion-byte equality, frozen-completion check, measured done-time before the original hard deadline, actual late settlement/recording sequence, original latency, one physical request and unchanged health assertions remain. The patch equals the whole-file diff. Static AST comparison confirms only `test_owned_completion_precedes_settlement_and_late_recording` changed; the seven other acceptance methods, including both reverse-membership cases, and every helper are identical. The only added import is the already selected real Pydantic `ValidationError`; `prior.U1Relevance` resolves to the actual imported contract. The module now contains 158 assertion calls.

Preparation v3 changes only one selected Python alias to this test and SQL index 142 to the independently reviewed schema correction. The prior 142-SQL prefix and final fixture are unchanged. Counts and exact identities remain 37 whole modules, four empty initializers, 144 SQL inputs and 17 unique selected methods, including all nine original composition regressions. Module digest is `061d1ac667f2b18ea4890bf20eef175458f9d2e3f99db207cf911fde8d84c47c`; SQL digest is `3840e31782a77a7d1460a682729b5168d49f655b50d1d1d57e94a0c7a133761b`. All 233 structured reference occurrences / 215 unique paths in the new preparation and bindings rehashed without mismatch.

Earlier source/test limitations remain. In particular, later association/current-use/retention/int64/ACK paths blocked in the failed run are not deemed fixed or passing by this static correction. Source02 and testv3 must run together under an independently reviewed exact instrument rebind. Fictional recording tests do not establish production qualification, full pipeline or worker integration, priced-spend completeness, late safety, deployment or platform completion.
