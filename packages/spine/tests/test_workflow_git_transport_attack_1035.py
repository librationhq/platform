"""Attack of #1035: the Git branch transport driven through the ordinary publisher entry.

Fictional, credential-free disposable bare repositories only: a destination that also carries
unrelated refs and objects, the holder's snapshot, and another writer's clone. Every Git command,
the transport's included, runs through `guarded`: it maps the transport's canonical URL to the
local destination and refuses, without running anything, any argument that still names a network
endpoint. Each publisher attempt is a fresh process, so a restart is a real one. Custody and its
checkpoint are real SQLite files; receipt reads, scans and the POST are in-process fictions.
"""
import json
import os
import select
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from packages.spine.tests import test_workflow_transfer as fixture
from tools.workflow_git_transport import GitBranchTransport
from tools.workflow_publisher import ReceiptOperation, publish_workflow
from tools.workflow_receipt_reader import GitHubReceiptScope
from tools.workflow_transfer import (
    OwnerRequest, PathRegistration, PullRequest, ReceiptComment, ReceiptPending, ReviewGrant, Transfer,
    TransferRefused,
)

ROOT = Path(__file__).resolve().parents[3]
REPOSITORY = "example-campus/fictional-publisher"
BRANCH = "refs/heads/codex/fictional-review"
NEIGHBOR = "refs/heads/codex/fictional-neighbor"
WORKFLOW = ".github/workflows/fictional-sweep.yml"
PUBLISHER = "fictional-publisher"
NETWORK = ("://", "github.com", "git@")
CHILD = ("import sys; sys.path.insert(0, sys.argv[1]); "
         "from packages.spine.tests import test_workflow_git_transport_attack_1035 as t; t.attempt_main(sys.argv[2:])")


class NetworkArgument(AssertionError):
    """A Git argument still names a network endpoint; nothing was run."""


def canonical(repository=REPOSITORY):
    return f"https://github.com/{repository}.git"


def git_env():
    env = {
        "PATH": os.environ["PATH"], "LC_ALL": "C", "GIT_CONFIG_NOSYSTEM": "1", "GIT_TERMINAL_PROMPT": "0",
        "GIT_NO_LAZY_FETCH": "1", "GIT_ALLOW_PROTOCOL": "file",
        "GIT_AUTHOR_NAME": "Fictional Holder", "GIT_AUTHOR_EMAIL": "holder@example.edu",
        "GIT_COMMITTER_NAME": "Fictional Holder", "GIT_COMMITTER_EMAIL": "holder@example.edu",
        "GIT_AUTHOR_DATE": "2026-06-01T00:00:00Z", "GIT_COMMITTER_DATE": "2026-06-01T00:00:00Z",
    }
    for name in ("HOME", "TMPDIR", "GIT_TRACE"):
        if name in os.environ:
            env[name] = os.environ[name]
    return env


def guarded(command, *, destination=None, log=None, stdin=None):
    """Map the canonical URL to the local destination; refuse any network argument before running."""
    args = tuple(str(destination) if destination is not None and arg == canonical() else arg for arg in command)
    if not args or args[0] != "git" or any(mark in arg for arg in args for mark in NETWORK):
        raise NetworkArgument("refused to run a Git command that names a network endpoint")
    result = subprocess.run(args, env=git_env(), input=stdin, capture_output=True, timeout=60)
    if log is not None:
        with open(log, "a", encoding="utf-8") as file:
            file.write(json.dumps({"args": args[1:], "rc": result.returncode,
                                   "stdout": result.stdout.decode("utf-8", "replace")}) + "\n")
    return result


def git(repo, *args, stdin=None):
    result = guarded(("git", "--no-replace-objects", f"--git-dir={repo}", *args),
                     stdin=None if stdin is None else stdin.encode())
    if result.returncode:
        raise AssertionError(f"fictional git {args[0]} failed: {result.stderr.decode(errors='replace')}")
    return result.stdout.decode().strip()


def objects(repo):
    return set(git(repo, "cat-file", "--batch-all-objects", "--batch-check=%(objectname)").split())


def refs(repo):
    listed = git(repo, "for-each-ref", "--format=%(refname) %(objectname)")
    return dict(line.split() for line in listed.splitlines())


def other_writer_advance(root):
    """Another writer's clone builds on the current destination tip and pushes it normally."""
    destination, other = root / "destination.git", root / "other.git"
    git(other, "fetch", "--quiet", "--no-tags", "--no-auto-maintenance", str(destination),
        f"+{BRANCH}:refs/remotes/review")
    tip = git(other, "rev-parse", "refs/remotes/review")
    note = git(other, "hash-object", "-w", "--stdin", stdin=f"Fictional other-writer note on {tip}.\n")
    tree = git(other, "mktree", stdin=git(other, "ls-tree", tip) + f"\n100644 blob {note}\tother-writer-note.txt\n")
    commit = git(other, "commit-tree", tree, "-p", tip, "-m", "Fictional other writer")
    git(other, "push", "--quiet", "--no-follow-tags", str(destination), f"{commit}:{BRANCH}")
    with open(root / "other-writer.jsonl", "a", encoding="utf-8") as file:
        file.write(json.dumps({"parent": tip, "commit": commit, "tree": tree, "note": note}) + "\n")
    return commit


def load_operation(root):
    facts = json.loads((root / "operation.json").read_text(encoding="utf-8"))["operation"]
    return ReceiptOperation(
        GitHubReceiptScope(**facts["scope"]), facts["registration_id"], PathRegistration(**facts["registration"]),
        PullRequest(**facts["pull_request"]),
        OwnerRequest(facts["request"]["requester"], Transfer(**facts["request"]["transfer"])),
        ReviewGrant(facts["grant"]["reviewer"], Transfer(**facts["grant"]["transfer"])), facts["candidate_commit"],
    )


def attempt_main(argv):
    """One publisher process. Triggers name a boundary: `<before|after>:<git verb>#<n>:<action>`, or a
    receipt-side point (`post:exit-before`, `post:exit-after`, `return:exit`)."""
    root, visible, triggers = Path(argv[0]), argv[1] == "1", set(argv[2:])
    operation = load_operation(root)
    destination, snapshot, log = root / "destination.git", root / "snapshot.git", root / "git-log.jsonl"
    target = operation.request.transfer
    seen = {}

    def run_git(command):
        prefix = ("git", "--no-replace-objects", f"--git-dir={snapshot}", "--no-lazy-fetch",
                  "-c", "http.followRedirects=false")
        assert command[:6] == prefix and "fetch" not in command, command
        tag = f"{command[6]}#{seen.setdefault(command[6], 0) + 1}"
        seen[command[6]] += 1
        for when in ("before", "after"):
            if when == "after":
                result = guarded(command, destination=destination, log=log)
            if f"{when}:{tag}:exit" in triggers:
                os._exit(80 if when == "before" else 81)
            if f"{when}:{tag}:advance" in triggers:
                other_writer_advance(root)
            if f"{when}:{tag}:hold" in triggers:
                print(json.dumps({"held": f"{when}:{tag}"}), flush=True)
                sys.stdin.readline()
        if f"after:{tag}:lose" in triggers:
            raise subprocess.TimeoutExpired(command, 60)
        return result

    def scan_branch(repo, supplied):
        assert (Path(repo), supplied) == (snapshot, operation)
        shown = git(snapshot, "show", "-s", "--format=%T%n%P", operation.candidate_commit).splitlines()
        assert shown == [target.tree, target.expected_head], shown

    def scan_receipt(repository, pull_request, body):
        assert (repository, pull_request) == (target.repository, target.pull_request)
        assert body.partition("\n")[0] == f"Workflow publication receipt for {operation.candidate_commit}"

    def post(repository, pull_request, body):
        if "post:exit-before" in triggers:
            os._exit(85)
        fixture._post_fictional_comment(root / "posts.db", repository, pull_request, body)
        if "post:exit-after" in triggers:
            os._exit(86)

    def projection():
        found = fixture._fictional_posts(root / "posts.db") if visible else []
        return fixture._receipt_projection(operation.scope, found)

    try:
        transport = GitBranchTransport(snapshot, operation, run_git=run_git)
        receipt = publish_workflow(
            operation, store=root / "custody" / "receipt.db",
            checkpoint=lambda key, before, after: fixture._compare_checkpoint(
                root / "witness" / "checkpoint.db", key, before, after),
            read_destination=transport.read_destination, update_branch=transport.update_branch,
            scan_branch=scan_branch, scan_receipt=scan_receipt,
            graphql=lambda query, variables: projection().graphql(query, variables),
            rest_get=lambda route: projection().rest(route), post=post,
        )
    except ReceiptPending as error:
        outcome = {"outcome": "pending", "message": str(error)}
    except TransferRefused as error:
        outcome = {"outcome": "refused", "message": str(error)}
    else:
        if "return:exit" in triggers:
            os._exit(88)
        outcome = {"outcome": "receipt", "id": receipt}
    print(json.dumps(outcome), flush=True)


class GitTransportAttack(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = root = Path(folder.name)
        self.destination, self.snapshot, self.other = (root / f"{n}.git" for n in ("destination", "snapshot", "other"))
        for repo in (self.destination, self.snapshot, self.other):
            git(repo, "init", "--quiet", "--bare", "--template=", "--initial-branch=main")
        git(self.destination, "config", "core.logAllRefUpdates", "always")

        # The holder pre-stages the approved expected head and the candidate in its own bare snapshot.
        snap = self.snapshot
        readme = git(snap, "hash-object", "-w", "--stdin", stdin="Fictional trial.\n")
        base_entry = f"100644 blob {readme}\tREADME.md\n"
        self.head = git(snap, "commit-tree", git(snap, "mktree", stdin=base_entry), "-m", "Fictional prepared branch")
        workflow = git(snap, "hash-object", "-w", "--stdin", stdin="name: Fictional transfer fixture\n")
        workflows = git(snap, "mktree", stdin=f"100644 blob {workflow}\tfictional-sweep.yml\n")
        github = git(snap, "mktree", stdin=f"040000 tree {workflows}\tworkflows\n")
        self.tree = git(snap, "mktree", stdin=f"040000 tree {github}\t.github\n" + base_entry)
        self.candidate = git(snap, "commit-tree", self.tree, "-p", self.head, "-m", "Fictional approved transfer")
        self.staged = objects(snap)
        self.assertEqual(len(self.staged), 8)

        # The destination already has the PR branch at the expected head, plus unrelated refs and objects.
        dest = self.destination
        git(dest, "fetch", "--quiet", "--no-tags", "--no-write-fetch-head", "--no-auto-maintenance", str(snap), self.head)
        for ref in ("refs/heads/main", BRANCH):
            git(dest, "update-ref", ref, self.head)
        self.unrelated = set()
        for ref, text in ((NEIGHBOR, "neighbour"), ("refs/pull/17/head", "pull-head"),
                          ("refs/heads/codex/fictional-unrelated", "unrelated")):
            note = git(dest, "hash-object", "-w", "--stdin", stdin=f"Fictional {text}-only note.\n")
            tree = git(dest, "mktree", stdin=f"{base_entry}100644 blob {note}\t{text}-note.txt\n")
            commit = git(dest, "commit-tree", tree, "-p", self.head, "-m", f"Fictional {text} work")
            git(dest, "update-ref", ref, commit)
            self.unrelated |= {note, tree, commit}
        tag = git(dest, "mktag", stdin=(f"object {commit}\ntype commit\ntag fictional-tag\n"
                                        "tagger Fictional Tagger <tagger@example.edu> 1780272000 +0000\n\nFictional tag.\n"))
        git(dest, "update-ref", "refs/tags/fictional-tag", tag)
        self.unrelated |= {tag, git(dest, "hash-object", "-w", "--stdin", stdin="Fictional loose note.\n")}
        self.assertFalse(self.unrelated & self.staged)

        target = Transfer(REPOSITORY, 17, BRANCH, self.head, self.tree)
        pr = PullRequest(REPOSITORY, 17, BRANCH, "fictional-owner", "fictional-maker")
        grant = ReviewGrant("fictional-reviewer", target)
        registration = PathRegistration(REPOSITORY, WORKFLOW, PUBLISHER, grant.reviewer, active=True)
        self.body = f"Workflow publication receipt for {self.candidate}\n" + json.dumps({
            "repository": REPOSITORY, "pull_request": 17, "destination": BRANCH, "expected_head": self.head,
            "commit": self.candidate, "tree": self.tree, "publisher": PUBLISHER, "paths": [WORKFLOW],
        }, sort_keys=True)
        scope = fixture.FictionalGitHubReceiptReads(ReceiptComment(1, REPOSITORY, 17, PUBLISHER, self.body)).scope
        self.operation = ReceiptOperation(scope, "fictional-registration", registration, pr,
                                          OwnerRequest(pr.owner, target), grant, self.candidate)
        (root / "operation.json").write_text(self.operation.binding(), encoding="utf-8")
        for name in ("custody", "witness"):
            (root / name).mkdir()
        fixture._publisher_fixture_state(root, "provision", self.operation)

    # -- processes and observations -------------------------------------------------------------

    def start(self, *triggers, visible=True):
        process = subprocess.Popen(
            [sys.executable, "-E", "-s", "-B", "-c", CHILD, str(ROOT), str(self.root), "1" if visible else "0",
             *triggers],
            env=git_env(), cwd=self.root, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            text=True,
        )
        self.addCleanup(lambda: process.poll() is None and (process.kill(), process.communicate()))
        return process

    def finish(self, process, *, status=0, resume=None):
        stdout, stderr = process.communicate(input=resume, timeout=120)
        self.assertEqual((process.returncode, stderr), (status, ""), stdout)
        return json.loads(stdout) if status == 0 else stdout

    def attempt(self, *triggers, visible=True, status=0):
        return self.finish(self.start(*triggers, visible=visible), status=status)

    def wait_held(self, process):
        self.assertTrue(select.select([process.stdout], [], [], 60)[0], "publisher never reached its hold")
        return json.loads(process.stdout.readline())["held"]

    def log(self, verb):
        path = self.root / "git-log.jsonl"
        lines = path.read_text(encoding="utf-8").splitlines() if path.exists() else []
        return [entry for entry in map(json.loads, lines) if verb in entry["args"]]

    def landed(self):
        """Publisher writes the destination itself recorded: reflog entries that set the branch to the candidate."""
        entries = git(self.destination, "reflog", "show", "--no-abbrev", "--format=%H %gs", BRANCH).splitlines()
        return sum(1 for line in entries if line.split()[0] == self.candidate)

    def custody(self):
        state = fixture._read_custody_state(self.root / "custody" / "receipt.db")
        digest = fixture._checkpoint_digest(self.operation.binding(), state)
        fixture._compare_checkpoint(self.root / "witness" / "checkpoint.db", self.operation.key(), digest, digest)
        return state

    def posts(self):
        return fixture._fictional_posts(self.root / "posts.db")

    def other_writer(self):
        path = self.root / "other-writer.jsonl"
        return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()] if path.exists() else []

    def assert_snapshot(self, at):
        """The snapshot holds exactly what the holder staged and at most the approved branch pointer."""
        self.assertEqual(refs(self.snapshot), {BRANCH: at} if at else {})
        held = objects(self.snapshot)
        self.assertEqual(held, self.staged)
        foreign = {oid for entry in self.other_writer() for oid in (entry["commit"], entry["tree"], entry["note"])}
        self.assertFalse(held & (self.unrelated | foreign))

    def assert_unrelated_refs_untouched(self):
        current = refs(self.destination)
        for ref in ("refs/heads/main", NEIGHBOR, "refs/pull/17/head", "refs/tags/fictional-tag"):
            self.assertIn(ref, current)
        self.assertEqual(current["refs/heads/main"], self.head)

    def assert_published_once(self):
        self.assertEqual(refs(self.destination)[BRANCH], self.candidate)
        self.assertEqual(self.landed(), 1)
        self.assertEqual(self.posts(), [(1, REPOSITORY, 17, self.body)])
        self.assertEqual(self.custody(), "receipt:1")
        self.assert_snapshot(self.candidate)
        self.assert_unrelated_refs_untouched()

    # -- 0. the network guard ---------------------------------------------------------------------

    def test_guard_refuses_network_arguments_before_running_anything(self):
        log = self.root / "guard-log.jsonl"
        for command in (("git", "ls-remote", "--", canonical("example-campus/elsewhere"), BRANCH),
                        ("git", "push", "git@example.edu:example-campus/fictional.git", "HEAD"),
                        ("git", "fetch", "ssh://example.edu/fictional.git"),
                        ("git", "-c", "remote.x.url=github.com/example-campus/fictional", "ls-remote", "x")):
            with self.assertRaises(NetworkArgument):
                guarded(command, destination=self.destination, log=log)
        self.assertFalse(log.exists())
        mapped = guarded(("git", f"--git-dir={self.snapshot}", "ls-remote", "--refs", "--", canonical(), BRANCH),
                         destination=self.destination, log=log)
        self.assertEqual((mapped.returncode, mapped.stdout.decode()), (0, f"{self.head}\t{BRANCH}\n"))

        # A transport whose URL the harness does not map is refused by the guard, not sent.
        elsewhere = "example-campus/fictional-elsewhere"
        target = Transfer(elsewhere, 17, BRANCH, self.head, self.tree)
        pr = PullRequest(elsewhere, 17, BRANCH, "fictional-owner", "fictional-maker")
        scope = fixture.FictionalGitHubReceiptReads(ReceiptComment(1, elsewhere, 17, PUBLISHER, "x")).scope
        operation = ReceiptOperation(scope, "fictional-registration",
                                     PathRegistration(elsewhere, WORKFLOW, PUBLISHER, "fictional-reviewer", True),
                                     pr, OwnerRequest(pr.owner, target), ReviewGrant("fictional-reviewer", target),
                                     self.candidate)
        transport = GitBranchTransport(self.snapshot, operation,
                                       run_git=lambda c: guarded(c, destination=self.destination, log=log))
        with self.assertRaises(NetworkArgument):
            transport.read_destination()
        # One mapped read and the constructor's three local commands ran; the unmapped read did not.
        self.assertEqual(len(log.read_text(encoding="utf-8").splitlines()), 4)

    # -- 1. the normal case: a caller awaiting a clear outcome -----------------------------------

    def test_normal_caller_gets_one_write_one_receipt_and_a_read_only_repeat(self):
        self.assertEqual(self.attempt(), {"outcome": "receipt", "id": 1})
        self.assert_published_once()
        pushes = len(self.log("push"))
        self.assertEqual(pushes, 1)
        self.assertEqual(self.attempt(), {"outcome": "receipt", "id": 1})
        self.assertEqual(len(self.log("push")), pushes)
        self.assert_published_once()

    def test_caller_awaiting_a_delayed_receipt_gets_it_without_a_second_write_or_post(self):
        self.assertEqual(self.attempt(visible=False),
                         {"outcome": "pending", "message": "PR receipt not confirmed for the published commit"})
        self.assertEqual((self.custody(), len(self.posts()), self.landed()), ("reserved", 1, 1))
        self.assertEqual(self.attempt(visible=False)["outcome"], "pending")
        self.assertEqual(self.attempt(), {"outcome": "receipt", "id": 1})
        self.assertEqual(len(self.log("push")), 1)
        self.assert_published_once()

    # -- 2. an acknowledgment lost during publication ---------------------------------------------

    def test_lost_push_acknowledgment_restart_recovers_the_same_single_receipt(self):
        self.assertEqual(self.attempt("after:push#1:lose"),
                         {"outcome": "pending", "message": "exact Git branch update could not be confirmed"})
        self.assertEqual((refs(self.destination)[BRANCH], self.landed()), (self.candidate, 1))
        self.assertEqual((self.custody(), self.posts()), ("ready", []))
        self.assert_snapshot(self.head)
        self.assertEqual(self.attempt(), {"outcome": "receipt", "id": 1})
        self.assertEqual(self.attempt(), {"outcome": "receipt", "id": 1})
        self.assertEqual(len(self.log("push")), 1)
        self.assert_published_once()

    # -- 3. a different writer advances the agreed destination ------------------------------------

    def test_other_writer_before_the_first_read_is_refused_without_a_write(self):
        moved = other_writer_advance(self.root)
        for _ in range(2):
            self.assertEqual(self.attempt(), {"outcome": "refused",
                                              "message": "destination branch is no longer at the expected head"})
        self.assertEqual((refs(self.destination)[BRANCH], self.landed(), self.log("push")), (moved, 0, []))
        self.assertEqual((self.custody(), self.posts()), ("ready", []))
        self.assert_snapshot(None)
        self.assert_unrelated_refs_untouched()

    def test_other_writer_between_read_and_push_loses_the_lease_and_is_preserved(self):
        self.assertEqual(self.attempt("before:push#1:advance"),
                         {"outcome": "pending", "message": "exact Git branch update could not be confirmed"})
        moved = self.other_writer()[0]["commit"]
        self.assertEqual(self.log("push")[0]["rc"], 1)
        self.assertIn("[rejected] (stale info)", self.log("push")[0]["stdout"])
        self.assertEqual(self.attempt()["outcome"], "refused")
        self.assertEqual((refs(self.destination)[BRANCH], self.landed(), len(self.log("push"))), (moved, 0, 1))
        self.assertEqual((self.custody(), self.posts()), ("ready", []))
        self.assert_snapshot(self.head)
        self.assert_unrelated_refs_untouched()

    def test_other_writer_after_the_write_is_preserved_and_nothing_is_posted(self):
        """The supported part of the post-write case: no second write, no receipt, the other commit kept."""
        outcome = self.attempt("after:push#1:advance")
        self.assertEqual(outcome["outcome"], "refused")
        moved = self.other_writer()[0]
        self.assertEqual((moved["parent"], refs(self.destination)[BRANCH]), (self.candidate, moved["commit"]))
        self.assertEqual((self.landed(), len(self.log("push"))), (1, 1))
        self.assertEqual(self.attempt()["outcome"], "refused")
        self.assertEqual((self.custody(), self.posts(), len(self.log("push"))), ("ready", [], 1))
        self.assert_snapshot(self.head)

    @unittest.expectedFailure
    def test_publisher_does_not_answer_refused_after_its_own_write_landed(self):
        """OPEN. The push lands; another writer then builds on the published commit. Every answer is
        TransferRefused ("no longer at the expected head") although the approved commit is in the branch,
        and no receipt is ever recorded for it.
        EXPECTED_FAILURE: publish_workflow answers a destination that moved past its own landed write with the receipt or ReceiptPending, never TransferRefused (it needs custody, or a durable record of the branch write, read before the moved destination is refused); waits for a second writer on the destination being supported
        EXPECTED_FAILURE_PATH: tools/workflow_publisher.py
        EXPECTED_FAILURE_PATH: tools/workflow_git_transport.py
        """
        first = self.attempt("after:push#1:advance")
        self.assertEqual((self.landed(), self.other_writer()[0]["parent"]), (1, self.candidate))
        self.assertNotEqual(first["outcome"], "refused", first)
        self.assertNotEqual(self.attempt()["outcome"], "refused")

    @unittest.expectedFailure
    def test_restart_after_lost_acknowledgment_does_not_answer_refused_when_another_writer_built_on_it(self):
        """OPEN. The push lands and its acknowledgment is lost; before the restart another writer builds on the
        published commit. The restart answers TransferRefused, forever, with custody still `ready`.
        EXPECTED_FAILURE: a restart after a lost branch acknowledgment answers the receipt or ReceiptPending, never TransferRefused, once the approved commit has landed and another writer has built on it; waits for a second writer on the destination being supported
        EXPECTED_FAILURE_PATH: tools/workflow_publisher.py
        EXPECTED_FAILURE_PATH: tools/workflow_git_transport.py
        """
        self.assertEqual(self.attempt("after:push#1:lose")["outcome"], "pending")
        other_writer_advance(self.root)
        self.assertEqual((self.landed(), self.other_writer()[0]["parent"]), (1, self.candidate))
        restart = self.attempt()
        self.assertNotEqual(restart["outcome"], "refused", restart)

    @unittest.expectedFailure
    def test_read_only_repeat_after_a_recorded_receipt_does_not_answer_refused(self):
        """OPEN. The publication completes: one write, receipt 1, custody `receipt:1`. The branch owner then
        pushes on top, as a pull request ordinarily continues. A read-only repeat answers TransferRefused
        instead of the receipt that custody and the pull request both hold.
        EXPECTED_FAILURE: a repeat of a completed publication returns its recorded receipt (or ReceiptPending), never TransferRefused, after another writer advances the destination; waits for a second writer on the destination being supported
        EXPECTED_FAILURE_PATH: tools/workflow_publisher.py
        EXPECTED_FAILURE_PATH: tools/workflow_git_transport.py
        """
        self.assertEqual(self.attempt(), {"outcome": "receipt", "id": 1})
        other_writer_advance(self.root)
        self.assertEqual(self.custody(), "receipt:1")
        repeat = self.attempt()
        self.assertNotEqual(repeat["outcome"], "refused", repeat)

    # -- 4. a restart at each boundary ------------------------------------------------------------

    def test_restart_at_each_boundary_yields_one_write_and_one_receipt(self):
        boundaries = {
            "after:ls-remote#1:exit": (81, "ready"),
            "after:update-ref#1:exit": (81, "ready"),
            "before:push#1:exit": (80, "ready"),
            "after:push#1:exit": (81, "ready"),
            "after:ls-remote#2:exit": (81, "ready"),
            "after:update-ref#2:exit": (81, "ready"),
            "post:exit-after": (86, "reserved"),
            "return:exit": (88, "receipt:1"),
        }
        for trigger, (status, custody) in boundaries.items():
            with self.subTest(trigger):
                self.setUp()
                self.attempt(trigger, status=status)
                self.assertEqual(self.custody(), custody)
                self.assertEqual(self.attempt(), {"outcome": "receipt", "id": 1})
                self.assertEqual(self.attempt(), {"outcome": "receipt", "id": 1})
                self.assert_published_once()

    def test_death_after_reservation_before_post_stays_read_only_with_one_write(self):
        self.attempt("post:exit-before", status=85)
        for _ in range(2):
            self.assertEqual(self.attempt(), {"outcome": "pending",
                                              "message": "PR receipt not confirmed for the published commit"})
        self.assertEqual((self.custody(), self.posts(), self.landed(), len(self.log("push"))), ("reserved", [], 1, 1))
        self.assert_snapshot(self.candidate)

    def test_two_publishers_at_once_write_once_and_both_learn_the_one_receipt(self):
        held = self.start("before:push#1:hold")
        self.assertEqual(self.wait_held(held), "before:push#1")
        self.assertEqual(self.attempt(), {"outcome": "receipt", "id": 1})
        self.assertEqual(self.finish(held, resume="\n"), {"outcome": "receipt", "id": 1})
        pushes = self.log("push")
        self.assertEqual([entry["rc"] for entry in pushes], [0, 0])
        self.assertIn("[up to date]", pushes[1]["stdout"])
        self.assert_published_once()

    # -- 5. ls-remote against odd advertised ref sets ---------------------------------------------

    def test_missing_destination_is_pending_without_a_write(self):
        git(self.destination, "update-ref", "-d", BRANCH)
        self.assertEqual(self.attempt(), {"outcome": "pending", "message": "exact Git destination could not be read"})
        self.assertEqual((self.log("push"), self.custody(), self.posts()), ([], "ready", []))
        self.assert_snapshot(None)

    def test_tail_matching_neighbor_ref_holds_publication_pending_until_removed(self):
        decoy = "refs/heads/zz/refs/heads/codex/fictional-review"
        git(self.destination, "update-ref", decoy, self.head)
        self.assertEqual(len(self.log("ls-remote")), 0)
        self.assertEqual(self.attempt(), {"outcome": "pending", "message": "exact Git destination could not be read"})
        self.assertEqual(self.log("ls-remote")[0]["stdout"], f"{self.head}\t{BRANCH}\n{self.head}\t{decoy}\n")
        self.assertEqual((self.log("push"), self.custody()), ([], "ready"))
        git(self.destination, "update-ref", "-d", decoy)
        self.assertEqual(self.attempt(), {"outcome": "receipt", "id": 1})

    def test_destination_at_an_unapproved_commit_is_refused_and_not_acquired(self):
        git(self.destination, "update-ref", BRANCH, refs(self.destination)[NEIGHBOR])
        self.assertEqual(self.attempt()["outcome"], "refused")
        self.assertEqual((self.log("push"), self.custody()), ([], "ready"))
        self.assert_snapshot(None)

    def test_odd_advertisements_never_pass_as_the_destination(self):
        h, b = self.head.encode(), BRANCH.encode()
        exact = h + b"\t" + b + b"\n"
        odd = [
            exact + h + b"\trefs/heads/zz/" + b + b"\n", h + b"\t" + b + b"\r\n", h.upper() + b"\t" + b + b"\n",
            h[:-1] + b"\t" + b + b"\n", h + b"\t" + b + b"\tpeeled\n", b"", h + b" " + b + b"\n", exact + b"\n",
            h + b"\t" + b + b"\0\n", h + b"\t" + b.replace(b"fictional", b"Fictional") + b"\n", b"\t" + b + b"\n",
            h + b"0" + b"\t" + b + b"\n",
        ]
        for advertised in odd + [exact]:
            with self.subTest(advertised=advertised):
                def run_git(command, advertised=advertised):
                    if "ls-remote" in command:
                        return subprocess.CompletedProcess(command, 0, advertised, b"")
                    return guarded(command, destination=self.destination)
                transport = GitBranchTransport(self.snapshot, self.operation, run_git=run_git)
                if advertised is exact:
                    self.assertEqual(transport.read_destination(), (self.snapshot, self.head))
                else:
                    with self.assertRaisesRegex(ReceiptPending, "could not be read"):
                        transport.read_destination()


if __name__ == "__main__":
    unittest.main()
