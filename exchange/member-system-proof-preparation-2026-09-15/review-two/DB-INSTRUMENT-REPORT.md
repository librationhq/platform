# Database instrument source review — changes requested

Reviewed `run_db.py` version
`b0af236a9087f52ce8ff7bb93d45ba42dcccf266f5aee7d2c0ba8f59cbc28d8c`,
`db-bootstrap.sql` `64ac87df…`, and `DB-HISTORICAL-INPUTS.json` `c3a60f63…`.
This is source reasoning only. No candidate, test, SQL, Docker, subprocess,
listener or browser was executed. The earlier proof-source report remains intact.

**P1 — the first cleanup-time interrupt can skip child-group termination and
reaping.** In `parent`, the process-group cleanup is the `finally` following
`process.wait(...)`. Its post-TERM `process.wait(timeout=3)` catches only
`TimeoutExpired`, and its signal calls catch only `ProcessLookupError`. The
installed TERM/INT handler raises `KeyboardInterrupt`.

A first parent interrupt during that cleanup block therefore escapes to the outer
handler, skipping remaining SIGKILL and the final `process.wait(timeout=5)`.
Container disposal and scratch removal then proceed without establishing that
the child/group has stopped. A concrete failing sequence is a child timeout,
TERM sent to the group, followed by a parent interrupt while awaiting a child
that has not yet exited. The child may still hold or write TSA scratch material;
`child_reaped` is never established. This is independent of the correctly guarded
final drift scan. Preserve the interruption but make remaining owned-group
teardown/reaping unavoidable, or defer that signal until teardown finishes.
No signal reproduction was run.

Other inspected boundaries are coherent: fixed worker 4332/loopback port 9833;
cached image inspection and `--pull=never`; label verification before removal;
new output directory; explicit fictional DSNs; child process group; explicit
`dont_write_bytecode`; separately guarded final drift, container cleanup and
scratch cleanup. The main-work deadline is 360 seconds with separately bounded
cleanup calls, not a universal 360-second wall clock. Child wait is at most
120 seconds. The bootstrap creates a NOSUPERUSER/NOBYPASSRLS role and deliberately
grants mutation privileges on only the new checkpoint table to exercise refusal.

The historical manifest has 123 unique paths in exact 0001–0123 order. Every
path/hash pair equals its entry in the named prior manifest, whose hash matches.
This is metadata comparison; the 123 SQL bodies were not re-read or rehashed.
The proposed total of 125 requires the frozen final manifest to append the exact
candidate SQL and bootstrap.

`BOUND_SHA='TO_BE_BOUND'` is an acknowledged preparation placeholder. Final
imports, executable bindings, ten-test selection and complete SQL order still
need their separate frozen-manifest review before execution. This report does
not claim those unseen bindings are complete or that the tests qualify the
producer/exporter. Root was notified of the P1; the reviewer changed no harness.
