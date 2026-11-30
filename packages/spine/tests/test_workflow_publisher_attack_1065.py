"""Attack on pull request 1065 (issue 1037): two publishers at once, through the public entry.

Custody `publishing` means "an attempt may have written". A second publisher process that reads it
retries the conditional push, as a restart after a crash must. When that retry lands and its
acknowledgement is lost, another writer then builds on the published commit, and the first
(fresh) attempt's own push is rejected as stale, the first attempt rolls custody back to `ready`.
The next run then answers that the destination "is no longer at the expected head": the
publisher's own write landed and its receipt is refused, the outcome issue 1037 exists to end.

The last two tests pass on the reviewed head. They witness two guards the change claims and that
no test of the change kills when broken: a retry never rolls custody back, and a recorded
publication is never pushed again.

Every interleaving is held open by construction (executor hooks and events), never by speed.
Only fictional local bare repositories are used; nothing reaches a network.
"""

from functools import partial
import json
import os
import subprocess
import threading
import unittest
from unittest.mock import patch

from packages.spine.tests import test_workflow_transfer as fixture
from tools.workflow_git_transport import GitBranchTransport
from tools.workflow_publisher import ReceiptOperation, publish_workflow
from tools.workflow_transfer import ReceiptComment, ReceiptPending, TransferRefused


class TwoPublishersAtOnceTest(unittest.TestCase):
    def setUp(self):
        trial = fixture.FictionalWorkflowPublication()
        trial.setUp()
        self.addCleanup(trial.doCleanups)
        self.trial = trial
        environment = patch.dict(os.environ, trial.env, clear=True)
        environment.start()
        self.addCleanup(environment.stop)

        target = trial.request.transfer
        self.candidate = trial.candidate()
        trial.git(trial.destination, "config", "receive.denyNonFastForwards", "true")
        receipt = ReceiptComment(
            1, target.repository, target.pull_request, trial.registration.publisher,
            f"Workflow publication receipt for {self.candidate}\n" + json.dumps({
                "repository": target.repository, "pull_request": target.pull_request,
                "destination": target.destination, "expected_head": target.expected_head,
                "commit": self.candidate, "tree": target.tree, "publisher": trial.registration.publisher,
                "paths": [trial.workflow],
            }, sort_keys=True),
        )
        scope = fixture.FictionalGitHubReceiptReads(receipt).scope
        self.operation = ReceiptOperation(scope, "fictional-registration", trial.registration,
                                          trial.pr, trial.request, trial.grant, self.candidate)
        self.root = trial.publisher.parent
        for folder in ("custody", "witness"):
            (self.root / folder).mkdir()
        fixture._publisher_fixture_state(self.root, "provision", self.operation)
        self.posts = self.root / "posts.db"
        self.url = f"https://github.com/{scope.repository}.git"
        self.landed_pushes = 0

        # The second publisher holds its own bare snapshot, pre-staged with the same approved objects,
        # and shares the one custody and its independent checkpoint, as separate processes would.
        self.second_snapshot = self.root / "second-publisher.git"
        trial.git(self.second_snapshot, "init", "--quiet", "--bare", "--template=", "--initial-branch=main")
        trial.git(self.second_snapshot, "fetch", "--quiet", "--no-tags", "--no-write-fetch-head",
                  "--no-auto-maintenance", str(trial.publisher), self.candidate)

    def transport(self, snapshot, *, before_push=None, after_push=None):
        def run_git(command):
            self.assertIn("--no-lazy-fetch", command)
            self.assertNotIn("fetch", command)
            pushing = "push" in command
            if pushing and before_push is not None:
                before_push()
            before = self.branch_head() if pushing else None
            result = subprocess.run([str(self.trial.destination) if arg == self.url else arg for arg in command],
                                    env=self.trial.env, capture_output=True, timeout=30)
            if pushing and before != self.candidate and self.branch_head() == self.candidate:
                self.landed_pushes += 1
            if pushing and after_push is not None:
                after_push(command, result)
            return result

        return GitBranchTransport(snapshot, self.operation, run_git=run_git)

    def publish(self, transport, *, scan_receipt=None):
        def projection():
            return fixture._receipt_projection(self.operation.scope, fixture._fictional_posts(self.posts))

        return publish_workflow(
            self.operation, store=self.root / "custody" / "receipt.db",
            checkpoint=partial(fixture._compare_checkpoint, self.root / "witness" / "checkpoint.db"),
            read_destination=transport.read_destination, update_branch=transport.update_branch,
            scan_branch=lambda repo, supplied: None,
            scan_receipt=scan_receipt or (lambda repository, pr, body: None),
            graphql=lambda q, v: projection().graphql(q, v), rest_get=lambda route: projection().rest(route),
            post=partial(fixture._post_fictional_comment, self.posts),
        )

    def answer(self, transport):
        try:
            return self.publish(transport)
        except (ReceiptPending, TransferRefused) as error:
            return error

    def custody(self):
        return fixture._read_custody_state(self.root / "custody" / "receipt.db")

    def branch_head(self):
        return self.trial.git(self.trial.destination, "rev-parse", self.trial.branch)

    def another_writer_builds_on_the_branch(self):
        remote, parent = self.trial.destination, self.branch_head()
        note = self.trial.git(remote, "hash-object", "-w", "--stdin", stdin=f"Fictional follow-up on {parent}.\n")
        tree = self.trial.git(remote, "mktree",
                              stdin=self.trial.git(remote, "ls-tree", parent) + f"\n100644 blob {note}\tfollow-up.txt\n")
        commit = self.trial.git(remote, "commit-tree", tree, "-p", parent, "-m", "Fictional other writer")
        self.trial.git(remote, "update-ref", self.trial.branch, commit, parent)

    def publication_landed(self):
        return subprocess.run(
            ["git", f"--git-dir={self.trial.destination}", "merge-base", "--is-ancestor",
             self.candidate, self.branch_head()], env=self.trial.env, capture_output=True,
        ).returncode == 0

    def assert_truthful_after_landing(self, state, answer):
        if self.publication_landed():
            self.assertNotEqual(
                state, "ready",
                "custody says `ready` (no attempt) although a publisher's write of the approved commit landed")
            self.assertNotIsInstance(
                answer, TransferRefused,
                f"the publisher refused ({answer}) after a publisher's own write landed (issue 1037)")
        if not isinstance(answer, int):
            self.assertEqual(fixture._fictional_posts(self.posts), [], "a receipt was posted but not returned")
        self.assertLessEqual(self.landed_pushes, 1, "the approved commit was published twice")

    def test_a_fresh_attempts_stale_rollback_never_erases_another_publishers_landed_write(self):
        """FINDING BLOCKING: tools/workflow_publisher.py publish_workflow, the BranchUpdateRejected
        handler (`transition=({"publishing"}, "ready")`) and the `state not in {"ready", "publishing"}`
        gate that lets a second process push under the first one's `publishing` mark."""
        second_publisher = []

        def second_publisher_loses_its_acknowledgement(command, result):
            raise subprocess.TimeoutExpired(command, 10)

        def while_the_first_attempt_is_publishing():
            if second_publisher:
                return
            second = self.transport(self.second_snapshot, after_push=second_publisher_loses_its_acknowledgement)
            second_publisher.append(self.answer(second))
            self.another_writer_builds_on_the_branch()

        first = self.transport(self.trial.publisher, before_push=while_the_first_attempt_is_publishing)
        with self.assertRaises(ReceiptPending):
            self.publish(first)
        self.assertEqual(len(second_publisher), 1)
        state = self.custody()
        self.assert_truthful_after_landing(state, self.answer(self.transport(self.trial.publisher)))

    def test_a_retrys_stale_rejection_never_rolls_back_the_first_attempts_landed_write(self):
        """Witness (passes on the reviewed head): the `if was_ready:` guard on the rollback."""
        first_at_push, release_first, first_done = threading.Event(), threading.Event(), threading.Event()
        first_answer = []

        def first_waits_at_its_push():
            first_at_push.set()
            self.assertTrue(release_first.wait(30), "the retry never released the first attempt")

        def first_loses_its_acknowledgement(command, result):
            raise subprocess.TimeoutExpired(command, 10)

        def first_attempt():
            try:
                first_answer.append(self.answer(self.transport(
                    self.trial.publisher, before_push=first_waits_at_its_push,
                    after_push=first_loses_its_acknowledgement)))
            finally:
                first_done.set()

        def retry_lets_the_first_land_then_another_writer_builds():
            release_first.set()
            self.assertTrue(first_done.wait(30), "the first attempt never finished")
            self.another_writer_builds_on_the_branch()

        thread = threading.Thread(target=first_attempt)
        thread.start()
        self.addCleanup(thread.join, 30)
        self.addCleanup(release_first.set)
        self.assertTrue(first_at_push.wait(30), "the first attempt never reached its push")
        self.assertEqual(self.custody(), "publishing")
        retry = self.answer(self.transport(self.second_snapshot,
                                           before_push=retry_lets_the_first_land_then_another_writer_builds))
        thread.join(30)
        self.assertIsInstance(first_answer[0], ReceiptPending)
        self.assertIsInstance(retry, ReceiptPending)
        state = self.custody()
        self.assert_truthful_after_landing(state, self.answer(self.transport(self.trial.publisher)))

    def test_a_recorded_publication_is_never_pushed_again_when_the_branch_returns_to_its_expected_head(self):
        """Witness (passes on the reviewed head): `published` custody is refused at the push gate."""
        def receipt_scan_unavailable(repository, pr, body):
            raise TransferRefused("fictional receipt scan unavailable")

        with self.assertRaisesRegex(TransferRefused, "receipt scan unavailable"):
            self.publish(self.transport(self.trial.publisher), scan_receipt=receipt_scan_unavailable)
        self.assertEqual((self.custody(), self.branch_head(), self.landed_pushes), ("published", self.candidate, 1))
        self.trial.git(self.trial.destination, "update-ref", self.trial.branch, self.trial.head, self.candidate)

        with self.assertRaisesRegex(ReceiptPending, "already attempted"):
            self.publish(self.transport(self.trial.publisher))
        self.assertEqual((self.custody(), self.branch_head(), self.landed_pushes),
                         ("published", self.trial.head, 1))
        self.assertEqual(fixture._fictional_posts(self.posts), [])


if __name__ == "__main__":
    unittest.main()
