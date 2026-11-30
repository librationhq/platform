"""Attack on pull request 1065, round two (issue 1037): a witness for the `mark_published` guard.

`_advance(mark_published=True)` moves only `ready` or an attempt mark to `published` and leaves
`published`, `reserved` and `receipt:<id>` alone. No test of the change, and none of round one, fails
when that guard is removed: custody then moves backward from `reserved` to `published` whenever the
destination still holds the candidate, the dispatch reservation is spent a second time, and a second
receipt is POSTed while the first is not yet visible. This test passes on the reviewed head and fails
with the guard removed.

Only fictional local bare repositories are used; nothing reaches a network.
"""

from functools import partial
import json
import os
import subprocess
import unittest
from unittest.mock import patch

from packages.spine.tests import test_workflow_transfer as fixture
from tools.workflow_git_transport import GitBranchTransport
from tools.workflow_publisher import ReceiptOperation, publish_workflow
from tools.workflow_transfer import ReceiptComment, ReceiptPending


class DelayedReceiptCustodyTest(unittest.TestCase):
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
        self.receipt = ReceiptComment(
            1, target.repository, target.pull_request, trial.registration.publisher,
            f"Workflow publication receipt for {self.candidate}\n" + json.dumps({
                "repository": target.repository, "pull_request": target.pull_request,
                "destination": target.destination, "expected_head": target.expected_head,
                "commit": self.candidate, "tree": target.tree, "publisher": trial.registration.publisher,
                "paths": [trial.workflow],
            }, sort_keys=True),
        )
        scope = fixture.FictionalGitHubReceiptReads(self.receipt).scope
        self.operation = ReceiptOperation(scope, "fictional-registration", trial.registration,
                                          trial.pr, trial.request, trial.grant, self.candidate)
        self.root = trial.publisher.parent
        for folder in ("custody", "witness"):
            (self.root / folder).mkdir()
        fixture._publisher_fixture_state(self.root, "provision", self.operation)
        self.posts = self.root / "posts.db"
        self.url = f"https://github.com/{scope.repository}.git"
        self.pushes = 0

    def publish(self, *, visible):
        def run_git(command):
            self.assertIn("--no-lazy-fetch", command)
            self.assertNotIn("fetch", command)
            self.pushes += "push" in command
            return subprocess.run([str(self.trial.destination) if arg == self.url else arg for arg in command],
                                  env=self.trial.env, capture_output=True, timeout=30)

        def projection():
            posts = fixture._fictional_posts(self.posts) if visible else []
            return fixture._receipt_projection(self.operation.scope, posts)

        transport = GitBranchTransport(self.trial.publisher, self.operation, run_git=run_git)
        return publish_workflow(
            self.operation, store=self.root / "custody" / "receipt.db",
            checkpoint=partial(fixture._compare_checkpoint, self.root / "witness" / "checkpoint.db"),
            read_destination=transport.read_destination, update_branch=transport.update_branch,
            scan_branch=lambda repo, supplied: None, scan_receipt=lambda repository, pr, body: None,
            graphql=lambda q, v: projection().graphql(q, v), rest_get=lambda route: projection().rest(route),
            post=partial(fixture._post_fictional_comment, self.posts),
        )

    def custody(self):
        return fixture._read_custody_state(self.root / "custody" / "receipt.db")

    def test_a_delayed_receipt_is_never_posted_twice_while_the_branch_still_holds_the_candidate(self):
        """Witness (passes on the reviewed head): the `mark_published` guard in
        tools/workflow_publisher.py `_advance` that leaves `reserved` custody where it is."""
        one_post = [(1, self.receipt.repository, self.receipt.pull_request, self.receipt.body)]
        with self.assertRaisesRegex(ReceiptPending, "PR receipt not confirmed"):
            self.publish(visible=False)
        self.assertEqual((self.custody(), self.pushes, fixture._fictional_posts(self.posts)),
                         ("reserved", 1, one_post))

        for _ in range(2):
            with self.assertRaisesRegex(ReceiptPending, "PR receipt not confirmed"):
                self.publish(visible=False)
            self.assertEqual((self.custody(), self.pushes, fixture._fictional_posts(self.posts)),
                             ("reserved", 1, one_post))

        self.assertEqual(self.publish(visible=True), 1)
        self.assertEqual((self.custody(), self.pushes, fixture._fictional_posts(self.posts)),
                         ("receipt:1", 1, one_post))


if __name__ == "__main__":
    unittest.main()
