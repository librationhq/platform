# Acceptance schema correction review

2026-09-20. T0/off-cliff static successor review. I authored neither this correction nor the acceptance product source. Earlier unchanged retained-pass helper authorship is disclosed in the original `SOURCE-REVIEW.md`; this report does not independently reapprove those helpers. No target import, SQL, Docker, network or runtime execution was performed.

**Disposition: no material defect found in the exact identifier correction; suitable for the separately reviewed bounded rerun.** Candidate01 remains failed. This source-only conclusion is not evidence that the corrected PostgreSQL function or acceptance suite passes.

| Input | SHA-256 |
| --- | --- |
| `candidate02/schema.sql` | `2e79ea40d8c10c0e9e7693323a576c7d743b9d92330c57fc5d6fb752674b41bc` |
| `schema-v2.patch` | `f04b5e2e7fffe2f78467f9ee4cde75555583ff367c8df23c5f60a19cd37f049a` |
| `BINDINGS-v2.json` | `b64b08dd397f006e62020850d2a931395314fdf4e167b7035f5caf793e87ee4b` |
| `SCHEMA-CORRECTION.md` | `c97861592cc9ea6af6c622dcef158ee34eb1dbac59ebf73899ea87e5d3af2d14` |
| Failed-run audit | `fc066d462bb9f7f60e8d6307010d55a6279cc87d52dfcb624f9a65f4207bd88f` |

The saved run directly exposed `42702 AmbiguousColumn` in `check_fictional_result_sources` at the source-card union's `FROM spine.reports ... ANY(reports)`. The declared local array and implicit relation whole-row reference collide. That concrete defect was missed in the original static source review. The failed audit distinguishes this directly observed cause from protected wrapper errors whose individual underlying causes were not recorded.

I read the complete affected function and exact patch. The only changes are 27 occurrences of four local array identifiers: eight `source_report_ids`, nine `source_card_ids`, four `source_receipt_ids` and six `source_dek_ids`. Reversing precisely these unique identifiers reconstructs the entire predecessor schema byte for byte. Every byte before and after the affected function is unchanged, and the patch equals the actual whole-file diff. JSON keys, schema/table/column names, values, cardinality limits, union/relationship checks, revision rules, metadata projections and error messages remain intact. Remaining locals do not collide with relation or selected column names in the actual affected statements.

The disambiguated array references therefore preserve the intended source checks without introducing a different lookup, role or authority path. Source admission and registry/card/pass lock ordering, fixed definer privileges, atomic run/event/association guards, single birth transaction witness, reciprocal reverse IDs, tagged-event immutability, later cleanup and exact retained-ID checks are untouched. The correction changes no raw-content retention or current-use policy, no Python source and no SQL outside this function.

All 44 structured binding occurrences / 41 unique paths rehashed successfully, including unchanged Python candidates. `BINDINGS-v2.json` changes only its selected schema, status and explicit correction evidence. The independently corrected frozen-output test and a precise preparation/launcher rebind remain separate prerequisites. Preserve the original source review and failed run; a fresh actual run must establish the later previously blocked paths.
