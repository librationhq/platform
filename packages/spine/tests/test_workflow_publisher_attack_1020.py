"""The attack on pull request #1020, round one: the publisher's one receipt attempt and its custody.

Every case drives the public entry, `tools.workflow_publisher.record_publisher_receipt`, against the
change's own fictional Git fixture (two fresh bare repositories in a temporary folder), a real SQLite
custody file and a separate SQLite checkpoint in another folder. GitHub is a fictional in-process
conversation built from the change's own `FictionalGitHubReceiptReads`: nothing here reaches a network,
a token or a live registration. A crash is a `BaseException` raised at the named boundary (nothing in
the routine catches one, so the open SQLite transaction is abandoned as a dying process abandons it),
or, in the process cases, `os._exit` in a fresh interpreter. A held state is held by a pipe, never by
the machine's speed.

Every name and value here is fictional.
"""
import hashlib
import json
import os
import pathlib
import select
import sqlite3
import subprocess
import sys
import unittest
from contextlib import closing
from dataclasses import asdict, replace
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.tests import test_workflow_transfer as base  # noqa: E402
from tools import workflow_publisher, workflow_receipt_reader, workflow_transfer  # noqa: E402
from tools.workflow_transfer import (  # noqa: E402
    OwnerRequest, PathRegistration, PullRequest, ReceiptComment, ReceiptPending, ReviewGrant, Transfer,
    TransferRefused,
)

ROOT = Path(__file__).resolve().parents[3]


class Crash(BaseException):
    """The process dies here. The routine catches no BaseException."""


def _sqlite(file, mode=None):
    """Open a fictional SQLite file (module level: the suite's census reads a class's `connect` as a database)."""
    return sqlite3.connect(file) if mode is None else sqlite3.connect(file.as_uri() + f"?mode={mode}", uri=True)


def digest(binding, state):
    return hashlib.sha256(json.dumps([binding, state]).encode("utf-8")).hexdigest()


class FictionalCheckpoint:
    """An independent compare-and-advance in its own SQLite file, held apart from the custody file."""

    def __init__(self, path, hook=None):
        self.path, self.hook, self.calls = path, hook, []

    @classmethod
    def provision(cls, path, key, binding):
        path.parent.mkdir(parents=True, exist_ok=True)
        with closing(_sqlite(path)) as db, db:
            db.execute("CREATE TABLE checkpoint (operation TEXT PRIMARY KEY, digest TEXT NOT NULL)")
            db.execute("INSERT INTO checkpoint VALUES (?, ?)", (key, digest(binding, "ready")))
        return cls(path)

    def __call__(self, key, before, after):
        self.calls.append((before, after))
        if self.hook:
            self.hook("before", before, after)
        with closing(_sqlite(self.path, "rw")) as db, db:
            db.execute("BEGIN IMMEDIATE")
            if db.execute("SELECT digest FROM checkpoint WHERE operation = ?", (key,)).fetchone() != (before,):
                raise ReceiptPending("fictional checkpoint does not match custody")
            if after != before:
                db.execute("UPDATE checkpoint SET digest = ? WHERE operation = ?", (after, key))
        if self.hook:
            self.hook("after", before, after)

    def current(self):
        with closing(_sqlite(self.path, "ro")) as db:
            return db.execute("SELECT digest FROM checkpoint").fetchone()[0]


class FictionalConversation:
    """The fictional PR conversation: what the publisher posted, as the change's own read fixture shows it."""

    def __init__(self, scope, posts_db=None):
        self.scope = scope
        self.posts_db = posts_db
        self.comments = []
        self.dispatched = 0
        self.visible = True
        self.name_on_github = scope.repository
        self.failures = []
        self.on_post = None
        self.on_read = None
        self.reads = 0

    def visible_comments(self):
        if self.posts_db is None:
            return list(self.comments)
        with closing(_sqlite(self.posts_db, "ro")) as db:
            return db.execute("SELECT id, body FROM posts ORDER BY id").fetchall()

    def posted(self):
        """How many times the POST was dispatched."""
        return self.dispatched if self.posts_db is None else len(self.visible_comments())

    def post(self, repository, pull_request, body):
        if self.posts_db is None:
            self.dispatched += 1
            self.comments.append((max((n for n, _ in self.comments), default=0) + 1, body))
        else:
            with closing(_sqlite(self.posts_db)) as db, db:
                db.execute("INSERT INTO posts (body) VALUES (?)", (body,))
        if self.on_post:
            self.on_post()

    def _projection(self):
        scope = self.scope
        fixture = base.FictionalGitHubReceiptReads(ReceiptComment(
            9, scope.repository, scope.pull_request, scope.publisher, "fictional placeholder",
        ))
        fixture.repository["nameWithOwner"] = self.name_on_github
        nodes = [fixture.add_receipt(number, body) for number, body in self.visible_comments()] if self.visible else []
        fixture.pages = {None: {"totalCount": len(nodes), "nodes": nodes, "pageInfo": {
            "hasNextPage": False, "endCursor": "fictional-page-one" if nodes else None}}}
        return fixture

    def graphql(self, query, variables):
        self.reads += 1
        if self.on_read:
            self.on_read()
        if self.failures:
            raise self.failures.pop(0)
        return self._projection().graphql(query, variables)

    def rest(self, path):
        return self._projection().rest(path)


class _PublisherFixture(unittest.TestCase):
    """The change's own Git fixture, borrowed without its tests."""

    _base = base.FictionalWorkflowPublication
    branch, workflow, workflow_content = _base.branch, _base.workflow, _base.workflow_content
    setUp = _base.setUp
    git, import_objects, refs, candidate = _base.git, _base.import_objects, _base.refs, _base.candidate
    publish_fixture, publish_for_pr_receipt, receipt_ref = (
        _base.publish_fixture, _base.publish_for_pr_receipt, _base.receipt_ref)

    def arrange(self):
        self.commit = self.publish_for_pr_receipt()
        placeholder = ReceiptComment(9, self.pr.repository, self.pr.number, self.registration.publisher, "x")
        self.scope = base.FictionalGitHubReceiptReads(placeholder).scope
        self.operation = workflow_publisher.ReceiptOperation(
            self.scope, "fictional-registration-1", self.registration, self.pr, self.request, self.grant, self.commit,
        )
        self.root = self.publisher.parent
        self.store = self.root / "custody" / "receipt.db"
        self.store.parent.mkdir()
        key, binding = self.operation.key(), self.operation.binding()
        with closing(_sqlite(self.store)) as db, db:
            db.execute("CREATE TABLE receipts (operation TEXT PRIMARY KEY, binding TEXT NOT NULL, state TEXT NOT NULL)")
            db.execute("INSERT INTO receipts VALUES (?, ?, 'ready')", (key, binding))
        self.checkpoint = FictionalCheckpoint.provision(self.root / "witness" / "checkpoint.db", key, binding)
        self.github = FictionalConversation(self.scope)
        self.published = self.refs(self.destination)

    def record(self, operation=None, **overrides):
        arguments = dict(store=self.store, checkpoint=self.checkpoint, graphql=self.github.graphql,
                         rest_get=self.github.rest, post=self.github.post) | overrides
        with patch.dict(os.environ, self.env, clear=True):
            return workflow_publisher.record_publisher_receipt(self.destination, operation or self.operation,
                                                               **arguments)

    def state(self):
        with closing(_sqlite(self.store, "ro")) as db:
            return db.execute("SELECT state FROM receipts").fetchone()[0]

    def at(self, state):
        return digest(self.operation.binding(), state)

    def assert_custody(self, state, checkpoint_state, posts):
        self.assertEqual(self.state(), state)
        self.assertEqual(self.checkpoint.current(), self.at(checkpoint_state))
        self.assertEqual(self.github.posted(), posts)
        self.assertEqual(self.refs(self.destination), self.published)

    def assert_every_restart_pending(self, times=3):
        for _ in range(times):
            with self.assertRaises(ReceiptPending):
                self.record()


class CrashAtEveryBoundary(_PublisherFixture):
    """A process that dies at each boundary, then fresh calls: never a second POST."""

    def setUp(self):
        super().setUp()
        self.arrange()

    def crash_at(self, phase, before_state, after_state):
        def hook(when, before, after):
            if (when, before, after) == (phase, self.at(before_state), self.at(after_state)):
                raise Crash
        self.checkpoint.hook = hook

    def test_death_before_the_reservation_leaves_the_one_attempt_intact(self):
        self.crash_at("before", "ready", "ready")
        with self.assertRaises(Crash):
            self.record()
        self.checkpoint.hook = None
        self.assert_custody("ready", "ready", 0)
        self.assertEqual(self.record(), 1)
        self.assert_custody("receipt:1", "receipt:1", 1)

    def test_death_after_the_checkpoint_reserves_but_before_sqlite_commits_never_posts(self):
        self.crash_at("after", "ready", "reserved")
        with self.assertRaises(Crash):
            self.record()
        self.checkpoint.hook = None
        self.assert_custody("ready", "reserved", 0)
        self.assert_every_restart_pending()
        self.assert_custody("ready", "reserved", 0)

    def test_death_after_sqlite_commits_and_before_the_post_is_read_only_forever(self):
        def die():
            raise Crash
        self.github.on_read = die
        with self.assertRaises(Crash):
            self.record()
        self.github.on_read = None
        self.assert_custody("reserved", "reserved", 0)
        self.assert_every_restart_pending()
        self.assert_custody("reserved", "reserved", 0)

    def test_death_after_the_post_recovers_the_one_receipt_and_saves_its_id(self):
        def die():
            raise Crash
        self.github.on_post = die
        with self.assertRaises(Crash):
            self.record()
        self.github.on_post = None
        self.assert_custody("reserved", "reserved", 1)
        self.github.visible = False
        self.assert_every_restart_pending()
        self.github.visible = True
        self.assertEqual(self.record(), 1)
        self.assert_custody("receipt:1", "receipt:1", 1)

    def test_death_while_saving_the_id_after_the_checkpoint_stays_pending(self):
        self.crash_at("after", "reserved", "receipt:1")
        with self.assertRaises(Crash):
            self.record()
        self.checkpoint.hook = None
        self.assert_custody("reserved", "receipt:1", 1)
        self.assert_every_restart_pending()

    def test_after_confirmation_every_restart_reads_the_saved_original(self):
        self.assertEqual(self.record(), 1)
        for _ in range(3):
            self.assertEqual(self.record(), 1)
        self.assert_custody("receipt:1", "receipt:1", 1)


class OneAttemptOnly(_PublisherFixture):
    def setUp(self):
        super().setUp()
        self.arrange()

    def test_a_post_that_raises_anything_is_the_one_attempt(self):
        for error in (RuntimeError("fictional HTTP 502"), ConnectionError("fictional reset"),
                      workflow_transfer.ReceiptAcknowledgementLost()):
            with self.subTest(error=type(error).__name__):
                self.reprovision()
                def fail(error=error):
                    raise error
                self.github.on_post = fail
                self.github.visible = False
                with self.assertRaises((RuntimeError, ConnectionError, ReceiptPending)):
                    self.record()
                self.github.on_post = None
                self.assert_every_restart_pending()
                self.assert_custody("reserved", "reserved", 1)
                self.github.visible = True
                self.assertEqual(self.record(), 1)
                self.assert_custody("receipt:1", "receipt:1", 1)

    def reprovision(self):
        for path in (self.store, self.checkpoint.path):
            path.unlink()
        self.store.parent.rmdir()
        self.checkpoint.path.parent.rmdir()
        self.arrange_custody_only()

    def arrange_custody_only(self):
        self.store.parent.mkdir()
        key, binding = self.operation.key(), self.operation.binding()
        with closing(_sqlite(self.store)) as db, db:
            db.execute("CREATE TABLE receipts (operation TEXT PRIMARY KEY, binding TEXT NOT NULL, state TEXT NOT NULL)")
            db.execute("INSERT INTO receipts VALUES (?, ?, 'ready')", (key, binding))
        self.checkpoint = FictionalCheckpoint.provision(self.checkpoint.path, key, binding)
        self.github = FictionalConversation(self.scope)

    def test_saved_original_refuses_an_identical_replacement_and_a_duplicate(self):
        self.assertEqual(self.record(), 1)
        original = self.github.comments[0]
        self.github.comments.append((42, original[1]))
        with self.assertRaisesRegex(ReceiptPending, "conflicting"):
            self.record()
        self.github.comments.remove(original)
        for _ in range(3):
            with self.assertRaisesRegex(ReceiptPending, "saved comment ID"):
                self.record()
        self.assert_custody("receipt:1", "receipt:1", 1)

    def test_a_receipt_already_visible_before_the_first_attempt_is_adopted_without_a_post(self):
        self.github.comments.append((7, self.expected_body()))
        self.assertEqual(self.record(), 7)
        self.assert_custody("receipt:7", "receipt:7", 0)

    def expected_body(self):
        return f"Workflow publication receipt for {self.commit}\n" + json.dumps({
            "repository": self.pr.repository, "pull_request": self.pr.number, "destination": self.branch,
            "expected_head": self.head, "commit": self.commit, "tree": self.grant.transfer.tree,
            "publisher": self.registration.publisher, "paths": [self.workflow],
        }, sort_keys=True)


class StaleFactsBeforeTheReservation(_PublisherFixture):
    def setUp(self):
        super().setUp()
        self.arrange()

    def test_a_moved_local_branch_leaves_the_attempt_ready_and_a_corrected_one_posts_once(self):
        later = self.git(self.destination, "commit-tree", self.grant.transfer.tree, "-p", self.commit,
                         "-m", "Fictional later revision")
        self.git(self.destination, "update-ref", self.branch, later, self.commit)
        with self.assertRaisesRegex(TransferRefused, "published commit"):
            self.record()
        self.assertEqual((self.state(), self.checkpoint.current(), self.github.reads), ("ready", self.at("ready"), 0))
        self.git(self.destination, "update-ref", self.branch, self.commit, later)
        self.assertEqual(self.record(), 1)
        self.assert_custody("receipt:1", "receipt:1", 1)

    def test_changed_reissued_or_renamed_facts_leave_the_attempt_ready(self):
        renamed = "example.edu/fictional-renamed"
        changes = {
            "revoked registration": replace(self.operation, registration=replace(self.registration, active=False)),
            "reissued registration": replace(self.operation, registration_id="fictional-registration-2"),
            "renamed repository": replace(
                self.operation, scope=replace(self.scope, repository=renamed),
                registration=replace(self.registration, repository=renamed),
                pull_request=replace(self.pr, repository=renamed)),
            "other publisher app": replace(self.operation, scope=replace(self.scope, app_id=31)),
        }
        for label, operation in changes.items():
            with self.subTest(change=label), self.assertRaisesRegex(ReceiptPending, "exact operation"):
                self.record(operation)
            self.assertEqual((self.state(), self.checkpoint.current(), self.github.reads),
                             ("ready", self.at("ready"), 0))
        self.assertEqual(self.record(), 1)
        self.assert_custody("receipt:1", "receipt:1", 1)


class TheCheckpoint(_PublisherFixture):
    def setUp(self):
        super().setUp()
        self.arrange()

    def test_no_checkpoint_or_a_refusing_one_leaves_the_attempt_ready(self):
        with self.assertRaisesRegex(ReceiptPending, "no independent checkpoint"):
            self.record(checkpoint=None)
        def refuse(*_):
            raise ReceiptPending("fictional checkpoint holder refused")
        with self.assertRaisesRegex(ReceiptPending, "refused"):
            self.record(checkpoint=refuse)
        def unreachable(*_):
            raise TimeoutError("fictional checkpoint timed out")
        with self.assertRaisesRegex(ReceiptPending, "unavailable"):
            self.record(checkpoint=unreachable)
        self.assert_custody("ready", "ready", 0)
        self.assertEqual(self.record(), 1)

    def test_a_checkpoint_whose_advance_reply_is_lost_never_posts(self):
        def lose_reply(when, before, after):
            if when == "after" and after == self.at("reserved"):
                raise TimeoutError("fictional reply lost after the advance")
        self.checkpoint.hook = lose_reply
        with self.assertRaisesRegex(ReceiptPending, "unavailable"):
            self.record()
        self.checkpoint.hook = None
        self.assert_custody("ready", "reserved", 0)
        self.assert_every_restart_pending()

    def test_sqlite_rolled_back_while_the_checkpoint_is_not_stays_pending(self):
        snapshots = {"ready": self.store.read_bytes()}
        self.github.visible = False
        def keep_reserved():
            snapshots.setdefault("reserved", self.store.read_bytes())
        self.github.on_post = keep_reserved
        with self.assertRaises(ReceiptPending):
            self.record()
        self.github.on_post = None
        self.github.visible = True
        self.assertEqual(self.record(), 1)
        confirmed = self.store.read_bytes()
        for label, older in snapshots.items():
            with self.subTest(restored=label):
                self.store.write_bytes(older)
                self.github.visible = label != "ready"
                with self.assertRaises(ReceiptPending):
                    self.record()
                self.github.visible = False
                with self.assertRaises(ReceiptPending):
                    self.record()
                self.store.write_bytes(confirmed)
                self.github.visible = True
        self.assertEqual(self.github.posted(), 1)

    def test_the_checkpoint_restored_from_an_old_snapshot_while_sqlite_is_not_stays_pending(self):
        old = self.checkpoint.path.read_bytes()
        self.assertEqual(self.record(), 1)
        self.checkpoint.path.write_bytes(old)
        self.github.visible = False
        self.assert_every_restart_pending()
        self.assertEqual(self.github.posted(), 1)

    def test_a_lax_compare_with_a_true_advance_still_allows_one_post_after_a_sqlite_rollback(self):
        ready = self.store.read_bytes()
        strict = self.checkpoint
        def lax(key, before, after):
            if before != after:
                strict(key, before, after)
        self.assertEqual(self.record(checkpoint=lax), 1)
        self.store.write_bytes(ready)
        self.github.visible = False
        for _ in range(3):
            with self.assertRaises(ReceiptPending):
                self.record(checkpoint=lax)
        self.assertEqual(self.github.posted(), 1)


class AttemptSpentBeforeThePost(_PublisherFixture):
    """FINDING (OPEN): a refusal raised after the reservation commits and before the POST spends the one attempt."""

    def setUp(self):
        super().setUp()
        self.arrange()

    @unittest.expectedFailure
    def test_a_read_failure_before_the_post_leaves_the_attempt_for_the_next_process(self):
        """OPEN (attack on #1020, round one). The routine commits `reserved` (tools/workflow_publisher.py
        line 133, inside `_advance`, lines 99-104) before `record_transfer_receipt` (line 138) reads the
        conversation, and that read comes before the POST. One failed GitHub read there (the reader's own
        contract says its callbacks raise on HTTP errors) spends the one attempt while this process knows
        that no POST was sent: every later process is read-only, nothing is ever posted, and nothing in
        custody tells the custodian that the attempt never reached the transport.
        EXPECTED_FAILURE: Waits for the live publisher adapter (#625): a refusal before the POST must leave the attempt unspent.
        EXPECTED_FAILURE_PATH: tools/workflow_publisher.py
        EXPECTED_FAILURE_PATH: tools/workflow_receipt_reader.py
        """
        self.github.failures.append(ConnectionError("fictional HTTP 502 before the POST"))
        with self.assertRaisesRegex(ReceiptPending, "read failed"):
            self.record()
        self.assertEqual(self.github.posted(), 0, "the failed read came before the POST")
        self.assertEqual(self.state(), "ready", "no POST was sent: the one attempt is still unspent")
        self.assertEqual(self.record(), 1)
        self.assert_custody("receipt:1", "receipt:1", 1)

    @unittest.expectedFailure
    def test_a_stale_registered_scope_refused_by_github_leaves_the_attempt_ready(self):
        """OPEN (attack on #1020, round one). The preflight that runs before the reservation checks only
        the local Git snapshot, never the registered GitHub scope. A repository renamed on GitHub after the
        custodian provisioned the binding, read with the provisioned (stale) scope, passes the preflight,
        spends the attempt, and is refused by the conversation read before any POST: the same stale-facts
        defect the change cured for a stale checkout, reached through the scope instead.
        EXPECTED_FAILURE: Waits for the live publisher adapter (#625): a refusal before the POST must leave the attempt unspent.
        EXPECTED_FAILURE_PATH: tools/workflow_publisher.py
        EXPECTED_FAILURE_PATH: tools/workflow_receipt_reader.py
        """
        self.github.name_on_github = "example.edu/fictional-renamed"
        with self.assertRaisesRegex(ReceiptPending, "does not match the registered receipt scope"):
            self.record()
        self.assertEqual(self.github.posted(), 0, "the scope was refused before the POST")
        self.assertEqual(self.state(), "ready", "no POST was sent: the one attempt is still unspent")


def _worker():
    """One fresh publisher process: argv = folder, mode."""
    root, mode = Path(sys.argv[1]), sys.argv[2]
    facts = json.loads((root / "operation.json").read_text(encoding="utf-8"))
    operation = workflow_publisher.ReceiptOperation(
        workflow_receipt_reader.GitHubReceiptScope(**facts["scope"]), facts["registration_id"],
        PathRegistration(**facts["registration"]), PullRequest(**facts["pull_request"]),
        OwnerRequest(facts["request"]["requester"], Transfer(**facts["request"]["transfer"])),
        ReviewGrant(facts["grant"]["reviewer"], Transfer(**facts["grant"]["transfer"])), facts["candidate_commit"],
    )
    binding = operation.binding()
    store = root / ("custody-copy" if mode.endswith("own-copy") else "custody") / "receipt.db"

    def hook(when, before, after):
        reserving = (before, after) == (digest(binding, "ready"), digest(binding, "reserved"))
        if mode == "die-after-reserving-checkpoint" and when == "after" and reserving:
            os._exit(81)
        if mode.startswith("hold-in-reservation") and when == "before" and reserving:
            print("holding", flush=True)
            sys.stdin.readline()

    conversation = FictionalConversation(operation.scope, root / "posts.db")
    if mode == "die-before-post":
        conversation.on_read = lambda: os._exit(82)
    try:
        receipt = workflow_publisher.record_publisher_receipt(
            Path((root / "destination").read_text(encoding="utf-8")), operation, store=store,
            checkpoint=FictionalCheckpoint(root / "witness" / "checkpoint.db", hook),
            graphql=conversation.graphql, rest_get=conversation.rest, post=conversation.post,
        )
    except ReceiptPending:
        print("pending")
        sys.exit(75)
    except TransferRefused:
        print("refused")
        sys.exit(76)
    print(receipt)


class FreshProcesses(_PublisherFixture):
    """Real process death and two processes racing on one operation."""

    def setUp(self):
        super().setUp()
        self.arrange()
        (self.root / "operation.json").write_text(json.dumps(asdict(self.operation)), encoding="utf-8")
        (self.root / "destination").write_text(str(self.destination), encoding="utf-8")
        posts = self.root / "posts.db"
        with closing(_sqlite(posts)) as db, db:
            db.execute("CREATE TABLE posts (id INTEGER PRIMARY KEY, body TEXT NOT NULL)")
        self.github = FictionalConversation(self.scope, posts)

    def start(self, mode):
        return subprocess.Popen(
            [sys.executable, "-c",
             "from packages.spine.tests import test_workflow_publisher_attack_1020 as a; a._worker()",
             str(self.root), mode],
            cwd=ROOT, env=self.env | {"PYTHONPATH": str(ROOT), "PYTHONDONTWRITEBYTECODE": "1"},
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
        )

    def finish(self, process, status, expected, resume=None):
        with process:
            try:
                out, err = process.communicate(input=resume, timeout=30)
            except subprocess.TimeoutExpired:
                process.kill()
                process.communicate()
                raise
        self.assertEqual((process.returncode, out.strip(), err), (status, expected, ""))

    def held(self, mode):
        process = self.start(mode)
        self.addCleanup(lambda: process.poll() is None and (process.kill(), process.communicate()))
        self.assertTrue(select.select([process.stdout], [], [], 30)[0], "the holder never reached the checkpoint")
        self.assertEqual(process.stdout.readline().strip(), "holding")
        return process

    def test_a_process_killed_after_the_checkpoint_reserves_never_posts(self):
        self.finish(self.start("die-after-reserving-checkpoint"), 81, "")
        self.assert_custody("ready", "reserved", 0)
        for _ in range(3):
            self.finish(self.start("regular"), 75, "pending")
        self.assert_custody("ready", "reserved", 0)

    def test_a_process_killed_after_sqlite_commits_and_before_the_post_never_posts(self):
        self.finish(self.start("die-before-post"), 82, "")
        self.assert_custody("reserved", "reserved", 0)
        for _ in range(3):
            self.finish(self.start("regular"), 75, "pending")
        self.assert_custody("reserved", "reserved", 0)

    def test_two_processes_on_one_custody_file_post_once(self):
        holder = self.held("hold-in-reservation")
        self.finish(self.start("regular"), 75, "pending")
        self.finish(holder, 0, "1", resume="go\n")
        self.finish(self.start("regular"), 0, "1")
        self.assert_custody("receipt:1", "receipt:1", 1)

    def test_two_processes_with_separate_custody_copies_and_one_checkpoint_post_once(self):
        copy = self.root / "custody-copy"
        copy.mkdir()
        (copy / "receipt.db").write_bytes(self.store.read_bytes())
        holder = self.held("hold-in-reservation")
        self.finish(self.start("regular-own-copy"), 0, "1")
        self.finish(holder, 75, "pending", resume="go\n")
        self.finish(self.start("regular"), 75, "pending")
        self.assertEqual(self.github.posted(), 1)
        self.assertEqual(self.checkpoint.current(), self.at("receipt:1"))


if __name__ == "__main__":
    unittest.main()
