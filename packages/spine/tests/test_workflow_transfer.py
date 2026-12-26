"""Offline transfer qualification against ordinary Git objects in a fictional clone."""
import hashlib
import json
import os
import select
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from contextlib import closing, nullcontext
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

from tools import workflow_publisher, workflow_receipt_reader, workflow_transfer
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


class FictionalPRComments:
    def __init__(self, publisher):
        self.publisher = publisher
        self.comments = []
        self.creates = []
        self.lose_acknowledgement = False
        self.store_comment = True

    def list_comments(self, repository, pull_request):
        return tuple(self.comments)

    def create_comment(self, repository, pull_request, body):
        self.creates.append((repository, pull_request))
        if self.store_comment:
            self.comments.append(workflow_transfer.ReceiptComment(
                len(self.comments) + 1, repository, pull_request, self.publisher, body,
            ))
        if self.lose_acknowledgement:
            raise workflow_transfer.ReceiptAcknowledgementLost


class FictionalGitHubReceiptReads:
    bot = {"__typename": "Bot", "id": "fictional-bot-node", "databaseId": 29}
    app = {"id": 30, "node_id": "fictional-app-node"}
    clean_edits = {"lastEditedAt": None, "editor": None, "includesCreatedEdit": False,
                   "userContentEdits": {"totalCount": 0, "pageInfo": {"hasNextPage": False}}}

    def __init__(self, receipt):
        self.receipt = receipt
        self.repository = {"id": "fictional-repository-node", "databaseId": 26,
                           "nameWithOwner": receipt.repository}
        pr_database_id = 2**32 + 27
        self.pr = {"id": "fictional-pr-node", "fullDatabaseId": str(pr_database_id), "number": receipt.pull_request}
        self.scope = workflow_receipt_reader.GitHubReceiptScope(
            receipt.repository, 26, "fictional-repository-node", receipt.pull_request,
            pr_database_id, "fictional-pr-node", receipt.author, 29, "fictional-bot-node", 30, "fictional-app-node",
        )
        self.comments = {}
        self.rest_comments = {}
        self.receipt_node = self.add_receipt(receipt.id, receipt.body)
        other = {"id": "fictional-other-comment-node", "fullDatabaseId": "8", "author": {"__typename": "User"}}
        self.pages = {
            None: {"totalCount": 2, "nodes": [other],
                   "pageInfo": {"hasNextPage": True, "endCursor": "fictional-page-one"}},
            "fictional-page-one": {"totalCount": 2, "nodes": [self.receipt_node],
                                  "pageInfo": {"hasNextPage": False, "endCursor": "fictional-page-two"}},
        }
        self.reads = []

    def add_receipt(self, number, body):
        node_id = f"fictional-receipt-{number}"
        node = {"id": node_id, "fullDatabaseId": str(number), "author": self.bot.copy()}
        self.comments[node_id] = {
            **node, **self.clean_edits, "__typename": "IssueComment", "body": body,
            "issue": {"id": self.pr["id"]}, "pullRequest": {**self.pr, "repository": self.repository},
            "createdAt": "2026-06-01T00:00:00Z", "updatedAt": "2026-06-01T00:00:00Z",
        }
        self.rest_comments[number] = {
            "id": number, "node_id": node_id, "body": body,
            "issue_url": f"https://api.github.com/repos/{self.receipt.repository}/issues/{self.receipt.pull_request}",
            "user": {"type": "Bot", "id": self.bot["databaseId"], "node_id": self.bot["id"]},
            "performed_via_github_app": self.app.copy(),
            "created_at": "2026-06-01T00:00:00Z", "updated_at": "2026-06-01T00:00:00Z",
        }
        return node

    def graphql(self, query, variables):
        if "node(id: $id)" in query:
            self.reads.append(("node", variables["id"]))
            return {"data": {"node": self.comments.get(variables["id"])}}
        owner, name = self.receipt.repository.split("/")
        assert variables == {"owner": owner, "name": name, "number": self.receipt.pull_request,
                             "cursor": variables["cursor"]}
        cursor = variables["cursor"]
        self.reads.append(("page", cursor))
        return {"data": {"repository": {
            **self.repository, "pullRequest": {**self.pr, "comments": self.pages[cursor]},
        }}}

    def rest(self, path):
        prefix = f"repos/{self.receipt.repository}/issues/comments/"
        assert path.startswith(prefix)
        number = int(path.removeprefix(prefix))
        self.reads.append(("rest", number))
        return self.rest_comments[number]

    def reader(self):
        return workflow_receipt_reader.GitHubReceiptReader(self.scope, self.graphql, self.rest)


class FictionalWorkflowPublication(unittest.TestCase):
    """Exercise the publisher's Git boundary inside two fresh bare fixtures."""

    branch = "refs/heads/codex/fictional-review"
    workflow = ".github/workflows/fictional-sweep.yml"
    workflow_content = "name: Fictional transfer fixture\n"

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
        self.import_objects(self.head)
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

    @property
    def receipt_ref(self):
        return f"refs/fictional/receipts/{self.pr.number}"

    def import_objects(self, *oids):
        self.git(self.destination, "fetch", "--quiet", "--no-tags", "--no-write-fetch-head",
                 "--no-auto-maintenance", str(self.publisher), *oids)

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
        receipt = {"repository": target.repository, "pull_request": target.pull_request,
                   "destination": target.destination, "expected_head": target.expected_head,
                   "commit": commit, "tree": target.tree, "publisher": self.registration.publisher,
                   "paths": paths}
        receipt_id = self.git(self.publisher, "hash-object", "-w", "--stdin",
                              stdin=json.dumps(receipt, sort_keys=True) + "\n")
        self.import_objects(commit, receipt_id)
        if after_verification is not None:
            after_verification()
        # Both refs belong to this fictional destination. Git commits the branch
        # advance and its immutable PR receipt together or leaves both untouched.
        transaction = (f"update {target.destination} {commit} {target.expected_head}\n"
                       f"create {self.receipt_ref}/{commit} {receipt_id}\n")
        try:
            self.git(self.destination, "update-ref", "--no-deref", "--stdin", stdin=transaction)
        except subprocess.CalledProcessError as error:
            raise TransferRefused("Git refused the conditional update of the fictional destination") from error
        return receipt_id

    def publish_for_pr_receipt(self):
        self.publish_fixture(self.registration)
        return self.git(self.destination, "rev-parse", self.branch)

    def record_on_pr(self, transport, commit, *, create, **recovery):
        with patch.dict(os.environ, self.env, clear=True):
            return workflow_transfer.record_transfer_receipt(
                self.destination, pull_request=self.pr, request=self.request, grant=self.grant,
                registrations=(self.registration,), publisher=self.registration.publisher,
                candidate_commit=commit, transport=transport, create=create, **recovery,
            )

    def github_receipt_fixture(self):
        commit = self.publish_for_pr_receipt()
        original = FictionalPRComments(self.registration.publisher)
        self.record_on_pr(original, commit, create=True)
        return commit, original.comments[0]

    def test_native_receipt_read_finishes_all_pages_and_rechecks_the_original_id(self):
        commit, valid = self.github_receipt_fixture()
        github = FictionalGitHubReceiptReads(valid)
        refs = self.refs(self.destination)
        self.assertEqual(self.record_on_pr(github.reader(), commit, create=False), valid.id)
        self.assertEqual(github.reads, [
            ("page", None), ("page", "fictional-page-one"),
            ("node", github.receipt_node["id"]), ("rest", valid.id),
        ])
        self.assertEqual(self.record_on_pr(github.reader(), commit, create=False, expected_receipt_id=valid.id),
                         valid.id)
        self.assertEqual(self.refs(self.destination), refs)

    def test_native_receipt_read_refuses_edited_receipt_even_with_original_body(self):
        commit, valid = self.github_receipt_fixture()
        github = FictionalGitHubReceiptReads(valid)
        node = github.comments[github.receipt_node["id"]]
        node["lastEditedAt"] = "2026-06-01T00:01:00Z"
        with self.assertRaisesRegex(workflow_transfer.ReceiptPending, "edit state"):
            self.record_on_pr(github.reader(), commit, create=False)
        node["lastEditedAt"] = None
        del node["includesCreatedEdit"]
        with self.assertRaises(workflow_transfer.ReceiptPending):
            self.record_on_pr(github.reader(), commit, create=False)

    def test_native_receipt_read_refuses_truncated_and_duplicate_conversations(self):
        commit, valid = self.github_receipt_fixture()
        github = FictionalGitHubReceiptReads(valid)
        first, last = github.pages.values()
        first["nodes"], last["nodes"] = last["nodes"], first["nodes"]
        first["pageInfo"]["hasNextPage"] = False
        with self.assertRaisesRegex(workflow_transfer.ReceiptPending, "pagination"):
            self.record_on_pr(github.reader(), commit, create=False)
        first["pageInfo"]["hasNextPage"] = True
        last["nodes"] = [github.add_receipt(42, valid.body)]
        with self.assertRaisesRegex(workflow_transfer.ReceiptPending, "conflicting"):
            self.record_on_pr(github.reader(), commit, create=False)
        last["nodes"] = first["nodes"]
        with self.assertRaisesRegex(workflow_transfer.ReceiptPending, "repeated comment"):
            self.record_on_pr(github.reader(), commit, create=False)

    def test_native_receipt_read_verifies_pr_binding_app_identity_and_exact_bytes(self):
        commit, valid = self.github_receipt_fixture()
        for surface, fields, error in (
            ("node", {"pullRequest": None}, "scope"),
            ("node", {"id": "fictional-different-node"}, "identity"),
            ("rest", {"performed_via_github_app": {"id": 31, "node_id": "fictional-app-node"}}, "identity"),
            ("rest", {"body": valid.body.replace("\n", "\r\n")}, "bytes"),
        ):
            with self.subTest(surface=surface, expected_error=error):
                github = FictionalGitHubReceiptReads(valid)
                result = github.comments[github.receipt_node["id"]] if surface == "node" else github.rest_comments[valid.id]
                result.update(fields)
                with self.assertRaisesRegex(workflow_transfer.ReceiptPending, error):
                    self.record_on_pr(github.reader(), commit, create=False)

    def test_native_receipt_read_cannot_replace_a_missing_saved_id(self):
        commit, valid = self.github_receipt_fixture()
        github = FictionalGitHubReceiptReads(replace(valid, id=42))
        with self.assertRaisesRegex(workflow_transfer.ReceiptPending, "saved comment ID"):
            self.record_on_pr(github.reader(), commit, create=False, expected_receipt_id=valid.id)
        missing = FictionalPRComments(self.registration.publisher)
        with self.assertRaisesRegex(workflow_transfer.ReceiptPending, "not confirmed"):
            self.record_on_pr(missing, commit, create=True, expected_receipt_id=valid.id)
        self.assertEqual(missing.creates, [])

    def test_pr_receipt_recovers_lost_acknowledgement_and_suppresses_replay(self):
        commit = self.publish_for_pr_receipt()
        refs = self.refs(self.destination)
        transport = FictionalPRComments(self.registration.publisher)
        transport.lose_acknowledgement = True

        receipt = self.record_on_pr(transport, commit, create=True)
        self.assertEqual(receipt, 1)
        self.assertEqual(self.record_on_pr(transport, commit, create=False), receipt)
        self.assertEqual(self.record_on_pr(transport, commit, create=True), receipt)
        self.assertEqual(transport.creates, [(self.pr.repository, self.pr.number)])
        self.assertEqual(self.refs(self.destination), refs)

        record = json.loads(transport.comments[0].body.split("\n", 1)[1])
        self.assertEqual(record, {
            "repository": self.pr.repository, "pull_request": self.pr.number, "destination": self.branch,
            "expected_head": self.head, "commit": commit, "tree": self.grant.transfer.tree,
            "publisher": self.registration.publisher, "paths": [self.workflow],
        })

    def publisher_process_fixture(self):
        commit = self.publish_for_pr_receipt()
        body = f"Workflow publication receipt for {commit}\n" + json.dumps({
            "repository": self.pr.repository, "pull_request": self.pr.number, "destination": self.branch,
            "expected_head": self.head, "commit": commit, "tree": self.grant.transfer.tree,
            "publisher": self.registration.publisher, "paths": [self.workflow],
        }, sort_keys=True)
        expected = workflow_transfer.ReceiptComment(1, self.pr.repository, self.pr.number,
                                                     self.registration.publisher, body)
        folder = self.publisher.parent
        (folder / "custody").mkdir()
        (folder / "witness").mkdir()
        operation = workflow_publisher.ReceiptOperation(
            FictionalGitHubReceiptReads(expected).scope, "fictional-registration-revision", self.registration,
            self.pr, self.request, self.grant, commit,
        )
        binding = operation.binding()
        (folder / "custody" / "operation.json").write_text(binding, encoding="utf-8")
        (folder / "custody" / "destination").write_text(str(self.destination), encoding="utf-8")
        self.publisher_record = expected
        self.published_refs = self.refs(self.destination)
        self.assert_publisher_result(self.start_publisher("provision"), 0, "")
        return folder

    def start_publisher(self, mode, *, visible=False, change=""):
        return subprocess.Popen(
            [sys.executable, "-c", "import test_workflow_transfer as t; t._publisher_process()",
             str(self.publisher.parent), mode, str(int(visible)), change],
            env=self.env | {"PYTHONPATH": os.pathsep.join((str(Path(__file__).resolve().parent),
                                                        str(Path(__file__).resolve().parents[3])))},
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
        )

    def hold_publisher(self, mode, marker, *, visible=False):
        process = self.start_publisher(mode, visible=visible)

        def stop():
            if process.poll() is None:
                process.kill()
                process.communicate()

        self.addCleanup(stop)
        self.assertTrue(select.select([process.stdout], [], [], 10)[0], f"publisher did not report {marker}")
        self.assertEqual(process.stdout.readline().strip(), marker)
        return process

    def assert_publisher_result(self, process, status, expected, *, resume=None):
        with process:
            try:
                stdout, stderr = process.communicate(input=resume, timeout=10)
            except subprocess.TimeoutExpired:
                process.kill()
                process.communicate()
                raise
        self.assertEqual((process.returncode, stdout.strip(), stderr), (status, expected, ""))
        self.assertEqual(self.refs(self.destination), self.published_refs)

    def assert_one_publisher_post(self):
        expected = self.publisher_record
        row = [expected.id, expected.repository, expected.pull_request, expected.body]
        self.assert_publisher_result(self.start_publisher("posts"), 0, json.dumps([row]))

    def test_qualification_holder_publishes_and_recovers_receipt_through_one_entry(self):
        path = ".github/workflows/publisher-qualification.yml"
        contents = (
            "name: Publisher qualification\n\non:\n  workflow_dispatch:\n\npermissions: {}\n\n"
            "jobs:\n  noop:\n    if: ${{ false }}\n    runs-on: ubuntu-latest\n"
            "    steps:\n      - run: \":\"\n"
        )
        workflow = self.git(self.publisher, "hash-object", "-w", "--stdin", stdin=contents)
        self.assertEqual(workflow, "a8a4a03ab3f69635714bb014df27cbe8e78e0fe7")
        folder = self.git(self.publisher, "mktree", stdin=f"100644 blob {workflow}\tpublisher-qualification.yml\n")
        github = self.git(self.publisher, "mktree", stdin=f"040000 tree {folder}\tworkflows\n")
        readme = self.git(self.publisher, "ls-tree", self.head, "README.md")
        tree = self.git(self.publisher, "mktree", stdin=f"040000 tree {github}\t.github\n{readme}\n")
        target = replace(self.request.transfer, tree=tree)
        self.request = replace(self.request, transfer=target)
        self.grant = replace(self.grant, transfer=target)
        commit = self.candidate()
        registration = replace(self.registration, path=path)
        expected = workflow_transfer.ReceiptComment(1, target.repository, target.pull_request, registration.publisher,
            f"Workflow publication receipt for {commit}\n" + json.dumps({
                "repository": target.repository, "pull_request": target.pull_request, "destination": self.branch,
                "expected_head": self.head, "commit": commit, "tree": tree,
                "publisher": registration.publisher, "paths": [path],
            }, sort_keys=True))
        operation = workflow_publisher.ReceiptOperation(
            FictionalGitHubReceiptReads(expected).scope, "fictional-registration-revision", registration,
            self.pr, self.request, self.grant, commit,
        )
        root = self.publisher.parent
        custody, witness = root / "custody", root / "witness"
        custody.mkdir()
        witness.mkdir()
        store, checkpoint_path, posts = custody / "receipt.db", witness / "checkpoint.db", root / "posts.db"
        (custody / "operation.json").write_text(operation.binding(), encoding="utf-8")
        (custody / "destination").write_text(str(self.publisher), encoding="utf-8")
        _publisher_fixture_state(root, "provision", operation)

        before = {ref: self.head for ref in ("refs/heads/main", self.branch, "refs/heads/codex/fictional-neighbor")}
        refs = before.copy()
        writes = []
        blocked_scans = {"branch", "receipt"}

        def read_destination():
            self.git(self.publisher, "update-ref", "--no-deref", self.branch, refs[self.branch])
            return self.publisher, refs[self.branch]

        def update_branch(transfer, candidate):
            self.assertEqual((transfer, candidate), (target, commit))
            self.assertEqual(refs[transfer.destination], transfer.expected_head)
            refs[transfer.destination] = candidate
            writes.append("branch")

        def scan_branch(repo, supplied):
            self.assertEqual(supplied, operation)
            self.assertEqual(self.git(repo, "show", "-s", "--format=%T%n%P", commit).splitlines(), [tree, self.head])
            self.assertEqual(self.git(repo, "show", f"{commit}:{path}"), contents.rstrip("\n"))
            if "branch" in blocked_scans:
                raise TransferRefused("fictional branch scan unavailable")

        def scan_receipt(repository, pull_request, body):
            self.assertEqual((repository, pull_request, body), (expected.repository, expected.pull_request, expected.body))
            self.assertEqual(refs[self.branch], commit)
            if "receipt" in blocked_scans:
                raise TransferRefused("fictional receipt scan unavailable")

        def checkpoint(key, previous, next_digest):
            _compare_checkpoint(checkpoint_path, key, previous, next_digest)

        def post(repository, pull_request, body):
            self.assertEqual((repository, pull_request, body), (expected.repository, expected.pull_request, expected.body))
            self.assertEqual(refs[self.branch], commit)
            _post_fictional_comment(posts, repository, pull_request, body)
            writes.append("receipt")
            raise workflow_transfer.ReceiptAcknowledgementLost

        def projection():
            return _receipt_projection(operation.scope, _fictional_posts(posts))

        def publish(facts=operation):
            with patch.dict(os.environ, self.env, clear=True):
                return workflow_publisher.publish_workflow(
                    facts, store=store, checkpoint=checkpoint, read_destination=read_destination,
                    update_branch=update_branch, scan_branch=scan_branch, scan_receipt=scan_receipt,
                    graphql=lambda query, variables: projection().graphql(query, variables),
                    rest_get=lambda route: projection().rest(route), post=post,
                )

        def assert_custody(state):
            self.assertEqual(_read_custody_state(store), state)
            digest = _checkpoint_digest(operation.binding(), state)
            checkpoint(operation.key(), digest, digest)

        with self.assertRaisesRegex(TransferRefused, "active registration"):
            publish(replace(operation, registration=replace(registration, active=False)))
        with self.assertRaisesRegex(TransferRefused, "branch scan unavailable"):
            publish()
        self.assertEqual(refs, before)
        self.assertEqual(writes, [])
        self.assertEqual(_fictional_posts(posts), [])
        assert_custody("ready")

        blocked_scans.remove("branch")
        with self.assertRaisesRegex(TransferRefused, "receipt scan unavailable"):
            publish()
        self.assertEqual(refs, before | {self.branch: commit})
        self.assertEqual(writes, ["branch"])
        self.assertEqual(_fictional_posts(posts), [])
        # Confirmed branch publication is recorded while the receipt POST reservation stays unspent.
        assert_custody("published")

        blocked_scans.remove("receipt")
        self.assertEqual(publish(), expected.id)
        assert_custody(f"receipt:{expected.id}")
        blocked_scans.update(("branch", "receipt"))
        self.assertEqual(publish(), expected.id)
        self.assertEqual(writes, ["branch", "receipt"])

        # Relaunch the same entry against the persisted readback and an externally
        # supplied checkpoint. The new process forbids either writer or scanner.
        self.published_refs = self.refs(self.destination)
        self.assert_publisher_result(self.start_publisher("joined-restart", visible=True), 0, str(expected.id))
        self.assertEqual(refs, before | {self.branch: commit})
        self.assertEqual(_fictional_posts(posts), [(expected.id, expected.repository, expected.pull_request, expected.body)])
        assert_custody(f"receipt:{expected.id}")

    def test_publisher_preserves_the_first_attempt_until_the_local_checkout_verifies(self):
        self.publisher_process_fixture()
        self.assert_publisher_result(self.start_publisher("stale-checkout"), 76, "refused")
        self.assert_publisher_result(self.start_publisher("posts"), 0, "[]")
        self.assert_publisher_result(self.start_publisher("state"), 0, "ready")
        self.assert_publisher_result(self.start_publisher("regular", visible=True), 0, "1")
        self.assert_one_publisher_post()

    def assert_pre_post_read_refusal_leaves_attempt_ready(self, change):
        self.publisher_process_fixture()
        self.assert_publisher_result(self.start_publisher("regular", change=change), 75, "pending")
        self.assert_publisher_result(self.start_publisher("posts"), 0, "[]")
        self.assert_publisher_result(self.start_publisher("state"), 0, "ready")
        self.assert_publisher_result(self.start_publisher("regular", visible=True), 0, "1")
        self.assert_publisher_result(self.start_publisher("regular", visible=True), 0, "1")
        self.assert_one_publisher_post()

    def test_publisher_first_attempt_survives_a_failed_conversation_read(self):
        self.assert_pre_post_read_refusal_leaves_attempt_ready("read-failed")

    def test_publisher_first_attempt_survives_a_mismatched_conversation_scope(self):
        self.assert_pre_post_read_refusal_leaves_attempt_ready("scope-mismatch")

    def test_publisher_restart_never_posts_twice_while_receipt_is_delayed(self):
        self.publisher_process_fixture()
        first = self.hold_publisher("hold-post", "dispatched")
        self.assert_publisher_result(self.start_publisher("regular"), 75, "pending")
        self.assert_publisher_result(first, 75, "pending", resume="continue\n")
        self.assert_one_publisher_post()
        self.assert_publisher_result(self.start_publisher("regular", visible=True), 0, "1")
        self.assert_publisher_result(self.start_publisher("regular", visible=True), 0, "1")
        self.assert_one_publisher_post()

    def test_publisher_death_during_the_first_read_leaves_the_attempt_ready(self):
        self.publisher_process_fixture()
        self.assert_publisher_result(self.start_publisher("die-during-read"), 77, "")
        self.assert_publisher_result(self.start_publisher("posts"), 0, "[]")
        self.assert_publisher_result(self.start_publisher("state"), 0, "ready")
        self.assert_publisher_result(self.start_publisher("regular", visible=True), 0, "1")
        self.assert_one_publisher_post()

    def test_publisher_death_after_reservation_before_post_leaves_recovery_read_only(self):
        self.publisher_process_fixture()
        self.assert_publisher_result(self.start_publisher("die-after-reservation"), 78, "")
        self.assert_publisher_result(self.start_publisher("state"), 0, "reserved")
        self.assert_publisher_result(self.start_publisher("regular", visible=True), 75, "pending")
        self.assert_publisher_result(self.start_publisher("posts"), 0, "[]")

    def test_publisher_cannot_post_from_an_empty_read_after_another_process_posts(self):
        self.publisher_process_fixture()
        first = self.hold_publisher("hold-empty-read", "empty-read", visible=True)
        self.assert_publisher_result(self.start_publisher("posts"), 0, "[]")
        self.assert_publisher_result(self.start_publisher("regular", visible=True), 0, "1")
        self.assert_publisher_result(first, 75, "pending", resume="continue\n")
        self.assert_publisher_result(self.start_publisher("regular", visible=True), 0, "1")
        self.assert_one_publisher_post()

    def test_publisher_recovers_process_exit_at_dispatch_and_receipt_boundaries(self):
        folder = self.publisher_process_fixture()
        self.assert_publisher_result(self.start_publisher("after-dispatch"), 71, "")
        store = folder / "custody" / "receipt.db"
        reserved = store.read_bytes()
        self.assert_publisher_result(self.start_publisher("regular"), 75, "pending")
        self.assert_publisher_result(self.start_publisher("learned-id", visible=True), 72, "")
        self.assert_publisher_result(self.start_publisher("regular", visible=True, change="missing-id"), 75, "pending")
        self.assert_publisher_result(self.start_publisher("committed-id", visible=True), 73, "")
        self.assert_publisher_result(self.start_publisher("state"), 0, "receipt:1")
        self.assert_publisher_result(self.start_publisher("regular", visible=True), 0, "1")
        for change in ("missing-id", "replacement-id", "registration", "pr", "repository", "publisher", "tree"):
            with self.subTest(change=change):
                self.assert_publisher_result(self.start_publisher("regular", visible=True, change=change), 75, "pending")
        confirmed = store.read_bytes()
        store.write_bytes(reserved)
        self.assert_publisher_result(self.start_publisher("regular", visible=True), 75, "pending")
        store.write_bytes(confirmed)
        self.assert_publisher_result(self.start_publisher("regular", visible=True), 0, "1")
        self.assert_one_publisher_post()

    def test_publisher_stays_pending_after_custody_loss_rollback_or_unknown_state(self):
        folder = self.publisher_process_fixture()
        store = folder / "custody" / "receipt.db"
        witness = folder / "witness" / "checkpoint.db"
        unspent = store.read_bytes()
        checkpoint = witness.read_bytes()
        self.assert_publisher_result(self.start_publisher("no-witness"), 75, "pending")
        witness.unlink()
        self.assert_publisher_result(self.start_publisher("regular"), 75, "pending")
        witness.write_bytes(checkpoint)
        self.assert_publisher_result(self.start_publisher("regular", visible=True), 0, "1")
        current = store.read_bytes()
        for state in (None, b"", unspent):
            with self.subTest(state=None if state is None else len(state)):
                store.unlink()
                if state is not None:
                    store.write_bytes(state)
                self.assert_publisher_result(self.start_publisher("regular", visible=True), 75, "pending")
                if state is None:
                    self.assertFalse(store.exists())
                store.write_bytes(current)
        self.assert_publisher_result(self.start_publisher("corrupt-state"), 0, "")
        self.assert_publisher_result(self.start_publisher("regular", visible=True), 75, "pending")
        self.assert_one_publisher_post()

    def test_publisher_stays_pending_when_only_the_external_checkpoint_committed(self):
        self.publisher_process_fixture()
        self.assert_publisher_result(self.start_publisher("after-checkpoint", visible=True), 74, "")
        self.assert_publisher_result(self.start_publisher("state"), 0, "reserved")
        self.assert_publisher_result(self.start_publisher("regular", visible=True), 75, "pending")
        self.assert_one_publisher_post()

    def test_pr_receipt_recovery_stays_read_only_while_acknowledgement_is_unclear(self):
        commit = self.publish_for_pr_receipt()
        transport = FictionalPRComments(self.registration.publisher)
        transport.lose_acknowledgement = True
        transport.store_comment = False

        with self.assertRaisesRegex(workflow_transfer.ReceiptPending, "not confirmed"):
            self.record_on_pr(transport, commit, create=True)
        with self.assertRaisesRegex(workflow_transfer.ReceiptPending, "not confirmed"):
            self.record_on_pr(transport, commit, create=False)
        self.assertEqual(transport.creates, [(self.pr.repository, self.pr.number)])

    def test_pr_receipt_uses_exact_scope_and_publisher_identity(self):
        commit = self.publish_for_pr_receipt()
        native = FictionalPRComments(self.registration.publisher)
        self.record_on_pr(native, commit, create=True)
        valid = native.comments[0]
        transport = FictionalPRComments(self.registration.publisher)
        transport.comments.extend((
            replace(valid, repository="example.edu/other-fictional"),
            replace(valid, id=2, pull_request=self.pr.number + 1),
            replace(valid, id=3, author="fictional-other-publisher"),
        ))

        self.assertEqual(self.record_on_pr(transport, commit, create=True), 4)
        self.assertEqual(transport.creates, [(self.pr.repository, self.pr.number)])
        self.assertEqual(transport.comments[-1].body, valid.body)

    def test_pr_receipt_refuses_duplicate_or_conflicting_publisher_receipts(self):
        commit = self.publish_for_pr_receipt()
        transport = FictionalPRComments(self.registration.publisher)
        self.record_on_pr(transport, commit, create=True)
        first = transport.comments[0]
        for body in (first.body, first.body.replace(self.grant.transfer.tree, self.base_tree)):
            with self.subTest(body=body):
                transport.comments[:] = [first, replace(first, id=2, body=body)]
                with self.assertRaisesRegex(workflow_transfer.ReceiptPending, "conflicting"):
                    self.record_on_pr(transport, commit, create=True)
        self.assertEqual(transport.creates, [(self.pr.repository, self.pr.number)])

    def test_pr_receipt_refuses_unpublished_or_moved_destination(self):
        transport = FictionalPRComments(self.registration.publisher)
        candidate = self.candidate()
        self.import_objects(candidate)
        with self.assertRaisesRegex(TransferRefused, "published commit"):
            self.record_on_pr(transport, candidate, create=True)

        commit = self.publish_for_pr_receipt()
        advanced = self.git(self.destination, "commit-tree", self.grant.transfer.tree,
                            "-p", commit, "-m", "Fictional next revision")
        self.git(self.destination, "update-ref", self.branch, advanced, commit)
        with self.assertRaisesRegex(TransferRefused, "published commit"):
            self.record_on_pr(transport, commit, create=True)
        with self.assertRaisesRegex(TransferRefused, "sole parent"):
            self.record_on_pr(transport, advanced, create=True)
        self.assertEqual(transport.creates, [])

    def test_qualified_transfer_writes_one_commit_and_one_verifiable_receipt(self):
        before = dict(line.split() for line in self.refs(self.destination).splitlines())
        receipt_id = self.publish_fixture(self.registration)
        actual = dict(line.split() for line in self.refs(self.destination).splitlines())
        landed = actual[self.branch]
        self.assertNotEqual(landed, self.head, "publishing must advance the approved destination")
        receipt_ref = f"{self.receipt_ref}/{landed}"
        self.assertEqual(actual, before | {self.branch: landed, receipt_ref: receipt_id})
        self.assertEqual(self.git(self.destination, "rev-list", "--count", f"{self.head}..{landed}"), "1")
        tree, parents = self.git(self.destination, "show", "-s", "--format=%T%n%P", landed).splitlines()
        self.assertEqual((tree, parents), (self.grant.transfer.tree, self.head))
        self.assertEqual(self.git(self.destination, "show", f"{landed}:{self.workflow}"),
                         self.workflow_content.rstrip("\n"))
        self.assertEqual(self.git(self.destination, "rev-parse", receipt_ref), receipt_id)
        verified = json.loads(self.git(self.destination, "cat-file", "blob", receipt_ref))
        self.assertEqual(verified, {
            "repository": self.pr.repository, "pull_request": self.pr.number, "destination": self.branch,
            "expected_head": self.head, "commit": landed, "tree": tree,
            "publisher": self.registration.publisher, "paths": [self.workflow],
        })
        with self.assertRaisesRegex(TransferRefused, "expected head"):
            self.publish_fixture(self.registration)
        self.assertEqual(self.git(self.destination, "rev-parse", receipt_ref), receipt_id)
        self.assertEqual(self.git(self.destination, "rev-parse", self.branch), landed)

    def test_second_approved_revision_on_one_pr_records_the_new_destination(self):
        first_request, first_grant = self.request, self.grant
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

        second_receipt = self.publish_fixture(self.registration)
        second_commit = self.git(self.destination, "rev-parse", self.branch)
        history = dict(line.split() for line in self.refs(self.destination, self.receipt_ref).splitlines())
        self.assertEqual(history, {
            f"{self.receipt_ref}/{first_commit}": first_receipt,
            f"{self.receipt_ref}/{second_commit}": second_receipt,
        })
        for commit, approval in ((first_commit, first_request.transfer), (second_commit, target)):
            with self.subTest(commit=commit):
                ref = f"{self.receipt_ref}/{commit}"
                stored = json.loads(self.git(self.destination, "cat-file", "blob", ref))
                self.assertEqual((stored["commit"], stored["expected_head"], stored["tree"]),
                                 (commit, approval.expected_head, approval.tree))
                self.assertEqual(self.git(self.destination, "rev-parse", f"{commit}^{{tree}}"), approval.tree)

        accepted = self.refs(self.destination)
        for request, grant in ((self.request, self.grant), (first_request, first_grant)):
            self.request, self.grant = request, grant
            with self.subTest(expected_head=request.transfer.expected_head):
                with self.assertRaisesRegex(TransferRefused, "expected head"):
                    self.publish_fixture(self.registration)
                self.assertEqual(self.refs(self.destination), accepted)

    def test_preexisting_receipt_prevents_the_branch_update(self):
        commit = self.candidate()
        ref = f"{self.receipt_ref}/{commit}"
        existing = self.git(self.destination, "hash-object", "-w", "--stdin",
                            stdin="Previously recorded fictional receipt")
        self.git(self.destination, "update-ref", ref, existing)
        before = self.refs(self.destination)
        with self.assertRaisesRegex(TransferRefused, "conditional update"):
            self.publish_fixture(self.registration)
        self.assertEqual(self.refs(self.destination), before)

    def test_head_moving_after_verification_refuses_the_update_and_leaves_no_receipt(self):
        before = dict(line.split() for line in self.refs(self.destination).splitlines())
        later = self.git(self.publisher, "commit-tree", self.base_tree, "-p", self.head,
                         "-m", "Fictional concurrent branch advance")
        self.import_objects(later)

        def advance():
            self.git(self.destination, "update-ref", self.branch, later, self.head)

        with self.assertRaisesRegex(TransferRefused, "conditional update") as refused:
            self.publish_fixture(self.registration, after_verification=advance)
        self.assertIsInstance(refused.exception.__cause__, subprocess.CalledProcessError)
        self.assertIn(f"is at {later} but expected {self.head}", refused.exception.__cause__.stderr)
        actual = dict(line.split() for line in self.refs(self.destination).splitlines())
        self.assertEqual(actual, before | {self.branch: later})
        self.assertEqual(self.refs(self.destination, self.receipt_ref), "")

    def test_revoked_or_wrong_scope_leaves_the_destination_and_receipt_untouched(self):
        refs = self.refs(self.destination)
        for registration in (replace(self.registration, active=False),
                             replace(self.registration, path=".github/workflows/fictional-neighbor.yml")):
            with self.subTest(registration=registration):
                with self.assertRaisesRegex(TransferRefused, "active registration"):
                    self.publish_fixture(registration)
                self.assertEqual(self.refs(self.destination), refs)
                self.assertEqual(self.refs(self.destination, self.receipt_ref), "")
                with self.assertRaises(subprocess.CalledProcessError):
                    self.git(self.destination, "cat-file", "-t", self.candidate())



def _checkpoint_digest(binding, state):
    return hashlib.sha256(json.dumps([binding, state]).encode()).hexdigest()


def _publisher_fixture_state(root, mode, operation):
    """Initialize or inspect fixture-owned files."""
    store = root / "custody" / "receipt.db"
    witness = root / "witness" / "checkpoint.db"
    posts = root / "posts.db"
    if mode == "provision":
        binding = operation.binding()
        with closing(sqlite3.Connection(store)) as db, db:
            db.execute("CREATE TABLE receipts (operation TEXT PRIMARY KEY, binding TEXT NOT NULL, state TEXT NOT NULL)")
            db.execute("INSERT INTO receipts VALUES (?, ?, 'ready')", (operation.key(), binding))
        with closing(sqlite3.Connection(witness)) as db, db:
            db.execute("CREATE TABLE checkpoint (operation TEXT PRIMARY KEY, digest TEXT NOT NULL)")
            db.execute("INSERT INTO checkpoint VALUES (?, ?)",
                       (operation.key(), _checkpoint_digest(binding, "ready")))
        with closing(sqlite3.Connection(posts)) as db, db:
            db.execute("CREATE TABLE posts (id INTEGER PRIMARY KEY, repository, pr, body)")
    if mode == "corrupt-state":
        with closing(sqlite3.Connection(store.as_uri() + "?mode=rw", uri=True)) as db, db:
            db.execute("UPDATE receipts SET state = 'unknown'")
    if mode == "state":
        print(_read_custody_state(store))
    if mode == "posts":
        print(json.dumps(_fictional_posts(posts)))


def _read_custody_state(path):
    with closing(sqlite3.Connection(path.as_uri() + "?mode=ro", uri=True)) as db:
        return db.execute("SELECT state FROM receipts").fetchone()[0]


def _compare_checkpoint(path, key, before, after):
    with closing(sqlite3.Connection(path.as_uri() + "?mode=rw", uri=True)) as db, db:
        db.execute("BEGIN IMMEDIATE")
        if db.execute("SELECT digest FROM checkpoint WHERE operation = ?", (key,)).fetchone() != (before,):
            raise workflow_transfer.ReceiptPending("checkpoint does not match custody")
        if after != before:
            db.execute("UPDATE checkpoint SET digest = ? WHERE operation = ?", (after, key))


def _post_fictional_comment(path, repository, pr, body):
    with closing(sqlite3.Connection(path.as_uri() + "?mode=rw", uri=True)) as db, db:
        db.execute("INSERT INTO posts (repository, pr, body) VALUES (?, ?, ?)", (repository, pr, body))


def _fictional_posts(path):
    with closing(sqlite3.Connection(path.as_uri() + "?mode=ro", uri=True)) as db:
        return db.execute("SELECT id, repository, pr, body FROM posts ORDER BY id").fetchall()


def _receipt_projection(scope, posts, *, change=""):
    fixture = FictionalGitHubReceiptReads(workflow_transfer.ReceiptComment(
        9, scope.repository, scope.pull_request, scope.publisher, "fixture placeholder",
    ))
    if change == "scope-mismatch":
        fixture.repository["nameWithOwner"] = "example.edu/fictional-renamed"
    nodes = [fixture.add_receipt(42 if change == "replacement-id" else native_id, body)
             for native_id, _, _, body in posts]
    fixture.pages = {None: {"totalCount": len(nodes), "nodes": nodes, "pageInfo": {
        "hasNextPage": False, "endCursor": "fictional-page-one" if nodes else None,
    }}}
    return fixture


def _publisher_process():
    """Independent witness, forked worker and delayed fictional GitHub projection."""
    root, mode, visible, change = sys.argv[1:]
    root = Path(root)
    custody = root / "custody"
    facts = json.loads((custody / "operation.json").read_text(encoding="utf-8"))["operation"]
    scope = workflow_receipt_reader.GitHubReceiptScope(**facts["scope"])
    request = OwnerRequest(facts["request"]["requester"], Transfer(**facts["request"]["transfer"]))
    grant = ReviewGrant(facts["grant"]["reviewer"], Transfer(**facts["grant"]["transfer"]))
    operation = workflow_publisher.ReceiptOperation(
        scope, facts["registration_id"], PathRegistration(**facts["registration"]),
        PullRequest(**facts["pull_request"]), request, grant, facts["candidate_commit"],
    )
    if mode in {"provision", "corrupt-state", "state", "posts"}:
        _publisher_fixture_state(root, mode, operation)
        return
    if change == "registration":
        operation = replace(operation, registration_id="fictional-other-registration")
    if change == "tree":
        operation = replace(operation, grant=replace(grant, transfer=replace(grant.transfer, tree="0" * 40)))
    for label, field in (("pr", "pull_request_id"), ("repository", "repository_id"), ("publisher", "app_id")):
        if change == label:
            operation = replace(operation, scope=replace(scope, **{field: getattr(scope, field) + 1}))

    checkpoint_reserved = False

    def checkpoint(key, before, after):
        nonlocal checkpoint_reserved
        has_id = after == _checkpoint_digest(operation.binding(), "receipt:1") and after != before
        if has_id and mode == "learned-id":
            os._exit(72)
        # This independent fixture retains an irreversible high-water mark when
        # the local receipt database is replaced by an authentic old snapshot.
        _compare_checkpoint(root / "witness" / "checkpoint.db", key, before, after)
        if has_id and mode == "after-checkpoint":
            os._exit(74)
        checkpoint_reserved = after != before and after == _checkpoint_digest(operation.binding(), "reserved")

    advance = workflow_publisher._advance

    def exit_at_reservation_commit(*args, **kwargs):
        state = advance(*args, **kwargs)
        if checkpoint_reserved:
            os._exit(78)
        return state

    def post(repository, pr, body):
        _post_fictional_comment(root / "posts.db", repository, pr, body)
        if mode == "after-dispatch":
            os._exit(71)
        if mode == "hold-post":
            print("dispatched", flush=True)
            sys.stdin.readline()
            raise workflow_transfer.ReceiptAcknowledgementLost

    def projection():
        found = _fictional_posts(root / "posts.db") if visible == "1" and change != "missing-id" else []
        return _receipt_projection(scope, found, change=change)

    wait_for_other_process = mode == "hold-empty-read"

    def graphql(query, variables):
        nonlocal wait_for_other_process
        if change == "read-failed":
            raise ConnectionError("fictional HTTP 502 before POST")
        if mode == "die-during-read":
            os._exit(77)
        response = projection().graphql(query, variables)
        if wait_for_other_process:
            comments = response["data"]["repository"]["pullRequest"]["comments"]
            assert comments["totalCount"] == 0
            wait_for_other_process = False
            print("empty-read", flush=True)
            sys.stdin.readline()
        return response

    repo = Path((custody / "destination").read_text(encoding="utf-8"))
    if mode == "stale-checkout":
        repo = root / "publisher.git"
    crash_probe = (patch.object(workflow_publisher, "_advance", exit_at_reservation_commit)
                   if mode == "die-after-reservation" else nullcontext())
    try:
        with crash_probe:
            arguments = dict(store=custody / "receipt.db", checkpoint=None if mode == "no-witness" else checkpoint,
                             graphql=graphql, rest_get=lambda path: projection().rest(path), post=post)
            if mode == "joined-restart":
                def read_destination():
                    head = subprocess.check_output(
                        ["git", "--no-replace-objects", f"--git-dir={repo}", "show-ref", "--hash", "--verify",
                         operation.request.transfer.destination], text=True,
                    ).strip()
                    return repo, head

                def unexpected(*_):
                    raise AssertionError("the restarted publisher must be read-only")

                receipt = workflow_publisher.publish_workflow(
                    operation, **(arguments | {"post": unexpected}), read_destination=read_destination,
                    update_branch=unexpected, scan_branch=unexpected, scan_receipt=unexpected,
                )
            else:
                receipt = workflow_publisher.record_publisher_receipt(repo, operation, **arguments)
    except workflow_transfer.ReceiptPending:
        print("pending")
        sys.exit(75)
    except TransferRefused:
        print("refused")
        sys.exit(76)
    if mode == "committed-id":
        os._exit(73)
    print(receipt)


if __name__ == "__main__":
    unittest.main()
