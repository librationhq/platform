# Named replay instrument, Stage 1

This is a development replay and artifact collector, not the M5 stranger ceremony.
It does not acquire fresh source, install dependencies, build, run the full oracle,
reserve Docker resources, clean up databases, reproduce all ledger claims, or
establish examination readiness. Those Stage 2 obligations remain outstanding.
No source ledger states or AMBER limitations change.

After an external owner reserves an execution window and a db_util worker, the
internal development invocation is:

```
PYTHONDONTWRITEBYTECODE=1 python3 tools/stranger.py replay --output /tmp/new-replay --reserved-worker 4651
```

Do not run it alongside an oracle or another owner of that worker. The actual
fixture environment variable is SPINE_TEST_WORKER. The replay sets it in its child;
it reserves nothing. Output must not already exist. Each run receives a fresh ID,
and partial output is retained. Exit zero means only that the six named tests and
their retained export evidence completed; resource_cleanup stays unmeasured and
ceremony_complete stays false. A timeout kills only the known child process group;
escaped sessions, Docker containers and volumes require the external owner's
closure process. No generic sweep or host cleanup is attempted.

The standard unittest loader runs the five whole story methods and the existing
ledger test from the fixed REQUIRED list. A normal TextTestResult records public
callbacks. Skips, expected failures, failed/skipped subtests, fixture errors, late
cleanup failures, missing IDs or unfinished output cannot fill a required success.
The source contract binds the named test/support/verifier bytes; it is reviewed
source, not independent authenticity or a complete product-tree provenance claim.
After a reviewed fixture or instrument change, regenerate only its file hashes
and have the new contract reviewed with the change. Unlisted product bytes and
fresh-acquisition provenance remain Stage 2 responsibilities.

Capture is explicit and inactive outside this child: no environment opt-in, module
hook, global patch or partial oracle collection. The six fixture files retain ten
original successful response bodies before mutation and fourteen original CLI
invocations: six expected successes, eight expected refusals, twelve head-pinned
and two intentionally unpinned negatives. Those numbers describe required coverage,
not a report that real journeys have run. Negative controls remain negative-only.
Raw route bytes and reserialized/tampered inputs are distinct artifacts. Borrowed
LivingLoop helpers identify the actual journey TestCase, not their source filename.

For each response, extra capture-only fixture DB head reads bracket the request;
the retained body must reach that head. Original CLI argv stays unchanged. J5's
control head derives from its earlier DB-pinned verified tail. Only exact matching
bytes, public CA, head, source and ordinary mode may reuse an existing success.
Otherwise at most five extra separate-process pinned checks verify secondary raw
originals. ESS controls retain the shim bytes and are explicitly emulation. The
existing shim requires a shell-safe OpenSSL executable path. Binary digests and
Python runtime identity are retained; broader toolchain parity belongs to Stage 2.

Only public CA material is copied. No cookie, private key, whole TSA directory or
full environment is retained. The local authority is fictional, not real-world
independent trust; its short certificate validity can limit later CLI replay.
Event files and content-addressed blobs are exclusive and checked again by the
supervisor. Their hashes detect missing/changed evidence; they are not a signature
against a party able to rewrite the instrument and the entire output together.

The five story outcomes are bounded rehearsal evidence. All other 163 named ledger
selectors at the reviewed baseline remain unmeasured, and the ledger test proves
structure, not their execution. This output is not the 212-row ceremony transcript.

Safe source/synthetic checks for a lease without database authority:

```
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest packages.spine.tests.test_stranger
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest packages.spine.tests.test_suite_integrity
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest packages.spine.tests.test_tenancy_guard.CensusDetectionTest
```

The WHOLE tenancy-guard module starts a database and is not a static check. The
synthetic instrument suite uses temporary fictional modules, in-memory response
objects and harmless child commands; it does not run the real six-fixture replay.
Ordinary and distinct bypass review plus register/revert/digest and required gates
remain necessary before an instrument landing. A maker's focused checks are not
those independent doors.

The retained stream is also checked as one chronological lifecycle: setup
provenance, one run start, each ordered test's start/subtests/success/stop, and
one run stop. Original response and CLI records must occur inside their matching
active story before its outcome; additional verification records belong after
the successful suite. The structured ordinary summary must agree with that
stream. The same validator governs live capture and retained revalidation;
normal negative and fixture callbacks are recorded without changing unittest
semantics and make the evidence incomplete. Human text output is not authority.
