"""Offline transfer qualification against ordinary Git objects in a fictional clone."""
import json
import os
import subprocess
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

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


class FictionalWorkflowPublication(unittest.TestCase):
    """Exercise the publisher's Git boundary inside two fresh bare fixtures."""

    branch = "refs/heads/codex/fictional-review"
    workflow = ".github/workflows/fictional-sweep.yml"
    workflow_content = "name: Fictional transfer fixture\n"
    receipt_ref = "refs/fictional/receipts/17"

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.publisher = Path(folder.name) / "publisher.git"
        self.destination = Path(folder.name) / "destination.git"
        self.env = {
            "PATH": os.environ["PATH"],
            "LC_ALL": "C",
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_NO_LAZY_FETCH": "1",
            "GIT_ALLOW_PROTOCOL": "file",
            "GIT_TERMINAL_PROMPT": "0",
            "GIT_AUTHOR_DATE": "2026-06-01T00:00:00Z",
            "GIT_COMMITTER_DATE": "2026-06-01T00:00:00Z",
        }
        for repo in (self.publisher, self.destination):
            self.git(repo, "init", "--quiet", "--bare", "--template=", "--initial-branch=main")

        readme = self.git(self.publisher, "hash-object", "-w", "--stdin", stdin="Fictional trial.\n")
        base_entry = f"100644 blob {readme}\tREADME.md\n"
        self.base_tree = self.git(self.publisher, "mktree", stdin=base_entry)
        self.head = self.git(self.publisher, "commit-tree", self.base_tree, "-m", "Fictional prepared branch")
        self.import_commit(self.head)
        for ref in ("refs/heads/main", self.branch, "refs/heads/codex/fictional-neighbor"):
            self.git(self.destination, "update-ref", ref, self.head)

        workflow = self.git(self.publisher, "hash-object", "-w", "--stdin", stdin=self.workflow_content)
        workflows = self.git(self.publisher, "mktree", stdin=f"100644 blob {workflow}\tfictional-sweep.yml\n")
        github = self.git(self.publisher, "mktree", stdin=f"040000 tree {workflows}\tworkflows\n")
        tree = self.git(self.publisher, "mktree", stdin=f"040000 tree {github}\t.github\n" + base_entry)
        target = Transfer("example.edu/fictional", 17, self.branch, self.head, tree)
        self.pr = PullRequest(target.repository, target.pull_request, self.branch, "fictional-owner", "fictional-maker")
        self.request = OwnerRequest(self.pr.owner, target)
        self.grant = ReviewGrant("fictional-reviewer", target)
        self.registration = PathRegistration(
            target.repository, self.workflow, "fictional-publisher", self.grant.reviewer, active=True,
        )

    def git(self, repo, *args, stdin=None):
        return subprocess.run(
            ["git", "--no-replace-objects", f"--git-dir={repo}",
             "-c", "user.name=Fictional Publisher", "-c", "user.email=publisher@example.edu", *args],
            env=self.env, input=stdin, check=True, capture_output=True, text=True,
        ).stdout.strip()

    def import_commit(self, oid):
        self.git(self.destination, "fetch", "--quiet", "--no-tags", "--no-write-fetch-head",
                 "--no-auto-maintenance", str(self.publisher), oid)

    def refs(self, repo, *prefixes):
        return self.git(repo, "for-each-ref", "--format=%(refname) %(objectname)", *prefixes)

    def candidate(self):
        target = self.grant.transfer
        return self.git(self.publisher, "commit-tree", target.tree, "-p", target.expected_head,
                        "-m", "Fictional approved workflow transfer")

    def publish_fixture(self, registration, *, after_verification=None):
        target = self.grant.transfer
        commit = self.candidate()
        observed = self.git(self.destination, "show-ref", "--hash", "--verify", target.destination)
        self.git(self.publisher, "update-ref", "--no-deref", target.destination, observed)
        with patch.dict(os.environ, self.env, clear=True):
            paths = verify_transfer(
                self.publisher, pull_request=self.pr, request=self.request, grant=self.grant,
                registrations=(registration,), publisher=self.registration.publisher, candidate_commit=commit,
            )
        self.import_commit(commit)
        if after_verification is not None:
            after_verification()
        try:
            self.git(self.destination, "update-ref", "--no-deref", target.destination, commit, target.expected_head)
        except subprocess.CalledProcessError as error:
            raise TransferRefused("Git refused the conditional update of the fictional destination") from error

        receipt = {"repository": target.repository, "pull_request": target.pull_request,
                   "destination": target.destination, "expected_head": target.expected_head,
                   "commit": commit, "tree": target.tree, "publisher": self.registration.publisher,
                   "paths": paths}
        receipt_id = self.git(self.publisher, "hash-object", "-w", "--stdin",
                              stdin=json.dumps(receipt, sort_keys=True) + "\n")
        self.git(self.publisher, "update-ref", "--no-deref", self.receipt_ref, receipt_id, "0" * len(receipt_id))
        return receipt_id

    def test_qualified_transfer_writes_one_commit_and_one_verifiable_receipt(self):
        before = dict(line.split() for line in self.refs(self.destination).splitlines())
        receipt_id = self.publish_fixture(self.registration)
        actual = dict(line.split() for line in self.refs(self.destination).splitlines())
        landed = actual[self.branch]
        self.assertNotEqual(landed, self.head, "publishing must advance the approved destination")
        self.assertEqual(actual, before | {self.branch: landed})
        self.assertEqual(self.git(self.destination, "rev-list", "--count", f"{self.head}..{landed}"), "1")
        tree, parents = self.git(self.destination, "show", "-s", "--format=%T%n%P", landed).splitlines()
        self.assertEqual((tree, parents), (self.grant.transfer.tree, self.head))
        self.assertEqual(self.git(self.destination, "show", f"{landed}:{self.workflow}"),
                         self.workflow_content.rstrip("\n"))
        self.assertEqual(self.git(self.publisher, "rev-parse", self.receipt_ref), receipt_id)
        verified = json.loads(self.git(self.publisher, "cat-file", "blob", receipt_id))
        self.assertEqual(verified, {
            "repository": self.pr.repository, "pull_request": self.pr.number, "destination": self.branch,
            "expected_head": self.head, "commit": landed, "tree": tree,
            "publisher": self.registration.publisher, "paths": [self.workflow],
        })
        with self.assertRaisesRegex(TransferRefused, "expected head"):
            self.publish_fixture(self.registration)
        self.assertEqual(self.git(self.publisher, "rev-parse", self.receipt_ref), receipt_id)
        self.assertEqual(self.git(self.destination, "rev-parse", self.branch), landed)

    def test_second_approved_revision_on_one_pr_records_the_new_destination(self):
        first_receipt = self.publish_fixture(self.registration)
        first_commit = self.git(self.destination, "rev-parse", self.branch)
        revised_blob = self.git(self.publisher, "hash-object", "-w", "--stdin",
                                stdin="name: Revised fictional transfer fixture\n")
        workflows = self.git(self.publisher, "mktree",
                             stdin=f"100644 blob {revised_blob}\tfictional-sweep.yml\n")
        github = self.git(self.publisher, "mktree", stdin=f"040000 tree {workflows}\tworkflows\n")
        readme = self.git(self.publisher, "ls-tree", first_commit, "README.md")
        revised_tree = self.git(self.publisher, "mktree", stdin=f"040000 tree {github}\t.github\n{readme}\n")
        target = replace(self.request.transfer, expected_head=first_commit, tree=revised_tree)
        self.request = replace(self.request, transfer=target)
        self.grant = replace(self.grant, transfer=target)

        try:
            second_receipt = self.publish_fixture(self.registration)
        except (subprocess.CalledProcessError, TransferRefused) as error:
            landed_tree = self.git(self.destination, "rev-parse", self.branch + "^{tree}")
            current_receipt = self.git(self.publisher, "rev-parse", self.receipt_ref)
            self.fail(f"approved follow-up raised {type(error).__name__}; "
                      f"approved revision landed={landed_tree == revised_tree}, "
                      f"first receipt still current={current_receipt == first_receipt}")
        first, second = [json.loads(self.git(self.publisher, "cat-file", "blob", oid))
                         for oid in (first_receipt, second_receipt)]
        self.assertEqual(first["commit"], first_commit)
        self.assertEqual((second["expected_head"], second["tree"], second["commit"]),
                         (first_commit, revised_tree, self.git(self.destination, "rev-parse", self.branch)))

    def test_head_moving_after_verification_refuses_the_update_and_leaves_no_receipt(self):
        before = dict(line.split() for line in self.refs(self.destination).splitlines())
        later = self.git(self.publisher, "commit-tree", self.base_tree, "-p", self.head,
                         "-m", "Fictional concurrent branch advance")
        self.import_commit(later)

        def advance():
            self.git(self.destination, "update-ref", self.branch, later, self.head)

        with self.assertRaisesRegex(TransferRefused, "conditional update") as refused:
            self.publish_fixture(self.registration, after_verification=advance)
        self.assertIsInstance(refused.exception.__cause__, subprocess.CalledProcessError)
        self.assertIn(f"is at {later} but expected {self.head}", refused.exception.__cause__.stderr)
        actual = dict(line.split() for line in self.refs(self.destination).splitlines())
        self.assertEqual(actual, before | {self.branch: later})
        self.assertEqual(self.refs(self.publisher, self.receipt_ref), "")

    def test_revoked_or_wrong_scope_leaves_the_destination_and_receipt_untouched(self):
        refs = self.refs(self.destination)
        for registration in (replace(self.registration, active=False),
                             replace(self.registration, path=".github/workflows/fictional-neighbor.yml")):
            with self.subTest(registration=registration):
                with self.assertRaisesRegex(TransferRefused, "active registration"):
                    self.publish_fixture(registration)
                self.assertEqual(self.refs(self.destination), refs)
                self.assertEqual(self.refs(self.publisher, self.receipt_ref), "")
                with self.assertRaises(subprocess.CalledProcessError):
                    self.git(self.destination, "cat-file", "-t", self.candidate())


if __name__ == "__main__":
    unittest.main()
