#!/usr/bin/env python3
"""road/landing_guard.py: what an orchestrator reads before it merges a pull request, after #959 lands (APPROVAL.md;
the description of #959, "the transition"). It reads GitHub and decides nothing for GitHub: it says LAND or HOLD.

    landing_guard.py road     --repo OWNER/NAME --head <40 hex> --squash-time ISO [--runs FILE]
    landing_guard.py approval --repo OWNER/NAME --head <40 hex> --author LOGIN [--statuses FILE]
    landing_guard.py land     (both: every argument of the two)

`road`: the `road` result that judged the head is the new deciding workflow's. The NEWEST check run named `road` on
the head (as GitHub's merge box takes the latest) must be the `road` job of a run of .github/workflows/road.yml under
pull_request_target, whose workflow run was CREATED after #959's squash commit (--squash-time), on its first attempt,
with an `approval` job among its jobs (only the new road.yml has one), concluded success; and no check run named
`road` from any other workflow may stand on the head. (Line B of the attack on #959 measured six cases; a guard that
reads only "the newest run started after the squash" lands four that must hold.)

`approval`: the head's newest `approval` status that counts (road/decide.py `approval`, the attack's own rule) is
success. `road` judges again only when the pull request changes, so a refusal set after a grant leaves an older
green `road`; this read stops the landing.

FILE: the API's answers as JSON, for a test or a record. `--runs`: a list of check runs, each {name, started_at,
completed_at, conclusion, run: {path, event, created_at, run_attempt, jobs: [names]}}. `--statuses`: GitHub's list
of the head's statuses. Without a FILE it reads them with `gh api` (read only; nothing is written). Exit 0: LAND;
1: HOLD, with the reason; 2: it could not read what it needs (that is a HOLD too). Standard library only; Python 3.12.
What it cannot see: a branch rule, the merge queue, a check from outside GitHub Actions (none is required)."""
import argparse, datetime, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import approval_status, decide  # noqa: E402  (whose approval counts, and the rule that reads it)

DECIDING = ".github/workflows/road.yml"


def when(text):
    """An ISO 8601 time (GitHub's `...Z` form included) -> an aware datetime."""
    t = datetime.datetime.fromisoformat(str(text).replace("Z", "+00:00"))
    if t.tzinfo is None:
        raise ValueError(f"a time without its zone: {text!r}")
    return t


def judged(runs, squash):
    """-> (lands, why) for the check runs named `road` on the head."""
    runs = [r for r in runs if r.get("name") == "road"]
    if not runs:
        return False, "no check run named `road` stands on the head"
    other = [r for r in runs if (r.get("run") or {}).get("path") != DECIDING
             or (r.get("run") or {}).get("event") != "pull_request_target"]
    if other:
        return False, (f"{len(other)} check run(s) named `road` from another workflow or event stand on the head: tell "
                       "the founder (only road.yml under pull_request_target may make it)")
    newest = max(runs, key=lambda r: (when(r["completed_at"]), when(r["started_at"])))
    run = newest["run"]
    if when(run["created_at"]) <= squash:
        return False, "the newest `road` came from a workflow run created before #959's squash: an old road judged it"
    if run.get("run_attempt") != 1:
        return False, "the newest `road` is a re-run (attempt > 1): it may be the old workflow's"
    if "approval" not in (run.get("jobs") or []):
        return False, "the newest `road`'s workflow run has no `approval` job: it is not the new road.yml"
    if newest.get("conclusion") != "success":
        return False, f"the newest `road` concluded {newest.get('conclusion')!r}"
    return True, "the newest `road` is the new road.yml's, created after the squash, first attempt, and it passed"


def approved(statuses, head, author):
    """-> (lands, why): the head's newest `approval` status that counts is success."""
    lands, words = decide.approval(True, statuses, approval_status.identity(), head, author)
    return lands, words


def gh(path, run=None):
    run = run or (lambda call: subprocess.run(call, capture_output=True, text=True))
    done = run(["gh", "api", path])
    if done.returncode != 0:
        raise RuntimeError(f"gh api {path}: could not read")
    return json.loads(done.stdout)


def fetch_runs(repo, head, run=None):
    """The check runs named `road` on the head, each with its workflow run (path, event, created, attempt, jobs)."""
    out = []
    for c in gh(f"repos/{repo}/commits/{head}/check-runs?check_name=road&filter=all&per_page=100", run)["check_runs"]:
        found = re.search(r"/actions/runs/(\d+)", str(c.get("details_url") or ""))
        wf = {}
        if found:
            w = gh(f"repos/{repo}/actions/runs/{found.group(1)}", run)
            jobs = gh(f"repos/{repo}/actions/runs/{found.group(1)}/attempts/{w.get('run_attempt')}/jobs?per_page=100", run)
            wf = {"path": w.get("path"), "event": w.get("event"), "created_at": w.get("created_at"),
                  "run_attempt": w.get("run_attempt"), "jobs": [j.get("name") for j in jobs.get("jobs", [])]}
        out.append({"name": c.get("name"), "started_at": c.get("started_at"), "completed_at": c.get("completed_at"),
                    "conclusion": c.get("conclusion"), "run": wf})
    return out


def _load(path):
    with open(path, encoding="utf-8") as fh:
        value = json.load(fh)
    if not isinstance(value, list):
        raise ValueError(f"{path} does not hold a list")
    return value


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("verb", choices=("road", "approval", "land"))
    for name in ("repo", "head", "squash-time", "author", "runs", "statuses"):
        ap.add_argument("--" + name, default="")
    a = ap.parse_args(argv)
    try:
        if not re.fullmatch(r"[0-9a-f]{40}", a.head) or not re.fullmatch(r"[\w.-]+/[\w.-]+", a.repo):
            raise ValueError("--head is 40 hex digits and --repo is OWNER/NAME")
        said, lands = [], True
        if a.verb in ("road", "land"):
            runs = _load(a.runs) if a.runs else fetch_runs(a.repo, a.head)
            ok, why = judged(runs, when(a.squash_time))
            lands, said = lands and ok, said + [f"road: {why}"]
        if a.verb in ("approval", "land"):
            statuses = _load(a.statuses) if a.statuses else gh(f"repos/{a.repo}/commits/{a.head}/statuses?per_page=100")
            ok, why = approved(statuses, a.head, a.author)
            lands, said = lands and ok, said + [f"approval: {why}"]
    except Exception as e:  # what cannot be read cannot land
        print(f"HOLD: landing_guard.py could not read what it needs ({type(e).__name__}: {decide.shown(e)})")
        return 2
    print(("LAND" if lands else "HOLD") + "\n" + "\n".join(decide.shown(line) for line in said))
    return 0 if lands else 1


if __name__ == "__main__":
    sys.exit(main())
