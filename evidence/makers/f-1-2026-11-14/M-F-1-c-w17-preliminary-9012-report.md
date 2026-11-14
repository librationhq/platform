*Saved verbatim from the report of maker 9012 on F-1; nothing below this line is added or removed.*

# C-W17 preliminary reading

The controlled Python 3.12 full-module run marked C-W17 `FAIL` while it was still running. Its redacted runner had not yet emitted the terminal failure frame or operands at this reading. The original full-module Python 3.12 and 3.14 runs both marked C-W17 `ok`. This is a source-based discrimination plan, not a cause finding.

## Witness and possible failure lines

`test_governed_handoff_races.py:837-870` creates one queued episode, holds `spine.emergency_handoff_heads` in `ROW EXCLUSIVE` mode on a separate transaction, runs a `spine_app` worker beat, releases the holder, checks the held beat and state, then runs a free beat. The holder conflicts with the performer's `_pre` `SHARE` lock (`triage/handoff.py:1019-1024`). `_start` sets a 250 ms lock timeout (`:210-218`), and `_isolated` counts SQLSTATE 55P03/57014/40P01/40001 per refused row move (`:1478-1501`). The test's checks are:

- Line 865: held beat `contention == 1`. A value above one could be multiple separately nominated moves timing out, not necessarily a retry of one move. A value zero or no organ would require a different explanation.
- Line 866: no handoff organ error. A present error is outside the expected per-row contention path.
- Line 867: zero fake calls and no attempt. A difference would mean a call or write survived the held beat, or a readback discrepancy.
- Line 868: episode remains `queued`. A different phase would need its actual transition and reason identified.
- Line 870: after release, exactly one fake receipt. If this is the failing line, the held-beat checks passed, and the free beat's sanitized organ counts/errors plus the post-beat attempt/phase are needed. The first-deadline clock alone is not an entry refusal in `eh_validate_entry` (`0127_governed_emergency_handoff.sql:1362-1387`).

## Time-sensitive nomination boundary

Discovery sets callback origin and `first_due_at = origin_at + 60 seconds`, with `next_due_at = origin_at` (`0127_governed_emergency_handoff.sql:769-802`). If the first deadline is already past or passes while the holder still owns the table lock, pass 2b `_OWED` can nominate a deadline-missed record, pass 4 `_DUE` still nominates the queued episode, and pass 5 `_UNPAGED` can nominate an owed page/unconfigured mark (`triage/handoff.py:950-954`, `:991-1008`, `:1615-1635`). Each move independently calls `_pre` and can add one contention. This source supports a **possible** count above one if the clock crosses the deadline; it does not establish that the controlled run crossed it. Whether the deadline passes before pass 2b, between passes, or after pass 5 changes which extra moves can be nominated. The fixture copies no on-call contact into its isolated campus (`test_governed_handoff.py:797-829`), so pass 5's `page_status='not_due'` branch is relevant if owed. The controlled full-module observer adds pass-through Python wrappers around `_nominate` and `_isolated` even outside its C-W21a capture; they add no SQL in C-W17 but could change timing near this boundary. This is an observation limit, not evidence that the wrappers caused the failure.

## Minimum next evidence

Read the eventual terminal frame first. Because the runner strips assertion messages, a future controlled run would need one narrow capture at C-W17 failure, before test cleanup: inspect the exception traceback's C-W17 frame locals for `held` and, if reached, `free`; save only fixed handoff counters (`contention`, `deadline_missed`, `claimed`, `entered`, `accepted`, `pages`, `held`), organ error/failure **types**, and the assertion line. A fresh read-only observer connection can record database clock against `first_due_at`, `first_deadline_missed_at`, page status, episode phase, direct attempt/outbox counts, and fake receipt/call counts for this card. Omit report text, receipt content, request snapshots, capabilities, raw exception messages and child output. A hook around the test method that re-raises the original assertion can capture this before cleanup without changing SQL, assertions, clocks or waits. That is a targeted addition to the existing full-module observer if warranted by the frame; do not launch another test based only on the current `FAIL` marker.

No test, Docker action, product edit, or observer edit was performed for this reading.

## Terminal correction

The controlled Python 3.12 full module finished with one failure in 57 tests (1469.079 seconds). Its redacted traceback locates C-W17 at **line 851**, inside `gh.cutc_ratify`, where `test_governed_handoff.py:3262` asserted that the artifact POST returned HTTP 201. The run did not reach card creation, `_discovered`, the held table lock, either worker beat, or any contention assertion. The response status and body were deliberately stripped by `SafeResult`, so the exact refusal remains unknown. The time-sensitive contention branches above are source possibilities for a run that reaches them; they are not an explanation of this observed failure.

The route is `api/console_api.py:3750-3762`. It authenticates the operator, parses the request, calls `triage/handoff.py::ratify_artifact` through `_handoff_conn`, and maps `HandoffRefused` to its status/code. `_handoff_conn` maps selected `eh_` check violations to HTTP 409 codes, contention/cancellation and operational errors to HTTP 503 `temporarily_unavailable`, and leaves other database errors for the outer app to handle (`console_api.py:3710-3748`). A failure could also occur before the performer is called. These are routes through the code, not observed statuses in this run.

The minimum next observation is one unchanged C-W17 invocation on an isolated worker, with a wrapper around only the artifact POST and ratify performer. Record HTTP status, a fixed-allowlist `detail.code` when present, whether the performer was called, and any performer exception type plus sanitized five-character SQLSTATE before the API catches it. Return the original response and re-raise the original exception; preserve the helper's actual 201 assertion. Do not persist response bodies, artifact payloads, credentials, session cookies or exception messages. This is more informative than repeating the whole module without the missing status evidence.
