"""Offline transfer qualification against ordinary Git objects in a fictional clone."""
import subprocess
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path

from tools.workflow_transfer import (
    OwnerRequest,
    PathRegistration,
    PullRequest,
    ReviewGrant,
    Transfer,
    TransferRefused,
    verify_transfer,
)


class WorkflowTransferTest(unittest.TestCase):
    repository = "example.edu/fictional"
    branch = "refs/heads/codex/fictional-transfer"
    workflow = ".github/workflows/fictional-sweep.yml"
    publisher = "fictional-publisher"

    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.repo = Path(directory.name)
        self.git("init", "--quiet", "--template=", "--initial-branch=main")
        self.git("config", "user.name", "Fictional Git Fixture")
        self.git("config", "user.email", "git-fixture@example.edu")
        self.add("README.md", "Fictional sweep fixture.\n")
        self.head = self.commit(self.git("write-tree"))
        self.git("update-ref", self.branch, self.head)
        self.add(self.workflow, "name: Fictional member sweep\n")
        self.tree = self.git("write-tree")
        self.candidate = self.commit(self.tree, self.head)
        self.transfer = Transfer(self.repository, 12, self.branch, self.head, self.tree)
        self.pr = PullRequest(self.repository, 12, self.branch, "fictional-owner", "fictional-maker")
        self.request = OwnerRequest(self.pr.owner, self.transfer)
        self.grant = ReviewGrant("fictional-reviewer", self.transfer)
        self.registration = PathRegistration(
            self.repository, self.workflow, self.publisher, self.grant.reviewer, active=True,
        )

    def git(self, *args):
        return subprocess.run(
            ["git", *args], cwd=self.repo, check=True, capture_output=True, text=True,
        ).stdout.strip()

    def add(self, path, text):
        file = self.repo / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(text, encoding="utf-8")
        self.git("add", "--", path)

    def commit(self, tree, *parents):
        parent_args = [argument for parent in parents for argument in ("-p", parent)]
        return self.git("commit-tree", tree, *parent_args, "-m", "Fictional transfer fixture")

    def verify(self, **overrides):
        facts = {
            "pull_request": self.pr, "request": self.request, "grant": self.grant,
            "registrations": (self.registration,), "publisher": self.publisher,
            "candidate_commit": self.candidate,
        }
        return verify_transfer(self.repo, **(facts | overrides))

    def test_approved_tree_and_single_parent_pass_without_updating_any_ref(self):
        before = self.git("for-each-ref", "--format=%(refname) %(objectname)")
        self.assertEqual(self.verify(), (self.workflow,))
        self.assertEqual(self.git("for-each-ref", "--format=%(refname) %(objectname)"), before)

    def test_revoked_missing_or_ambiguous_registration_refuses(self):
        revoked = replace(self.registration, active=False)
        for registrations in ((revoked,), (), (self.registration, revoked)):
            with self.subTest(registrations=registrations), self.assertRaisesRegex(
                TransferRefused, "active registration",
            ):
                self.verify(registrations=registrations)

    def test_owner_and_reviewer_must_be_distinct_with_registered_roles(self):
        with self.assertRaisesRegex(TransferRefused, "branch owner"):
            self.verify(request=replace(self.request, requester=self.pr.maker))
        for actor in (self.pr.owner, self.pr.maker, self.publisher):
            with self.subTest(actor=actor), self.assertRaisesRegex(TransferRefused, "independent"):
                self.verify(grant=replace(self.grant, reviewer=actor),
                            registrations=(replace(self.registration, reviewer=actor),))
        with self.assertRaisesRegex(TransferRefused, "active registration"):
            self.verify(grant=replace(self.grant, reviewer="fictional-other-reviewer"))
        with self.assertRaisesRegex(TransferRefused, "active registration"):
            self.verify(publisher="fictional-other-publisher")
        with self.assertRaisesRegex(TransferRefused, "independent"):
            self.verify(publisher=self.pr.maker,
                        registrations=(replace(self.registration, publisher=self.pr.maker),))

    def test_approval_matches_exact_destination_pr_repository_head_and_tree(self):
        for change in (
            {"destination": "refs/heads/codex/fictional-neighbor"},
            {"pull_request": 13}, {"repository": "example.edu/other-fictional"},
            {"expected_head": self.candidate}, {"tree": self.git("rev-parse", self.head + "^{tree}")},
        ):
            with self.subTest(change=change), self.assertRaisesRegex(TransferRefused, "same transfer"):
                self.verify(grant=replace(self.grant, transfer=replace(self.transfer, **change)))
        with self.assertRaisesRegex(TransferRefused, "pull request"):
            self.verify(pull_request=replace(self.pr, destination="refs/heads/codex/fictional-neighbor"))

    def test_advanced_ref_refuses_even_with_unchanged_approval(self):
        self.git("update-ref", self.branch, self.candidate, self.head)
        with self.assertRaisesRegex(TransferRefused, "expected head"):
            self.verify()

    def test_unregistered_neighbor_and_non_workflow_path_refuse(self):
        neighbor = self.workflow.replace("sweep", "neighbor")
        self.add(neighbor, "name: Fictional neighbor\n")
        changed = self.git("write-tree")
        transfer = replace(self.transfer, tree=changed)
        candidate = self.commit(changed, self.head)
        with self.assertRaisesRegex(TransferRefused, "active registration"):
            self.verify(request=replace(self.request, transfer=transfer),
                        grant=replace(self.grant, transfer=transfer), candidate_commit=candidate)

        both = (self.registration, replace(self.registration, path=neighbor))
        self.assertEqual(self.verify(request=replace(self.request, transfer=transfer),
                                     grant=replace(self.grant, transfer=transfer),
                                     candidate_commit=candidate, registrations=both),
                         tuple(sorted((self.workflow, neighbor))))

        self.add("README.md", "Fictional unrelated adjustment.\n")
        tree = self.git("write-tree")
        transfer = replace(self.transfer, tree=tree)
        with self.assertRaisesRegex(TransferRefused, "workflow file"):
            self.verify(request=replace(self.request, transfer=transfer),
                        grant=replace(self.grant, transfer=transfer),
                        candidate_commit=self.commit(tree, self.head),
                        registrations=(*both, replace(self.registration, path="README.md")))

    def test_commit_must_have_exact_approved_tree_and_only_the_expected_parent(self):
        different = self.commit(self.tree)
        for parents in ((), (different,), (self.head, different)):
            with self.subTest(parents=parents), self.assertRaisesRegex(TransferRefused, "sole parent"):
                self.verify(candidate_commit=self.commit(self.tree, *parents))
        other_tree = self.git("rev-parse", self.head + "^{tree}")
        with self.assertRaisesRegex(TransferRefused, "approved tree"):
            self.verify(candidate_commit=self.commit(other_tree, self.head))

    def test_main_or_a_non_branch_ref_can_never_be_a_destination(self):
        for destination in ("refs/heads/main", "refs/tags/fictional-transfer", "codex/fictional-transfer"):
            with self.subTest(destination=destination), self.assertRaisesRegex(TransferRefused, "destination"):
                target = replace(self.transfer, destination=destination)
                self.verify(pull_request=replace(self.pr, destination=destination),
                            request=replace(self.request, transfer=target),
                            grant=replace(self.grant, transfer=target))

    def test_missing_ref_or_non_commit_input_refuses(self):
        with self.assertRaisesRegex(TransferRefused, "commit"):
            self.verify(candidate_commit=self.tree)
        with self.assertRaisesRegex(TransferRefused, "object ID"):
            self.verify(candidate_commit=self.candidate[:12])
        self.git("update-ref", "-d", self.branch, self.head)
        with self.assertRaisesRegex(TransferRefused, "destination"):
            self.verify()


if __name__ == "__main__":
    unittest.main()
