"""Publish an approved workflow and recover its receipt in the publisher's custody.

The publisher supplies current authenticated transfer facts, prepublication
scans and a single-attempt POST. The separately held custody has one existing
SQLite file on a local durable filesystem, with a `receipts` table containing
`operation TEXT PRIMARY KEY, binding TEXT NOT NULL, state TEXT NOT NULL`. Its
custodian provisions the exact binding as `ready` only with independent evidence
that this operation has never had a chance to post. This module cannot provision
or restore custody.

The checkpoint is independent of the SQLite file and its backups. It must
atomically compare and advance its durable checkpoint for the binding, or
raise ReceiptPending. The publisher must obtain it from the holder of custody,
inaccessible to the maker, reviewer and PR code. SQLite alone cannot tell an
intact old snapshot from the original state. A missing or inconsistent record
at either location leaves the receipt pending, including when the checkpoint
commits but the SQLite transaction fails. There is no production adapter here.
"""
import hashlib
import json
import re
import sqlite3
from collections.abc import Callable
from contextlib import closing
from dataclasses import asdict, dataclass
from pathlib import Path

from tools.workflow_receipt_reader import GitHubReceiptReader, GitHubReceiptScope
from tools.workflow_transfer import (
    BranchUpdateRejected, OwnerRequest, PathRegistration, PullRequest, ReceiptPending, ReviewGrant,
    Transfer, TransferRefused, record_transfer_receipt, verify_published_transfer, verify_transfer,
)


@dataclass(frozen=True)
class ReceiptOperation:
    scope: GitHubReceiptScope
    registration_id: str
    registration: PathRegistration
    pull_request: PullRequest
    request: OwnerRequest
    grant: ReviewGrant
    candidate_commit: str

    def key(self) -> str:
        # Reissuing a registration or renaming the repository must not create
        # a second dispatch slot for the same receipt in the same conversation.
        return json.dumps([self.scope.repository_id, self.scope.pull_request_id, self.candidate_commit])

    def binding(self) -> str:
        if (not isinstance(self.registration_id, str) or not self.registration_id
                or (self.scope.repository, self.scope.pull_request) != (
                    self.pull_request.repository, self.pull_request.number,
                ) or (self.scope.repository, self.scope.publisher) != (
                    self.registration.repository, self.registration.publisher,
                )):
            raise ReceiptPending("incomplete registered publisher operation")
        return json.dumps({"version": 1, "operation": asdict(self)}, sort_keys=True)

    def transfer_facts(self):
        return dict(pull_request=self.pull_request, request=self.request, grant=self.grant,
                    registrations=(self.registration,), publisher=self.scope.publisher,
                    candidate_commit=self.candidate_commit)


class _PostingReader(GitHubReceiptReader):
    def __init__(self, scope, graphql, rest_get, post):
        super().__init__(scope, graphql, rest_get)
        self._post = post

    def create_comment(self, repository, pull_request, body):
        self._post(repository, pull_request, body)


def _checkpoint_digest(binding, state):
    return hashlib.sha256(json.dumps([binding, state]).encode("utf-8")).hexdigest()


def _is_publishing_state(state: str) -> bool:
    return (
        state == "publishing"
        or re.fullmatch(r"publishing:(?:[2-9]|[1-9][0-9]{1,19})", state) is not None
    )


def _advance(
    store, key, binding, checkpoint, *,
    transition=None, start_publish=False, mark_published=False,
    reserve_after=None, confirmed=None, adopt=False,
):
    try:
        with closing(sqlite3.connect(store.absolute().as_uri() + "?mode=rw", uri=True)) as db:
            db.execute("PRAGMA synchronous = FULL")
            db.execute("BEGIN IMMEDIATE")
            row = db.execute("SELECT binding, state FROM receipts WHERE operation = ?", (key,)).fetchone()
            if row is None or row[0] != binding:
                raise ReceiptPending("publisher custody is missing the exact operation")
            _, state = row
            if not isinstance(state, str) or (
                state not in {"ready", "published", "reserved"}
                and not _is_publishing_state(state)
                and not re.fullmatch(r"receipt:[1-9][0-9]{0,19}", state)
            ):
                raise ReceiptPending("publisher custody state is unknown")

            previous = _checkpoint_digest(binding, state)
            next_state = state
            if transition is not None:
                allowed_from, target_state = transition
                if state not in allowed_from:
                    raise ReceiptPending("publisher custody state does not allow this transition")
                next_state = target_state
            elif start_publish:
                if state == "ready":
                    next_state = "publishing"
                elif _is_publishing_state(state):
                    attempt = 1 if state == "publishing" else int(state.removeprefix("publishing:"))
                    next_state = f"publishing:{attempt + 1}"
                    if not _is_publishing_state(next_state):
                        raise ReceiptPending("publisher custody attempt counter overflowed")
                else:
                    raise ReceiptPending("publisher custody has already attempted the receipt")
            elif mark_published:
                if state == "ready" or _is_publishing_state(state):
                    next_state = "published"
            elif reserve_after is not None:
                if state not in {"ready", "published"}:
                    raise ReceiptPending("publisher custody has already spent the dispatch reservation")
                reserve_after()
                next_state = "reserved"
            elif confirmed is not None:
                next_state = f"receipt:{confirmed}"
                if state not in {"reserved", next_state} and not (state in {"ready", "published"} and adopt):
                    raise ReceiptPending("publisher custody lost the attempt or differs on the receipt ID")

            # Checkpoint first. A crash between commits leaves a mismatch and
            # stops the next process, even when it sees an intact older file.
            checkpoint(key, previous, _checkpoint_digest(binding, next_state))
            if state != next_state:
                db.execute("UPDATE receipts SET state = ? WHERE operation = ?", (next_state, key))
            db.commit()
            return state
    except (OSError, sqlite3.Error):
        raise ReceiptPending("publisher custody is unavailable") from None


def record_publisher_receipt(
    repo: Path, operation: ReceiptOperation, *, store: Path,
    checkpoint: Callable[[str, str, str], None] | None,
    graphql: Callable[[str, dict], object], rest_get: Callable[[str], object],
    post: Callable[[str, int, str], None],
    scan_receipt: Callable[[str, int, str], None] | None = None,
    branch_confirmed: bool = False,
) -> int:
    """Return a confirmed native ID only after the publisher has committed it.

    The checkpoint receives the stable operation key, previous digest and next
    digest. It must reject a missing key or previous-digest mismatch, including
    when the two digests are equal. A verified conversation read can find a
    receipt without reserving a dispatch. Only the process that commits the
    unreserved (`ready` or `published`) to `reserved` transition at the
    recorder's posting boundary can invoke the POST. Use scan_receipt for
    checks that can refuse before dispatch. With that callback, post must only
    dispatch the exact scanned bytes once.
    """
    if checkpoint is None:
        raise ReceiptPending("publisher custody has no independent checkpoint")
    key, binding = operation.key(), operation.binding()
    transfer = operation.transfer_facts()

    state = _advance(store, key, binding, checkpoint)
    can_create = state in {"ready", "published"}
    saved_id = int(state.removeprefix("receipt:")) if state.startswith("receipt:") else None
    reserved_here = False

    def reserve_and_post(repository, pull_request, body):
        nonlocal reserved_here

        def check_before_reservation():
            verify_published_transfer(repo, **transfer, branch_confirmed=branch_confirmed)
            if scan_receipt is not None:
                scan_receipt(repository, pull_request, body)

        _advance(store, key, binding, checkpoint, reserve_after=check_before_reservation)
        reserved_here = True
        post(repository, pull_request, body)

    reader = (_PostingReader(operation.scope, graphql, rest_get, reserve_and_post) if can_create
              else GitHubReceiptReader(operation.scope, graphql, rest_get))
    receipt_id = record_transfer_receipt(
        repo, **transfer, transport=reader, create=can_create, expected_receipt_id=saved_id,
        branch_confirmed=branch_confirmed,
    )
    _advance(store, key, binding, checkpoint, confirmed=receipt_id, adopt=can_create and not reserved_here)
    return receipt_id


def publish_workflow(
    operation: ReceiptOperation, *, store: Path,
    checkpoint: Callable[[str, str, str], None] | None,
    read_destination: Callable[[], tuple[Path, str]],
    update_branch: Callable[[Transfer, str], None],
    scan_branch: Callable[[Path, ReceiptOperation], None],
    scan_receipt: Callable[[str, int, str], None],
    graphql: Callable[[str, dict], object], rest_get: Callable[[str], object],
    post: Callable[[str, int, str], None],
) -> int:
    """Publish the exact approved commit, or recover its existing PR receipt.

    Supply fresh authenticated facts and an isolated Git readback of the
    registered destination and its observed head on each read. update_branch
    must update only that destination, conditional on the transfer's expected
    head. The scans must refuse by raising and cover the exact branch object
    bytes and PR comment bytes before their respective writes. The independent
    custodian supplies ready custody and its checkpoint before publication.
    """
    if checkpoint is None:
        raise ReceiptPending("publisher custody has no independent checkpoint")
    if not callable(scan_branch) or not callable(scan_receipt):
        raise TransferRefused("publisher requires both publication scans")
    key, binding = operation.key(), operation.binding()
    candidate = operation.candidate_commit
    expected_head = operation.request.transfer.expected_head
    transfer = operation.transfer_facts()
    repo, head = read_destination()

    if head == expected_head:
        verify_transfer(repo, **transfer)
        state = _advance(store, key, binding, checkpoint)
        if state != "ready" and not _is_publishing_state(state):
            raise ReceiptPending("publisher custody has already attempted the receipt")
        scan_branch(repo, operation)
        previous_state = _advance(store, key, binding, checkpoint, start_publish=True)
        try:
            update_branch(operation.request.transfer, candidate)
        except BranchUpdateRejected:
            if previous_state == "ready":
                try:
                    _advance(store, key, binding, checkpoint, transition=({"publishing"}, "ready"))
                except ReceiptPending:
                    raise ReceiptPending(
                        "publisher custody advanced while this branch update was rejected"
                    ) from None
            raise
        _advance(store, key, binding, checkpoint, mark_published=True)
        repo, head = read_destination()
        if head == expected_head:
            raise TransferRefused("destination readback differs from the exact published commit")
        return record_publisher_receipt(
            repo, operation, store=store, checkpoint=checkpoint, graphql=graphql, rest_get=rest_get,
            post=post, scan_receipt=scan_receipt, branch_confirmed=(head != candidate),
        )

    if head == candidate:
        verify_published_transfer(repo, **transfer, branch_confirmed=False)
        _advance(store, key, binding, checkpoint, mark_published=True)
        return record_publisher_receipt(
            repo, operation, store=store, checkpoint=checkpoint, graphql=graphql, rest_get=rest_get,
            post=post, scan_receipt=scan_receipt, branch_confirmed=False,
        )

    verify_published_transfer(repo, **transfer, branch_confirmed=True)
    state = _advance(store, key, binding, checkpoint)
    if state == "ready":
        raise TransferRefused("destination branch is no longer at the expected head")
    if _is_publishing_state(state):
        raise ReceiptPending("destination branch moved while branch publication outcome was unconfirmed")
    return record_publisher_receipt(
        repo, operation, store=store, checkpoint=checkpoint, graphql=graphql, rest_get=rest_get,
        post=post, scan_receipt=scan_receipt, branch_confirmed=True,
    )
