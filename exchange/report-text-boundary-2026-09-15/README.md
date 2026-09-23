# Report text validation at the API/storage boundary

T0/off-cliff, exchange-only prospective work. Root owns the diagnostic and cure;
the two independent reviews are separate. No product, Git or parked-package
action occurs. The selected backend is frozen iteration06, with only the API
candidate overlaid for the second run. Neither stopped backend task is selected.

The original five-request actual HTTP/PostgreSQL diagnostic returned four 500s
and one successful normal-text control. Narrative NUL (ordinary and affirmative)
and contact NUL failed during the first JSONB storage insert. A lone surrogate
was rejected by Pydantic, then failed while FastAPI serialized the validation
error's echoed input. This is not a claim that the surrogate reached storage.
None of those four requests created a receipt in this fixture. The original
runner, inputs, result and exception capture are preserved under `run01/` and
`run01-terminal.log`.

The one-file candidate rejects actual NUL in report text/contact at model
validation, without rewriting accepted text. Its RequestValidationError handler
returns a fixed response for POST /api/reports and delegates unrelated routes to
the existing handler. It catches no storage or transport exception. This is a
prospective HTTP-boundary correction, not shared adapter qualification or a new
receipt generation.

The eight-request candidate run preserves all five original cases and adds
empty affirmative, contact surrogate and visible Unicode controls. All eight
statuses match: five fixed 422 responses with no receipt, and three successful
receipts whose stored text equals the input. The empty affirmative request
retains its independent ground/engagement. Results show three reports/receipts,
one ground/engagement and no overflow/outbox. Root reverified all 310 original
and 311 candidate input bindings. Both owned DB/HTTP fixtures stopped; the
candidate run took 17.886 seconds and its terminal capture contains no traceback.

These are root-authored HTTP cases, not eight independently authored tests or
the full oracle. The historical130 schema fixture is not current gapless
migrations. No source has landed, no committed red/green history is established
by these snapshots, and no human response or comprehensive platform acceptance
is claimed. Independent candidate reviews remain pending at this checkpoint.

The source investigator initially suggested an affirmative-input contract fork,
then explicitly withdrew that recommendation against the existing API's valid
input bounds. Its original concern and superseding analysis remain in
`source-review/SOURCE-REVIEW.md`. No new founder decision is established. Rejected
requests are not represented as accepted affirmative acts; malformed-body
recovery, non-HTTP adapter behavior and broader Unicode qualification remain
separate scope. Manual guidance and the existing exact-empty affirmative path
are preserved.

Independent closure: both nonauthor reviewers approve the exact direct-report
API cure. Root read both reports in full, checked the first report's five
published artifact bindings, and bound the received reports with the actual
captures in `EVIDENCE.json`. Both reviews are source/evidence reviews with zero
independent runtime executions. No current judging refusal remains on this
one-file cure; the separate backend refusal remains open. The second reviewer
identified a conditional limit: deployment under a mounted URL/root-path prefix
needs its own route-relative error-handler qualification. No such supported
deployment is established here, and direct-route approval does not imply it.

This bounded preparation and both reviews are complete, with no fixture or
review job left running. Integration into current migrations, ordinary maintained
tests, the full oracle and any applicable enactment/landing remain separate.
