*Carried by the landing engine, the account's home directory written as `<HOME>` (ruling 287), 1 time; the original's sha256 is `693e7bf549ebd267`, as this directory's README records.*

*Saved verbatim from the report of maker 9084 on F-B1; nothing below this line is added or removed.*

# Unit9007 boundary cure proposal —9084, not applied

Candidate frozen2026-11-12T16:33:43Z. SOURCE-ONLY INVESTIGATION/PROPOSAL; all product sources remain pin-frozen. Requested Sol/high; actual served identity/effort unexposed. Maker, never checker. T2 fictional test-fixture cure, no production/authority act.

## Evidence and diagnosis

Read current test/helper and closed bridge preflight, original0031 role DDL and0116 role DDL. Original raw evidence retained untouched at `units/9007/execution/boundary-312/raw.log`, SHA256 `01d6ed3de4787d01cbb97c6dab001899949276cd0494e2288eff6fd684b3ac63`. Displayed failure excerpts with BOOTSTRAP_CHECKED JSON lines omitted on the second read; the original evidence was not filtered/replaced.

The two role errors occur BEFORE their intended assertions: line42 SET ROLE spine_app raises missing-role InvalidParameterValue; line52 ALTER FUNCTION OWNER TO spine_app raises UndefinedObject. The45-prefix fixture cannot contain0116, which creates spine_app. Original0031 does create `spine_routing_reader NOLOGIN NOSUPERUSER NOBYPASSRLS` and grants its membership to CURRENT_USER; that is verified source-owned fixture state. Root clarified that this verified prefix-owned role is permissible, superseding the initial suggestion to create another role. No new role/grant or foreign global role is needed.

The relay failure is the existing exact `errors == []` assertion receiving `['owned query pump did not reap']`. The current helper starts a second non-daemon thread whose client.recv/upstream.sendall can wait120s, then relies on cross-thread socket shutdown/close before a5s pump join. The failure proves non-reaping within5s, not which syscall held the pump. Root separately observed an extended wrapper lifetime, consistent with a lingering thread, but no stack was captured. I do NOT claim a proven OS/socket-root cause.

## Narrow proposed remedy

Candidate is a review copy ONLY: `test_bootstrap_ri.candidate.py.txt`. It is not a runnable alternate test entry and has not replaced the product module.

1. Both role legs use the0031-owned reader. A shared live assertion requires its exact name, false superuser/bypass/login/createdb/createrole/replication attributes and applying-session membership. The lesser-executor leg also asserts effective current_user after real SET ROLE. The existing intended preflight-error and unchanged-state assertions remain. The changed-owner leg still changes actual ownership before its snapshot, then requires the intended callback-posture refusal and no additional delta. No borrowed role, CREATE ROLE, new grant or privilege expansion.

2. Only the existing relay helper's transport changes. Remove the extra query-pump thread; the existing sole owner thread handles both directions with nonblocking sockets, select readiness and partial-write buffers. The parser retains real backend type/length/payload framing and the64MiB frame bound. Upon actual `CommandComplete(COMMIT)`, set the same event, withhold that entire frame and all following backend frames, drain only earlier queued frames (including checked-not-committed notices), then close the owned endpoints. Handshake/frontend data still goes to the assigned db_util endpoint; there is no synthetic COMMIT/error or SQL-result mock.

Cancellation observes the same stopped event within a50ms readiness poll; recv/send are nonblocking, so cancellation does not depend on waking a second thread's120s blocking call. The120s I/O-idle bound is retained as an explicit monotonic deadline refreshed only by actual transferred bytes;5s listener/connect and committed-event wait,12s owner-thread join, socket ownership/close and exception/error-list checks remain. There is no child pump to daemonize, leak or wait on. Removing its now-inapplicable5s join does not increase any bound. BlockingIOError handles only ordinary nonblocking readiness races, within the same idle deadline; there is no SQL retry/restart or blanket error suppression.

Existing unknown-outcome witness assertions are unchanged: actual OperationalError to client, real observed server COMMIT, empty relay errors, fresh exact committed-trigger/unchanged-ledger state, and fresh zero-target bridge retry. No assertion or lost-ack behavior was dropped.

## Pins and proposal scope

- Product `packages/spine/tests/test_bootstrap_ri.py` remains SHA256 `e2455486fdc53decfbf69143f2040a96a7183d8d5be75416cafee25e92a137f7`, rechecked after preparation.
- `test_bootstrap_ri.before.py.txt` is its exact unchanged copy.
- Candidate SHA256 `9cb189f271f80a99f1559f365b1a027ed2e21b0517bc1777bb9cf0069a45fac2`.
- `PROPOSED.diff` SHA256 `a6a6a19906fcf71b56b7ea33720c5b901f09e0e0dfbea9ebcefdbcba203a5a79`; +73/-41, confined to imports, this relay transport and the two role fixtures/live-posture helper.
- `CANDIDATE-PINS.sha256` pins original/candidate/diff.

All writes are ONLY under `<HOME>/Work/libration-codex/units/9007/boundary-cure-9084/`. No restore witness or product path edit. No test/application import, tests, syntax compilation/build, DB/socket/thread/process/daemon/resource operation, commit or push. Only source/evidence reads, candidate text edits, hashes/diffs and whitespace inspection occurred. No-index diff-check produced no diagnostics; exit1 denotes differing candidate text.

## Remaining uncertainty and next action

This is a proposed control-flow cure, not execution or source acceptance. The exact original blocking site is unknown. Actual SCRAM/startup forwarding, fragmented/coalesced backend framing, partial sends, prior-notice drain, withheld COMMIT, source fixture role posture, cancellation and exact reaping still require independent reading and admitted runtime. The new loop is slightly longer but removes one concurrent owner and its cancellation race; no general proxy framework is introduced. Buffers remain limited by this trusted fictional client/server workload and the explicit backend frame cap, not a generalized hostile-network memory bound.

Root must release product edits only after both source pinsets close. After that release, apply this reviewed candidate to the assigned test module, repin independently and run the meaningful full boundary module with actual owned cleanup evidence. Until then I stop with product bytes unchanged.
