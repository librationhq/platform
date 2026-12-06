# Reproduce the #657 observation window

Use a trusted local Git clone containing the protected main commits and the approved caller workflow blobs. Record the protected main SHA immediately before observation as `base` and an independently read protected main SHA as `tip`. The calculator inspects the first-parent interval after `base` through `tip`, in landing order. It only counts the current uninterrupted streak. A missing or invalid record breaks it. Later clean landings can begin another streak. The elapsed span runs from the first qualifying merge time to the last, measured in UTC.

## Collect each exact attempt

For a landing with tested squash SHA `$sha`, use these paths under a private evidence directory.

```text
<sha>/pr.json
<sha>/comparison.json
<sha>/activity.json             # when the protected ref update is available
<sha>/hosted/{run,jobs}.json
<sha>/shadow/{run,jobs}.json
<sha>/deciding/{run,jobs}.json    # only when the hosted comparison was a supplement
<sha>/hosted/logs-<run>-<attempt>.zip  # original supplement attempt archive
```

Save the unmodified ordinary REST JSON for the merged PR and the exact attempts. `gh` represents the authorized App wrapper in an agent session. `run` and `attempt` refer to one of the workflows above, and `folder` to its corresponding side. The current selected workflows fit one page of jobs. An expansion beyond that limit requires a complete export to satisfy the recorded `total_count`.

```sh
repo=librationhq/platform
gh api "repos/$repo/pulls/$pull" > "$evidence/$sha/pr.json"
gh api "repos/$repo/actions/runs/$run/attempts/$attempt" > "$folder/run.json"
gh api "repos/$repo/actions/runs/$run/attempts/$attempt/jobs?per_page=100" > "$folder/jobs.json"
```

Collect protected-main activity without actor fields. Save the unique result for a squash as `activity.json`. Leave the file absent when GitHub has no corresponding record. If the relevant record is contradictory or ambiguous, resolve the discrepancy before counting the landing.

```sh
gh api --paginate "repos/$repo/activity?ref=refs%2Fheads%2Fmain&per_page=100" \
  --jq '.[] | {id,activity_type,ref,before,after,timestamp}' > "$evidence/main-activity.jsonl"
```

Select the object whose `after` is `$sha`. The six fields above are the entire input needed for activity. The calculator requires `pr_merge` on `refs/heads/main`, the actual first parent as `before`, the squash as `after`, and a UTC timestamp no later than creation of either push run. GitHub records the PR merge and ref update separately, and either stamp can come first. The report keeps their intervals separate. A supplied activity record that contradicts the protected ref update or push runs breaks the streak.

Use the checked [shadow comparator](runner_shadow.md) to independently re-export and compare the exact attempts and save its original JSON output as `comparison.json`. When the protected `checks.yml` push ran the heavy jobs, its records belong in `hosted/`. For a skipped normal suite verified by the supplemental comparator, place the approved supplemental attempt in `hosted/` and the normal deciding push in `deciding/`. Keep the comparator's separate `deciding` attribution. A `workflow_run` supplement can have its caller's `head_sha` rather than the tested checkout. The original comparator verifies its admission log's source-attempt and checkout binding. The calculator corroborates the summarized attempt IDs, job IDs, timing, role, steps and test inventory against records. It has no way to authenticate somebody else's files or recreate missing logs.

An incomplete or unexplained result gets no successful comparison file at that landing. Retain its attempt IDs and diagnosis with the real records. Independently check for contradictory runs or unexplained prior attempts rather than selecting a favorable retry. Keep the fictional failing PR and its recovery as separate PR evidence. A PR-only comparison cannot stand in for a protected push landing.

## Calculate

Supply the protected caller digest, approved reusable workflow SHA and approved installation configuration digest recorded during observation. The calculator checks the complete caller file at each squash and confirms it contains those literal pins. The installation digest may be plain, single-quoted or double-quoted. Ambiguous or expression-valued pins cannot count. The workflow digest protects the meaning of the pin lines. GitHub job metadata provides the registered runner identity and the observed job steps. It has no independent installation attestation. Verify the matching installed configuration and slot from the screened installation and qualification records. Start a fresh window for a new approved configuration.

```sh
python3 tools/runner_observation.py "$evidence" --repo-tree "$clone" \
  --base "$base" --tip "$tip" --caller-sha256 "$caller_digest" \
  --callee-sha "$callee_sha" --installation-config-sha256 "$installation_digest" \
  --shadow-runner "$runner_id:$runner_name" --shadow-group "$runner_group_id" \
  --shadow-label "$runner_label" --shadow-prefix "$shadow_prefix" \
  --shadow-admission-job "$shadow_admission" > observation.json
```

An ordinary observation uses the two pinned operator files `runner_observation.py` and `runner_shadow.py`. For a supplemental comparison, also retain the matching reviewed `runner_shadow_supplement.py` with the two files. Supply `--supplement-workflow-id` from GitHub’s published `runner-shadow-hosted.yml` workflow record and `--supplement-workflow-blob` from the independently reviewed Git blob for that file. Preserve the hosted supplement’s original exact-attempt ZIP alongside its run and job records. The numbered admission step must bind the completed normal deciding run, attempt and landing SHA before the hosted heavy jobs begin. If the supplement caller ran on a later protected commit than the end of the measurement window, also supply `--supplement-protected-tip` from a verified later protected main ref. The calculator checks first-parent continuity through that caller. An unavailable or older supplemental reader, missing pins, or missing archive or admission proof leaves the supplemental landing unmatched. Normal hosted comparisons require none of these additional inputs. [Exact-attempt collection](runner_shadow_supplement.md)

Omit `--shadow-admission-job` if the approved workflow has none. `--shadow-runner` can be repeated for independently verified slots. For a successfully calculated report, use its `eligible` field. A successful process exit also covers a report whose streak is too short or has gaps.

GitHub run creation, attempt start and job completion fields supply the recorded timing. Queue time is each job's creation to start, and heavy elapsed execution is its start to completion. The control verdict time is the completion of the hosted deciding job. The shadow verdict uses the last successful job's completion in the exact attempt. When the protected GitHub activity record matches, the report uses its timestamp as the measured ref update. Without that record, it reports only the explicitly named deciding-workflow creation proxy for the push interval. Both cases provide actual merge-to-verdict intervals separately. The sums separate normal hosted heavy execution from supplemental hosted heavy execution. Those are potential displacement estimates from observed work, including setup and cleanup. Both sides ran during shadow, so actual displaced hosted time is zero. The report does not estimate billed minutes, runner capacity, rollback, or either independent approval. [#657](https://github.com/librationhq/platform/issues/657)

Run the local synthetic regression fixtures with `python3 tools/runner_observation_test.py`.
