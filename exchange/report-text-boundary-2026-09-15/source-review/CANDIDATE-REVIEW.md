# Report-text validation candidate — independent review

2026-09-15. **APPROVE for the bounded `POST /api/reports` compatibility cure.**
No actionable finding in the exact patch reviewed. This is a source/evidence
verdict, not a landing or whole-backend verdict. T0, off-cliff, report-only;
this reviewer authored no cure and executed no application or runtime harness.

The prior `SOURCE-REVIEW.md`, including its initial concern and the append-only
resolution that no founder fork is established, remains intact. Ordinary
representation validation requires no new founder action here.

## Exact artifact and checks

All paths below are under `exchange/report-text-boundary-2026-09-15/` unless
otherwise stated.

| Artifact | SHA-256 measured in this review |
|---|---|
| `candidate/validation.patch` | `4465eff6f1291dd24a1731ecb9374b8dfdc48a767d9d4f80c8fa2c189a44ca90` |
| `candidate/manifest.json` | `bf84add5cc6e9a93cf68a3a8fd3c1081bb47f230228deea8dae820aae5633ea2` |
| `candidate/files/packages/spine/api/app.py` | `9f57029a040cdbacdac150387879c8d57b713e9d9e6e08dcd80a97bc3428764d` |
| `run-candidate.py` | `b962003ec66007a77fb07642f356a96ce093e8782c3f3be3d286827cdf4d99c2` |
| `candidate-run01/results.json` | `1e38af71d297ebc9eba3684b3b29be2a3593a17c27162dd02c43576b77d9c5dc` |

Read the patch, manifest, complete candidate runner, candidate source around the
changed definitions and report route, recorded result, and terminal summary.
Read-only hashing, a full textual diff comparison, and AST parsing produced:

```text
{"candidate_matches": true, "manifest_parent_matches": true,
 "original_matches": true, "patch_matches_full_diff": true}
Candidate source AST parsed without importing or executing the application.
```

The parent manifest is still the frozen iteration-06 digest
`f0ea3464fa33b7935ab899a033a393de94ecb9de34f4d1e2931f05da493b3eec`;
the original application digest is
`3a548195bfcb493574083a2f8dc9c7e4d0e9245f4005d5567723a22f3e86493d`.
The candidate run's `inputs.json` binds that parent manifest, the candidate
application, and the runner to the same currently measured hashes. This reviewer
did not independently verify every imported dependency or rerun the fixture.

## Source judgment

**Accepted text is unchanged.** Candidate `app.py:173–178` checks for actual
U+0000 in `content_text` and `reporter_ref` and otherwise returns `value` itself.
It adds no trimming, Unicode normalization, replacement, escaping, truncation,
ASCII-only rule, or length change. `reporter_ref=None` passes the explicit
`value is not None` branch safely. Existing later contact normalization remains
unchanged; this cure does not promise to preserve contact whitespace that the
existing intake already normalizes.

**The existing affirmative-only input remains valid.** Empty `content_text`
contains no NUL, and the unchanged model validator at lines 180–186 still
accepts exactly empty text when the strict affirmative boolean is true. The
route at lines 509–514 still forwards the original text and boolean. This is
representation validation before acceptance; no new policy cancels a previously
accepted affirmative fact. The patch does not invent a durable receipt for a
rejected body.

**The failure response is narrowly scoped and does not echo input.** Lines
48–54 register only a `RequestValidationError` handler. Only method `POST` with
URL path exactly `/api/reports` receives the fixed 422 JSON object
`{"detail": "Invalid report input."}`. That branch reads no exception body,
calls no `exc.errors()` serialization, logs no input, and includes no rejected
text, contact, input-derived error sentence, or exception string in its response.
Other methods and paths delegate to FastAPI's existing handler. Query parameters
do not change the URL path comparison.

**Database and transport failures are not relabeled as validation.** The patch
adds no catch around `_conn`, receipt acceptance, SQL, or admission, and no
generic `Exception` handler. The original 409 translation for receipt
mismatch/unavailability is unchanged. Non-`RequestValidationError` failures are
not caught by this handler. This does not claim that arbitrary malformed
transport bytes become 422; the exercised surrogate was a decoded JSON string
rejected by Pydantic, and transport parsing has its own existing outcomes.

**Additional source-only edges beyond the root's original reproductions:**

- Visible text containing the literal six-character sequence `\u0000` remains
  unchanged: the condition tests actual NUL, not the printable backslash escape.
  Valid narrative containing a newline, tab, or ZWJ likewise gains no new
  rejection from this predicate when the existing presence rule accepts it.
- Whitespace-only content with affirmative true still fails the unchanged
  model validator; the patch does not broaden the exact-empty exception.
- A validation error caused by an extra field with a surrogate value also takes
  the fixed response on the report route, without attempting to echo that value.
  This follows the handler's exception-type/path scope and was not runtime-tested
  by this reviewer.

## Root-owned runtime evidence assessed

`run-candidate.py` sends authored fictional values through its bounded loopback
HTTP fixture and real PostgreSQL fixture. It compares each HTTP status with its
expected value, verifies the fixed JSON response for 422, queries receipts by
the generated request ID, and checks exact stored narrative for successful
requests. Its source does not substitute a mocked `ReportIn` or receipt SQL.
The result and terminal summary agree on success and completed cleanup.

| Recorded cases | Recorded result |
|---|---|
| Embedded NUL; affirmative NUL; lone surrogate; contact NUL; contact surrogate | Five requests: 422, fixed safe JSON, no receipt for each request ID |
| Ordinary valid text; empty affirmative with `None` contact; visible Unicode with `None` contact | Three requests: 200, one receipt each, exact stored text |

The recorded tenant totals are three reports, three receipts, one ground
revision, one emergency engagement, zero overflow rows, and zero outbox rows.
These are fixture totals, not proof of an external contact act. The evidence
also records no changed captured inputs or unbound imports, a stopped HTTP
listener, and removal of the owned fixture worker. The runner checks narrative
equality; this review's claim that the new field validator preserves valid
contact values is source-based, not a claim that contact equality was separately
asserted in that runtime.

The eight requests comprise five rejection cases plus three success controls;
they do not constitute all-channel qualification, a production-storage audit,
or proof that every arbitrary malformed HTTP body has been tested. No such
broader result is needed to approve this exact bounded correction.

**Explicit stop:** independent candidate source/evidence review is complete.
No cure, source mutation, runtime execution, parked-package work, or stopped-task
action was performed by this reviewer. The parent's integration and any later
qualification remain its work.
