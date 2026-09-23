# Own-record presentation successor

T0/off-cliff, fictional exchange-only maker work. Current source is `web/src/MemberRecordBody.tsx`, frozen by `candidate01/inputs/src/MemberRecordBody.tsx`. `implementation.diff` contains the complete change from the original body. The original candidate, tests, evidence and review remain untouched. The maker of this successor previously reviewed the original body; that approval covers only the original and supplies no independent approval of this successor. Root review and further independent review remain pending.

The body now displays dates as readable English UTC dates and clock times. Report headings use their received date; notice headings use the recorded lifecycle already supplied by the adapter. These headings are for scanning, not unique identifiers or newly inferred summaries. Full UUIDs remain available in each item's native `details` / `summary` disclosure. Records with matching dates or lifecycle labels can still share headings; their exact references distinguish them.

`About this page` holds the pagination explanation, entry cutoff, read-start time and their exact original strings. Each report or notice disclosure also preserves its exact relevant timestamps. Every existing `time` element retains the original complete `dateTime` value, including microseconds and the original UTC suffix. Visible clock times use whole seconds; exact precision remains available without rewriting the underlying value. Formatting explicitly uses English and UTC, matching the current English interface. It is not translation or internationalization qualification.

The original reader ownership, query/scope fences, focus recovery, fixed error messages, protected-content availability statements and pagination controls are unchanged. Notice guidance remains exact plain text outside the optional details, alongside its existing lifecycle and delivery statements. No guidance is hidden inside a metadata disclosure. There are no new dependencies, CSS, design system, authentication, data access, retention, storage or service claims.

## Verification

`candidate01` passes **22/22**, zero skipped, with TypeScript exit 0: all 18 original tests unchanged plus four new presentation tests. The new tests check readable headings while retaining full identifiers and exact time attributes, opening the native disclosures in jsdom, preserving guidance bytes/lifecycle/delivery meaning, and keeping a UTC day boundary correct with a non-English browser-language setting. The entire runtime used `TZ=America/Los_Angeles`, so the UTC expectation is not merely inherited from a UTC process default. This is a finite jsdom check of the current English interface, not a native browser, screen-reader, translated-interface or visual acceptance result.

The test history is preserved:

- `baseline01` has a maker instrument error: its new test fixture omitted one UUID group from the fictional member ID. The adapter therefore correctly rejected the request. Its four failing new tests do not establish presentation defects or a valid red baseline. Existing 18 tests passed and TypeScript exited 0.
- The correction changes only that fictional fixture's missing UUID group. `baseline02` runs the unchanged original body with the corrected four tests: the original 18 pass, while four new tests fail on absent readable headings/disclosures. This is the actual discriminating baseline.
- `candidate01` runs the same corrected test bytes against this successor; all 22 pass. No original assertion or setup was changed.

`run.py` refuses to overwrite any captured run. It checks both original working and frozen inputs plus four named cached tool-file hashes, makes finite review-local copies, and runs cached TypeScript and Vitest with explicit `--configLoader runner`, one worker and a 60-second limit per owned child. Every child completed and was reaped. The original inputs and captured runtime inputs remained unchanged through each run. No API, database, browser service, provider, installation or download was used.

## Copy and boundaries

All added copy is prospective and requires its applicable classification/enactment. The candidates are the readable report and notice headings; `About this page`, `Report details`, `Notice details`; reference/exact-time labels; the entry-cutoff explanation; and `Refresh newest starts again from the newest available page.` The entry-cutoff explanation preserves the existing distinction between creation/receipt bounds and live later state; it does not assert complete history or a simultaneous snapshot. The original disposition, protected-content, guidance, delivery, error and time claims retain their existing reserved status. Passing tests ratifies none of them.

The missing authenticated host, real route/safety-shell composition, native keyboard/assistive-technology and visual behavior, full own-record/redaction/retention rights, departed-member access and notice-producer qualification remain outside this packet. There is no product/canon/Git/index/ref/remote change and no parked-package action. R1/R2/D10 enactment and founder reservations remain unchanged.

Stop: this maker unit ends with the captured candidate for root and independent review. No further action is armed here.
