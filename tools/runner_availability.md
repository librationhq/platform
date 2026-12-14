# Ten-minute runner diagnostic

Run the reader offline using the policy approved for the installed lane and one screened observation:

```sh
python3 -I tools/runner_availability.py --policy policy.json --run-id "$run_id" \
  --attempt "$attempt" --evaluated-at "$utc" sample.json
```

Exit 1 writes one diagnostic to standard output. Exit 0 is silent when the attempt is below the
threshold, superseded, terminal, awaiting admission, assigned, or making progress. Exit 2 means
the queue evidence could not be verified and writes a fixed error to standard error. The named
runner's state can be unknown in a valid queue diagnostic. The reader uses no credentials,
network, logs, check updates, status updates, workflow dispatch, or hosted fallback. A separate
observer would consume the result. The deciding checks retain their existing authority.

## Policy and collection

The observer supplies a policy independently of the candidate workflow and the response data.
Pin `repository` with `id` and `full_name`, `workflow_id` and bare `workflow_path` for the regular
caller, and the full `callee_path` such as
`example-org/fictional/.github/workflows/runner-heavy.yml@<full commit SHA>`.
Pin `runner_group` with `id` and `name`, and `runner` with `id`, `name`, and the dedicated
custom `label`. The intended job names are the reviewed
`shadow / admission`, `shadow / fixed`, and `shadow / suite N of 8`.
The reader expects the exact one-slot trial. A second runner, different job names, or changed routing
needs a new review. [#657](https://github.com/librationhq/platform/issues/657)

For a single observation, collect the three GETs below in order. Each successful read is wrapped as
`{"at":"<UTC>","body":{...}}`. Use the GitHub response `Date` from a fresh authenticated 200 response,
converted to UTC seconds and ending in `Z`. Keep only the listed fields. The observer supplies its
trusted evaluation time to `--evaluated-at`, which can be recorded and replayed offline. Use one short
collection, with both queue reads no more than 60 seconds old and in order. This freshness limit is
separate from the ten-minute deadline. Failed or stale queue reads yield no diagnostic.

1. `inventory` is the 200 response projection from
   `GET /orgs/{owner}/actions/runner-groups/{group_id}/runners?per_page=100`. Put the request path
   without its pagination query in the wrapper's `endpoint`. Keep `total_count` and each runner's
   `id,name,status,busy,labels[].{name,type}`. Use `inventory: null` if unavailable or denied.
   The body carries no group ID per runner. Group membership comes from the authenticated,
   group-specific GET. The existing refusal stands. The returned count must describe the whole
   one-slot group. Older inventory, wrong identity, or ambiguous state yields unknown.
   [Runner-group GET](https://docs.github.com/en/rest/actions/self-hosted-runner-groups#list-self-hosted-runners-in-a-group-for-an-organization)
2. `jobs` is the projection from
   `GET /repos/{owner}/{repo}/actions/runs/{run_id}/attempts/{attempt}/jobs?per_page=100`.
   Keep `total_count` and each job's
   `id,run_id,run_attempt,head_sha,name,status,conclusion,created_at,started_at,completed_at,labels,runner_id,runner_name,runner_group_id,runner_group_name`.
   Preserve JSON nulls and the response count. The trial needs only ten rows on one page. A
   `started_at` value by itself does not establish progress for an unassigned queued row.
   [Exact-attempt jobs GET](https://docs.github.com/en/rest/actions/workflow-jobs#list-jobs-for-a-workflow-run-attempt)
3. `latest` is the projection from
   `GET /repos/{owner}/{repo}/actions/runs/{run_id}`. Keep
   `id,run_attempt,workflow_id,path,event,head_branch,head_sha,status,conclusion,created_at`,
   `repository.{id,full_name}`, `head_repository.{id,full_name}`, and
   `referenced_workflows[].{path,sha}`. Use the latest-run endpoint after the jobs read so a
   completed run or newer retry seen before evaluation can suppress the warning. Keep actor
   fields, logs and credentials outside the receipt.
   [Latest workflow run GET](https://docs.github.com/en/rest/actions/workflow-runs#get-a-workflow-run)

The deadline is ten minutes after the later of successful hosted admission and creation of the first
suite shard. A successful admission requires the sole job label `ubuntu-latest` and the runner group
`GitHub Actions` with ID `0`. The runner must have a positive ID and the name `GitHub Actions <id>`.
Use the time of the jobs read to establish that the deadline was reached. GitHub supplies job creation
time and status, without an independent queue-entry history. The sentence describes the
sample and does not reconstruct the runner state at an earlier deadline. A positive runner assignment,
an in-progress or terminal suite/fixed job, or an observed terminal or superseding run suppresses the
warning. This keeps a single active slot from triggering warnings for its remaining shards. Inventory
must come from the same collection, at or after the deadline and no later than the jobs sample.
GitHub can report an online and idle runner even while no job is assigned. The diagnostic reports that
state without attributing a cause. [GitHub routing rules](https://docs.github.com/en/actions/reference/runners/self-hosted-runners#routing-precedence-for-self-hosted-runners)

## Collect one observation

Run the operator collector from a separately trusted checkout, on a machine independent of the
trial Mac. It needs a previously approved policy with the actual group and runner IDs. Select
the run and attempt independently. The collector makes the exact-attempt jobs GET and the
latest-run GET in that order using an authorized wrapper with repository **Actions (read)**.
If an existing wrapper already has organization **Self-hosted runners (read)** for the selected
group, add `--inventory-app "$inventory_app"` to read that group first. Without this option
the collector makes zero organization requests. Denial, stale inventory or a different runner
produces `inventory: null`. The queue can still establish that no assignment was observed.
[Sourced fields and GitHub endpoints](#policy-and-collection)

```sh
set -eu
umask 077
python3 -I tools/runner_availability_collect.py --gh-app "$repo_app" \
  --policy "$policy" --run-id "$run_id" --attempt "$attempt" > "$out/sample.pending"
mv "$out/sample.pending" "$out/sample.json"
evaluated_at=$(jq -er .evaluated_at "$out/sample.json")
python3 -I tools/runner_availability.py --policy "$policy" --run-id "$run_id" \
  --attempt "$attempt" --evaluated-at "$evaluated_at" "$out/sample.json"
```

Use a fresh private output directory per observation. The collector validates the supplied policy,
uses the GitHub response Dates and records the observer's UTC time after the final read. Both
queue responses must be ordered and at most sixty seconds old. A successful export exits zero;
an unverifiable queue exits two with an empty standard output. The separate reader emits the
diagnostic on exit one. Job steps, logs, actor details, credentials and candidate code are outside
the sample. The approved wrappers belong only to the trusted collector. The collector has no
polling, notification or deduplication state. Actual timing and delivery need the trials below.

## Reproduce and qualify

```sh
python3.14 tools/runner_availability_test.py -v
python3.14 tools/runner_availability_collect_test.py -v
```

The tests use fictional data through the public command. Before using it for delivery, independently
verify the live queued job names/status/attempt projection, the official clocks around admission and
job creation, and the approved scope and credential isolation for inventory. The documented reads
use repository Actions read and, for group inventory, organization Self-hosted runners read. No
permission grant or credential change is part of this reader. A collector must separately demonstrate
that polling or delivery begins while the suite is stalled, meets the actual ten-minute deadline,
deduplicates by run and attempt, and respects progress and cancellation in the race between the
last read and delivery. Verify busy and offline delivery without altering the hosted decision or
launching a hosted replacement. [Operational dependency](https://github.com/librationhq/platform/issues/657)

## Original PR occurrence

The optional hosted watcher needs the protected policy plus `caller_sha256`, the digest of the
approved rendered regular caller in the protected operator checkout. The regular caller exposes a bounded run name
made from the PR number, activity, PR update second and head SHA. The current PR comparison accepts independent changes to main or the prospective merge. Use the
reviewed two workflow templates together. Pin the entire operator/caller/policy checkout to an already landed immutable SHA when publishing the observer. The native job stays advisory and runs only the
protected operator on GitHub. Its repository token needs Actions read, contents read for the
trusted checkout, and pull requests read for the current PR and lifecycle. The published job
passes no group inventory wrapper. It can report a stalled queue with the runner state unknown.

With the original GitHub-generated PR-target context and its projected scalar environment in the
reviewed workflow, run:

```sh
python3 -I tools/runner_availability_watch.py --gh-app "$(command -v gh)" \
  --policy tools/runner_availability_policy.json --caller .github/workflows/runner-shadow.yml
```

Once bound, the observer reads the exact job attempt and latest run with a deadline-aware backoff. Only a primary queue diagnostic triggers the final current PR, unique original source, lifecycle and fresh optional inventory recheck. One fixed GraphQL read requests only the last two relevant lifecycle nodes. Comment and review volume cannot hide later closure or reopening.
It suppresses a closed or superseded checkout, source and observer reruns, cancellation, and
ordinary job progress. Missing evidence, tied lifecycle changes and incomplete pages exit 2.
A verified diagnostic exits 1 and emits a native error annotation, with a summary carrying the
attempt and measured clocks. Verified inventory adds its response Date, group and runner IDs, status and busy flag to that line. Any unusable or absent inventory is recorded as unknown. GitHub's job completion timestamp supplies the later delivery
measurement. The evaluator first permits a warning *after* ten minutes of recorded queue age.
Read latency, runner scheduling and check publication are additional. A rerun of the source
alone does not dispatch a new PR event. Verifying that attempt requires a separately approved
trigger. `tools/runner_availability_watch_test.py` exercises the operator with fictional GETs.
