# Reader fixture capability clarification

This supplements the frozen README/PREPARATION without rewriting either.

The fictional reader is an ordinary, tenant-isolated role with explicit SELECT
on ai_runs.output, event_staging.payload and staging_quarantine.staging_row,
because PostgreSQL column privileges apply to the underlying columns used by
the actual CASE/receipt queries. Those are real read capabilities. The role can
issue other SQL that retrieves their full values; neither its name nor this
test makes it a database-enforced metadata-only role.

The candidate query's minimized JSONB transfers are the behavior under test.
The connection-local real JsonbLoader observation, including its positive
control, checks the exercised queries. The independent SELECT(content_text)
denial establishes an actual database boundary only for report prose. Neither
control qualifies arbitrary SQL by this role or a universally restricted
production reader. This fixture grants no end-user access or production seat.
