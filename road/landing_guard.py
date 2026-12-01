#!/usr/bin/env python3
"""road/landing_guard.py: what an orchestrator reads before it merges a pull request, after #959 lands (APPROVAL.md;
the description of #959, "the transition"). It reads GitHub and decides nothing for GitHub: it says LAND or HOLD.
RUN IT WITH A READ-ONLY TOKEN (`GH_TOKEN` of a token that may only read): it writes nothing, and a token that can
write statuses is the unbound mode's whole weakness (line B, second attack).

    GH_TOKEN=<a read-only token> landing_guard.py road --repo OWNER/NAME --head <40 hex> --squash-time ISO [--runs FILE]
    landing_guard.py approval --repo OWNER/NAME --head <40 hex> --author LOGIN [--statuses FILE]
    landing_guard.py land     (both: every argument of the two)

`road`: the `road` result that judged the head is the new deciding workflow's. The NEWEST check run named `road` on
the head (as GitHub's merge box takes the latest) must be GitHub Actions' own (its `app`), the `road` job of a run
of .github/workflows/road.yml under pull_request_target (the run is found by the check run's CHECK SUITE, never by
a URL its creator chose), whose workflow run was CREATED after #959's squash commit (--squash-time), on its first
attempt, with an `approval` job among its jobs (only the new road.yml has one), concluded success; and no check
run named `road` from any other app, workflow or event may stand on the head. (Line B measured these cases.)

`approval`: the head's newest `approval` status that counts (road/decide.py `approval`, the attack's own rule) is
success. `road` judges again only when the pull request changes, so a refusal set after a grant leaves an older
green `road`; this read stops the landing.

`land`: `road`, then, only when that run's `approval` job SUCCEEDED (the tier asked for an approval), `approval`.
When the job was skipped (the tier asked for none) no status is needed; any other conclusion holds.

FILE: the API's answers as JSON, for a test or a record. `--runs`: a list of check runs, each {name, app,
started_at, completed_at, conclusion, run: {path, event, created_at, run_attempt, jobs: [{name, conclusion}]}}.
`--statuses`: GitHub's list of the head's statuses. Without a FILE it reads them with `gh api` (read only), every
page; a list longer than what it read is not read as whole. Exit 0: LAND; 1: HOLD, with the reason; 2: it could not
read what it needs (that is a HOLD too). Standard library only; Python 3.12.
What it cannot see: a branch rule, the merge queue, a check from outside GitHub Actions (none is required)."""
import argparse, datetime, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import approval_status, decide  # noqa: E402  (whose approval counts, and the rule that reads it)

DECIDING = ".github/workflows/road.yml"
ACTIONS = "github-actions"  # the app of a check run that a GitHub Actions job made


def when(text):
    """An ISO 8601 time (GitHub's `...Z` form included) -> an aware datetime."""
    t = datetime.datetime.fromisoformat(str(text).replace("Z", "+00:00"))
    if t.tzinfo is None:
        raise ValueError(f"a time without its zone: {text!r}")
    return t


def judged(runs, squash):
    """-> (lands, why, the approval job's conclusion) for the check runs named `road` on the head."""
    runs = [r for r in runs if r.get("name") == "road"]
    if not runs:
        return False, "no check run named `road` stands on the head", None
    other = [r for r in runs if r.get("app") != ACTIONS or (r.get("run") or {}).get("path") != DECIDING
             or (r.get("run") or {}).get("event") != "pull_request_target"]
    if other:
        return False, (f"{len(other)} check run(s) named `road` from another app, workflow or event stand on the head: "
                       "tell the founder (only road.yml under pull_request_target may make it)"), None
    newest = max(runs, key=lambda r: (when(r["completed_at"]), when(r["started_at"])))
    run = newest["run"]
    jobs = {j.get("name"): j.get("conclusion") for j in run.get("jobs") or [] if isinstance(j, dict)}
    if when(run["created_at"]) <= squash:
        return False, "the newest `road` came from a workflow run created before #959's squash: an old road judged it", None
    if run.get("run_attempt") != 1:
        return False, "the newest `road` is a re-run (attempt > 1): it may be the old workflow's", None
    if "approval" not in jobs:
        return False, "the newest `road`'s workflow run has no `approval` job: it is not the new road.yml", None
    if newest.get("conclusion") != "success":
        return False, f"the newest `road` concluded {newest.get('conclusion')!r}", None
    if jobs["approval"] not in ("success", "skipped"):
        return False, f"the new road's `approval` job concluded {jobs['approval']!r}", None
    return True, "the newest `road` is the new road.yml's, created after the squash, first attempt, and it passed", \
        jobs["approval"]


def approved(statuses, head, author):
    """-> (lands, why): the head's newest `approval` status that counts is success."""
    return decide.approval(True, statuses, approval_status.identity(), head, author)


def gh(path, run=None):
    run = run or (lambda call: subprocess.run(call, capture_output=True, text=True))
    done = run(["gh", "api", path])
    if done.returncode != 0:
        raise RuntimeError(f"gh api {path}: could not read")
    return json.loads(done.stdout)


def _whole(body, key, path):
    """The list under `key` of a paged answer, refused when the answer says it holds more than it gave."""
    items = body.get(key) or []
    if not isinstance(body.get("total_count"), int) or body["total_count"] > len(items):
        raise RuntimeError(f"{path}: {body.get('total_count')} in all, {len(items)} read: not read as whole")
    return items


def fetch_runs(repo, head, run=None):
    """The check runs named `road` on the head, each with its app and its workflow run (found by the check suite):
    path, event, created, attempt, and its jobs with their conclusions."""
    out = []
    path = f"repos/{repo}/commits/{head}/check-runs?check_name=road&filter=all&per_page=100"
    for c in _whole(gh(path, run), "check_runs", path):
        wf = {}
        suite = (c.get("check_suite") or {}).get("id")
        if suite is not None:
            rpath = f"repos/{repo}/actions/runs?check_suite_id={int(suite)}&per_page=100"
            runs = _whole(gh(rpath, run), "workflow_runs", rpath)
            if len(runs) == 1:
                w = runs[0]
                jpath = f"repos/{repo}/actions/runs/{int(w['id'])}/attempts/{int(w.get('run_attempt') or 1)}/jobs?per_page=100"
                jobs = _whole(gh(jpath, run), "jobs", jpath)
                wf = {"path": w.get("path"), "event": w.get("event"), "created_at": w.get("created_at"),
                      "run_attempt": w.get("run_attempt"),
                      "jobs": [{"name": j.get("name"), "conclusion": j.get("conclusion")} for j in jobs]}
        out.append({"name": c.get("name"), "app": (c.get("app") or {}).get("slug"), "started_at": c.get("started_at"),
                    "completed_at": c.get("completed_at"), "conclusion": c.get("conclusion"), "run": wf})
    return out


def fetch_statuses(repo, head, run=None):
    """Every page of the head's statuses (GitHub lists them newest first, 100 to a page)."""
    out = []
    for page in range(1, 11):
        got = gh(f"repos/{repo}/commits/{head}/statuses?per_page=100&page={page}", run)
        if not isinstance(got, list):
            raise RuntimeError("the statuses are not a list")
        out += got
        if len(got) < 100:
            return out
    raise RuntimeError("more than 1,000 statuses on the head: not read as whole")


def _load(path):
    with open(path, encoding="utf-8") as fh:
        value = json.load(fh)
    if not isinstance(value, list):
        raise ValueError(f"{path} does not hold a list")
    return value


def main(argv=None, run=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("verb", choices=("road", "approval", "land"))
    for name in ("repo", "head", "squash-time", "author", "runs", "statuses"):
        ap.add_argument("--" + name, default="")
    a = ap.parse_args(argv)
    try:
        if not re.fullmatch(r"[0-9a-f]{40}", a.head) or not re.fullmatch(r"[\w.-]+/[\w.-]+", a.repo):
            raise ValueError("--head is 40 hex digits and --repo is OWNER/NAME")
        said, lands, asked = [], True, a.verb == "approval"
        if a.verb in ("road", "land"):
            runs = _load(a.runs) if a.runs else fetch_runs(a.repo, a.head, run)
            ok, why, job = judged(runs, when(a.squash_time))
            lands, said = lands and ok, said + [f"road: {why}"]
            if a.verb == "land" and ok:
                if job == "success":
                    asked = True
                elif job == "skipped":
                    said.append("approval: the new road's `approval` job was skipped (the tier asked for none): none needed")
                else:
                    lands, said = False, said + [f"approval: the new road's `approval` job concluded {job!r}"]
        if asked and lands:
            statuses = _load(a.statuses) if a.statuses else fetch_statuses(a.repo, a.head, run)
            ok, why = approved(statuses, a.head, a.author)
            lands, said = lands and ok, said + [f"approval: {why}"]
    except Exception as e:  # what cannot be read cannot land
        print(f"HOLD: landing_guard.py could not read what it needs ({type(e).__name__}: {decide.shown(e)})")
        return 2
    print(("LAND" if lands else "HOLD") + "\n" + "\n".join(decide.shown(line) for line in said))
    return 0 if lands else 1


if __name__ == "__main__":
    sys.exit(main())
