"""The attack on pull request #1024, round one: the first receipt attempt is reserved at the posting boundary.

Every case drives the public entry, `tools.workflow_publisher.record_publisher_receipt`, against the
change's own fictional Git fixture (two fresh bare repositories in a temporary folder), a real SQLite
custody file and a separate SQLite checkpoint in another folder. GitHub is a fictional in-process
conversation built from the change's own `FictionalGitHubReceiptReads`: nothing here reaches a network,
a token or a live registration. A crash is a `BaseException` raised at the named boundary (nothing in
the routine catches one, so an open SQLite transaction is abandoned as a dying process abandons it), or
`os._exit` in a fresh interpreter. A second writer runs to completion inside the first one's read (a
hook), or is held by an event or a pipe: never by the machine's speed.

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
import threading
import unittest
from contextlib import closing
from dataclasses import asdict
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
    """The fictional PR conversation: what the publisher posted, as the change's own read fixture shows it.

    `before_write` runs inside the POST callback before the fictional network write (a crash or a refusal
    there leaves zero POSTs); `on_post` runs after it. `on_read` runs before a GraphQL read is answered,
    `after_read` after its answer is fixed and before it is returned. `fail_at` maps a GraphQL read's
    ordinal to the exception it raises, and `rest_fail_at` does the same for REST reads.
    """

    def __init__(self, scope, posts_db=None):
        self.scope = scope
        self.posts_db = posts_db
        self.comments = []
        self.dispatched = 0
        self.visible = True
        self.name_on_github = scope.repository
        self.fail_at, self.rest_fail_at = {}, {}
        self.answer = None
        self.before_write = self.on_post = self.on_read = self.after_read = None
        self.reads = self.rest_reads = 0

    def visible_comments(self):
        if self.posts_db is None:
            return list(self.comments)
        with closing(_sqlite(self.posts_db, "ro")) as db:
            return db.execute("SELECT id, body FROM posts ORDER BY id").fetchall()

    def posted(self):
        """How many times the POST was written."""
        return self.dispatched if self.posts_db is None else len(self.visible_comments())

    def post(self, repository, pull_request, body):
        if self.before_write:
            self.before_write()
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
        if self.reads in self.fail_at:
            raise self.fail_at.pop(self.reads)
        if self.answer is not None:
            return self.answer
        response = self._projection().graphql(query, variables)
        if self.after_read:
            self.after_read()
        return response

    def rest(self, path):
        self.rest_reads += 1
        if self.rest_reads in self.rest_fail_at:
            raise self.rest_fail_at.pop(self.rest_reads)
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
        self.provision_custody(self.store)
        key, binding = self.operation.key(), self.operation.binding()
        self.checkpoint = FictionalCheckpoint.provision(self.root / "witness" / "checkpoint.db", key, binding)
        self.github = FictionalConversation(self.scope)
        self.published = self.refs(self.destination)

    def provision_custody(self, store):
        store.parent.mkdir()
        with closing(_sqlite(store)) as db, db:
            db.execute("CREATE TABLE receipts (operation TEXT PRIMARY KEY, binding TEXT NOT NULL, state TEXT NOT NULL)")
            db.execute("INSERT INTO receipts VALUES (?, ?, 'ready')", (self.operation.key(), self.operation.binding()))

    def reprovision(self):
        """The custodian's fresh `ready`, with evidence that nothing was posted, for the next sub-case."""
        for file in (self.store, self.checkpoint.path):
            file.unlink()
        self.store.parent.rmdir()
        self.provision_custody(self.store)
        self.checkpoint = FictionalCheckpoint.provision(
            self.checkpoint.path, self.operation.key(), self.operation.binding())
        self.github = FictionalConversation(self.scope)

    def record_raw(self, store=None, **overrides):
        arguments = dict(store=store or self.store, checkpoint=self.checkpoint, graphql=self.github.graphql,
                         rest_get=self.github.rest, post=self.github.post) | overrides
        return workflow_publisher.record_publisher_receipt(self.destination, self.operation, **arguments)

    def record(self, store=None, **overrides):
        with patch.dict(os.environ, self.env, clear=True):
            return self.record_raw(store, **overrides)

    def state(self, store=None):
        with closing(_sqlite(store or self.store, "ro")) as db:
            return db.execute("SELECT state FROM receipts").fetchone()[0]

    def at(self, state):
        return digest(self.operation.binding(), state)

    def expected_body(self):
        return f"Workflow publication receipt for {self.commit}\n" + json.dumps({
            "repository": self.pr.repository, "pull_request": self.pr.number, "destination": self.branch,
            "expected_head": self.head, "commit": self.commit, "tree": self.grant.transfer.tree,
            "publisher": self.registration.publisher, "paths": [self.workflow],
        }, sort_keys=True)

    def assert_custody(self, state, checkpoint_state, posts):
        self.assertEqual(self.state(), state)
        self.assertEqual(self.checkpoint.current(), self.at(checkpoint_state))
        self.assertEqual(self.github.posted(), posts)
        self.assertEqual(self.refs(self.destination), self.published)

    def assert_agrees(self, returned):
        """An observed receipt agrees with both custody records and with the one comment in the conversation."""
        self.assertEqual(self.state(), f"receipt:{returned}")
        self.assertEqual(self.checkpoint.current(), self.at(f"receipt:{returned}"))
        self.assertEqual(self.github.visible_comments(), [(returned, self.expected_body())])

    def assert_no_reservation_was_tried(self):
        self.assertNotIn((self.at("ready"), self.at("reserved")), self.checkpoint.calls)

    def assert_every_restart_pending(self, times=3):
        for _ in range(times):
            with self.assertRaises(ReceiptPending):
                self.record()

    def assert_one_post_then_the_same_id(self, times=3):
        self.assertEqual(self.record(), 1)
        self.assert_agrees(1)
        for _ in range(times):
            self.assertEqual(self.record(), 1)
        self.assert_custody("receipt:1", "receipt:1", 1)
        self.assert_agrees(1)


class FailedFirstConversationRead(_PublisherFixture):
    """1 and 4: a refused or failed read before the POST leaves the one attempt for exactly one later POST."""

    def setUp(self):
        super().setUp()
        self.arrange()

    def test_original_witness_one_unmarked_a_failed_read_leaves_the_attempt_for_the_next_process(self):
        self.github.fail_at[1] = ConnectionError("fictional HTTP 502 before the POST")
        with self.assertRaisesRegex(ReceiptPending, "read failed"):
            self.record()
        self.assertEqual(self.github.posted(), 0, "the failed read came before the POST")
        self.assertEqual(self.state(), "ready", "no POST was sent: the one attempt is still unspent")
        self.assert_custody("ready", "ready", 0)
        self.assertEqual(self.checkpoint.calls, [(self.at("ready"), self.at("ready"))])
        self.assert_one_post_then_the_same_id()

    def test_original_witness_two_unmarked_a_stale_scope_refused_by_github_leaves_the_attempt_ready(self):
        self.github.name_on_github = "example.edu/fictional-renamed"
        with self.assertRaisesRegex(ReceiptPending, "does not match the registered receipt scope"):
            self.record()
        self.assertEqual(self.github.posted(), 0, "the scope was refused before the POST")
        self.assertEqual(self.state(), "ready", "no POST was sent: the one attempt is still unspent")
        self.assert_custody("ready", "ready", 0)
        self.assert_no_reservation_was_tried()
        self.github.name_on_github = self.scope.repository
        self.assert_one_post_then_the_same_id()

    def test_every_kind_of_failed_first_read_keeps_ready_and_the_next_call_posts_once(self):
        failures = {
            "connection reset": ConnectionError("fictional reset"),
            "timeout": TimeoutError("fictional read timeout"),
            "rate limited": RuntimeError("fictional HTTP 403 secondary rate limit"),
        }
        answers = {
            "GraphQL errors envelope": {"errors": [{"message": "fictional upstream error"}]},
            "no JSON object": ["fictional", "list"],
            "truncated page": {"data": {"repository": {"id": "fictional-repository-node"}}},
        }
        for label in (*failures, *answers):
            with self.subTest(read=label):
                self.reprovision()
                if label in failures:
                    self.github.fail_at[1] = failures[label]
                else:
                    self.github.answer = answers[label]
                with self.assertRaises(ReceiptPending):
                    self.record()
                self.assert_custody("ready", "ready", 0)
                self.assert_no_reservation_was_tried()
                self.github.answer = None
                self.assert_one_post_then_the_same_id(times=1)

    def test_a_failed_confirming_read_of_an_already_visible_receipt_keeps_ready_and_adopts_it_later(self):
        self.github.comments.append((7, self.expected_body()))
        self.github.fail_at[2] = ConnectionError("fictional HTTP 502 on the comment node")
        with self.assertRaisesRegex(ReceiptPending, "read failed"):
            self.record()
        self.github.rest_fail_at[1] = ConnectionError("fictional HTTP 502 on the REST comment")
        with self.assertRaisesRegex(ReceiptPending, "read failed"):
            self.record()
        self.assert_custody("ready", "ready", 0)
        self.assertEqual(self.record(), 7)
        self.assert_custody("receipt:7", "receipt:7", 0)
        self.assert_agrees(7)
        self.assert_no_reservation_was_tried()

    def test_a_failed_read_after_the_post_is_the_attempt_and_recovery_saves_the_one_id(self):
        def fail_next_read():
            self.github.fail_at[self.github.reads + 1] = ConnectionError("fictional HTTP 502 after the POST")
        self.github.on_post = fail_next_read
        with self.assertRaisesRegex(ReceiptPending, "read failed"):
            self.record()
        self.github.on_post = None
        self.assert_custody("reserved", "reserved", 1)
        self.github.fail_at[self.github.reads + 1] = ConnectionError("fictional HTTP 502 on recovery")
        with self.assertRaisesRegex(ReceiptPending, "read failed"):
            self.record()
        self.assert_custody("reserved", "reserved", 1)
        self.assert_one_post_then_the_same_id()


class RestartBeforeAndAfterTheReservation(_PublisherFixture):
    """2 and 6: what a restart reports at each boundary, and that it is true of custody and the conversation."""

    def setUp(self):
        super().setUp()
        self.arrange()

    def test_death_during_the_first_read_leaves_ready_and_the_next_process_posts_once(self):
        def die():
            raise Crash
        self.github.on_read = die
        with self.assertRaises(Crash):
            self.record()
        self.github.on_read = None
        self.assert_custody("ready", "ready", 0)
        self.assert_no_reservation_was_tried()
        self.assert_one_post_then_the_same_id()

    def test_death_in_the_branch_recheck_under_the_reservation_lock_leaves_ready(self):
        def die(*_, **__):
            raise Crash
        with patch.object(workflow_publisher, "verify_published_transfer", die), self.assertRaises(Crash):
            self.record()
        self.assert_custody("ready", "ready", 0)
        self.assert_no_reservation_was_tried()
        self.assert_one_post_then_the_same_id()

    def test_death_after_the_checkpoint_reserves_and_before_sqlite_commits_never_posts(self):
        def hook(when, before, after):
            if (when, before, after) == ("after", self.at("ready"), self.at("reserved")):
                raise Crash
        self.checkpoint.hook = hook
        with self.assertRaises(Crash):
            self.record()
        self.checkpoint.hook = None
        self.assert_custody("ready", "reserved", 0)
        self.assert_every_restart_pending()
        self.github.visible = False
        self.assert_every_restart_pending()
        self.assert_custody("ready", "reserved", 0)

    def test_death_after_the_reservation_commits_and_before_the_write_is_read_only_forever(self):
        def die():
            raise Crash
        self.github.before_write = die
        with self.assertRaises(Crash):
            self.record()
        self.github.before_write = None
        self.assert_custody("reserved", "reserved", 0)
        for _ in range(3):
            with self.assertRaisesRegex(ReceiptPending, "not confirmed"):
                self.record()
        self.assert_custody("reserved", "reserved", 0)

    def test_death_after_the_write_recovers_the_one_receipt_and_saves_its_id(self):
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
        self.assert_one_post_then_the_same_id()

    def test_a_branch_moved_during_the_first_read_is_refused_at_the_reservation_and_ready_is_kept(self):
        later = self.git(self.destination, "commit-tree", self.grant.transfer.tree, "-p", self.commit,
                         "-m", "Fictional later revision")

        def move_branch():
            self.github.after_read = None
            self.git(self.destination, "update-ref", self.branch, later, self.commit)
        self.github.after_read = move_branch
        with self.assertRaisesRegex(TransferRefused, "published commit"):
            self.record()
        self.assertEqual((self.state(), self.checkpoint.current(), self.github.posted()),
                         ("ready", self.at("ready"), 0))
        self.git(self.destination, "update-ref", self.branch, self.commit, later)
        self.assert_one_post_then_the_same_id()

    def test_a_visible_receipt_cannot_be_adopted_from_a_ready_restored_while_the_checkpoint_is_not(self):
        ready = self.store.read_bytes()
        self.assertEqual(self.record(), 1)
        self.store.write_bytes(ready)
        reads = self.github.reads
        self.assert_every_restart_pending()
        self.assertEqual((self.state(), self.github.reads, self.github.posted()), ("ready", reads, 1))


class AnotherWriterDuringTheFirstRead(_PublisherFixture):
    """3 and 5: a second writer acts inside the first one's read: one POST, one ID, told truly."""

    def setUp(self):
        super().setUp()
        self.arrange()

    def other_writer(self, **expect):
        def run():
            self.github.on_read = self.github.after_read = None
            if "returns" in expect:
                self.assertEqual(self.record(store=expect.get("store")), expect["returns"])
            else:
                with self.assertRaises(expect["raises"]):
                    self.record(store=expect.get("store"))
        return run

    def test_a_writer_that_finishes_after_an_empty_first_read_leaves_no_second_post(self):
        self.github.after_read = self.other_writer(returns=1)
        with self.assertRaisesRegex(ReceiptPending, "already spent"):
            self.record()
        self.assert_custody("receipt:1", "receipt:1", 1)
        self.assert_agrees(1)
        self.assert_one_post_then_the_same_id()

    def test_a_writer_that_finishes_before_the_first_read_is_answered_is_adopted_without_a_post(self):
        self.github.on_read = self.other_writer(returns=1)
        self.assertEqual(self.record(), 1)
        self.assert_custody("receipt:1", "receipt:1", 1)
        self.assert_agrees(1)

    def test_a_writer_that_reserves_and_dies_during_the_first_read_leaves_recovery_read_only(self):
        def die():
            raise Crash
        self.github.before_write = die
        self.github.after_read = self.other_writer(raises=Crash)
        with self.assertRaisesRegex(ReceiptPending, "already spent"):
            self.record()
        self.github.before_write = None
        self.assert_custody("reserved", "reserved", 0)
        self.assert_every_restart_pending()
        self.assert_custody("reserved", "reserved", 0)

    def test_a_writer_between_its_write_and_its_confirmation_is_adopted_and_both_agree(self):
        posted, release, results = threading.Event(), threading.Event(), {}

        def hold_after_write():
            self.github.on_post = None
            posted.set()
            self.assertTrue(release.wait(30))

        def writer():
            try:
                results["writer"] = self.record_raw()
            except BaseException as error:  # reported below, on the test's own thread
                results["writer"] = error

        def start_writer():
            self.github.on_read = None
            self.github.on_post = hold_after_write
            thread = threading.Thread(target=writer)
            thread.start()
            results["thread"] = thread
            self.assertTrue(posted.wait(30), "the other writer never reached its write")

        self.github.on_read = start_writer
        with patch.dict(os.environ, self.env, clear=True):
            first = self.record_raw()
            self.assertEqual(self.state(), "receipt:1")
            release.set()
            results["thread"].join(30)
        self.assertEqual((first, results["writer"]), (1, 1))
        self.assert_custody("receipt:1", "receipt:1", 1)
        self.assert_agrees(1)

    def test_a_writer_on_a_second_custody_copy_with_one_checkpoint_never_lets_the_first_post_or_adopt(self):
        copy = self.root / "custody-copy" / "receipt.db"
        copy.parent.mkdir()
        copy.write_bytes(self.store.read_bytes())
        for hook in ("after_read", "on_read"):
            with self.subTest(writer_finishes=hook):
                setattr(self.github, hook, self.other_writer(returns=1, store=copy))
                with self.assertRaises(ReceiptPending):
                    self.record()
                self.assertEqual((self.state(), self.state(copy)), ("ready", "receipt:1"))
                self.assertEqual((self.checkpoint.current(), self.github.posted()), (self.at("receipt:1"), 1))
                self.assert_every_restart_pending()
                self.assertEqual(self.record(store=copy), 1)
                copy.write_bytes(self.store.read_bytes())
                self.checkpoint.path.unlink()
                self.checkpoint = FictionalCheckpoint.provision(
                    self.checkpoint.path, self.operation.key(), self.operation.binding())
                self.github = FictionalConversation(self.scope)


class PostCallbackRefusesBeforeItsWrite(_PublisherFixture):
    """FINDING (OPEN): a refusal inside the POST callback, before its write, still spends the one attempt."""

    def setUp(self):
        super().setUp()
        self.arrange()

    @unittest.expectedFailure
    def test_a_publication_scan_unavailable_before_the_write_leaves_the_attempt_for_the_next_process(self):
        """OPEN (attack on #1024, round one). The receipt body is built inside `record_transfer_receipt`,
        and the transport contract (tools/workflow_transfer.py, `create_comment`) applies the Wall 7
        publication scan inside the POST callback. The change commits `reserved` in `reserve_and_post`
        (tools/workflow_publisher.py line 143) before it calls `post` (line 145), so a scan that is
        unavailable, or any refusal raised before the write, spends the one attempt with zero POSTs: the
        same outcome the change cures for a failed read, reached through the scan instead.
        EXPECTED_FAILURE: Waits for the live publisher adapter and its Wall 7 publication scan (#625): a refusal raised inside the POST callback before its write must leave the attempt unspent.
        EXPECTED_FAILURE_PATH: tools/workflow_publisher.py
        EXPECTED_FAILURE_PATH: tools/workflow_transfer.py
        """
        def scan_unavailable():
            raise TransferRefused("fictional publication scan unavailable before the write")
        self.github.before_write = scan_unavailable
        with self.assertRaises((TransferRefused, ReceiptPending)):
            self.record()
        self.github.before_write = None
        self.assertEqual(self.github.posted(), 0, "the scan refused before the write")
        self.assertEqual(self.state(), "ready", "no POST was written: the one attempt is still unspent")
        self.assert_one_post_then_the_same_id()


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
    conversation = FictionalConversation(operation.scope, root / "posts.db")

    def hold(marker):
        def held():
            conversation.after_read = conversation.on_post = None
            print(marker, flush=True)
            sys.stdin.readline()
        return held

    if mode == "die-during-first-read":
        conversation.on_read = lambda: os._exit(91)
    if mode == "die-before-write":
        conversation.before_write = lambda: os._exit(93)
    if mode == "die-after-write":
        conversation.on_post = lambda: os._exit(94)
    if mode == "hold-after-empty-read":
        conversation.after_read = hold("empty-read")
    if mode == "hold-after-write":
        conversation.on_post = hold("posted")
    recheck = workflow_publisher.verify_published_transfer
    if mode == "die-in-recheck":
        def recheck(*_, **__):
            os._exit(92)
    try:
        with patch.object(workflow_publisher, "verify_published_transfer", recheck):
            receipt = workflow_publisher.record_publisher_receipt(
                Path((root / "destination").read_text(encoding="utf-8")), operation,
                store=root / "custody" / "receipt.db",
                checkpoint=FictionalCheckpoint(root / "witness" / "checkpoint.db"),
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
    """2, 3 and 6 with real process death and three processes on one operation."""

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
             "from packages.spine.tests import test_workflow_publisher_attack_1024 as a; a._worker()",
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

    def held(self, mode, marker):
        process = self.start(mode)
        self.addCleanup(lambda: process.poll() is None and (process.kill(), process.communicate()))
        self.assertTrue(select.select([process.stdout], [], [], 30)[0], f"the holder never reported {marker}")
        self.assertEqual(process.stdout.readline().strip(), marker)
        return process

    def assert_regular_returns_one(self, times=3):
        for _ in range(times):
            self.finish(self.start("regular"), 0, "1")
        self.assert_custody("receipt:1", "receipt:1", 1)
        self.assert_agrees(1)

    def test_a_process_killed_during_its_first_read_leaves_one_post_for_the_next(self):
        self.finish(self.start("die-during-first-read"), 91, "")
        self.assert_custody("ready", "ready", 0)
        self.assert_regular_returns_one()

    def test_a_process_killed_in_the_recheck_under_the_lock_leaves_one_post_for_the_next(self):
        self.finish(self.start("die-in-recheck"), 92, "")
        self.assert_custody("ready", "ready", 0)
        self.assert_regular_returns_one()

    def test_a_process_killed_after_the_reservation_and_before_the_write_never_posts(self):
        self.finish(self.start("die-before-write"), 93, "")
        self.assert_custody("reserved", "reserved", 0)
        for _ in range(3):
            self.finish(self.start("regular"), 75, "pending")
        self.assert_custody("reserved", "reserved", 0)

    def test_a_process_killed_after_the_write_is_recovered_with_its_one_post(self):
        self.finish(self.start("die-after-write"), 94, "")
        self.assert_custody("reserved", "reserved", 1)
        self.assert_regular_returns_one()

    def test_three_processes_one_held_after_an_empty_read_one_after_its_write_post_once_and_agree(self):
        reader = self.held("hold-after-empty-read", "empty-read")
        writer = self.held("hold-after-write", "posted")
        self.assert_custody("reserved", "reserved", 1)
        self.finish(self.start("regular"), 0, "1")
        self.finish(reader, 75, "pending", resume="go\n")
        self.finish(writer, 0, "1", resume="go\n")
        self.assert_regular_returns_one()



class _Interleaving:
    """Names each call, counts its events, and at a planned event crashes it or runs another call inside it."""

    def __init__(self, test, plan):
        self.test, self.plan, self.stack, self.counts, self.results, self.fired = test, plan, [], {}, {}, set()
        self.disagreements = []

    def call(self, name):
        self.stack.append(name)
        try:
            returned = self.test.record()
        except ReceiptPending:
            self.results[name] = "pending"
        except TransferRefused:
            self.results[name] = "refused"
        except Crash:
            self.results[name] = "crash"
        else:
            # Recorded, not raised: a call nested inside a GraphQL read would have its AssertionError
            # converted to ReceiptPending by the reader, and the disagreement would be lost.
            test = self.test
            agreed = (test.state(), test.checkpoint.current(), test.github.visible_comments()) == (
                f"receipt:{returned}", test.at(f"receipt:{returned}"), [(returned, test.expected_body())])
            self.results[name] = returned if agreed else f"disagrees:{returned}"
            if not agreed:
                self.disagreements.append(name)
        finally:
            self.stack.pop()
        return self.results[name]

    def event(self, kind):
        if not self.stack:
            return
        name = self.stack[-1]
        number = self.counts[name, kind] = self.counts.get((name, kind), 0) + 1
        action = self.plan.get((name, kind, number))
        if action is None:
            return
        self.fired.add((name, kind, number))
        if action == "crash":
            raise Crash
        self.call(action)


class EveryCallbackPointOfTheFirstWriter(_PublisherFixture):
    """3, 5 and 6 over every point: a second writer or a crash inside the first one's call. One POST, one ID."""

    CALLBACKS = [(kind, number) for kind in ("read", "answered") for number in (1, 2, 3)] + [
        ("before-write", 1), ("after-write", 1)]
    CHECKPOINTS = [(kind, number) for kind in ("checkpoint-before", "checkpoint-after") for number in (1, 2, 3)]

    def setUp(self):
        super().setUp()
        self.arrange()

    def wire(self, interleaving):
        github = self.github
        github.on_read = lambda: interleaving.event("read")
        github.after_read = lambda: interleaving.event("answered")
        github.before_write = lambda: interleaving.event("before-write")
        github.on_post = lambda: interleaving.event("after-write")
        self.checkpoint.hook = lambda when, before, after: interleaving.event(f"checkpoint-{when}")

    def plans(self):
        second = [None] + [("B", *point) for point in self.CALLBACKS + self.CHECKPOINTS]
        for point in self.CALLBACKS:
            yield {("A", *point): "crash"}
            for fate in second:
                yield {("A", *point): "B"} | ({fate: "crash"} if fate else {})
        for point in self.CHECKPOINTS:
            yield {("A", *point): "crash"}

    def test_a_second_writer_or_a_crash_at_every_point_never_posts_twice_and_never_disagrees(self):
        ran, seen = 0, set()
        for hidden in (False, True):
            for plan in self.plans():
                self.reprovision()
                self.github.visible = not hidden
                interleaving = _Interleaving(self, plan)
                self.wire(interleaving)
                interleaving.call("A")
                if set(plan) - interleaving.fired:
                    continue
                ran += 1
                with self.subTest(plan=sorted(plan.items()), hidden=hidden, results=interleaving.results):
                    self.assertEqual(interleaving.disagreements, [])
                    self.assertLessEqual(self.github.posted(), 1)
                    self.assertIn(self.state(), {"ready", "reserved", "receipt:1"})
                    for result in interleaving.results.values():
                        self.assertIn(result, {1, "pending", "crash"})
                    crashed_points = {point[1] for point, action in plan.items() if action == "crash"}
                    self.github.on_read = self.github.after_read = None
                    self.github.before_write = self.github.on_post = self.checkpoint.hook = None
                    self.github.visible = True
                    stranded = self.state() != "ready" and self.github.posted() == 0
                    torn = self.checkpoint.current() != self.at(self.state())
                    try:
                        final = self.record()
                    except ReceiptPending:
                        final = "pending"
                    seen.add((interleaving.results["A"], interleaving.results.get("B"), final))
                    if final == "pending":
                        self.assertTrue(
                            (stranded and "before-write" in crashed_points)
                            or (torn and "checkpoint-after" in crashed_points),
                            "pending although no crash stranded the attempt")
                    else:
                        self.assertEqual(final, 1)
                        self.assert_custody("receipt:1", "receipt:1", 1)
                        self.assert_agrees(1)
        self.assertGreater(ran, 100)
        # The road is not vacuous: each named outcome was reached by at least one plan.
        self.assertLessEqual({
            ("pending", 1, 1),  # the second writer finished inside the first one's read: no second POST
            (1, 1, 1),  # the first writer adopted or confirmed the second one's receipt: one ID
            ("crash", None, 1),  # the first writer died before the reservation: the next call posts once
            ("crash", None, "pending"),  # it died after the reservation and before the write: read-only
            ("pending", "crash", "pending"),  # the second writer reserved and died: read-only
        }, seen)


if __name__ == "__main__":
    unittest.main()
