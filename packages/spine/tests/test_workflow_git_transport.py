"""The holder publishes through the ordinary entry using real disposable Git."""

from functools import partial
import json
import os
import subprocess
import unittest
from unittest.mock import patch

from packages.spine.tests import test_workflow_transfer as fixture
from tools.workflow_git_transport import GitBranchTransport
from tools.workflow_publisher import ReceiptOperation, publish_workflow
from tools.workflow_transfer import ReceiptComment, ReceiptPending, TransferRefused


class WorkflowGitTransportTest(unittest.TestCase):
    def setUp(self):
        trial = fixture.FictionalWorkflowPublication()
        trial.setUp()
        self.addCleanup(trial.doCleanups)
        self.trial = trial
        environment = patch.dict(os.environ, trial.env, clear=True)
        environment.start()
        self.addCleanup(environment.stop)

        self.target = target = trial.request.transfer
        self.candidate = trial.candidate()
        remote = trial.destination
        self.receiver_blob = trial.git(remote, "hash-object", "-w", "--stdin", stdin="Fictional receiver-only note.\n")
        readme = trial.git(remote, "ls-tree", trial.head, "README.md")
        receiver_tree = trial.git(remote, "mktree",
                                  stdin=f"{readme}\n100644 blob {self.receiver_blob}\treceiver-note.txt\n")
        self.intervening = trial.git(remote, "commit-tree", receiver_tree, "-p", trial.head,
                                     "-m", "Fictional concurrent branch update")
        trial.git(trial.destination, "config", "receive.denyNonFastForwards", "true")
        self.expected = ReceiptComment(
            1, target.repository, target.pull_request, trial.registration.publisher,
            f"Workflow publication receipt for {self.candidate}\n" + json.dumps({
                "repository": target.repository, "pull_request": target.pull_request,
                "destination": target.destination, "expected_head": target.expected_head,
                "commit": self.candidate, "tree": target.tree, "publisher": trial.registration.publisher,
                "paths": [trial.workflow],
            }, sort_keys=True),
        )
        scope = fixture.FictionalGitHubReceiptReads(self.expected).scope
        self.operation = ReceiptOperation(scope, "fictional-registration", trial.registration,
                                          trial.pr, trial.request, trial.grant, self.candidate)
        self.root = trial.publisher.parent
        for folder in ("custody", "witness"):
            (self.root / folder).mkdir()
        fixture._publisher_fixture_state(self.root, "provision", self.operation)
        self.posts = self.root / "posts.db"
        self.pushes = 0
        self.main = "refs/heads/main"
        self.neighbor = "refs/heads/codex/fictional-neighbor"

    def publish(self, *, advance=None, lose_result=False):
        trial = self.trial
        url = f"https://github.com/{self.operation.scope.repository}.git"

        def run_git(command):
            self.assertIn("--no-lazy-fetch", command)
            self.assertNotIn("fetch", command)
            if "ls-remote" in command:
                self.assertEqual(command[-3:], ("--", url, self.target.destination))
            pushing = "push" in command
            if pushing:
                self.assertEqual(command[-4:], (
                    f"--force-with-lease={self.target.destination}:{self.target.expected_head}",
                    "--", url, f"{self.candidate}:{self.target.destination}",
                ))
                self.pushes += 1
                if advance is not None:
                    trial.git(trial.destination, "update-ref", advance, self.intervening, trial.head)
            result = subprocess.run(
                [str(trial.destination) if arg == url else arg for arg in command],
                env=trial.env, capture_output=True, timeout=10,
            )
            if pushing and lose_result:
                self.assertEqual(result.returncode, 0)
                raise subprocess.TimeoutExpired(command, 10)
            return result

        def scan_branch(repo, operation):
            self.assertEqual(operation, self.operation)
            self.assertEqual(trial.git(repo, "show", "-s", "--format=%T%n%P", self.candidate).splitlines(),
                             [self.target.tree, trial.head])

        def scan_receipt(repository, pr, body):
            self.assertEqual((repository, pr, body),
                             (self.expected.repository, self.expected.pull_request, self.expected.body))
            self.assertEqual(self.refs()[trial.branch], self.candidate)

        def projection():
            return fixture._receipt_projection(self.operation.scope, fixture._fictional_posts(self.posts))

        transport = GitBranchTransport(trial.publisher, self.operation, run_git=run_git)
        return publish_workflow(
            self.operation, store=self.root / "custody" / "receipt.db",
            checkpoint=partial(fixture._compare_checkpoint, self.root / "witness" / "checkpoint.db"),
            read_destination=transport.read_destination, update_branch=transport.update_branch,
            scan_branch=scan_branch, scan_receipt=scan_receipt,
            graphql=lambda q, v: projection().graphql(q, v), rest_get=lambda route: projection().rest(route),
            post=partial(fixture._post_fictional_comment, self.posts),
        )

    def refs(self):
        return dict(line.split() for line in self.trial.refs(self.trial.destination).splitlines())

    def assert_receiver_note_stays_outside_snapshot(self):
        for oid in (self.receiver_blob, self.intervening):
            result = subprocess.run(
                ["git", "--no-lazy-fetch", f"--git-dir={self.trial.publisher}", "cat-file", "-e", oid],
                env=self.trial.env, capture_output=True,
            )
            self.assertNotEqual(result.returncode, 0)

    def test_lost_branch_result_recovers_one_receipt_and_preserves_other_writer(self):
        self.assert_receiver_note_stays_outside_snapshot()
        with self.assertRaisesRegex(ReceiptPending, "exact Git branch update"):
            self.publish(advance=self.neighbor, lose_result=True)
        self.assertEqual(self.refs(), {
            self.main: self.trial.head, self.neighbor: self.intervening, self.trial.branch: self.candidate,
        })
        self.assertEqual(fixture._fictional_posts(self.posts), [])
        self.assertEqual((self.publish(), self.publish(), self.pushes), (1, 1, 1))
        self.assert_receiver_note_stays_outside_snapshot()
        self.assertEqual(fixture._fictional_posts(self.posts), [
            (1, self.expected.repository, self.expected.pull_request, self.expected.body),
        ])

    def test_other_writer_at_destination_prevents_stale_publish(self):
        self.assert_receiver_note_stays_outside_snapshot()
        with self.assertRaisesRegex(ReceiptPending, "exact Git branch update"):
            self.publish(advance=self.trial.branch)
        with self.assertRaisesRegex(TransferRefused, "destination branch is no longer at the expected head"):
            self.publish()
        self.assertEqual(self.pushes, 1)
        self.assert_receiver_note_stays_outside_snapshot()
        self.assertEqual(self.refs(), {
            self.main: self.trial.head, self.neighbor: self.trial.head, self.trial.branch: self.intervening,
        })
        self.assertEqual(fixture._fictional_posts(self.posts), [])
