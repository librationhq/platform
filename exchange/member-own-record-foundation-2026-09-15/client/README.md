# Member retained-record read adapter

T0/off-cliff fictional exchange preparation. Current source is `web/src/memberRecord.ts`; current evidence is `candidate03/results.json`. TypeScript passes and **22 distinct Vitest tests pass**, with zero skipped tests and unchanged finite input hashes. Tests use Node and fictional stub fetch only. No API, database, browser, provider, UI, product, or Git action was taken for this unit.

## Interface and existing scope

```ts
const reader = createMemberRecordReader(transport?)
const page = await reader.readPage(expectedScope, { kind?, cursor?, signal? })
reader.cancel()
reader.dispose()
```

`expectedScope` contains `tenant_id`, `member_id`, and `session_id`; its type is derived from the existing exported `MemberContext.member` type. Obtain those fields from the **ready** existing `memberReporting` context. Client07 and focus-cure candidate03 `memberReporting.ts` and `reportSession.ts` are byte-identical; `sources.json` binds both. The copied `reportSession.ts`/`reportSubmission.ts` are unchanged type dependencies, not a new authority implementation or additional test suites. The adapter's type-only import adds no session runtime.

Only a pending request's generation and cancellation function are retained. A new read supersedes the old one, including a read within the same scope. `cancel()` invalidates a pending result; `dispose()` also prevents reuse. The caller must cancel on existing context pause, sign-in/out, scope change, or disposal, clear old displayed records, and restart pagination after a scope change. This caller integration is **not implemented here**. Already returned data cannot be retrospectively withdrawn by cancelling a reader.

The adapter sends only `kind` (default `reports`) and an optional bounded opaque cursor to same-origin `GET /api/member/record`. It uses cookies, `cache: no-store`, redirect refusal, and an owned abort signal. The expected scope stays local and is compared with the complete response scope; it is not sent as identity authority. The cursor is not a credential. No login, directory, storage, record cache, request retry, or read-acknowledgment mechanism is added.

## Accepted projection and failures

Only exact `member-record/v1`, `retained_authorized_records`, the requested kind, and the expected scope are accepted. Objects have closed key sets and immutable returned projections. Pages contain at most 20 distinct object IDs, notices at most six delivery entries, and available guidance at most 20,000 Unicode code points. Approved words are not truncated or rewritten. A three-million-character JSON parsing bound accommodates the full page even with six-character control-character escapes; this is **not** a streaming download/memory bound.

Report dispositions preserve `recorded`/`not_recorded`/`unavailable`. The supported recorded code is `not_campus` with a timestamp and withheld reason; unsupported or contradictory representations are rejected. Notice lifecycle/channel/delivery values follow the current backend sets, including the restriction on `confirmed_read` for SMS/email. `withheld` and `unavailable` require null text; unavailable lifecycle cannot release guidance. No receipt, responsibility, safety, comprehension, or completeness claim is invented.

UTC timestamp validation preserves microseconds, rejects impossible dates, and keeps `pagination_cutoff` separate from `read_started_at`. The former bounds entry creation/acceptance; later disposition, lifecycle, and delivery states remain live. No client-clock freshness threshold or historical-snapshot claim is introduced.

`MemberRecordReadError.code` is one of `session_required`, `cursor_rejected`, `invalid_request`, `invalid_response`, `unavailable`, `aborted`, `superseded`, or `closed`. Error text is fixed and contains no server body or thrown transport detail. Failure-status bodies are not read. The reader does not independently mutate session authority on 401. The ten-second request deadline follows the existing context-read lifetime; timeout, abort, cancel, and supersession also settle when transport ignores the signal. Checks occur after transport, after body reading, after projection, and at the final asynchronous return. Cancellation cannot undo server-side reads or access logging.

## Evidence and limits

`tests-before-candidate.json` freezes the first 20 tests before candidate source existed; it makes no committed or runtime red-first claim. `candidate01` preserves their passing run. Subsequent source examination produced two additional discriminating tests:

- `return-boundary-baseline`: one selected test actually failed because a decoded page crossed the final async return after cancellation. The cure rechecks current generation/cancellation after `Promise.race` resolves. Candidate02 passed all 21 tests.
- `page-bound-baseline`: one selected test actually failed because the original parsing bound rejected a legal 20-item page expanded by JSON escaping. The bound now accounts for the entire contracted page. Candidate03 passes all 22 tests. Unselected tests in each targeted baseline are not counted as executed evidence.

The current suite covers request minimization, empty and typed pages, all three wrong-scope dimensions, closed projections and contradictory fields, timestamp validity and live-state semantics, Unicode and full-page bounds, delivery honesty, sanitized failures, ignored aborts, supersession, disposal, deadlines, the final return boundary, and immutable isolated results without storage or logs. Exact commands use the fixed cached Node 22.23.2, cached TypeScript, and Vitest 4.1.10 with explicit `--configLoader runner`, one worker, and this single test file. Each child had a 60-second execution bound and owned-process-group termination/reaping on timeout. No install or actual network was used.

`implementation.diff` and `sources.json` bind the final source, test, existing public client sources, backend contract, cured endpoint, and composed app. Backend provenance, synthetic-notice producer limits, comparison retirement, durable audit/sealing limits, full own-record redaction, appeals, and departed-member access remain exactly those of the backend packet. The adapter does not qualify them further.

Stop: ready for root source review before actual HTTP integration. No further action is armed in this delegated client unit.
