# One-slot cleanup job records

This packet checks whether two independently selected successful fixture-bearing jobs were consecutive
in the complete recorded order for the trial's one registered runner. It does not run jobs or establish
the cleanup marker, the integrity of the host, or authority for protected checks. Those observations
are recorded separately and must name the exact same run, attempt and job IDs. The checkout step
and suite output are the reviewed bridge's projections of the verified guest frame. GitHub REST
metadata by itself cannot prove that a frame or condition existed inside the guest. [#657](https://github.com/librationhq/platform/issues/657)

## Scope and retention

Reviewers independently verify a fresh dedicated runner ID and name, one runner in the pinned
group, the private repository-only and full-SHA callee-only restrictions, the immutable admitted
`runner-shadow.yml` caller, and the physically verified registration window. The window should
cover all assignments under the fresh registration. This evidence depends on that scope holding
throughout the window. A registration or name re-created during the window needs new evidence.
Use the known marker fixture's exact checkout, module and count. Its dynamic module must be on
worker 1 of the actual two-worker suite plan for both jobs. A PR's API `head_sha` may be different
from the checkout.
[Group scope](https://docs.github.com/en/enterprise-cloud@latest/actions/how-tos/manage-runners/self-hosted-runners/manage-access#changing-which-workflows-can-access-an-organization-runner-group) [Runner routing](https://docs.github.com/en/actions/reference/runners/self-hosted-runners#routing-precedence-for-self-hosted-runners)

Keep a screened baseline of the caller inventory when starting the controlled window, and retain
contemporaneous identifying records of admissions, run attempts and scope changes through its close.
Freeze new trial admissions and reruns, finish or cancel pending jobs, and close the physical
assignment window before the two collection sweeps. Compare those independently retained records
against the final inventory. Independently establish that no runs, attempts or jobs were lost,
deleted, expired or hidden by permissions during the relevant interval. The two post-window sweeps
detect observable changes and missing pages. A run created and deleted within the window could be
absent from both sweeps and an earlier baseline. If reviewers cannot rule out losses using the
controlled custody or a separately retained, complete record, report adjacency only among the
surviving records and leave cleanup acceptance unresolved. GitHub supports deleting workflow runs.
The offline reader cannot authenticate arbitrary supplied JSON, logs, window bounds or assertions.
[Workflow runs and deletion](https://docs.github.com/en/rest/actions/workflow-runs)

## Collect and replay

Use the authorized agents' App helper for the existing repository Actions read permission.
This example collects one complete unfiltered caller workflow inventory. It lists the workflow's
runs, fetches every historical attempt from 1 through each run's latest `run_attempt`, and fetches the
exact jobs list for each attempt. It rechecks the run list at the end. No success, branch, timestamp
or recent-run filter is used. Both sweeps must match, including terminal statuses, timestamps,
identities and steps. A projected exact HTTP 200 with zero jobs counts as evidence for a historical
attempt that never launched work. No assumption is made about attempt-level clock ordering.
[Workflow run list](https://docs.github.com/en/rest/actions/workflow-runs#list-workflow-runs-for-a-workflow)
[Exact attempt](https://docs.github.com/en/rest/actions/workflow-runs#get-a-workflow-run-attempt)
[Exact attempt jobs](https://docs.github.com/en/rest/actions/workflow-jobs#list-jobs-for-a-workflow-run-attempt)

This intentionally supports a small trial in which each listing occupies one nonfull page. HTTP
pagination, count mismatch, incompleteness or an inventory change yields no export. The one-page
limit applies to this packet. The collector retains only screened JSON and the bracketing UTC
seconds from authenticated HTTP `Date` headers. Every attempt and jobs read must fall in that
bracket. No tokens, redirect URLs or raw headers are saved.

```sh
set -e
umask 077
python3.14 -I tools/runner_slot_records/collect.py --gh-app "$approved_app" --workflow-id "$caller_workflow_id" > first.json
# Start the second independent request sweep after the first recorded end second.
python3.14 -I tools/runner_slot_records/collect.py --gh-app "$approved_app" --workflow-id "$caller_workflow_id" > second.json
```

Build `policy.json` independently of the candidate job results. Its fields are `window.start` and
`window.end` (UTC in seconds ending in `Z`), numeric `workflow_id`, `callee` of the form
`librationhq/platform/.github/workflows/runner-guest-jobs.yml@<full SHA>`, a `runner` object with
`id,name,group_id,group_name,label`, and `fixture` with `checkout,module,tests`. The ordered
two-element `targets` list specifies `run_id,attempt,job_id,shard` for the writer then reader.
Use `test_runner_657_slot_fixture` and its one successful test for this witness. Pin the actual
PR synthetic merge checkout independently. Check both approved trial source blobs at that commit
before using it for the two targets. The inactive fixture branch tip and the PR API's `head_sha`
are separate identities. The caller path, reusable job prefix and job names are pinned to this trial.

For each target require exactly one successful `Stage the approved source`,
`Record checked-out commit`, `One job of the suite` and `Tear down the guest`, in that order.
Successful teardown metadata records the workflow step's verdict. Independent VM disposal and
marker custody still need their own evidence.

For only the two target job IDs, independently export the named successful
`Record checked-out commit` and `One job of the suite` passages by the exact attempt and step
numbers. Use the #880 step export instructions from an authorized environment. Keep raw downloads
private, since log redirects can include temporary URLs. Share only the original timestamped
commit line and screened suite plan, worker trailers, module counts and job summary, named
`<job-id>-<step-number>.txt`. Use the actual attempt's step numbers and preserve the original
line order. In the local rehearsal envelope the step files moved from `-1.txt` and `-2.txt` to
`-2.txt` for checkout and `-3.txt` for suite, with staging at step 1 and teardown at step 4. An
ambiguous source or inaccessible log leaves the witness unverified. [Pinned #880 log format](https://github.com/librationhq/platform/blob/44ec8a6a3463375988d16f9edcccdc1ef9923c04/tools/runner_shadow.md)

```sh
python3.14 -I tools/runner_slot_records/slot_records.py --reader tools/runner_shadow.py \
  policy.json first.json second.json screened-steps
```

Exit 0 prints conditional recorded adjacency with the selected job identities and the inventory
counts. Exit 1 supplies no match. The checker orders all assigned jobs on the approved runner by
their own GitHub start and completion timestamps. It refuses any touching or overlapping intervals,
even if the tie looks plausible for one slot. It accounts for fixed, failed, and cancelled jobs and
reruns. A skipped or cancelled job with no runner ID or name and no start is unassigned. A
possibly started job without attribution is uncertain. Another identified runner outside the scoped
group can overlap without disrupting the slot. The two target jobs also need the successful hosted
admission record in their exact attempts. Choose a pair with real step evidence from those attempts.

## Rehearse with projected steps

The separate inactive guest fixture is on `codex/runner-657-slot-fixture`. For a local rehearsal,
read its full commit SHA in the fixture clone. Supply two distinct, already screened suite outputs
from its documented guest fixture procedure and their separately projected checkout lines. The
reader runs offline, without executing that branch. The helper prepends fictional GitHub timestamps
to each supplied line and passes it to the packaged checker without editing the input files.
Its job metadata is fictional. This rehearsal does not supply live cleanup acceptance.

```sh
fixture_tip=$(git -C "$fixture_clone" rev-parse --verify 'refs/heads/codex/runner-657-slot-fixture^{commit}')
python3.14 -I -B tools/runner_slot_records/test_slot_records.py --replay \
  --reader tools/runner_shadow.py --checkout "$fixture_tip" \
  --writer-suite "$writer_suite" --reader-suite "$reader_suite" \
  --writer-checkout "$writer_checkout" --reader-checkout "$reader_checkout"
```

`--intervening-job` adds a fictional fixed job between the two targets and must exit 1. Run the
focused regressions with `python3.14 -I -B tools/runner_slot_records/test_slot_records.py -v`. Their
executable App wrapper fixture uses separate HTTP dates and exercises errors, totals and pagination.
