# Actual receipt rehearsal failure and review correction

2026-09-19. `/root/runtime_preflight_review`; T0/off-cliff saved-evidence audit.
Only this report was written. No rerun, target import, SQL or Docker inspection
was performed. I reviewed the original source/launcher but made neither; I did
author the reused human SQL fixture. Historical source/readiness reports and
the failed run remain unchanged.

**RED: all thirty selected methods errored in `setUp`, before any of their
116 test-body assertions executed.** This run qualifies no receipt behavior,
publisher cure or concurrency regression. Unittest attempted thirty methods in
0.507 seconds and reported thirty errors, zero failures/skips/expected failures
or unexpected successes. The child exited 1; parent and child both report
`passed=false`. Parent/child elapsed times were 19.350/1.193 seconds.

| Actual `run01` artifact | SHA256 |
| --- | --- |
| `parent-results.json` | `65efd5d1ac17ea55b8dc696197d19192a0104472609e5e8c86e8f4b575223dc0` |
| `child-results.json` | `ae366338ce45cd599ff9127ec60753e0848a3a03ab056521d35910fad9618c07` |
| `tests.txt` | `2b7857989dea17e982062d0d6479ef9dc18c91964dc218c20abcd351428d5bd7` |
| `child-terminal.txt` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |

The transcript and a whole-file structural check show the same failure in all
thirty tracebacks: test line 108, ordinary app `INSERT INTO spine.cards`, then
`psycopg.ProgrammingError: Source fence context is unavailable`. The recorded
database context names `case_source_fence_mode`, `enter_case_source_write` and
`source_write_statement_fence`. The terminal file is empty.

The selected source-fence schema requires an actual typed tenant transaction
before card creation. Its first guard checks `app.tenant_transaction` along with
current tenant and READ COMMITTED; the selected bare app connection only sets a
session tenant. The source assigns PFS03 to this context refusal, matching the
recorded message/context. It fails **before** attempting the per-tenant fence-row
lookup. The fixture also creates no corresponding `case_security_fences` row;
after fixing the owner context, that missing row would independently produce
PFS02. Inserting only a fence row cannot cure the observed first failure.

This corrects my earlier `publisher-receipt-tests/SOURCE-REVIEW.md`
(`c5f6c5492deeaf1c574d847be3d34484cef013b3d49bf43314337aef17832fca`),
which found no setup conflict after examining the nonclaim staging guards but
overlooked card creation's earlier statement trigger. My launcher readiness
relied on that incomplete source assessment. The preserved method/assertion
comparison and input-binding observations remain valid; they did not establish
fixture compatibility. Future review must trace setup writes through the actual
selected guards, not only the main test subject.

The bounded successor direction is an actual owner-created fence row and the
existing typed `tenant_transaction` around the two card INSERT sites: `setUp`
and the extra-card negative fixture. That supplies real prerequisites without
fabricating a nonce, disabling a trigger or expanding app grants. Keep existing
receipt/fold session semantics and all business assertions. This report records
the necessary correction, not a claim that a successor has run successfully.

All 137 prepared SQL inputs were applied in their exact order by successful
`psql -X ... ON_ERROR_STOP=1` commands. Actual selected source origins match all
eight prepared modules, including publisher `21c59e...` and test `18bc8a...`.
I independently rehashed all 293 observed runtime files and the twelve unchanged
packaged native images. The child records 328 module origins; input/runtime/
startup drift and cache creation are absent. These are loading/instrument facts,
not test-body coverage.

Cleanup evidence is complete. Both saved inspections match container ID
`e9e4a17d71ed3846d39df985498953757a4790350219cf07bb6ae79af49304be`,
label `36b0e8f8bd2749c088f75a4794164d2b`, exact cached ARM image, loopback 9857,
one-GiB/two-CPU/256-PID limits and no host bind mount. The child was reaped.
Exact-ID `rm -f -v` succeeded, followed by a successful empty owned-name listing.
No timeout, interruption or cleanup error is recorded. This audit made no new
container-state claim beyond those saved observations.
