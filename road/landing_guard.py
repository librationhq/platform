#!/usr/bin/env python3
"""road/landing_guard.py: what an orchestrator reads before it merges a pull request, after #959 lands (APPROVAL.md;
the description of #959, "the transition"). It reads GitHub and decides nothing for GitHub: it says LAND or HOLD.
RUN IT WITH A READ-ONLY TOKEN (`GH_TOKEN` of a token that may only read): it writes nothing, and a token that can
write statuses is the unbound mode's whole weakness (line B, second attack).

    GH_TOKEN=<a read-only token> landing_guard.py road --repo OWNER/NAME --head <40 hex> --squash-time ISO [--runs FILE]
    landing_guard.py approval --repo OWNER/NAME --head <40 hex> --author LOGIN [--statuses FILE]
    landing_guard.py land     (both: every argument of the two)
    landing_guard.py checkout --repo OWNER/NAME --run ID --main <40 hex> --head <40 hex> --tree <40 hex> [--answers FILE]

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

`checkout` (the checks batch, the founder's answer 24 of 1 December 2026): every job of checks.yml prints, first, one
notice `checkout-published` naming the commit it checked out, that commit's parents and its tree. This reads them back
for run ID of the head and says LAND (exit 0) only when ALL of these hold:
  (a) run ID is .github/workflows/checks.yml's, event pull_request, completed, success, on the head;
  (b) every check run named `checks` on the head (filter=all, read whole) is GitHub Actions' and belongs, by its CHECK
      SUITE, to a pull_request run of .github/workflows/checks.yml; none is pending; the newest by its start is run ID's;
  (c) the run's latest attempt lists `tier`, `fast` and `checks`, each concluded success;
  (d) for every job of that attempt that concluded success (its check run named by the last part of its
      `check_run_url`, digits only, never a URL a check run's creator chose): the annotations read are as many as the
      check run's `output.annotations_count`, that count is below CAP, exactly one annotation reads as a publication
      (a title that is `checkout-published` trimmed and in any letter case, or a message holding `commit=` or `tree=`),
      and it is a notice titled exactly `checkout-published` of the exact form;
  (e) all the publications name one commit C, whose parents are exactly [main's tip, the head] and whose tree is T;
  (f) GitHub's record of C (git/commits) has those parents and that tree;
  (g) the tree id of .github/workflows in T is the one in main's tree (a folder missing on either side differs).
When (a) to (f) hold and (g) does not: exit 3, the self-attestation sentence: a change to .github/workflows/ is its
own word (every workflow of the merge runs on the same event, and a workflow a same-repository pull request adds can
ask for more than `contents: read`; whether that token could write this run's check runs is not verified). Any of (a)
to (f) failing: HOLD, exit 1, one sentence per failing job and field. A merge_group run is refused with its own
sentence (its rule belongs to the queue's part two). What it cannot read whole: exit 2. The publication is only as
honest as the runner that printed it.

FILE: the API's answers as JSON, for a test or a record. `--answers` (checkout): one object, {API path: answer}, as a
record keeps GitHub's answers; a path it lacks cannot be read. `--runs`: a list of check runs, each {name, app,
started_at, completed_at, conclusion, run: {path, event, created_at, run_attempt, jobs: [{name, conclusion}]}}.
`--statuses`: GitHub's list of the head's statuses. Without a FILE it reads them with `gh api` (read only), every
page; a list longer than what it read is not read as whole. Exit 0: LAND; 1: HOLD, with the reason; 2: it could not
read what it needs (that is a HOLD too);
3 (`checkout` only): the publications are the change's own word. Standard library only; Python 3.12.
What it cannot see: a branch rule, the merge queue, a check from outside GitHub Actions (none is required)."""
import argparse, datetime, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import approval_status, decide  # noqa: E402  (whose approval counts, and the rule that reads it)

DECIDING = ".github/workflows/road.yml"
ACTIONS = "github-actions"  # the app of a check run that a GitHub Actions job made
CHECKS = ".github/workflows/checks.yml"
PUBLISHED = "checkout-published"
# CAP: the most annotations GitHub keeps for one job. Source: GitHub's documentation of workflow commands and their
# limits (10 warning and 10 error annotations a step, 50 annotations a job), not read in this session; the rehearsal
# (S10) confirms or corrects it. A job at the cap may have lost an annotation, so its word is not taken.
CAP = 50
FORM = re.compile(r"commit=([0-9a-f]{40}) parents=((?:[0-9a-f]{40}(?:,[0-9a-f]{40})*)?) tree=([0-9a-f]{40})")
# The words of `checkout`, each written once.
LAND_CHECKOUT = ("checkout: every job of checks run {run} (attempt {a}) that succeeded published one checkout, all of "
                 "commit `{c}`, whose parents are main's tip `{m}` and the head `{h}` and whose tree is the integration's "
                 "`{t}`; GitHub's record of that commit agrees.")
SELF_ATTESTED = ("checkout: the publications match, but this landing changes .github/workflows/, where the workflow that "
                 "publishes them lives, so they are this change's own word: the independent checkout receipt decides.")
MERGE_GROUP = ("checkout: run {run} is a merge_group run: this reader judges pull_request runs only; the rule for a merge "
               "group's candidate belongs to the queue's part two.")
RUN_FILE = "checkout: run {run} is not a run of .github/workflows/checks.yml (its workflow file: {x})."
RUN_EVENT = "checkout: run {run} was not started by a pull_request event (its event: {x})."
RUN_STATUS = "checkout: run {run} has not completed (its status: {x})."
RUN_CONCLUSION = "checkout: run {run} did not conclude success (its conclusion: {x})."
RUN_HEAD = "checkout: run {run} did not test the head `{h}` (its head: {x})."
CHECKS_NONE = "checkout: no check run named `checks` stands on the head `{h}`."
CHECKS_FOREIGN = ("checkout: {k} check run(s) named `checks` on the head are not GitHub Actions' own, from a pull_request "
                  "run of .github/workflows/checks.yml.")
CHECKS_PENDING = "checkout: {k} check run(s) named `checks` on the head have not completed."
CHECKS_NEWEST = "checkout: the newest check run named `checks` on the head, by its start, is not run {run}'s."
JOB_MISSING = "checkout: the latest attempt ({a}) of run {run} has no job named {job}."
JOB_FAILED = "checkout: job {job} of the latest attempt ({a}) concluded {x}, not success."
PUB_NONE = "checkout: job {job} succeeded and published no checkout."
PUB_MANY = "checkout: job {job} carries {k} annotations that read as a publication; exactly one may."
PUB_FORM = ("checkout: job {job}'s publication is not a notice titled checkout-published of the form commit=<40 hex> "
            "parents=<40 hex>,... tree=<40 hex>.")
PUB_CAP = ("checkout: job {job} carries {k} annotations, at or above GitHub's cap of {cap} for one job: an annotation may "
           "have been dropped.")
PUB_PARENTS = "checkout: job {job} published a commit whose parents are {x}, not main's tip `{m}` and the head `{h}`."
PUB_TREE = "checkout: job {job} published the tree {x}, not the integration's `{t}`."
PUB_COMMITS = "checkout: the jobs published {k} different commits, so they did not all check out one."
RECORD_PARENTS = ("checkout: GitHub's record of the published commit `{c}` has the parents {x}, not main's tip `{m}` and the "
                  "head `{h}`.")
RECORD_TREE = "checkout: GitHub's record of the published commit `{c}` has the tree {x}, not the integration's `{t}`."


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


def _reads_as_published(note):
    """An annotation that reads as a publication: its title, trimmed, is `checkout-published` in any letter case, or
    its message holds `commit=` or `tree=`."""
    message = str(note.get("message") or "")
    return str(note.get("title") or "").strip().lower() == PUBLISHED or "commit=" in message or "tree=" in message


def _annotations(repo, cid, run):
    """Every annotation of a check run, page by page (100 to a page), and its `output.annotations_count`."""
    body = gh(f"repos/{repo}/check-runs/{cid}", run)
    count = (body.get("output") or {}).get("annotations_count")
    if not isinstance(count, int) or isinstance(count, bool):
        raise RuntimeError(f"check run {cid}: no annotations_count")
    notes = []
    for page in range(1, 11):
        got = gh(f"repos/{repo}/check-runs/{cid}/annotations?per_page=100&page={page}", run)
        if not isinstance(got, list):
            raise RuntimeError(f"check run {cid}: its annotations are not a list")
        notes += got
        if len(got) < 100:
            break
    else:
        raise RuntimeError(f"check run {cid}: more than 1,000 annotations: not read as whole")
    if len(notes) != count or not all(isinstance(n, dict) for n in notes):
        raise RuntimeError(f"check run {cid}: {count} annotations counted, {len(notes)} read: not read as whole")
    return notes


def _workflows(repo, tree, run):
    """The tree id of .github/workflows in a tree, walked one folder at a time; None when either folder is missing."""
    sha = tree
    for name in (".github", "workflows"):
        body = gh(f"repos/{repo}/git/trees/{sha}", run)
        if body.get("truncated") is not False or not isinstance(body.get("tree"), list):
            raise RuntimeError(f"tree {decide.shown(sha)}: not read as whole")
        found = [e for e in body["tree"] if isinstance(e, dict) and e.get("path") == name and e.get("type") == "tree"]
        if len(found) != 1:
            return None
        sha = found[0].get("sha")
    return sha


def checkout(repo, run_id, main, head, tree, run=None):
    """-> (exit code, the lines to print): 0 LAND, 1 HOLD, 3 the publications are the change's own word. Raises when
    something cannot be read whole (the caller's exit 2)."""
    shown, r = decide.shown, f"repos/{repo}"
    wf = gh(f"{r}/actions/runs/{run_id}", run)
    if wf.get("event") == "merge_group":
        return 1, ["HOLD", MERGE_GROUP.format(run=run_id)]
    said = [words.format(run=run_id, h=head, x=shown(wf.get(field))) for field, words, ok in (
        ("path", RUN_FILE, CHECKS), ("event", RUN_EVENT, "pull_request"), ("status", RUN_STATUS, "completed"),
        ("conclusion", RUN_CONCLUSION, "success"), ("head_sha", RUN_HEAD, head)) if wf.get(field) != ok]
    if said:  # (a)
        return 1, ["HOLD"] + said
    attempt = wf.get("run_attempt")
    if not isinstance(attempt, int) or isinstance(attempt, bool) or attempt < 1:
        raise RuntimeError("the run's attempt is not a number")
    cpath = f"{r}/commits/{head}/check-runs?check_name=checks&filter=all&per_page=100"
    checks = [c for c in _whole(gh(cpath, run), "check_runs", cpath) if isinstance(c, dict) and c.get("name") == "checks"]
    if not checks:  # (b)
        said.append(CHECKS_NONE.format(h=head))
    else:
        foreign, pending, owners = 0, 0, []
        for c in checks:
            suite, owner = (c.get("check_suite") or {}).get("id"), None
            if (c.get("app") or {}).get("slug") == ACTIONS and isinstance(suite, int) and not isinstance(suite, bool):
                spath = f"{r}/actions/runs?check_suite_id={suite}&per_page=100"
                runs = _whole(gh(spath, run), "workflow_runs", spath)
                if len(runs) == 1 and runs[0].get("path") == CHECKS and runs[0].get("event") == "pull_request":
                    owner = runs[0].get("id")
            foreign += owner is None
            pending += c.get("status") != "completed"
            owners.append((when(c["started_at"]), owner))
        newest = max(start for start, _owner in owners)
        said += [CHECKS_FOREIGN.format(k=foreign)] * bool(foreign) + [CHECKS_PENDING.format(k=pending)] * bool(pending)
        if any(owner != run_id for start, owner in owners if start == newest):
            said.append(CHECKS_NEWEST.format(run=run_id))
    jpath = f"{r}/actions/runs/{run_id}/attempts/{attempt}/jobs?per_page=100"
    jobs = [j for j in _whole(gh(jpath, run), "jobs", jpath) if isinstance(j, dict)]
    for name in ("tier", "fast", "checks"):  # (c)
        mine = [j for j in jobs if j.get("name") == name]
        said += [JOB_MISSING.format(a=attempt, run=run_id, job=shown(name))] * (not mine)
        said += [JOB_FAILED.format(job=shown(name), a=attempt, x=shown(j.get("conclusion"))) for j in mine
                 if j.get("conclusion") != "success"]
    published = []
    for j in jobs:  # (d), (e)
        if j.get("conclusion") != "success":
            continue
        name, part = shown(j.get("name")), str(j.get("check_run_url") or "").rsplit("/", 1)[-1]
        if not re.fullmatch(r"[0-9]+", part):
            raise RuntimeError(f"job {name}: its check run cannot be named")
        notes = _annotations(repo, int(part), run)
        if len(notes) >= CAP:
            said.append(PUB_CAP.format(job=name, k=len(notes), cap=CAP))
            continue
        reads = [n for n in notes if _reads_as_published(n)]
        if len(reads) != 1:
            said.append(PUB_MANY.format(job=name, k=len(reads)) if reads else PUB_NONE.format(job=name))
            continue
        note = reads[0]
        found = (FORM.fullmatch(str(note.get("message"))) if note.get("annotation_level") == "notice"
                 and note.get("title") == PUBLISHED else None)
        if not found:
            said.append(PUB_FORM.format(job=name))
            continue
        c, parents, t = found.group(1), found.group(2).split(",") if found.group(2) else [], found.group(3)
        published.append(c)
        if parents != [main, head]:
            said.append(PUB_PARENTS.format(job=name, x=shown(",".join(parents)), m=main, h=head))
        if t != tree:
            said.append(PUB_TREE.format(job=name, x=shown(t), t=tree))
    if len(set(published)) > 1:
        said.append(PUB_COMMITS.format(k=len(set(published))))
    if said:
        return 1, ["HOLD"] + said
    if not published:
        raise RuntimeError("no job published a checkout")
    c = published[0]
    record = gh(f"{r}/git/commits/{c}", run)  # (f)
    parents = [p.get("sha") if isinstance(p, dict) else p for p in record.get("parents") or []]
    if parents != [main, head]:
        said.append(RECORD_PARENTS.format(c=c, x=shown(",".join(map(str, parents))), m=main, h=head))
    if (record.get("tree") or {}).get("sha") != tree:
        said.append(RECORD_TREE.format(c=c, x=shown((record.get("tree") or {}).get("sha")), t=tree))
    if said:
        return 1, ["HOLD"] + said
    main_tree = (gh(f"{r}/git/commits/{main}", run).get("tree") or {}).get("sha")  # (g)
    if not isinstance(main_tree, str) or not re.fullmatch(r"[0-9a-f]{40}", main_tree):
        raise RuntimeError("main's tree cannot be read")
    ours, mains = _workflows(repo, tree, run), _workflows(repo, main_tree, run)
    if ours is None or ours != mains:
        return 3, [SELF_ATTESTED]
    return 0, ["LAND", LAND_CHECKOUT.format(run=run_id, a=attempt, c=c, m=main, h=head, t=tree)]


def served(path):
    """The `run` seam over a FILE of GitHub's answers, {API path: answer}: a path it lacks is refused."""
    with open(path, encoding="utf-8") as fh:
        answers = json.load(fh)
    if not isinstance(answers, dict):
        raise ValueError(f"{path} does not hold an object")
    return lambda call: subprocess.CompletedProcess(call, 0 if call[-1] in answers else 1,
                                                    stdout=json.dumps(answers.get(call[-1])))


def _load(path):
    with open(path, encoding="utf-8") as fh:
        value = json.load(fh)
    if not isinstance(value, list):
        raise ValueError(f"{path} does not hold a list")
    return value


def main(argv=None, run=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("verb", choices=("road", "approval", "land", "checkout"))
    for name in ("repo", "head", "squash-time", "author", "runs", "statuses", "run", "main", "tree", "answers"):
        ap.add_argument("--" + name, default="")
    a = ap.parse_args(argv)
    try:
        if not re.fullmatch(r"[0-9a-f]{40}", a.head) or not re.fullmatch(r"[\w.-]+/[\w.-]+", a.repo):
            raise ValueError("--head is 40 hex digits and --repo is OWNER/NAME")
        if a.verb == "checkout":
            if not re.fullmatch(r"[0-9]+", a.run) or not all(re.fullmatch(r"[0-9a-f]{40}", x) for x in (a.main, a.tree)):
                raise ValueError("--run is a number, and --main and --tree are 40 hex digits")
            code, lines = checkout(a.repo, int(a.run), a.main, a.head, a.tree, served(a.answers) if a.answers else run)
            print("\n".join(lines))
            return code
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
