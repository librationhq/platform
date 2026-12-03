# Comparing a fast-only landing with a separately approved hosted supplement

Use this offline operator tool when the ordinary protected-main checks passed and skipped the eight-shard matrix and fixed database/console job. The normal push decides the landing. The supplemental hosted run supplies a same-commit heavy reference for the independent Mac comparison. This tool does not run in the installer or on the runner. For full normal hosted runs and the intentional failure and recovery, use `python3 road/runner/host-job/shadow_compare.py` with the [same projected evidence and arguments](runner_shadow.md) as `runner_shadow.py`. That command shares the current fixed parser with this supplement tool. For an offline copy of the updated comparator, keep `road/runner/host-job/shadow_compare.py`, `road/runner/host-job/evidence.py` and `road/scan.py` at their repository-relative paths alongside the three operator files in `tools/`.

## Original evidence

Use trusted sources for the landed squash SHA, a current protected-main tip, the separately approved Git **blob** for `.github/workflows/runner-shadow-hosted.yml`, the three expected run/attempt numbers and the enrolled runner IDs, names, group and label. Keep the tested tree, caller commit and first-parent history in a trusted local Git clone. A `workflow_run` can execute at a newer main commit. Its caller must be on that history, contain the approved blob and admit the precise deciding run, attempt and landing. Every heavy checkout must show the landing SHA.

In a new mode-0700 evidence directory, capture the original responses for each of the three roles. Use the existing authorized App wrapper in place of `gh`. The three exact-attempt endpoints below supply the original bytes. Run the commands once per role, setting `role` to `deciding`, `hosted` or `shadow` and setting `run` and `attempt` from the independent selection. Keep temporary download redirects and raw logs private.

```sh
set -eu
umask 077
out="$evidence/$role"
mkdir "$out"
api="repos/librationhq/platform/actions/runs/$run/attempts/$attempt"
gh api "$api" > "$out/run.json"
gh api "$api/jobs?per_page=100" > "$out/jobs.json"
if [ "$role" != deciding ]; then
  gh api "$api/logs" > "$out/logs-$run-$attempt.zip"
fi
```

The jobs response must contain its complete count on one page. The normal push's authenticated job and named step records establish its control verdict. Preserve the original hosted and Mac ZIPs promptly, while GitHub still supplies their numbered step files, and retain their hashes for independent replay. The reader opens original ZIP members in memory without extraction. It pairs each unique REST job name with a unique archive job stem, then selects required logs by their REST step number in that directory. GitHub's current archive spells `qualify / suite 1 of 8` as `qualify _ suite 1 of 8`. The aggregate filename ordinal carries no job ID. Hosted or Mac ZIPs with missing required numbered steps, unfamiliar job naming, duplicate members or ambiguous associations cannot support the comparison. Preserve the original responses for independent re-export. The local files alone cannot authenticate their download endpoint. [Exact attempt logs API](https://docs.github.com/en/rest/actions/workflow-runs#download-workflow-run-attempt-logs) · [Exact attempt jobs API](https://docs.github.com/en/rest/actions/workflow-jobs#list-jobs-for-a-workflow-run-attempt)

## Compare and observe

```sh
python3 tools/runner_shadow_supplement.py \
  --sha "$landed_sha" --protected-tip "$protected_main_tip" --repo-tree "$trusted_clone" \
  --supplement-workflow-blob "$approved_supplement_blob" \
  --deciding "$deciding_run/$deciding_attempt" --hosted "$hosted_run/$hosted_attempt" \
  --shadow "$shadow_run/$shadow_attempt" --shadow-prefix "$shadow_prefix" \
  --shadow-runner "$runner_id:$runner_name" --shadow-group "$group_id" --shadow-label "$label" \
  --shadow-admission-job "$mac_admission_name" "$evidence" > "$evidence/comparison.pending" &&
mv "$evidence/comparison.pending" "$evidence/comparison.json"
```

Use the exact shadow job prefix from the reviewed workflow and repeat `--shadow-runner` for other enrolled IDs. Omit `--shadow-admission-job` only when the caller has no such job. Run from the trusted operator checkout with a clean environment. Each run must have completed successfully. Its jobs must fit its creation, start and finish bounds. Required evidence comes from complete, timestamped UTF-8 records with an optional initial UTF-8 signature and LF or CRLF physical line endings in the named step. Un-timestamped continuation lines, including multi-line checkout parameters, carry no evidence and preserve their positions. The checkout command and its result must occupy adjacent records. The controlling tier and fast jobs must finish before the deciding verdict, the deciding run must finish before the supplement is created, and the heavy jobs must follow their own admission. Queue times come from job metadata. Push and merge times are separate measurements handled by the observation calculator.

Success emits one comparison in the protected observation schema. All eight shards must select the same ordered modules across their two workers, cover the Git tree and report matching per-module test totals. The outer unittest trailer supplies each worker's aggregate verdict and exception counts. Its skip and expected-failure counts cannot be assigned to individual modules. The fixed jobs compare the database oracle verdict and Vitest's aggregate file and test counts. The current parser preserves Vitest's `expected fail` as its own test count and requires zero ordinary failures for a successful fixed job. The protected comparison still requires the outer trailer to end its worker output. The hosted push on 2 December 2026 remains ineligible because one worker logged an additional record after its trailer. Receipt-only output lacking the outer trailer is also ineligible. [Hosted format example](https://github.com/librationhq/platform/actions/runs/46898124099/attempts/1) A missing, truncated, unsupported or different result exits nonzero and emits no comparison.

Supply the comparison, the same REST records and the independent protected landing/caller evidence to the existing observation calculator. It separately checks the approved Mac caller, reusable workflow and installation pins, and computes the window across all protected landings. Console-derived counts alone carry no qualification credit. [Count evidence](https://github.com/librationhq/platform/issues/1537) A single successful comparison establishes neither eligibility nor saved billable minutes. [Observation input and command](runner_observation.md)
