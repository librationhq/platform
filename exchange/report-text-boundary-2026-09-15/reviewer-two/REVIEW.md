# Independent review two — report text boundary

15 September 2026. T0, off-cliff, report-only. Reviewer: delegated nonauthor
`report_text_cure_review_two`. Only this reviewer directory was authored.

**Verdict: PASS within the direct `POST /api/reports` candidate boundary.**
No blocking finding in the proposed change was established. This is a source
and existing-capture review, with **zero independently executed API, database,
or diagnostic runtime cases**. It does not ratify, land, activate, or qualify
the wider R3 implementation.

The reviewed candidate source is
`candidate/files/packages/spine/api/app.py`, SHA-256
`9f57029a040cdbacdac150387879c8d57b713e9d9e6e08dcd80a97bc3428764d`.
The original backend06 source is SHA-256
`3a548195bfcb493574083a2f8dc9c7e4d0e9245f4005d5567723a22f3e86493d`,
and its parent manifest is SHA-256
`f0ea3464fa33b7935ab899a033a393de94ecb9de34f4d1e2931f05da493b3eec`.
All three digests were independently recomputed and matched
`candidate/manifest.json`. Reconstructing the unified diff from those two
sources reproduced `candidate/validation.patch` exactly. The current bytes of
`run.py` and `run-candidate.py` each matched their own captured input digest.
I did not rehash the complete dependency inventories.

## What the source establishes

- **Refusal occurs before this endpoint opens storage.** `ReportIn` adds an
  after-field validator for `content_text` and `reporter_ref` (candidate
  lines 173–178). A NUL raises `ValueError`; accepted values are returned
  unchanged. `create_report` opens `_conn` only after FastAPI has supplied
  a valid `ReportIn` (lines 503–514). These are the only new accepted-value
  checks, and the only source changes are the imports, error handler, and
  validator shown in the patch.
- **Existing input constraints remain.** `extra="forbid"`, the 20,000-character
  content bound, 320-character optional reference bound, UUID request field,
  strict affirmative boolean, and the visible-text-or-exact-empty-affirmative
  predicate retain their original definitions. The validator neither trims
  nor normalizes text. The exact empty affirmative exception remains possible;
  an affirmative flag does not override a NUL refusal.
- **Unrepresentable validation input is not rendered into the report error.**
  The handler (lines 48–54) returns the fixed JSON object
  `{"detail":"Invalid report input."}` for this method and path. It does not
  inspect, stringify, log, or encode `exc.errors()` or the request body.
  Pydantic's pre-existing surrogate rejection therefore no longer needs its
  invalid input echoed into a UTF-8 response for this path.
- **Request identity and server-owned provenance are unchanged.** The original
  and candidate route pass `body.request_id`, affirmative intent, text and
  reference into `submit_received_report` identically; server-owned channel,
  tier, and provenance are also unchanged. The patch does not create a receipt
  identity or rewrite one on refusal. Retry/dedup semantics themselves were
  not independently tested here.
- **Unhandled operational failures retain their meaning.** The added handler
  catches `RequestValidationError`, not `Exception`, database errors, or
  response-validation errors. The route's existing two receipt exceptions
  still map to HTTP 409; unrelated failures are not relabeled as bad input.
  No evidence here proves recovery from a database outage or downstream fault.
- **Scope is deliberately limited.** Other methods and paths call FastAPI's
  default request-validation handler. This does not establish the same refusal
  or no-echo behavior for SMS, email, operator routes, or direct Python callers.

These statements are compatible with the ENTRY candidate's clause 2 (preserved
affirmative intent and server-owned provenance), clause 4 (unsupported input
must not manufacture a completed assessment), and its acceptance limits.
That contract is explicitly a candidate. This review supplies no new authority
for a handoff, disclosure, or interpretation of an unsupported report.

## Existing runtime evidence reviewed

`run01/results.json` records five direct fictional HTTP requests: three NUL
variants and one lone-surrogate case returned HTTP 500, while the valid control
returned HTTP 200. All four refused-case request identities had zero receipt
rows. Its terminal capture identifies PostgreSQL's unsupported NUL conversion
for the three NUL cases and a `RequestValidationError` followed by a
`UnicodeEncodeError` during default error rendering for the surrogate case.
This is an observed failed validation boundary; the record remains unchanged.

`candidate-run01/results.json` records eight direct fictional HTTP requests:
five refusals and three accepted controls. The five refusals are report NUL,
affirmative report NUL, report lone surrogate, reference NUL, and reference lone
surrogate. All returned HTTP 422 with zero receipt rows, and the runner checked
the decoded response against the exact fixed object above. The three accepted
controls are ordinary text, exact empty text with affirmative true, and visible
Unicode containing a combining mark and emoji. Each returned HTTP 200, had one
receipt matching the submitted request identity and returned receipt identity,
and stored `content_text` equal to the submitted Python string.

The candidate's six checked tenant table counts are: reports 3, receipts 3,
ground revisions 1, emergency engagements 1, overflow 0, outbox 0. Those counts
are consistent with the eight request results. They do not establish absence of
every possible write in every table, and the ground/engagement total is not a
separate proof of the full emergency workflow. Exact accepted `reporter_ref`
storage was not measured by these cases; unchanged pass-through is supported
by the source diff.

Both records report empty input-change and unbound-import lists, a stopped HTTP
thread, and removal of their owned database worker. `run-candidate.py` selects
the pinned candidate API source in the helper's overlay map before importing
the API. Its socket is bound to loopback and the harness verifies a unique
run marker before submitting requests. The allowed-route wrapper exposes only
the direct report route and that marker; I did not run the helper or services.
The captures establish the finite historical130 fixture results, not a current
full-schema gate, browser/assistive-technology result, provider result, or
deployment result.

## Conditional route-prefix limitation

Candidate line 52 compares `request.url.path` to the literal `/api/reports`.
In the locally installed Starlette source named by the baseline traceback,
`datastructures.py:40` derives this URL path from `scope["path"]`, while
`_utils.py:96` and `routing.py:245` remove a matching `root_path` for route
matching. Thus a hypothetical mounted scope with path
`/fixture/api/reports` and root path `/fixture` can reach this endpoint while
failing the error handler's literal-path check. NUL input would then use the
default echoing validation response, and a lone surrogate could reproduce the
default renderer failure. This is a source-derived conditional consequence,
not an independently executed reproduction.

No named supported deployment requiring that prefix was provided or sought.
It is therefore an explicit limit of this direct-route PASS, not a blocker or
a request to broaden this cure. Before claiming mounted/root-path support,
scope by the matched endpoint or otherwise use the same route-relative path
semantics as the router, and exercise that exact configuration.

## Work manifest and stop

Authored only `reviewer-two/REVIEW.md`. No product, canon, Git/ref, remote,
vault, parked-package, other-reviewer, or original-capture changes were made.
No services were started and no full API/helper was imported. No separate
stopped task was inspected or restarted. Next action belongs to root: retain
this narrowly scoped verdict with the candidate and original failed capture.
This independent review is explicitly stopped after delivery.
