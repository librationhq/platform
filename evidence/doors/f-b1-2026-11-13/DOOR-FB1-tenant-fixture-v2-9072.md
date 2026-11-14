*Saved verbatim from the report of door 9072 on F-B1; nothing below this line is added or removed.*

# Unit9007 tenant fixture V2 — independent review9072

Signed 2026-11-12, reviewer9072, requested Sol/high; served identity/effort unexposed. **Source-clear for this narrow fixture-order correction; no supported material defect or test-oracle reduction found. Runtime success/SAFE remains unestablished.**

Actual owned `platform-f-9007-bootstrap-ri/packages/spine/tests/test_tenant_coherence.py` matched frozen SHA `fd3b24f3957cb50e8411f828eb32247834e146569547c245bf0da8baaa83816c` before/after review. Read whole maker REPORT.md (`0781fd4835a2e757d172ba22966a586cf48c60a1d3fcf0e711133658e810bf3c`), whole narrow V1-V2.diff (`8ecfd0d8c0de3fff9eb7b404125eaf954b19d22c49af7938d39f0f52b0e5c263`), actual method/context and independently compared live source with saved V1 (`2f8ac980a7c59910427a640518704898fc3b408f093f6ee905a7de8905c9638e`). Exact delta is +8/-4, all within this method.

The recorded raw log matches `a939c1eafa6ef8b7b9339d61af5a6676b9493d95a142098bee8d3a3e5e68d445`. Its relevant excerpt shows actual CREATE FK calling the installed hardener's ALTER on cards, which raises ObjectInUse because cards has pending trigger events; the second schema and final census errors are subsequent aborted-transaction errors. This supports the fixture-order diagnosis; it does not explain the separate restore/bulk stack failures or prove this cure passes.

V2 creates **both** schema tables/FKs and runs both original exact `['A','A']` assertions before any tenant/card DML. Only then does it insert the same tenant/cards and run both original replica-mode probes. Moving only the first FK would have left the second DDL after card writes; the two-loop arrangement addresses that seam without flushing events, disabling callbacks, changing SQL or broadening privilege.

The rollback-only outer transaction, both real lawful insert rowcounts, exact ForeignKeyViolation/23503/`bootstrap_new_fk_binding` negative checks, nested rollback isolation, per-table one-row counts, origin restoration and complete derived non-system tenant pending0 census are unchanged. Complete rows still isolate the named composite FK. No assertion, bound, prior test or cleanup was removed. This replaces only the tenant-module pin in earlier source applicability; the rest of SOURCE-v1 and BOUNDARY-v2 retain their stated scopes and limits.

No tests/imports/compilation/builds, DB/resources, product edits or authority/release action by this reviewer. This report uses existing offline evidence only. Root's actual rerun remains necessary, and the separate provisional0135 stack cure requires its own frozen-source review; neither is accepted here.
