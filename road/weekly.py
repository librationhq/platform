#!/usr/bin/env python3
"""road/weekly.py: the road, measured for one week. One page under 60 lines.
Exit 1 if a tripwire fired or 2 if required GitHub evidence could not be read.

    weekly.py                          the last whole week (Monday to Sunday, UTC)
    weekly.py --end 2026-11-16         the week that ends before that day (00:00 UTC)
    weekly.py --weeks 4 --out DIR      four weeks, oldest first; each page (and its table of landings) kept in DIR
    weekly.py --data FILE              also keep what was read, cut down to the fields used (no person's login)
    weekly.py --from FILE              compute from such a file: no call
    weekly.py --compute-credit FILE    add the billing owner's dated, account-wide compute credit reading
    weekly.py --functional-since YYYY-MM-DD  explicit first active UTC day for historical readings
    weekly.py --self-test              the arithmetic and the tripwires on a small made-up week: no call

WHAT IS READ (reads only; `gh api`): merged pull requests and their commits, reviews and changed files (GraphQL);
workflow runs by creation date (REST list); the jobs and commit statuses of the runs' commits (GraphQL queries,
40 commits a call); the test source on main as each week ended (distinct blobs in batches). Extra file pages
are read for landings with more than 100 changed files. No call per run.

DEFINITIONS
  landing            a pull request merged into main inside the week (by its merge time)
  lines and files    lines are GitHub's additions and deletions for each pull request. Files count only change
                     types ADDED and DELETED. Weekly totals sum the landings. Old readings may lack these counts
  hours              from the pull request's opening to its merge
  commits after      commits of the pull request, as merged, dated after its opening (a commit that a force-push
                     replaced is not seen)
  runs               workflow runs on the landing's branch up to its merge, on its merge group, and on main at its
                     merge commit
  runner-minutes     the sum over those runs' jobs of (finished - started). GitHub bills each job rounded up; this
                     is not rounded. Only the latest attempt of a re-run job is seen
  reverted           a later merged pull request titled `Revert "..."` that names this one's number or title
  needed him         the landing carries an approving review by a person (not an App). Before the reform agents
                     acted under his own sign-in, so GitHub cannot show what needed him: the number reads 0
  needed attack      a commit of the landing carries the commit status `attack`, or the `attack` job of the `road`
                     workflow ran on its head (new road only)
  attack verdicts    the landing's commits that carry an `attack` status (GitHub shows the newest per commit here)
  attack overdue     a landing that needed attack whose landed head commit carries no `attack` status in state
                     success one day after it merged: the attack owed after the merge is late, or the change
                     merged while its verdict was still pending. Each landing is judged once, on the page of the
                     week in which its day runs out. Whose status counts (road/attack_identity.toml) is NOT read:
                     any creator's success counts here
  red main           a run of a suite workflow on a push to main that ended failure, timed_out, cancelled or
                     startup_failure, OR that was re-run (GitHub lists only the last attempt, so a run on main with
                     an attempt above 1 was red once, even if it reads green now); "reverted" if a revert merged
                     within the limit after it ended (for a re-run: at any time from its start to the limit after)
  slowest job        per successful run of a suite workflow, its longest job; the page shows the median and the worst
  expected failures  documented marks on main at the end of the week, counted once per defining test method
  daily functional   an optional 03:37 UTC schedule for fixed fictional front-door tests. Each active slot has one
                     day to get a successful functional job on main. The page carries the slot when its deadline
                     falls in the week. Each UTC slot counts once even if several runs were created. A created run
                     shows that GitHub accepted the schedule. A job's start and finish provide distinct evidence.
                     The default records workflow registration and the first GitHub-recorded landing on main.
                     The first eligible slot starts at or after both timestamps, even without a workflow run.
                     A disabled workflow still owes its due slots in the absence of an authorized pause boundary.

Standard library only. A fresh reading uses the road's Python 3.12 toolchain.
Saved input and --self-test also run on Python 3.9 or newer."""
import argparse, datetime, hashlib, json, os, re, statistics, subprocess, sys
from decimal import Decimal

# ---- THE TRIPWIRES (root's first values). A tripwire fires when its number is OVER its limit. ----
TRIPWIRES = {
    "attack_hours":   6,     # median hours from opened to merged, for a landing that needed attack
    "attack_rounds":  2,     # median attack verdicts on a landing that needed attack
    "red_main_min":   30,    # a red main must be reverted within this many minutes
    "slowest_job":    10,    # minutes: the median, over the week's suite runs, of the run's slowest job
    "wall_approvals": 3,     # approvals asked of the founder in the week
    "attack_overdue": 0,     # landings that needed attack with no `attack` success on the landed head a day after
}
SUITE_WORKFLOWS = ("checks", "ai-code-gates")   # the new road's workflow that runs the suite, and today's
ATTACK_DUE = datetime.timedelta(days=1)        # how long after its merge a landing may stand without its attack
RED = ("failure", "timed_out", "cancelled", "startup_failure")   # how a run on main ends when main is red
FUNCTIONAL_WORKFLOW = ".github/workflows/daily-functional.yml"
FUNCTIONAL_JOB = "functional-checks"
FUNCTIONAL_UTC = datetime.time(3, 37, tzinfo=datetime.timezone.utc)
ONE_DAY = datetime.timedelta(days=1)
LEAD_DAYS = 14                                  # runs older than this before the first week are not read

COMPUTE_CREDIT_LIMIT = 80
CREDIT_SNAPSHOT_HELP = """The owner supplies the billing account's total included compute credit and
credit used month to date in USD. This includes eligible Actions and cloud
sandbox compute or memory. Runner minutes and billed overages are separate.

Run road/weekly.py --compute-credit FILE. Example owner file
  {"kind": "github-included-compute-credit-usd", "billing_account": "example-billing",
   "billing_month": "2026-06", "as_of": "2026-06-01T10:00:00Z",
   "used_usd": "83.00", "included_usd": "100.00"}

Take the reading before running the report. Pass the same file again when using --from.
The latest full week uses the billing month and time of the GitHub reading.
Earlier or custom pages use the end of the covered dates as the cutoff and
the billing month immediately before it. Billing months start at midnight UTC.
The owner reading must be at or before that page's cutoff and within 24 hours to show
current utilization. An older reading from the same month still alerts if it reached 80%.
"""

REPO = os.environ.get("ENACT_REPO", "librationhq/platform")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import expected_failures  # noqa: E402

CALLS = 0


def github_instant(value, delta=datetime.timedelta(0)):
    """UTC datetime and sub-microsecond digits, ordered together without rounding."""
    match = re.fullmatch(r"(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2})(?:\.(\d+))?(Z|[+-]\d{2}:\d{2})",
                         value, re.ASCII | re.IGNORECASE) if isinstance(value, str) else None
    if not match:
        raise ValueError("GitHub timestamp requires a date, time and UTC offset")
    second, fraction, offset = match.groups()
    fraction = fraction or ""
    moment = datetime.datetime.strptime(second.upper() + offset.upper(), "%Y-%m-%dT%H:%M:%S%z")
    moment = moment.replace(microsecond=int(fraction[:6].ljust(6, "0")))
    try:
        return moment.astimezone(datetime.timezone.utc) + delta, fraction[6:].rstrip("0")
    except OverflowError as error:
        raise ValueError("GitHub timestamp is outside the supported UTC range") from error


def T(value):
    """Calendar calculations at datetime precision."""
    return github_instant(value)[0] if value else None


def instant_text(instant):
    moment, tail = instant
    second = moment.replace(tzinfo=None, microsecond=0).isoformat()
    fraction = (f"{moment.microsecond:06d}" + tail).rstrip("0")
    return second + ("." + fraction if fraction else "") + "Z"


def gh(args, what):
    global CALLS
    CALLS += 1
    logs = os.path.join(os.path.dirname(HERE), "logs")
    if os.path.isdir(logs):
        with open(os.path.join(logs, "api-calls.log"), "a", encoding="utf-8") as fh:
            fh.write(f"{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\tweekly.py\t{what}\n")
    done = subprocess.run(["gh", "api"] + args, capture_output=True, text=True)
    if done.returncode != 0:
        raise RuntimeError(f"GitHub could not be read ({what}): {done.stderr.strip()[:200]}")
    return json.loads(done.stdout)


def graphql(query, what):
    if re.search(r"\bmutation\b", query):
        raise RuntimeError("this program only reads")
    out = gh(["graphql", "-f", "query=" + query], "GRAPHQL-QUERY\t" + what)
    if out.get("errors") and not out.get("data"):
        raise RuntimeError(f"GitHub refused the query ({what}): {json.dumps(out['errors'])[:200]}")
    return out["data"]


# ---------------------------------------------------------------- reading

def key(title):
    return hashlib.sha256(re.sub(r"\W+", " ", title or "").strip().lower().encode()).hexdigest()[:16]


FILE_PAGE = "pageInfo{hasNextPage endCursor} nodes{changeType}"


def file_counts(owner, name, pr):
    number, files = pr["number"], pr["files"]
    statuses, cursors = [], set()
    while files is not None and files["nodes"] is not None:
        statuses.extend(n["changeType"] for n in files["nodes"] if n is not None)
        page = files["pageInfo"]
        if not page["hasNextPage"]:
            if len(statuses) == pr["changedFiles"]:
                return statuses.count("ADDED"), statuses.count("DELETED")
            break
        cursor = page["endCursor"]
        if not cursor or cursor in cursors:
            break
        cursors.add(cursor)
        q = ('query{repository(owner:"%s",name:"%s"){pullRequest(number:%d){files(first:100, after:%s){%s}}}}'
             % (owner, name, number, json.dumps(cursor), FILE_PAGE))
        next_pr = graphql(q, f"changed files of pull request #{number}")["repository"]["pullRequest"]
        files = next_pr["files"] if next_pr else None
    raise RuntimeError(f"GitHub did not return a complete file list for pull request #{number}")


def fetch(start, end):
    """Everything the pages need for [start, end), cut down to the fields used. No person's login is kept."""
    owner, name = REPO.split("/")
    prs, after = [], None
    while True:
        q = ('query{repository(owner:"%s",name:"%s"){pullRequests(first:50%s,states:MERGED,baseRefName:"main",'
             'orderBy:{field:UPDATED_AT,direction:DESC}){pageInfo{hasNextPage endCursor} nodes{number title bodyText '
             'createdAt mergedAt updatedAt headRefName headRefOid mergeCommit{oid} '
             'additions deletions changedFiles files(first:100){%s} '
             'commits(first:100){totalCount nodes{commit{oid committedDate}}} '
             'reviews(first:40){nodes{state author{__typename ... on Bot{login}}}}}}}}'
             % (owner, name, ', after:"%s"' % after if after else "", FILE_PAGE))
        page = graphql(q, f"merged pull requests, page {len(prs) // 50 + 1}")["repository"]["pullRequests"]
        for n in page["nodes"]:
            m = re.match(r'Revert "(.*)"\s*$', n["title"] or "")
            pr = {
                "number": n["number"], "created": n["createdAt"], "merged": n["mergedAt"], "branch": n["headRefName"],
                "head": n["headRefOid"], "merge_commit": (n["mergeCommit"] or {}).get("oid"),
                "title_key": key(n["title"]),             # a digest: titles are compared, never kept or printed
                "reverts_title_key": key(m.group(1)) if m else None,
                "reverts_numbers": [int(x) for x in re.findall(r"#(\d+)", n["bodyText"] or "")][:20] if m else [],
                "commits": [(c["commit"]["oid"], c["commit"]["committedDate"]) for c in n["commits"]["nodes"]],
                "commit_count": n["commits"]["totalCount"],
                "reviews": [(r["state"], (r["author"] or {}).get("__typename"), (r["author"] or {}).get("login"))
                            for r in n["reviews"]["nodes"]]}
            if start <= T(n["mergedAt"]) < end:
                files_added, files_removed = file_counts(owner, name, n)
                pr.update(lines_added=n["additions"], lines_removed=n["deletions"],
                          files_added=files_added, files_removed=files_removed)
            prs.append(pr)
        last = page["nodes"][-1]["updatedAt"] if page["nodes"] else None
        if not page["pageInfo"]["hasNextPage"] or not last or T(last) < start - ATTACK_DUE:
            break
        after = page["pageInfo"]["endCursor"]
    landings = [p for p in prs if start - ATTACK_DUE <= T(p["merged"]) < end]   # with those whose day runs out in the span
    # A Sunday functional slot can first be due on Monday's page.
    lo = min([T(p["created"]) for p in landings] + [start - ONE_DAY])
    lo = max(lo, start - datetime.timedelta(days=LEAD_DAYS)).date()
    runs, incomplete = [], []

    def read_runs(a, b):
        first = gh([f"repos/{REPO}/actions/runs?created={a}..{b}&per_page=100&page=1"], f"GET\truns created {a}..{b}, page 1")
        if first["total_count"] > 1000 and a < b:    # GitHub lists at most 1,000 runs for one query: halve the span
            mid = a + (b - a) // 2
            read_runs(a, mid)
            read_runs(mid + datetime.timedelta(days=1), b)
            return
        got, page = first["workflow_runs"], 1
        while len(got) < min(first["total_count"], 1000):
            page += 1
            more = gh([f"repos/{REPO}/actions/runs?created={a}..{b}&per_page=100&page={page}"],
                      f"GET\truns created {a}..{b}, page {page}")["workflow_runs"]
            if not more:
                break
            got += more
        if len({r["id"] for r in got}) < first["total_count"]:
            incomplete.append([a.isoformat(), b.isoformat()])
        runs.extend({"id": r["id"], "workflow": r["name"], "workflow_path": r.get("path"),
                     "event": r["event"], "branch": r["head_branch"],
                     "sha": r["head_sha"], "conclusion": r["conclusion"], "created": r["created_at"],
                     "started": r.get("run_started_at") or r["created_at"], "updated": r["updated_at"],
                     "attempt": r.get("run_attempt", 1)} for r in got)

    read_runs(lo, end.date())
    shas = sorted({r["sha"] for r in runs} | {p["head"] for p in landings})
    commits = {}
    frag = ("fragment C on Commit{oid checkSuites(first:30){totalCount nodes{workflowRun{url} "
            "checkRuns(first:60){totalCount nodes{name startedAt completedAt conclusion}}}} "
            "status{contexts{context state description creator{__typename ... on Bot{login}}}}}")
    for i in range(0, len(shas), 40):
        batch = shas[i:i + 40]
        q = 'query{repository(owner:"%s",name:"%s"){%s}} %s' % (
            owner, name, " ".join('c%d:object(oid:"%s"){...C}' % (k, s) for k, s in enumerate(batch)), frag)
        data = graphql(q, f"jobs and statuses of commits {i + 1} to {i + len(batch)} of {len(shas)}")["repository"]
        for k, s in enumerate(batch):
            c = data.get(f"c{k}")
            if not c:
                continue
            suites = {}
            for su in c["checkSuites"]["nodes"]:
                m = re.search(r"/actions/runs/(\d+)", (su["workflowRun"] or {}).get("url") or "")
                if m:
                    suites[m.group(1)] = [(j["name"], j["startedAt"], j["completedAt"], j["conclusion"])
                                          for j in su["checkRuns"]["nodes"]]
            commits[s] = {"jobs": suites, "suites": c["checkSuites"]["totalCount"],
                          "statuses": [(x["context"], x["state"], x["description"], (x["creator"] or {}).get("__typename"),
                                        (x["creator"] or {}).get("login")) for x in ((c["status"] or {}).get("contexts") or [])]}
    return {"repo": REPO, "read_at": instant_text((datetime.datetime.now(datetime.timezone.utc), "")),
            "runs_from": str(lo), "runs_through": end.date().isoformat(), "runs_incomplete": incomplete,
            "prs": prs, "runs": runs, "commits": commits, "calls": CALLS}


def fetch_expected_failure_counts(stops):
    """Read each week's last main revision, fetching a shared test blob only once."""
    import tier

    owner, repo = REPO.split("/")
    prefix = f'query{{repository(owner:{json.dumps(owner)},name:{json.dumps(repo)}){{'
    path_map = tier.load_map()
    snapshots = {}
    for stop in stops:
        until = (stop - datetime.timedelta(seconds=1)).strftime("%Y-%m-%dT%H:%M:%SZ")
        revisions = gh([f"repos/{REPO}/commits?sha=main&until={until}&per_page=1"], f"main through {until}")
        files = {}
        if revisions:
            sha = revisions[0]["sha"]
            expression = json.dumps(f"{sha}:{expected_failures.TESTS}")
            listing = graphql(prefix + f"object(expression:{expression}){{... on Tree{{entries{{name mode oid}}}}}}}}}}",
                              f"test source tree at {sha}")["repository"]["object"]
            for entry in listing["entries"] if listing else ():
                path = f"{expected_failures.TESTS}/{entry['name']}"
                if (entry["mode"] in (0o100644, 0o100755) and expected_failures.is_test_source(path)
                        and tier.classify(path, path_map)[0] != "WALL-FOUNDER"):
                    files[path] = entry["oid"]
        snapshots[stop.date().isoformat()] = files

    oids = sorted({oid for files in snapshots.values() for oid in files.values()})
    source = {}
    for i in range(0, len(oids), 40):
        batch = oids[i:i + 40]
        fields = " ".join(f'b{n}:object(oid:{json.dumps(oid)}){{... on Blob{{text isTruncated}}}}'
                          for n, oid in enumerate(batch))
        blobs = graphql(prefix + fields + "}}", f"test blobs {i + 1} to {i + len(batch)}")["repository"]
        for n, oid in enumerate(batch):
            blob = blobs.get(f"b{n}")
            if not blob or blob["isTruncated"] or blob["text"] is None:
                raise RuntimeError(f"could not read complete test source blob {oid}")
            source[oid] = blob["text"]

    marked = {(path, oid): len(expected_failures.read_marks(source[oid], path))
              for path, oid in {item for files in snapshots.values() for item in files.items()}}
    return {day: sum(marked[item] for item in files.items()) for day, files in snapshots.items()}


def functional_activation():
    """Read registration and the corresponding public path history on default main."""
    owner, repo = map(json.dumps, REPO.split("/"))
    path = json.dumps(FUNCTIONAL_WORKFLOW)
    expression = json.dumps("main:" + FUNCTIONAL_WORKFLOW)
    query = f"""
    query {{
      repository(owner: {owner}, name: {repo}) {{
        defaultBranchRef {{
          name
          target {{
            oid
            ... on Commit {{
              history(first: 100, path: {path}) {{
                pageInfo {{ hasNextPage }}
                nodes {{
                  oid
                  associatedPullRequests(first: 10) {{
                    pageInfo {{ hasNextPage }}
                    nodes {{ number baseRefName mergedAt mergeCommit {{ oid }} }}
                  }}
                }}
              }}
            }}
          }}
        }}
        object(expression: {expression}) {{ __typename oid }}
      }}
    }}
    """
    facts = {"path": FUNCTIONAL_WORKFLOW}
    stage = "default-branch workflow evidence unavailable"
    try:
        response = gh(["graphql", "-f", "query=" + query], "daily functional schedule on default main")
        if response.get("errors"):
            raise ValueError("incomplete default-branch response")
        repository = response["data"]["repository"]
        default = repository["defaultBranchRef"]
        head = default["target"]["oid"]
        if default["name"] != "main" or not re.fullmatch("[0-9a-f]{40}", head):
            raise ValueError("default branch is not verified main")
        facts.update(default_branch="main", default_head=head)
        history = default["target"]["history"]
        blob = repository["object"]
        if not history["nodes"] and history["pageInfo"]["hasNextPage"] is False and blob is None:
            return {**facts, "state": "inactive", "reason": "workflow absent from main"}
        if (not blob or blob["__typename"] != "Blob" or not re.fullmatch("[0-9a-f]{40}", blob["oid"])
                or history["pageInfo"]["hasNextPage"] is not False or not history["nodes"]):
            raise ValueError("current workflow path history is incomplete")
        facts["workflow_blob"] = blob["oid"]

        stage = "Actions workflow registration unavailable"
        metadata = gh([f"repos/{REPO}/actions/workflows/{os.path.basename(FUNCTIONAL_WORKFLOW)}"],
                      "daily functional workflow registration")
        if metadata["path"] != FUNCTIONAL_WORKFLOW or type(metadata["id"]) is not int or metadata["id"] < 1:
            raise ValueError("metadata does not identify the workflow")
        registered = github_instant(metadata["created_at"])
        facts.update(workflow_id=metadata["id"], workflow_created_at=metadata["created_at"],
                     workflow_state=metadata["state"])
        disabled = metadata["state"] in {"disabled_manually", "disabled_inactivity", "disabled_fork"}
        if metadata["state"] != "active" and not disabled:
            raise ValueError("workflow registration state is unknown")

        stage = "GitHub-recorded main landing unavailable"
        introduction = history["nodes"][-1]
        prs = introduction["associatedPullRequests"]
        if not re.fullmatch("[0-9a-f]{40}", introduction["oid"]) or prs["pageInfo"]["hasNextPage"] is not False:
            raise ValueError("path introduction is ambiguous")
        landings = [pr for pr in prs["nodes"]
                    if pr["baseRefName"] == "main" and pr.get("mergedAt") and pr.get("mergeCommit")]
        if len(landings) != 1:
            raise ValueError("path introduction needs one main landing")
        landing = landings[0]
        merged = github_instant(landing["mergedAt"])
        if (type(landing["number"]) is not int or landing["number"] < 1 or
                not re.fullmatch("[0-9a-f]{40}", landing["mergeCommit"]["oid"])):
            raise ValueError("main landing is not identifiable")
        active = max(registered, merged)
        return {**facts, "state": "interrupted" if disabled else "active", "introduced_by": introduction["oid"],
                "landing_pr": landing["number"], "landing_commit": landing["mergeCommit"]["oid"],
                "landing_merged_at": landing["mergedAt"], "active_from": instant_text(active)}
    except (RuntimeError, KeyError, TypeError, ValueError, AttributeError):
        return {**facts, "state": "unknown", "reason": stage}


def functional_start(data, explicit_date):
    if explicit_date is not None:
        return (datetime.datetime.combine(explicit_date, FUNCTIONAL_UTC), ""), None, False
    if "functional_activation" not in data:
        return None, "UNKNOWN (activation date unavailable in this reading)", False
    evidence = data["functional_activation"]
    if isinstance(evidence, dict):
        state = evidence.get("state")
        trusted_main = evidence.get("path") == FUNCTIONAL_WORKFLOW and evidence.get("default_branch") == "main"
        if trusted_main and state == "inactive":
            return None, "inactive on main", False
        if trusted_main and state in ("active", "interrupted"):
            try:
                active = github_instant(evidence["active_from"])
                if active == max(github_instant(evidence["workflow_created_at"]),
                                 github_instant(evidence["landing_merged_at"])):
                    explanation = "interrupted on main (Actions workflow disabled)" if state == "interrupted" else None
                    return active, explanation, False
            except (KeyError, ValueError, TypeError):
                pass
        reason = evidence.get("reason")
        if reason in ("default-branch workflow evidence unavailable", "Actions workflow registration unavailable",
                      "GitHub-recorded main landing unavailable"):
            return None, f"UNKNOWN ({reason})", True
    return None, "UNKNOWN (activation evidence could not be validated)", True


# ---------------------------------------------------------------- computing

def read_compute_credit(path):
    if path is None:
        return None, "supply an owner reading with --compute-credit"
    try:
        with open(path, encoding="utf-8") as fh:
            entry = json.load(fh)
        account, month = entry["billing_account"], entry["billing_month"]
        as_of = T(entry["as_of"])
        money = [entry["used_usd"], entry["included_usd"]]
        if (entry["kind"] != "github-included-compute-credit-usd"
                or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9-]{0,79}", account)
                or not re.fullmatch(r"[0-9]{4}-(0[1-9]|1[0-2])", month)
                or as_of is None
                or not all(re.fullmatch(r"[0-9]{1,12}(?:\.[0-9]{1,12})?", amount) for amount in money)):
            return None, "incompatible owner reading"
        used, included = map(Decimal, money)
        if included == 0:
            return None, "owner reading has no positive included credit"
        return (account, month, as_of, used, included), None
    except (OSError, ValueError, TypeError, KeyError):
        return None, "unreadable or incompatible owner reading"


def compute_credit_tripwire(credit, start, end, read_at, latest=None):
    if latest is None:
        read_monday = (read_at.replace(hour=0, minute=0, second=0, microsecond=0)
                       - datetime.timedelta(days=read_at.weekday()))
        latest_week = end == read_monday and end - start == datetime.timedelta(days=7)
    else:
        latest_week = bool(latest) and end - start == datetime.timedelta(days=7)
    cutoff = read_at if latest_week else min(end, read_at)
    month = f"{read_at if latest_week else end - datetime.timedelta(seconds=1):%Y-%m}"
    limit = COMPUTE_CREDIT_LIMIT
    label = f"monthly included compute credit ({month}, alert at {limit}%)"
    snapshot, reason = credit
    if snapshot is None:
        return f"{label}: unknown ({reason})", False

    account, snapshot_month, as_of, used, included = snapshot
    if snapshot_month != month:
        return f"{label}: unknown (owner reading is for {snapshot_month})", False
    # A closed month's total can be dated at the instant its credit resets.
    at_past_cutoff = not latest_week and as_of == end
    if as_of > cutoff or (f"{as_of:%Y-%m}" != month and not at_past_cutoff):
        return f"{label}: unknown (owner reading is outside the reporting cutoff or billing month)", False

    label = f"monthly included compute credit ({month}, billing account {account}, as of {instant_text((as_of, ''))})"
    amount = f"${used:f} of ${included:f} used"
    fired = used * 100 >= included * limit
    if cutoff - as_of > datetime.timedelta(days=1):
        stale = f"{label}: unknown current usage (stale owner reading, {amount})"
        return (f"{stale}. Last reading reached {limit}%: FIRED" if fired else stale), fired
    return f"{label}: {amount} (alert at {limit}%): {'FIRED' if fired else 'quiet'}", fired


def minutes(a, b):
    if not a or not b:
        return 0.0
    start, start_tail = github_instant(a)
    end, end_tail = github_instant(b)
    extra_microseconds = float("0." + end_tail) - float("0." + start_tail)
    return max(0.0, ((end - start).total_seconds() + extra_microseconds / 1_000_000) / 60)


def run_jobs(data, run):
    """-> [(job name, minutes)] of one run, or None when its jobs could not be read."""
    jobs = (data["commits"].get(run["sha"]) or {}).get("jobs", {}).get(str(run["id"]))
    if jobs is None:
        return None
    return [(n, minutes(s, e)) for n, s, e, c in jobs if c != "SKIPPED" and s and e]


def p90(xs):
    xs = sorted(xs)
    return xs[max(0, -(-len(xs) * 9 // 10) - 1)] if xs else None


def med(xs):
    return statistics.median(xs) if xs else None


def functional_run(data, run, deadline, observed):
    records = (data["commits"].get(run["sha"]) or {}).get("jobs", {}).get(str(run["id"])) or ()
    jobs = [j for j in records if j[0] == FUNCTIONAL_JOB]
    if len(jobs) != 1:
        return False, "error" if run["conclusion"] in RED else "job evidence unavailable"
    _, start, finish, conclusion = jobs[0]
    started = github_instant(start) if start else None
    finished = github_instant(finish) if finish else None
    if started is None:
        return False, "error" if run["conclusion"] in RED else "queued"
    if not github_instant(run["created"]) <= started <= observed:
        return False, "job evidence unavailable"
    if run["conclusion"] in RED or (conclusion and conclusion != "SUCCESS"):
        return True, "error"
    if not finished or run["conclusion"] is None:
        return True, "incomplete"
    if not started <= finished <= observed:
        return True, "job evidence unavailable"
    if run["conclusion"] == "success" and conclusion == "SUCCESS":
        return True, "passed on time" if finished <= (deadline, "") else "late pass"
    return True, "job evidence unavailable"


def functional_week(data, start, end, explicit_date):
    active_from, message, activation_unknown = functional_start(data, explicit_date)
    if active_from is None:
        return f"Daily functional checks: {message}", None, activation_unknown
    observed = github_instant(data["read_at"])
    # The REST date range includes both days. A slot can receive a run on
    # its deadline day before 03:37, so both days must have been read.
    # Older readings without the upper bound can still prove a timely run.
    date = datetime.date.fromisoformat
    try:
        lower, upper = date(data["runs_from"]), date(data["runs_through"])
        gaps = [(date(first), date(last)) for first, last in data.get("runs_incomplete", [])]
        if any(not lower <= first <= last <= upper for first, last in gaps):
            raise ValueError("invalid saved run gap")
    except (KeyError, TypeError, ValueError):
        lower = upper = None
        gaps = []
    runs = [(github_instant(run["created"]), run) for run in data["runs"]
            if run.get("workflow_path") == FUNCTIONAL_WORKFLOW
            and run["event"] == "schedule" and run["branch"] == "main"]
    slot = datetime.datetime.combine(start.date() - ONE_DAY, FUNCTIONAL_UTC)
    scheduled = created = started = passed = 0
    waiting, overdue, unavailable = [], [], []
    priority = ("late pass", "error", "job evidence unavailable", "incomplete", "queued")
    while slot + ONE_DAY < end:
        deadline = slot + ONE_DAY
        if (slot, "") >= active_from and start <= deadline:
            scheduled += 1
            candidates = [run for at, run in runs if (slot, "") <= at < (deadline, "") and at <= observed]
            created += bool(candidates)
            reports = [functional_run(data, run, deadline, observed) for run in candidates]
            started += any(began for began, _ in reports)
            outcomes = {outcome for _, outcome in reports}
            if "passed on time" in outcomes:
                passed += 1
            elif (deadline, "") > observed:
                waiting.append(f"{slot.date()} pending deadline")
            elif (upper is None or not lower <= slot.date() <= deadline.date() <= upper
                  or any(first <= deadline.date() and slot.date() <= last for first, last in gaps)):
                unavailable.append(slot.date())
            else:
                state = next((state for state in priority if state in outcomes), "missing")
                overdue.append(f"{slot.date()} {state}")
        slot = deadline
    line = f"Daily functional checks: {scheduled} scheduled, {created} created, {started} started, {passed} passed on time"
    if explicit_date is None:
        line += f" (active from {instant_text(active_from)})"
    if message:
        line += f" — {message}"
    if waiting:
        line += f" ({len(waiting)} pending; {waiting[0]})"
    if unavailable:
        line += f" (UNKNOWN: {len(unavailable)} unevaluated; {unavailable[0]} run evidence unavailable)"
    details = ", ".join(overdue[:7])
    if len(overdue) > 7:
        details += f", and {len(overdue) - 7} more"
    wire = ("functional checks overdue", len(overdue), details) if overdue or not unavailable else None
    return line, wire, bool(unavailable)


def week(data, start, end, functional_since=None,
         credit=(None, "supply an owner reading with --compute-credit"), latest=None):
    """-> (the page's lines, the table's rows, tripwires fired, unknown daily evidence)"""
    prs, runs = data["prs"], data["runs"]
    landings = sorted((p for p in prs if start <= T(p["merged"]) < end), key=lambda p: github_instant(p["merged"]))
    by_branch = {}
    for p in sorted(prs, key=lambda p: github_instant(p["merged"])):
        by_branch.setdefault(p["branch"], []).append(p)
    by_merge = {p["merge_commit"]: p for p in prs if p["merge_commit"]}
    slack = datetime.timedelta(minutes=5)

    def owner_of(r):
        if r["event"] == "push" and r["branch"] == "main":
            p = by_merge.get(r["sha"])
            return p["number"] if p else None
        m = re.match(r"gh-readonly-queue/main/pr-(\d+)-", r["branch"] or "")
        if m:
            return int(m.group(1))
        for p in by_branch.get(r["branch"], []):       # the earliest landing of that branch that merged after the run
            if github_instant(r["created"]) <= github_instant(p["merged"], slack):
                return p["number"]
        return None

    unread, reruns = 0, 0
    cost, owner = {}, {}
    for r in runs:
        jobs = run_jobs(data, r)
        this_week = start <= T(r["created"]) < end
        if jobs is None:
            unread += this_week
            jobs = [("(the run, by its own clock)", minutes(r["started"], r["updated"]))]
        reruns += this_week and r["attempt"] > 1
        cost[r["id"]], owner[r["id"]] = jobs, owner_of(r)
    read_at, read_tail = github_instant(data["read_at"])

    def attack_of(p):
        """-> (needed attack, its commits that carry an `attack` status, the landed head has an `attack` success, head's jobs)"""
        st = {}
        for oid, _ in p["commits"] + [(p["head"], None)]:
            for ctx, state, desc, typ, login in (data["commits"].get(oid) or {}).get("statuses", []):
                if ctx == "attack":
                    st[oid] = (state or "").upper()
        head_jobs = [(r["workflow"], n) for r in runs if r["sha"] == p["head"] for n, _ in cost[r["id"]]]
        return bool(st) or ("road", "attack") in head_jobs, st, st.get(p["head"]) == "SUCCESS", head_jobs

    rows = []
    for p in landings:
        mine = [r for r in runs if owner[r["id"]] == p["number"]]
        attack, st, attacked, head_jobs = attack_of(p)
        later = [q for q in prs if q["reverts_title_key"] is not None and github_instant(q["merged"]) > github_instant(p["merged"])
                 and (p["number"] in q["reverts_numbers"] or q["reverts_title_key"] == p["title_key"])]
        rows.append({
            "number": p["number"], "merged": p["merged"], "hours": minutes(p["created"], p["merged"]) / 60,
            "commits_after": sum(1 for _, d in p["commits"] if d and github_instant(d) > github_instant(p["created"])),
            "runs": len(mine), "runner_min": sum(m for r in mine for _, m in cost[r["id"]]),
            "suite": any(w == "checks" and n.startswith("suite ") for w, n in head_jobs),
            "attack": attack, "verdicts": len(st),
            "overdue": attack and not attacked and (read_at, read_tail) >= github_instant(p["merged"], ATTACK_DUE),
            "founder": any(s == "APPROVED" and typ == "User" for s, typ, _ in p["reviews"]),
            "reverted": bool(later),
            "revert_minutes": min((minutes(p["merged"], q["merged"]) for q in later), default=None),
            "lines_added": p.get("lines_added"), "lines_removed": p.get("lines_removed"),
            "files_added": p.get("files_added"), "files_removed": p.get("files_removed")})
    in_week = [r for r in runs if start <= T(r["created"]) < end]
    total_min = sum(m for r in in_week for _, m in cost[r["id"]])
    stray_min = sum(m for r in in_week if owner[r["id"]] is None for _, m in cost[r["id"]])
    n = len(rows)

    def change_total(field):
        counts = [r[field] for r in rows]
        return "n/a" if None in counts else f"{sum(counts):,}"

    num = lambda x, d=1: "n/a" if x is None else f"{x:,.{d}f}"
    deferred = data.get("expected_failure_counts", {}).get(end.date().isoformat(), "unavailable in saved data")
    L = [f"THE ROAD, WEEK {start.date()} to {(end - datetime.timedelta(days=1)).date()} (Monday to Sunday, UTC)   {data['repo']}",
         f"GitHub data read {data['read_at']}. Definitions in road/weekly.py.", "",
         f"landings (pull requests merged into main)      {n}",
         f"lines added / removed                          {change_total('lines_added')} / {change_total('lines_removed')}",
         f"files added / removed                          {change_total('files_added')} / {change_total('files_removed')}",
         f"hours from opened to merged                    median {num(med([r['hours'] for r in rows]))}   p90 {num(p90([r['hours'] for r in rows]))}",
         f"commits after opening, per landing             median {num(med([r['commits_after'] for r in rows]), 0)}   most {num(max([r['commits_after'] for r in rows], default=None), 0)}",
         f"workflow runs on the landings                  {sum(r['runs'] for r in rows)}   ({num(sum(r['runs'] for r in rows) / n if n else None)} a landing)",
         f"runner-minutes on the landings                 {num(sum(r['runner_min'] for r in rows), 0)}   ({num(sum(r['runner_min'] for r in rows) / n if n else None, 0)} a landing; median {num(med([r['runner_min'] for r in rows]), 0)})",
         f"runner-minutes of every run started this week  {num(total_min, 0)}   ({num(stray_min, 0)} on no landing of main; {len(in_week)} runs)",
         f"reverted later                                 {sum(r['reverted'] for r in rows)}",
         f"needed him (a person's approving review)       {sum(r['founder'] for r in rows)}",
         f"needed attack (the new road's statuses)        {sum(r['attack'] for r in rows)}" + ("" if any(r["attack"] for r in rows) else "   (no landing carried them)"),
         f"test methods marked expected failure at week end  {deferred}",
         "", "BY WORKFLOW (runs started this week)        runs  runner-min  run's own clock, median min  slowest job, median min"]
    names = sorted({r["workflow"] for r in in_week}, key=lambda w: -sum(m for r in in_week if r["workflow"] == w for _, m in cost[r["id"]]))
    for w in names[:6]:
        rs = [r for r in in_week if r["workflow"] == w]
        good = [r for r in rs if r["conclusion"] == "success"]
        L.append(f"  {w[:40]:<40} {len(rs):>5}  {sum(m for r in rs for _, m in cost[r['id']]):>10,.0f}  {num(med([minutes(r['started'], r['updated']) for r in good])):>27}  {num(med([max([m for _, m in cost[r['id']]], default=0) for r in good])):>23}")
    if len(names) > 6:
        L.append(f"  and {len(names) - 6} more workflow(s)")
    # the tripwires
    att = [r for r in rows if r["attack"]]
    suite_runs = [r for r in in_week if r["workflow"] in SUITE_WORKFLOWS and r["conclusion"] == "success"]
    slow = [max([m for _, m in cost[r["id"]]], default=0) for r in suite_runs]
    reds = [r for r in in_week if r["workflow"] in SUITE_WORKFLOWS and r["event"] == "push" and r["branch"] == "main"
            and (r["conclusion"] in RED or r["attempt"] > 1)]
    late = 0
    for r in reds:
        since = github_instant(r["created"] if r["attempt"] > 1 else r["updated"])   # a re-run's red moment is not listed
        limit = github_instant(r["updated"], datetime.timedelta(minutes=TRIPWIRES["red_main_min"]))
        fix = [q for q in prs if q["reverts_title_key"] is not None and since <= github_instant(q["merged"]) <= limit]
        late += not fix
    due = [p for p in prs if start <= T(p["merged"]) + ATTACK_DUE < end and attack_of(p)[0]]   # their day ran out this week
    overdue = sorted(p["number"] for p in due if not attack_of(p)[2])
    wires = [
        ("hours to merge where attack was needed, median", med([r["hours"] for r in att]), TRIPWIRES["attack_hours"], "no landing needed attack"),
        ("attack verdicts on such a landing, median", med([r["verdicts"] for r in att]), TRIPWIRES["attack_rounds"], "no landing needed attack"),
        (f"red mains not reverted within {TRIPWIRES['red_main_min']} minutes ({len(reds)} red, {sum(r['attempt'] > 1 for r in reds)} of them re-run)", late, 0, None),
        (f"the suite's slowest job, minutes, median of {len(slow)} runs (worst {num(max(slow, default=None))})", med(slow), TRIPWIRES["slowest_job"], "no successful suite run"),
        ("approvals asked of him this week", sum(r["founder"] for r in rows), TRIPWIRES["wall_approvals"], None),
        (f"needed attack, and no `attack` success on the landed head a day after the merge{''.join(' #%d' % n for n in overdue[:12])}",
         len(overdue) if due else None, TRIPWIRES["attack_overdue"], "no landing whose day ran out this week needed attack"),
    ]
    functional_line, functional_wire, functional_unknown = functional_week(data, start, end, functional_since)
    L += ["", functional_line]
    if functional_wire:
        what, count, details = functional_wire
        wires.append((what, count, 0, None))
        if details:
            L.append(f"  {details}")
    credit_line, credit_fired = compute_credit_tripwire(credit, start, end, read_at, latest=latest)
    L.append(credit_line)
    fired = int(credit_fired)
    L += ["", "TRIPWIRES (fires when over its limit)"]
    for i, (what, value, limit, empty) in enumerate(wires, 1):
        state = f"not evaluated: {empty}" if value is None else ("FIRED" if value > limit else "quiet")
        fired += state == "FIRED"
        L.append(f"  {i}. {what}: {num(value, 2) if isinstance(value, float) else value if value is not None else '-'} (limit {limit}): {state}")
    L += ["", f"THE COSTLIEST LANDINGS ({min(n, 12)} of {n})   pull request  hours  commits after  runs  runner-min"
          "  lines added  lines removed  files added  files removed  marks"]
    for r in sorted(rows, key=lambda r: -r["runner_min"])[:12]:
        marks = "".join(k for k, f in (("S", "suite"), ("A", "attack"), ("F", "founder"), ("N", "overdue"), ("R", "reverted")) if r[f]) or "-"
        L.append(f"  #{r['number']:<6} {r['hours']:>8.1f} {r['commits_after']:>6} {r['runs']:>6} {r['runner_min']:>9.0f}"
                 f"  {num(r['lines_added'], 0):>11}  {num(r['lines_removed'], 0):>13}"
                 f"  {num(r['files_added'], 0):>11}  {num(r['files_removed'], 0):>13}  {marks}")
    if n > 12:
        L.append(f"  --out DIR writes all {n} landings to weekly-{start.date()}.tsv")
    L += ["  marks: S the new suite ran, A needed attack, F needed him, N no attack success a day after the merge, R reverted later",
          f"notes: of this week's runs, {unread} whose jobs GitHub did not show are counted by the run's own clock and {reruns} "
          f"were re-run (only the last attempt's jobs are counted); runs before {data['runs_from']} are not read"]
    assert len(L) < 60, len(L)
    return L, rows, fired, functional_unknown


# ---------------------------------------------------------------- the self-test (made-up data, no call)

def self_test():
    z = lambda d, h=0, m=0: f"2026-01-{d:02d}T{h:02d}:{m:02d}:00Z"
    pr = lambda n, c, m, **k: {"number": n, "created": c, "merged": m, "branch": f"b{n}", "head": f"h{n}", "merge_commit": f"m{n}",
                              "title_key": f"change {n}", "reverts_title_key": None, "reverts_numbers": [],
                              "commits": [(f"h{n}", c)], "commit_count": 1, "reviews": [], **k}
    run = lambda i, w, e, b, s, c, t, concl="success", attempt=1: {"id": i, "workflow": w, "event": e, "branch": b, "sha": s, "conclusion": concl,
                                                                  "created": c, "started": c, "updated": t, "attempt": attempt}
    data = {"repo": "made/up", "read_at": z(20), "runs_from": "2026-01-01", "calls": 0,
            "expected_failure_counts": {"2026-01-12": 2},
            "prs": [pr(1, z(5, 0), z(5, 2)),
                    pr(2, z(6, 0), z(6, 10), commits=[("h2a", z(5, 23)), ("h2", z(6, 5))], reviews=[("APPROVED", "User", None), ("APPROVED", "Bot", "x[bot]")]),
                    pr(3, z(7, 0), z(7, 8)),
                    pr(4, z(7, 9), z(7, 9, 20), title_key="revert change 3", reverts_title_key="change 3", reverts_numbers=[3]),
                    pr(5, z(7, 17), z(8, 1)),      # merged while its verdict was pending
                    pr(6, z(7, 18), z(8, 3)),      # attack owed after the merge, never done
                    pr(7, z(4, 11), z(4, 12)),     # merged the day before this week, pending: its day runs out IN this week
                    pr(8, z(11, 5), z(11, 15))],   # pending too, but its day runs out NEXT week: not on this page's row
            "runs": [run(10, "checks", "pull_request", "b1", "h1", z(5, 0), z(5, 0, 30)),
                     run(11, "checks", "push", "main", "m1", z(5, 2), z(5, 2, 12), "failure"),
                     run(20, "checks", "pull_request", "b2", "h2", z(6, 5), z(6, 5, 30)),
                     run(21, "road", "pull_request_target", "b2", "h2", z(6, 5), z(6, 5, 2)),
                     run(22, "checks", "push", "main", "m2", z(6, 10), z(6, 10, 40), "success", 2),      # red, then re-run to green
                     run(41, "checks", "push", "main", "m4", z(7, 9, 20), z(7, 9, 50), "timed_out"),
                     run(60, "road", "pull_request_target", "b6", "h6", z(7, 18), z(7, 18, 1)),
                     run(30, "checks", "pull_request", "b3", "h3", z(7, 0), z(7, 0, 30)),
                     run(31, "checks", "push", "main", "m3", z(7, 8), z(7, 9), "failure"),
                     run(99, "other", "push", "stray", "s", z(8), z(8, 0, 7))],
            "commits": {"h1": {"jobs": {"10": [("suite 1 of 8", z(5, 0), z(5, 0, 12), "SUCCESS"), ("fast", z(5, 0), z(5, 0, 3), "SUCCESS")]}, "statuses": []},
                        "m1": {"jobs": {"11": [("suite 1 of 8", z(5, 2), z(5, 2, 12), "FAILURE")]}, "statuses": []},
                        "h2": {"jobs": {"20": [("suite 1 of 8", z(6, 5), z(6, 5, 11), "SUCCESS"), ("skipped one", None, None, "SKIPPED")],
                                        "21": [("attack", z(6, 5), z(6, 5, 1), "SUCCESS")]},
                               "statuses": [("attack", "SUCCESS", "attacked: no blocking finding", "Bot", "x[bot]")]},   # attacked in time
                        "h5": {"jobs": {}, "statuses": [("attack", "PENDING", "cannot judge: the suite would not start", "Bot", "x[bot]")]},
                        "h6": {"jobs": {"60": [("attack", z(7, 18), z(7, 18, 1), "SUCCESS")]}, "statuses": []},
                        "h7": {"jobs": {}, "statuses": [("attack", "PENDING", "cannot judge", "Bot", "x[bot]")]},
                        "h8": {"jobs": {}, "statuses": [("attack", "PENDING", "cannot judge", "Bot", "x[bot]")]},
                        "h2a": {"jobs": {}, "statuses": [("attack", "FAILURE", "2 findings", "Bot", "x[bot]")]},
                        "m2": {"jobs": {"22": [("suite 1 of 8", z(6, 10), z(6, 10, 13), "SUCCESS")]}, "statuses": []},
                        "m4": {"jobs": {"41": [("suite 1 of 8", z(7, 9, 20), z(7, 9, 50), "TIMED_OUT")]}, "statuses": []},
                        "h3": {"jobs": {"30": [("suite 1 of 8", z(7, 0), z(7, 0, 4), "SUCCESS")]}, "statuses": []},
                        "m3": {"jobs": {"31": [("suite 1 of 8", z(7, 8), z(7, 9), "FAILURE")]}, "statuses": []}}}
    lines, rows, fired, _ = week(data, T(z(5)), T(z(12)))
    by = {r["number"]: r for r in rows}
    ok = [sorted(by) == [1, 2, 3, 4, 5, 6, 8], by[1]["hours"] == 2 and by[2]["hours"] == 10, by[1]["runs"] == 2 and by[1]["runner_min"] == 27,
          by[2]["commits_after"] == 1 and by[2]["founder"] and by[2]["attack"] and by[2]["verdicts"] == 2 and not by[2]["overdue"],
          # tripwire 6: #5 (merged pending), #6 (owed after the merge, not done) and #7 (carried in from the day before)
          # fire it; #2 was attacked in time and does not; #8's day runs out next week, so it is not on this row
          any("a day after the merge #5 #6 #7: 3 (limit 0): FIRED" in l for l in lines),
          by[5]["overdue"] and by[6]["overdue"] and by[6]["attack"] and by[6]["verdicts"] == 0 and by[8]["overdue"] and not by[1]["attack"],
          by[2]["runner_min"] == 25 and by[2]["runs"] == 3, by[3]["reverted"] and not by[1]["reverted"], by[3]["runs"] == 2 and by[3]["runner_min"] == 64,
          by[4]["runs"] == 1 and by[4]["runner_min"] == 30,
          # four red mains: m1 failed, not reverted; m2 re-run to green, no revert; m3 failed, reverted 20 minutes
          # later; m4 timed out, not reverted. Three count against the tripwire.
          any("(4 red, 1 of them re-run): 3 (limit 0): FIRED" in l for l in lines),
          any("7 on no landing" in l for l in lines),
          any(l.split() == ["test", "methods", "marked", "expected", "failure", "at", "week", "end", "2"] for l in lines),
          # fired: attack hours (10, 8, 9, 10 -> 9.5) > 6; red mains; the slowest job's median (4, 11, 12, 13 -> 11.5)
          # > 10; three landings without their attack. Quiet: verdicts (2, 1, 0, 1 -> 1), approvals 1.
          fired == 4, sum("FIRED" in l for l in lines) == 4, len(lines) < 60]
    print("\n".join(lines))
    print("\nself-test: " + ("OK" if all(ok) else f"FAILED {[i for i, x in enumerate(ok) if not x]}"))
    return 0 if all(ok) else 1


def main(argv=None):
    ap = argparse.ArgumentParser(description="Report weekly GitHub activity and the included compute credit alert.",
                                 epilog=CREDIT_SNAPSHOT_HELP,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--end"); ap.add_argument("--days", type=int, default=7); ap.add_argument("--weeks", type=int, default=1)
    ap.add_argument("--out"); ap.add_argument("--data"); ap.add_argument("--from", dest="source")
    ap.add_argument("--functional-since", type=datetime.date.fromisoformat, metavar="YYYY-MM-DD")
    ap.add_argument("--compute-credit", metavar="FILE", help="include the billing owner's account-wide reading")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args(argv)
    if a.self_test:
        return self_test()
    utc = datetime.timezone.utc
    if a.end:
        end = datetime.datetime.strptime(a.end, "%Y-%m-%d").replace(tzinfo=utc)
    else:
        today = datetime.datetime.now(utc).replace(hour=0, minute=0, second=0, microsecond=0)
        end = today - datetime.timedelta(days=today.weekday())     # the last Monday, 00:00 UTC
    span = datetime.timedelta(days=a.days)
    functional_since = a.functional_since
    try:
        if a.source:
            with open(a.source, encoding="utf-8") as fh:
                data = json.load(fh)
            if functional_since is None and "functional_since" in data:
                saved_since = data["functional_since"]
                if not isinstance(saved_since, str):
                    raise ValueError("invalid saved functional activation date")
                functional_since = datetime.date.fromisoformat(saved_since)
        else:
            data = fetch(end - a.weeks * span, end)
            data["expected_failure_counts"] = fetch_expected_failure_counts(
                end - i * span for i in range(a.weeks - 1, -1, -1))
            if functional_since is None:
                data["functional_activation"] = functional_activation()
            else:
                data["functional_since"] = functional_since.isoformat()
            data["calls"] = CALLS
            if a.data:
                with open(a.data, "w", encoding="utf-8") as fh:
                    json.dump(data, fh, indent=0, sort_keys=True)
    except (RuntimeError, ValueError) as e:
        print(f"weekly.py: {e}", file=sys.stderr)
        return 2
    any_fired = 0
    unknown_daily_evidence = False
    credit = read_compute_credit(a.compute_credit)
    for i in range(a.weeks - 1, -1, -1):
        start, stop = end - (i + 1) * span, end - i * span
        latest = None if a.end else (i == 0 and a.days == 7)
        try:
            lines, rows, fired, unknown = week(data, start, stop, functional_since, credit, latest=latest)
        except ValueError as error:
            print(f"weekly.py: {error}", file=sys.stderr)
            return 2
        lines.append(f"({data['calls']} calls to GitHub for the whole reading)")
        any_fired += fired
        unknown_daily_evidence |= unknown
        print("\n".join(lines) + "\n")
        if a.out:
            os.makedirs(a.out, exist_ok=True)
            with open(os.path.join(a.out, f"weekly-{start.date()}.txt"), "w", encoding="utf-8") as fh:
                fh.write("\n".join(lines) + "\n")
            with open(os.path.join(a.out, f"weekly-{start.date()}.tsv"), "w", encoding="utf-8") as fh:
                keys = list(rows[0]) if rows else []
                fh.write("\t".join(keys) + "\n" + "".join("\t".join(str(r[k]) for k in keys) + "\n" for r in rows))
    if unknown_daily_evidence:
        return 2
    return 1 if any_fired else 0


if __name__ == "__main__":
    sys.exit(main())
