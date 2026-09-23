# Static routing fixture correction

2026-09-23, test author `/root/spend_outcome_review`. No SQL or target was executed.

The original prepared bootstrap copied the prior fictional route date `2199-01-01`. Migration0105 defines `one_route_per_step_and_rank_per_authority` as `UNIQUE NULLS NOT DISTINCT(step,rank,authority,ratified_at)`. Since the qualified149 SQL basis already installs that row, the added fixture INSERT would fail before its v1 history existed. A whole-source static re-read found this after the first preparation was held for review.

Preserve `legacy-bootstrap.sql`, `PREPARATION.json` and `BINDINGS.json`. Their initial selection is not ready for execution. `legacy-bootstrap-v2.sql` changes exactly one SQL literal to `2199-01-02`; the already explicit latest-routing-ID selector then selects this separate fictional row. The fictional manifest, its commitment, IDs, role/guard path, decimal values and historical preimages are unchanged. Existing routing history is not edited. Test code, product source,37 IDs,48 modules and152 SQL count are unchanged. `PREPARATION-v2.json` and `BINDINGS-v2.json` select the successor and retain the original references. No retry or pass is claimed.
