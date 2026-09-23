# Assignment and paging transaction unit

T0/off-cliff exchange candidate, frozen for independent review. The five human
assignment/page acts now use the existing owned tenant connection and fresh
session guard on that connection. Their input locks, exact proposal binding,
permissions, results and event meanings are unchanged. No worker or provider
send is involved. This does not cure the separate strict wire/event P0.

Only `_dispatch_review_or_act` changes in production. Its outer connection is
the existing READ COMMITTED/LOCAL owner; its cursor and domain savepoints run
inside that unit. Reauthentication after the input locks uses the same active
connection. Existing HTTP exception mappings surround the complete unit,
including COMMIT. Unknown database failures still propagate and roll back.
No new diagnostic, copy, authorization or retry policy is introduced.

The existing Dispatch fixture's post-start statements move unchanged into
`prepare_dispatch_fixture`; both database-owning classes genuinely start their
own fixture before reusing those statements. Three new ordinary regressions
exercise existing complete-five-act and real-lock-wait assertions under a
one-slot app-role pool, and add an actual deferred-COMMIT failure/recovery case.
Original authorship of the reused methods remains intact. Tests assert that
the acting review has a real tenant owner and runs on the pool's one backend.

Manifest `6e915a77f357fa886ecf929790d3ead7a4927bc8e570fff93a8ca15f840516d2`
selects60 sources over the frozen tenant/session v2 selected59. Patch
`20b6b6b4a5f5b4e75e69f4c18bba2f61967dbc31a083f645368805227df27d3e`
changes three targets and reconstructs their exact bytes with zero fuzz/offset.
All57 selected Python sources compile. This is an incremental patch, not a
standalone60-file patch or a merge with later storage/origin/dispatch successors.

## Actual bounded verification

- `baseline01`: one failing test. The old action connection fails the actual
  owner assertion at review entry and the HTTP review returns409. This is a
  test-instrumented invariant failure, not a claimed preexisting production409
  or an actual pool timeout. The older notice/session pool exhaustion is a
  separate previously preserved counterexample.
- `candidate01`:40/40 pass:21 original dispatcher tests,16 existing review
  tests and3 new transaction cases. It includes real input-lock waits, actor
  expiry/disablement, competing reassignments, changed bindings, durable event
  atomicity and the complete five-act round trip.
- `candidate02`: all3 final transaction tests pass after strengthening the
  deferred-failure test to capture the exact SQLSTATE23514 and constraint
  `fictional_assignment_deferred`. Failure returns500 with no assignment/event;
  dropping that test trigger permits the same reviewed assignment to return200
  and commit one event. The deferred function requires current LOCAL tenant
  context. Production and fixture bytes are unchanged01→02; counts overlap.
- Actual normal discovery of the two changed modules finds24 unique cases:
  original dispatcher21 and new transaction3. The unchanged lifecycle and
  collection checker methods pass on exactly those two files. The unchanged
  review module was selected by its class for the16 compatibility cases; its
  whole-module imported-TestCase discovery is not qualified here.

The red run's unreached cleanup assertion originally named the wrong marker;
`baseline01/INPUT-PRECISION.md` and its saved source disclose that error. Final
tests check the actual `app.tenant_transaction` marker. No cleanup claim is
based on the unreached assertion. Candidate01's earlier test/runner inputs are
preserved before adding the exact deferred-error capture.

All runs used127 selected historical migrations, the existing pinned PG18.6
image, Python3.12.14 and owned loopback4320/9821, bounded to1GiB/2CPU/256PIDs.
There were no image pulls or new dependencies. Every run records unchanged
captured inputs and label-checked removal of its containers/volumes; worker4320
is absent. Pool evidence uses SET ROLE spine_app, with nonowner/NOSUPER/NOBYPASS
behavior, not deployment custody of an app login or a server transaction proxy.

## Limits

Independent reviews are pending. Other console families, intake and worker
units remain unmigrated. Complete role/zone/officer authorization, current
migration numbering, the strict wire/event boundary, provider behavior,
server-pooler qualification and full oracle are separate owed work. The
parallel signed-UUID session cure is not included. All founder-reserved acts,
parked packages and holds remain untouched. No product/canon/Git change or
landing follows from this candidate.
