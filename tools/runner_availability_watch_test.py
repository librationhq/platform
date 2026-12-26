"""The inactive PR advisory's public operator entry, with ordinary fictional GitHub records."""

from copy import deepcopy
from datetime import datetime, timedelta, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch
from urllib.parse import urlencode

sys.path.insert(0, str(Path(__file__).resolve().parent))
import runner_availability_collect_test as collection

ENTRY = Path(__file__).with_name("runner_availability_watch.py")
HEAD = "b" * 40
BASE = "c" * 40
MERGE = "d" * 40
BRANCH = "fixture/update"
CALLER = ".github/workflows/runner-shadow.yml"
PR = "repos/librationhq/platform/pulls/7"
LIFECYCLE = "graphql"
LIST = "repos/librationhq/platform/actions/workflows/115/runs?" + urlencode(
    dict(per_page=100, page=1, event="pull_request", head_sha=HEAD)
)


def graph_result(events):
    kinds = {"reopened": "ReopenedEvent", "closed": "ClosedEvent", "merged": "MergedEvent",
             "head_ref_force_pushed": "HeadRefForcePushedEvent", "head_ref_deleted": "HeadRefDeletedEvent",
             "head_ref_restored": "HeadRefRestoredEvent"}
    nodes = [{"__typename": kinds[event["event"]], "createdAt": event["created_at"]}
             for event in events if event["event"] in kinds][-2:]
    return {"data": {"repository": {"databaseId": 19, "nameWithOwner": collection.REPO,
            "pullRequest": {"number": 7, "fullDatabaseId": "75", "timelineItems": {"nodes": nodes}}}}}


class Watch(unittest.TestCase):
    def setUp(self):
        self.fixture = collection.Collection()
        self.fixture.setUp()
        self.addCleanup(self.fixture.doCleanups)
        self.root = self.fixture.folder
        scoped = self.root / "scoped-api"
        scoped.write_text(f"#!{sys.executable}\n" + """
from email.utils import formatdate
import json, os, sys
from pathlib import Path
root=Path(__file__).parent
if sys.argv[7] != "graphql":
    os.execv(str(root/"fictional-app"), [str(root/"fictional-app"), *sys.argv[1:]])
assert sys.argv[1:9] == ["api", "--method", "POST", "--include", "--header", "Cache-Control: no-cache", "graphql", "-f"]
assert len(sys.argv)==12 and sys.argv[10:]==["-F","number=7"]
query=sys.argv[9]
assert query.startswith("query=") and "query Lifecycle(" in query and "mutation" not in query
for token in ["timelineItems(last:2,itemTypes:", "CLOSED_EVENT", "REOPENED_EVENT", "MERGED_EVENT",
              "HEAD_REF_FORCE_PUSHED_EVENT", "HEAD_REF_DELETED_EVENT", "HEAD_REF_RESTORED_EVENT"]:
    assert token in query
record=json.loads((root/"responses").read_text())["graphql"]
with (root/"seen").open("a") as stream: print("graphql",file=stream)
print("HTTP/2.0 200 OK")
print("Date: " + (record["date"] or formatdate(usegmt=True)))
print()
print(json.dumps(record["body"]))
""")
        scoped.chmod(0o700)
        self.fixture.app = scoped
        self.caller = self.root / "caller.yml"
        self.caller.write_text("fictional approved caller bytes\n")
        self.policy_file = self.root / "policy.json"
        policy = json.loads(self.policy_file.read_text())
        policy["caller_sha256"] = sha256(self.caller.read_bytes()).hexdigest()
        self.policy_file.write_text(json.dumps(policy))
        self.policy = policy
        self.receipts = self.fixture.records(610)
        self.run = self.receipts[collection.RUN]["body"]
        self.run.update(event="pull_request", head_branch=BRANCH)
        self.repo = policy["repository"]
        self.at = self.run["created_at"]
        head = {"sha": HEAD, "ref": BRANCH, "repo": self.repo}
        base = {"sha": BASE, "ref": "main", "repo": self.repo}
        self.pr = dict(id=75, number=7, base=base, head=head, merge_commit_sha=MERGE,
                       state="open", updated_at=self.at)
        self.source = dict(self.run, pull_requests=[])
        self.event = {"action": "opened", "number": 7, "pull_request": deepcopy(self.pr),
                      "repository": self.repo, "irrelevant": "never print fictional body text"}
        self.timeline = []
        self.sources = [self.source]
        self.set_activity("opened")

    def set_activity(self, action):
        self.event["action"] = action
        self.source["display_title"] = f"availability-v1 7 {action} {self.at} {HEAD}"

    def invoke(self, *, inventory=False, observer_attempt=1, wrapper=None, extra_env=None, graph_override=None, now=None):
        date = self.receipts[collection.RUN]["date"]
        lifecycle_body = graph_result(self.timeline) if graph_override is None else graph_override
        for path, body in [(PR, self.pr), (LIFECYCLE, lifecycle_body),
                           (LIST, {"total_count": len(self.sources), "workflow_runs": self.sources})]:
            self.receipts[path] = dict(date=date, body=body)
        sent = self.receipts
        if now == "real":  # the packaged command itself on the machine's clock, each response dated as it is sent
            sent = {path: dict(record, date=None) for path, record in sent.items()}
        (self.root / "responses").write_text(json.dumps(sent))
        (self.root / "event").write_text(json.dumps(self.event))
        command = [sys.executable, "-I", str(ENTRY)] if now == "real" else collection.held(self.fixture.now, ENTRY)
        args = [*command, "--gh-app", str(wrapper or self.fixture.app),
                "--policy", str(self.policy_file), "--caller", str(self.caller)]
        if inventory:
            args += ["--inventory-app", str(self.fixture.app)]
        env = {"HOME": str(self.root), "PATH": os.defpath, "GITHUB_EVENT_NAME": "pull_request_target",
               "GITHUB_EVENT_PATH": str(self.root / "event"), "GITHUB_RUN_ATTEMPT": str(observer_attempt),
               "GITHUB_REPOSITORY": self.repo["full_name"], "GITHUB_REPOSITORY_ID": str(self.repo["id"]),
               "GITHUB_REF": "refs/heads/main", "GITHUB_SHA": BASE, "GITHUB_HEAD_REF": BRANCH}
        env.update(PR_ACTION=self.event["action"], PR_NUMBER="7", PR_ID="75", PR_UPDATED_AT=self.at,
                   PR_HEAD_REPO_ID=str(self.repo["id"]), PR_BASE_REPO_ID=str(self.repo["id"]),
                   PR_HEAD_SHA=HEAD, GITHUB_BASE_REF="main", OPERATOR_SHA="a"*40)
        if extra_env:
            env.update(extra_env)
        result = subprocess.run(args, cwd=self.root, env=env, capture_output=True, text=True, timeout=300)  # ends a hang only
        self.assertNotIn("fictional body text", result.stdout + result.stderr)
        return result

    def check(self, code, term, **kw):
        result = self.invoke(**kw)
        self.assertEqual(result.returncode, code, result)
        self.assertIn(term, result.stdout + result.stderr)
        if code != 1:
            self.assertNotIn("No runner had taken", result.stdout + result.stderr)
        return result.stdout

    def test_missing_association_can_use_approved_marker_and_admission(self):
        self.check(1, "runner state was unknown", now="real")
        result = self.check(1, "runner state was unknown")
        self.assertIn("source=683/1", result)
        self.assertIn("::error::No runner had taken", result)
        self.assertIn("queue_age_s=", result)
        self.assertIn("inventory=unknown", result)
        self.assertNotIn(collection.GROUP, (self.root / "seen").read_text())

    def test_busy_and_offline_require_optional_independent_inventory(self):
        offline = self.check(1, "scoped runner offline", inventory=True)
        self.assertIn("inventory_at=", offline)
        self.assertIn("group_id=11 runner_id=43 status=offline busy=false", offline)
        self.receipts[collection.GROUP + collection.PAGE]["body"]["runners"][0].update(
            status="online", busy=True)
        busy = self.check(1, "scoped runner online and busy", inventory=True)
        self.assertIn("group_id=11 runner_id=43 status=online busy=true", busy)
        self.receipts[collection.GROUP + collection.PAGE]["body"]["runners"][0]["labels"] = []
        unknown = self.check(1, "runner state was unknown", inventory=True)
        self.assertIn("inventory=unknown", unknown)
        self.assertNotIn("status=online", unknown)

    def test_reopen_and_synchronize(self):
        self.set_activity("reopened")
        self.timeline[:] = [{"event":"commented", "created_at":self.at}] * 140
        self.timeline.append({"event":"reopened","created_at":self.at})
        self.check(1, "runner state was unknown")
        self.timeline.append({"event": "closed", "created_at": self.at})
        self.timeline += [{"event":"commented", "created_at":self.at}] * 140
        self.check(2, "could not be verified")
        self.set_activity("synchronize")
        self.timeline.clear()
        self.check(1, "runner state was unknown")
        self.timeline.append({"event": "head_ref_force_pushed", "created_at": self.at})
        self.check(2, "could not be verified")

    def test_progress_cancellation_and_new_attempts_do_not_alert(self):
        job = self.receipts[collection.JOBS + collection.PAGE]["body"]["jobs"][1]
        job.update(runner_id=43, runner_name="fictional-mac", runner_group_id=11,
                   runner_group_name="fictional-group", status="in_progress")
        self.check(0, "progress")
        self.run.update(status="completed", conclusion="cancelled")
        self.check(0, "terminal")
        self.run.update(run_attempt=2)
        self.check(0, "superseded")
        self.check(0, "rerun", observer_attempt=2)

    def test_duplicate_or_contradictory_associations(self):
        self.sources.append(dict(self.source, id=684))
        self.check(2, "could not be verified")
        self.sources.pop()
        self.source["pull_requests"] = [{"id": 76, "number": 8, "base": self.pr["base"],
                                         "head": self.pr["head"]}]
        self.check(2, "could not be verified")

    def test_current_closure_and_changed_checkouts(self):
        self.pr["state"] = "closed"
        self.check(0, "superseded")
        self.pr["state"] = "open"
        self.pr["merge_commit_sha"] = None
        self.pr["base"]["sha"] = "e" * 40
        self.event["pull_request"]["merge_commit_sha"] = None
        self.source["pull_requests"] = [dict(id=75, number=7, base=deepcopy(self.pr["base"]), head=self.pr["head"])]
        self.check(1, "runner state was unknown")
        self.pr["head"] = dict(self.pr["head"], sha="f" * 40)
        self.check(0, "superseded")
        self.pr["head"] = self.event["pull_request"]["head"]
        self.pr["merge_commit_sha"] = MERGE
        self.caller.write_text("other reviewed configuration")
        self.check(2, "could not be verified")

    def test_older_run_does_not_own_later_occurrence_and_wait_ends_on_progress(self):
        # First listing has only an earlier occurrence at this exact head. Then the original run
        # appears and the suite is still young. The next jobs read records actual assignment.
        for job in self.receipts[collection.JOBS + collection.PAGE]["body"]["jobs"]:
            if "suite" in job["name"]:
                job["created_at"] = self.fixture.now.strftime("%Y-%m-%dT%H:%M:%SZ")
        wrapper = self.root / "appearing"
        code = """
import json, os, sys
from pathlib import Path
root = Path(__file__).parent
target = sys.argv[7]
if target in (LIST, JOBS):
    count = root / ('list-count' if target == LIST else 'jobs-count')
    idx = int(count.read_text()) if count.exists() else 0
    count.write_text(str(idx+1))
    data = json.loads((root/'responses').read_text())
    if target == LIST:
        data[target]['body']['workflow_runs'][0]['display_title'] = MARKER if idx else 'an older occurrence'
    elif idx:
        data[target]['body']['jobs'][1].update(status='in_progress',runner_id=43,runner_name='fictional-mac',
                                             runner_group_id=11,runner_group_name='fictional-group')
    (root/'responses').write_text(json.dumps(data))
os.execv(str(root/'scoped-api'), [str(root/'scoped-api'), *sys.argv[1:]])
"""
        code = code.replace("LIST", repr(LIST)).replace("JOBS", repr(collection.JOBS + collection.PAGE))
        wrapper.write_text(f"#!{sys.executable}\n" + code.replace("MARKER", repr(self.source["display_title"])))
        wrapper.chmod(0o700)
        self.check(0, "progress", wrapper=wrapper)
        self.assertEqual((self.root / "list-count").read_text(), "2")
        self.assertEqual((self.root / "jobs-count").read_text(), "2")

    def test_edit_during_wait_does_not_erase_an_unchanged_checkout(self):
        self.pr["updated_at"] = self.fixture.now.strftime("%Y-%m-%dT%H:%M:%SZ")
        self.check(1, "runner state was unknown")

    def test_full_stall_uses_at_most_30_repository_reads_and_one_late_inventory_read(self):
        import runner_availability_watch as watch
        import runner_availability_collect as collector
        jobs_route = collection.JOBS + collection.PAGE
        start = max(job["created_at"] for job in self.receipts[jobs_route]["body"]["jobs"] if "suite" in job["name"])
        zero = datetime.fromisoformat(start)
        reads = []
        elapsed = [0]
        date = lambda: zero + timedelta(seconds=elapsed[0])
        def get(app, path, projection):
            reads.append((path, elapsed[0]))
            if path == PR:
                body = self.pr
            elif path == LIFECYCLE:
                body = []
            elif path == LIST:
                body = {"total_count": 1, "workflow_runs": [self.source]}
            else:
                body = self.receipts[path]["body"]
            projected = subprocess.check_output(["jq", "-c", projection], input=json.dumps(body), text=True)
            return date().strftime("%Y-%m-%dT%H:%M:%SZ"), json.loads(projected)
        def graph(command):
            reads.append(("graphql",elapsed[0]))
            return date().strftime("%Y-%m-%dT%H:%M:%SZ"), graph_result([])
        class Clock:
            def monotonic(self):
                return elapsed[0]
            def sleep(self, seconds):
                elapsed[0] += seconds
            def now(self, timezone):
                return date()
        env = dict(GITHUB_EVENT_NAME="pull_request_target", GITHUB_REF="refs/heads/main",
                   GITHUB_REPOSITORY=collection.REPO,GITHUB_BASE_REF="main",GITHUB_HEAD_REF=BRANCH,
                   GITHUB_SHA=BASE,OPERATOR_SHA="a"*40,PR_NUMBER="7",PR_ID="75",PR_ACTION="opened",
                   PR_HEAD_SHA=HEAD,PR_UPDATED_AT=self.at,GITHUB_RUN_ATTEMPT="1",GITHUB_REPOSITORY_ID="19",
                   PR_HEAD_REPO_ID="19",PR_BASE_REPO_ID="19")
        clock = Clock()
        with (patch.dict(os.environ, env, clear=True), patch.object(watch, "time", clock),
              patch.object(watch,"now",date), patch.object(collector, "datetime", clock),
              patch.object(collector,"get",get), patch.object(watch,"get",get), patch.object(watch,"response",graph)):
            rc = watch.watch(self.fixture.app, self.fixture.app, self.policy, self.caller)
        self.assertEqual(rc, 1)
        group_reads = [age for path, age in reads if path.startswith("orgs/")]
        self.assertEqual(group_reads, [600], reads)
        self.assertLessEqual(len(reads)-len(group_reads), 30, reads)
        print(f"Fictional full stall: {len(reads)-len(group_reads)} repository reads (including one GraphQL query); {len(group_reads)} group GET at {group_reads[0]}s.")

    def test_second_read_suppresses_cancellation_and_subsequent_head(self):
        # Change one GET at a time, after a valid first queue observation.
        for target, field, value in [(PR, "state", "closed"), (collection.RUN, "status", "completed")]:
            with self.subTest(target=target):
                count = self.root / "counter"
                count.write_text("0")
                wrapper = self.root / "change"
                wrapper.write_text(f"#!{sys.executable}\n" + """
import json, os, sys
from pathlib import Path
root = Path(__file__).parent
if sys.argv[7] == TARGET:
    count = int((root/'counter').read_text())
    (root/'counter').write_text(str(count+1))
    if count:
        data = json.loads((root/'responses').read_text())
        data[TARGET]['body'][FIELD] = VALUE
        (root/'responses').write_text(json.dumps(data))
os.execv(str(root/'scoped-api'), [str(root/'scoped-api'), *sys.argv[1:]])
""".replace("TARGET", repr(target)).replace("FIELD", repr(field)).replace("VALUE", repr(value)))
                wrapper.chmod(0o700)
                self.check(0, "superseded" if target == PR else "terminal", wrapper=wrapper)

    def test_workflow_command_injection_step_summary_symlink_and_env_hardening(self):
        import io
        from contextlib import redirect_stdout
        import runner_availability_watch as watch

        # 1. Workflow command injection neutralization in _escape_annotation and deliver().
        injected = "alert 100%\r\n::add-mask::secret\n##[error]spoof\x07"
        escaped = watch._escape_annotation(injected)
        self.assertNotIn("\r", escaped)
        self.assertNotIn("\n", escaped)
        self.assertNotIn("::", escaped)
        self.assertNotIn("##[", escaped)
        self.assertIn("%25", escaped)
        self.assertIn("%0D%0A", escaped)
        for tricky in (":::error::spoof", "::::", ":::::", "###[error]spoof", "####[debug]spoof"):
            with self.subTest(tricky=tricky):
                cleaned = watch._escape_annotation(tricky)
                self.assertNotIn("::", cleaned)
                self.assertNotIn("##[", cleaned)

        # 2. GITHUB_STEP_SUMMARY rejects symlinks, relative paths, directories, and FIFOs without hanging.
        real_summary = self.root / "summary.md"
        self.check(1, "runner state was unknown", extra_env={"GITHUB_STEP_SUMMARY": str(real_summary)})
        self.assertIn("No runner had taken", real_summary.read_text(encoding="utf-8"))
        self.assertIn("source=683/1", real_summary.read_text(encoding="utf-8"))

        target = self.root / "victim.md"
        target.write_text("untouched\n", encoding="utf-8")
        sym_summary = self.root / "sym-summary.md"
        sym_summary.symlink_to(target)
        self.check(2, "could not be verified", extra_env={"GITHUB_STEP_SUMMARY": str(sym_summary)})
        self.assertEqual(target.read_text(encoding="utf-8"), "untouched\n")
        self.check(2, "could not be verified", extra_env={"GITHUB_STEP_SUMMARY": "relative-summary.md"})

        dir_summary = self.root / "summary-dir"
        dir_summary.mkdir()
        (self.root / "seen").write_text("")
        self.check(2, "could not be verified", extra_env={"GITHUB_STEP_SUMMARY": str(dir_summary)})
        self.assertEqual((self.root / "seen").read_text(), "")

        fifo_summary = self.root / "summary.fifo"
        os.mkfifo(fifo_summary)
        (self.root / "seen").write_text("")
        self.check(2, "could not be verified", extra_env={"GITHUB_STEP_SUMMARY": str(fifo_summary)})
        self.assertEqual((self.root / "seen").read_text(), "")
        with self.assertRaises((OSError, ValueError)):
            watch._append_step_summary(str(fifo_summary), "alert", "timing")
        reader_fd = os.open(str(fifo_summary), os.O_RDONLY | os.O_NONBLOCK)
        try:
            with self.assertRaises(ValueError):
                watch._append_step_summary(str(fifo_summary), "alert", "timing")
        finally:
            os.close(reader_fd)

        # 2b. event_context() rejects symlink and FIFO caller files without TOCTOU or hang.
        sym_caller = self.root / "sym-caller.yml"
        sym_caller.symlink_to(self.caller)
        fifo_caller = self.root / "fifo-caller.yml"
        os.mkfifo(fifo_caller)
        for bad_caller in (sym_caller, fifo_caller, dir_summary):
            with self.subTest(bad_caller=bad_caller.name):
                with self.assertRaises((OSError, ValueError)):
                    watch.event_context(self.policy, bad_caller)

        # 3. Non-canonical numeric env vars, unsafe head ref, and symlink caller are refused.
        for env_patch in (
            {"PR_NUMBER": "+7"},
            {"PR_ID": "7_5"},
            {"GITHUB_RUN_ATTEMPT": "+1"},
            {"GITHUB_HEAD_REF": "bad\n::error::spoof"},
            {"GITHUB_HEAD_REF": ""},
        ):
            with self.subTest(env_patch=env_patch):
                self.check(2, "could not be verified", extra_env=env_patch)

        # 4. Future PR updated_at, future lifecycle event, and spoofed fullDatabaseId are refused.
        future = (self.fixture.now + timedelta(minutes=5)).strftime("%Y-%m-%dT%H:%M:%SZ")
        self.pr["updated_at"] = future
        self.check(2, "could not be verified")
        self.pr["updated_at"] = self.at

        bad_graph = graph_result([{"event": "closed", "created_at": future}])
        self.check(2, "could not be verified", graph_override=bad_graph)
        bad_id_graph = graph_result([])
        bad_id_graph["data"]["repository"]["pullRequest"]["fullDatabaseId"] = "075"
        self.check(2, "could not be verified", graph_override=bad_id_graph)

        # 5. Clock skew making deliver() queue_age_s < 600 fails closed.
        evidence = {
            "inventory": None,
            "jobs": {"at": self.receipts[collection.JOBS + collection.PAGE]["body"]["jobs"][0]["created_at"],
                     "body": self.receipts[collection.JOBS + collection.PAGE]["body"]},
            "latest": {"at": self.at, "body": self.run},
            "evaluated_at": self.at,
        }
        skewed_now = datetime.fromisoformat(self.at) + timedelta(seconds=10)
        with (patch.dict(os.environ, {"GITHUB_SHA": BASE, "OPERATOR_SHA": "a" * 40}, clear=False),
              patch.object(watch, "now", lambda: skewed_now),
              redirect_stdout(io.StringIO())):
            with self.assertRaises(ValueError):
                watch.deliver(self.policy, 683, self.pr, evidence, "No runner had taken the suite.")

    def test_close_merge_or_force_push_with_real_timeline_events_exits_zero(self):
        """#3101: a real GitHub close, merge, or force-push updates both PR state/head and GraphQL timelineItems;
        watch must exit 0 ('PR superseded or closed.') rather than failing verification with exit 2."""
        cases = (
            ("closed", {"state": "closed"}, [{"event": "closed", "created_at": self.at}]),
            ("merged", {"state": "closed"}, [
                {"event": "merged", "created_at": self.at},
                {"event": "closed", "created_at": self.at},
            ]),
            ("force-pushed", {"head": {**self.pr["head"], "sha": "f" * 40}}, [
                {"event": "head_ref_force_pushed", "created_at": self.at},
            ]),
        )
        for label, pr_patch, timeline_events in cases:
            with self.subTest(transition=label):
                count_file = self.root / f"transition-{label}"
                count_file.write_text("0")
                wrapper = self.root / f"wrapper-{label}"
                graph_after = graph_result(timeline_events)
                wrapper.write_text(
                    f"#!{sys.executable}\n"
                    "import json, os, sys\n"
                    "from pathlib import Path\n"
                    "root = Path(__file__).parent\n"
                    f"count_file = Path({str(count_file)!r})\n"
                    "seen = int(count_file.read_text())\n"
                    f"if sys.argv[7] == {PR!r}:\n"
                    "    count_file.write_text(str(seen + 1))\n"
                    "    if seen == 1:\n"
                    "        data = json.loads((root / 'responses').read_text())\n"
                    f"        data[{PR!r}]['body'].update({pr_patch!r})\n"
                    f"        data['graphql']['body'] = {graph_after!r}\n"
                    "        (root / 'responses').write_text(json.dumps(data))\n"
                    "elif sys.argv[7] == 'graphql' and seen >= 1:\n"
                    "    data = json.loads((root / 'responses').read_text())\n"
                    f"    data['graphql']['body'] = {graph_after!r}\n"
                    "    (root / 'responses').write_text(json.dumps(data))\n"
                    "os.execv(str(root / 'scoped-api'), [str(root / 'scoped-api'), *sys.argv[1:]])\n",
                    encoding="utf-8",
                )
                wrapper.chmod(0o700)
                self.check(0, "PR superseded or closed.", wrapper=wrapper)

        # Mid-alert race: PR closes right between the pre-lifecycle current() check and verify_lifecycle().
        with self.subTest(transition="mid-alert-close"):
            count_file = self.root / "transition-mid-alert"
            count_file.write_text("0")
            wrapper = self.root / "wrapper-mid-alert"
            graph_after = graph_result([{"event": "closed", "created_at": self.at}])
            wrapper.write_text(
                f"#!{sys.executable}\n"
                "import json, os, sys\n"
                "from pathlib import Path\n"
                "root = Path(__file__).parent\n"
                f"count_file = Path({str(count_file)!r})\n"
                "seen = int(count_file.read_text())\n"
                f"if sys.argv[7] == {PR!r}:\n"
                "    count_file.write_text(str(seen + 1))\n"
                "elif sys.argv[7] == 'graphql':\n"
                "    data = json.loads((root / 'responses').read_text())\n"
                f"    data[{PR!r}]['body']['state'] = 'closed'\n"
                f"    data['graphql']['body'] = {graph_after!r}\n"
                "    (root / 'responses').write_text(json.dumps(data))\n"
                "os.execv(str(root / 'scoped-api'), [str(root / 'scoped-api'), *sys.argv[1:]])\n",
                encoding="utf-8",
            )
            wrapper.chmod(0o700)
            self.check(0, "PR superseded or closed.", wrapper=wrapper)


if __name__ == "__main__":
    unittest.main()
