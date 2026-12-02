# Comparing one hosted run and one Mac shadow run

Run this optional reviewer tool from a trusted checkout. It has no GitHub access and is outside the check path. Provide one exact attempt of `checks.yml` and one exact attempt of the separate shadow caller. The checked-out SHA must be known independently. For a landed comparison it is the protected-main squash SHA. For a pull request it may be the tested merge commit while the API `head_sha` is the pull request's own tip.

The format follows `checks.yml`, `road/suite.py`, and `web/package-lock.json` at protected main `233a48c59029865668dcfa63bdfe19bc134cd05a`. The shadow caller preserves the heavy job names, the worker deal, and each test step's output. Reusable-workflow callers may add an exact literal prefix such as `qualify / `. Each job needs exactly one recognized checkout evidence step before candidate code. The reader recognizes the baseline's pinned `actions/checkout`, or a host-side step named `Record checked-out commit` that emits one line from `git rev-parse HEAD` in the checkout being tested. When the latter supplies the evidence, give the pinned checkout action a distinct step name.

## Export the evidence

Use the authorized GitHub identity. Set `run`, `attempt`, and `out` independently for each side. Keep the raw files in a private work folder. GitHub's log redirects contain temporary access URLs, so save error output locally and omit it from receipts.

```sh
set -e
umask 077
repo=librationhq/platform
mkdir -p "$out"
gh api "repos/$repo/actions/runs/$run/attempts/$attempt" > "$out/run.json"
gh api "repos/$repo/actions/runs/$run/attempts/$attempt/jobs?per_page=100" > "$out/jobs.json"
gh run view "$run" --repo "$repo" --attempt "$attempt" --log > "$out/steps.tsv" 2> "$out/log-export.err"
```

Here `gh` represents the authorized App wrapper for agents. The GitHub CLI prefixes archive log lines with the job name and step name separated by tabs. The script below copies the timestamped payload into each numeric job-and-step file using the names and numbers in the exact attempt's records. Reject ambiguous names. `UNKNOWN STEP` from GitHub CLI is insufficient for a required step. If GitHub CLI cannot associate the logs, download the exact attempt's ZIP via **Download log archive** or `GET /repos/librationhq/platform/actions/runs/{run_id}/attempts/{attempt_number}/logs` from an authorized environment. Identify each job folder and numbered step unambiguously against `jobs.json`, then copy each of the required individual step files to `<job-id>-<step-number>.txt` with its timestamps intact. An unreadable or ambiguous export leaves this observation incomplete.

```sh
python3 - "$out" <<'PY'
import json
from pathlib import Path
import sys

out = Path(sys.argv[1])
required = {
    "Run actions/checkout@11d5960a326750d5838078e36cf38b85af677262",
    "Record checked-out commit",
    "One job of the suite",
    "The oracle's rows that need a database, once",
    "The console's witnesses",
    "Record skipped hosted attempt",
}
jobs = json.loads((out / "jobs.json").read_text())["jobs"]
paths = {}
for job in jobs:
    for step in job["steps"]:
        if step["name"] in required:
            key = job["name"], step["name"]
            if key in paths:
                raise SystemExit("ambiguous job or step names; recover the exact attempt archive")
            paths[key] = out / f"{job['id']}-{step['number']}.txt"
for path in paths.values():
    path.write_text("")
with (out / "steps.tsv").open(encoding="utf-8") as exported:
    for line in exported:
        parts = line.split("\t", 2)
        if len(parts) == 3 and (path := paths.get(tuple(parts[:2]))):
            with path.open("a", encoding="utf-8") as step:
                step.write(parts[2])
PY
```

Run with the approved workflow, exact runner identity, dedicated runner group, and job label as recorded on #657. `--shadow-prefix` is optional. When the shadow caller has a hosted admission job, supply its exact full name with `--shadow-admission-job`. That job must succeed on GitHub’s hosted runner. `--shadow-runner` can be repeated for multiple approved slots. `--repo-tree` must already contain the tested commit's Git trees. The reader uses their names to check the complete Python module inventory without importing candidate code.

```sh
python3 tools/runner_shadow.py --sha "$sha" --repo-tree "$clone" \
  --shadow-workflow "$shadow_workflow" --shadow-prefix "$shadow_prefix" \
  --shadow-runner "$runner_id:$runner_name" --shadow-group "$group_id" \
  --shadow-label "$runner_label" "$hosted" "$shadow" > comparison.json
```

An ordinary negative probe requires `--expect-failure` with the exact qualified unittest test ID. Both corresponding job records and outer unittest failure reports must show that one failure. Repeat the ordinary positive command after recovery. A difference or incomplete attempt exits nonzero and supplies no match. The JSON includes matched counts, worker assignments, timing from job records, and the GitHub run, attempt and job IDs. The elapsed time describes GitHub's observed job, including setup and cleanup. GitHub billing or elapsed time from push to verdict needs separate measurements.

The database oracle publishes a gate verdict and GitHub's CI-mode Vitest reporter publishes aggregate file and test counts, including skipped or todo counts. Python test totals come from the suite's module records reconciled against the outer unittest summaries. The reader expects the pinned protocol and refuses absent or unsupported evidence. The result compares observed test evidence. A reviewer must independently re-export the exact GitHub attempts, check the approved workflow and installed configuration, and screen any JSON or logs before posting. The qualification window, isolation, and rollback require their own acceptance evidence.


## Compare a fast-only protected-main landing

Use this mode once a separately approved `runner-shadow-hosted.yml` exists. Export three exact attempts using the procedure above. Place the successful normal `checks.yml` push in `deciding/`, the supplemental `workflow_run` in `hosted/`, and the `runner-shadow.yml` push in `shadow/`. Export the timestamped admission step named `Record skipped hosted attempt` with the heavy-job logs. The normal push must have successful tier, fast and deciding jobs and unscheduled suite and fixed jobs.

Supply the **independently approved Git blob ID** for `.github/workflows/runner-shadow-hosted.yml`. The local Git clone must contain the supplement's event revision and the tested landing. The reader checks the workflow blob at the event revision. The hosted admission log must identify the normal run ID, attempt and landed SHA. Every hosted and Mac heavy job must then show that landed SHA in its actual checkout step. A newer default-branch head on the supplemental event is valid when these checks pass.

```sh
python3 tools/runner_shadow.py --sha "$sha" --repo-tree "$clone" \
  --shadow-workflow .github/workflows/runner-shadow.yml --shadow-prefix "$shadow_prefix" \
  --shadow-runner "$runner_id:$runner_name" --shadow-group "$group_id" --shadow-label "$runner_label" \
  --hosted-supplement "$landing/hosted" --supplement-workflow-blob "$approved_workflow_blob" \
  "$landing/deciding" "$landing/shadow" > "$landing/comparison.json"
```

Include `--shadow-admission-job "$job_name"` when the approved Mac caller has a hosted admission job. The report records the deciding attempt separately and attributes the eight hosted suite jobs and fixed job to the supplement. The ordinary `checks.yml` result retains authority. The observation calculator can read this comparison and its three exact-attempt exports. A missing proof, mismatched checkout, or incomplete shard leaves the landing unqualified.

Both modes use the same suite and fixed-result readers. A hosted producer using the structured-receipt suite format needs its corresponding reader before it can qualify a landing. [Receipt format work](https://github.com/librationhq/platform/issues/1245)
