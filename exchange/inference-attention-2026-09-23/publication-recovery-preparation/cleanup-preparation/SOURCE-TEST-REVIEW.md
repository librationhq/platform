# Independent cleanup-only source and test review

**APPROVED for a separately reviewed, finite qualification preparation. No runtime or worker-integration approval.** No concrete blocking source or test defect found in the exact inputs below.

Reviewer: delegated `/root/spend_outcome_review`, 2026-09-23. I authored none of this cleanup candidate or its six tests. I previously authored the candidate02 fairness predecessor and the worker-options analysis; this review independently examines the other maker's cleanup addition and tests, and does not reapprove my unchanged fairness work. T0/off-cliff, read/hash/AST review only. No target imports, SQL, tests, launcher, Docker, provider/network, Git, canon or parked-package action. This report is my only written artifact.

## Exact inputs and mechanical findings

- `BINDINGS.json`: `ee6011e37193b01c9d73d932ae9e66677b5b3fd4c4c82502cfffbf0e83ba267d`.
- `publication_recovery.py`: `006fd58cc869e7e1aa587bad5c67bb9e56a5c90fea4268fce42ce676a518436e`.
- `test_cleanup_draft.py`: `7392f6a6d1cdcf1c181930fb6ec228e499f2c922387a6190549904497e08e6d3`.
- `source.patch`: `982641472ca43f2754b27a78aa8d9b6f69a615d7055e81d0336053b7e530f37d`.
- `tests.patch`: `c764defbce23ad55b414bfd714291c81649d4f0ac12449d8c35772dcef9254e4`.

I read the complete source, tests, both patches, README and STATIC, the existing owner/close/control paths, the actual `_DeadlineConnection` implementation, selected inherited setup, and installed psycopg Python close/closed implementations as files. I independently checked 262 bound reference occurrences across 258 distinct paths, including all proposed modules and all 163 predecessor SQL inputs: hashes and byte counts agree. The 85-alias map is precisely UNIT-v4 plus the candidate02 evidence replacement and recovery/cleanup-test additions; 11 package initializers are empty. All selected Python files parse. Source08 worker04 and pipeline07 remain selected as support; the refused publication worker integration is not substituted.

The predecessor recovery source is an exact byte prefix. Its class and six existing functions are AST-identical, including `_close_owned`, `_owned`, `_visit` and sweep. The sole source addition is `cleanup_fictional_publications`. Both patches independently reproduce their actual targets. Exactly six new methods match the proposed IDs. `METHODS=()` and the refusing `load_tests` remain disabled. No SQL, grants or product clocks change.

## Source judgment

The new entry validates the exact recovery type and a genuine BaseException-or-None primary before acquiring the existing mutex without waiting. The busy branch does not read or close the active owner's connection. Once acquired, cleanup calls the existing close helper exactly once: it neither opens a connection nor starts a transaction, scan, publication, provider call or queue operation. Scope binding and both scheduling cursors are preserved.

The unchanged helper retains the precise connection unless its actual `closed` property confirms closure. The selected `_DeadlineConnection` inherits actual psycopg `Connection.close`; no supplied connection/closed-result seam is introduced. Reading the installed implementation confirmed that the test's Python close entry and return are real reachable boundaries around native finish, and `closed` reads libpq status. This supports the fixture design, without constituting a native-runtime result.

Ordinary close failure produces safe unconfirmed status. A fault after actual closure clears custody but preserves that invocation's bounded error class; only a later fresh invocation can report confirmed cleanup. Earlier returned dictionaries are independent and are not rewritten. Confirmed here means no retained local connection, not no publication debt, successful commit, report visibility or delivery.

Control precedence remains the existing one. An already-active process control suppresses a secondary cleanup failure/control so the caller can bare-raise the original object. With no primary control, a new process control propagates, including when the supplied primary is an ordinary Exception. The API catches only ordinary close exceptions and releases the mutex in finally. It returns only fixed status fields, a retention Boolean and bounded class name; no exception text, credentials, report content or SQL is exposed.

## Six test judgments

| Witness | Concrete discriminator |
|---|---|
| Fresh and invalid state | Exact result dictionaries; no new-work entries; binding and cursor state remain empty. |
| Busy owner | A real sweep opens and owns a real connection, paused at actual upper-query function entry. Concurrent cleanup returns busy, preserves connection identity/open state, then the original owner resumes and closes it. |
| Failed close then retry | Initial real-sweep close fault creates actual retained custody. A second entry fault preserves the same open connection; the real retry closes it, preserves scope/cursors and leaves the earlier unconfirmed result unchanged. |
| Post-close error | Trace raises at actual Python close return and records `closed=True`; the result retains the error while custody is absent, and a fresh call confirms cleanup. |
| Existing caller control | An actual exception handler passes the original KeyboardInterrupt through a secondary SystemExit at close entry, then bare-raises the exact original object. |
| New cleanup control | With both None and an ordinary primary, the exact new SystemExit propagates; subsequent real cleanup proves custody and the mutex remained usable. |

The fault callbacks do not fabricate a result, connection, clock, SQL response or closed property. They observe identity/state, hold the actual owner at a declared boundary, or raise the named fault. No product/SQL call is hidden inside a trace/profile callback. The local no-new-work profile chains the exact outer guard first and checks owner/open/execute/discovery/publication entries; caught violations still fail its hit assertion. The held-owner test registers bounded release/join cleanup before starting its non-daemon thread. Retained connections receive actual close cleanups, and the ordinary retry is checked rather than assumed. Trace restoration is explicit; selected instrument final checks must still establish all observer and resource cleanup.

## Qualification boundary

A future instrument must select only these six IDs, allow exactly their inherited assembly setup, forbid provider dispatch and folding as well as worker/pipeline execution, and enforce exact outer profile chaining plus final trace/thread/resource integrity. The fixture needs PostgreSQL but no HTTP peer or provider request. Actual database timings and fault reachability remain unmeasured; an unexpectedly slow owner or setup must fail honestly rather than weakening the existing five-second sweep or the bounded test waits.

Mandatory native close is not wall-clock preemptible. This addition does not create a supervisor, schedule recovery, repair arrival-to-visible timing, cancel active threads, coordinate other runtime owners, or integrate worker shutdown. Fresh status is deliberately local custody status, not a durable error-history ledger. The original eight recovery cases, separate fairness qualification, unknown-COMMIT publication obligations and responsible-human consumption/delivery remain distinct. No complete-platform or production-readiness claim follows from this static approval.
