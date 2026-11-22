"""Verify Git mechanics for an exact workflow transfer, using trusted caller facts.

The caller supplies authenticated PR roles, an owner request, an independent
review grant, the current founder registrations and a local Git snapshot of
the destination. Identity and freshness cannot be established by this module.
It reads local metadata only. It performs no scan, commit, ref update, network
publication, or qualification registration.
"""
import os
import re
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable


class TransferRefused(ValueError):
    """The candidate or the supplied facts do not permit this transfer."""


@dataclass(frozen=True)
class PullRequest:
    repository: str
    number: int
    destination: str
    owner: str
    maker: str


@dataclass(frozen=True)
class Transfer:
    repository: str
    pull_request: int
    destination: str
    expected_head: str
    tree: str


@dataclass(frozen=True)
class OwnerRequest:
    requester: str
    transfer: Transfer


@dataclass(frozen=True)
class ReviewGrant:
    reviewer: str
    transfer: Transfer


@dataclass(frozen=True)
class PathRegistration:
    repository: str
    path: str
    publisher: str
    reviewer: str
    active: bool


def _git(repo: Path, *args: str, refuse: str) -> bytes:
    try:
        return subprocess.run(
            ["git", "--no-replace-objects", *args], cwd=repo,
            env={**os.environ, "GIT_NO_LAZY_FETCH": "1", "GIT_OPTIONAL_LOCKS": "0"},
            check=True, capture_output=True,
        ).stdout
    except (OSError, subprocess.CalledProcessError) as error:
        raise TransferRefused(refuse) from error


def _commit_headers(repo: Path, oid: str) -> tuple[list[bytes], list[bytes]]:
    kind = _git(repo, "cat-file", "-t", oid, refuse="commit object unavailable").strip()
    if kind != b"commit":
        raise TransferRefused("exact commit object required")
    header = _git(repo, "cat-file", "commit", oid, refuse="commit object unavailable")
    lines = header.partition(b"\n\n")[0].split(b"\n")
    trees = [line[len(b"tree "):] for line in lines if line.startswith(b"tree ")]
    parents = [line[len(b"parent "):] for line in lines if line.startswith(b"parent ")]
    return trees, parents


def _changed_workflows(repo: Path, head: str, tree: str) -> tuple[str, ...]:
    raw = _git(
        repo, "diff-tree", "-r", "--raw", "-z", "--no-commit-id", "--no-renames",
        "--no-ext-diff", "--no-textconv", "--ignore-submodules=none", head, tree, "--",
        refuse="cannot compare the local Git trees",
    )
    if not raw:
        raise TransferRefused("the candidate changes no workflow path")
    records = raw.removesuffix(b"\0").split(b"\0")
    workflows = []
    modes = {b"000000", b"100644", b"100755"}
    for metadata, name in zip(records[::2], records[1::2], strict=True):
        old_mode, new_mode, *_ = metadata.split()
        path = name.decode("utf-8", errors="surrogateescape")
        parent, _, basename = path.rpartition("/")
        if (parent != ".github/workflows" or not basename.isprintable()
                or not basename.endswith((".yml", ".yaml"))
                or old_mode.removeprefix(b":") not in modes or new_mode not in modes):
            raise TransferRefused("every changed path must be a regular workflow file")
        workflows.append(path)
    return tuple(workflows)


def verify_transfer(
    repo: Path, *,
    pull_request: PullRequest,
    request: OwnerRequest,
    grant: ReviewGrant,
    registrations: Iterable[PathRegistration],
    publisher: str,
    candidate_commit: str,
) -> tuple[str, ...]:
    """Return the exact verified paths or refuse. Never perform the transfer.

    Use an isolated local Git snapshot. A publisher must authenticate and
    recheck its records, honor Wall 7 and update the remote branch only
    conditional on the exact expected head.
    """
    target = request.transfer
    if request.requester != pull_request.owner or not pull_request.owner:
        raise TransferRefused("a request from the branch owner is required")
    if target != grant.transfer:
        raise TransferRefused("request and review must describe the same transfer")
    requested_pr = (target.repository, target.pull_request, target.destination)
    trusted_pr = (pull_request.repository, pull_request.number, pull_request.destination)
    if (requested_pr != trusted_pr or not target.repository
            or type(target.pull_request) is not int or target.pull_request < 1):
        raise TransferRefused("the transfer must match the trusted pull request")
    actors = (pull_request.owner, pull_request.maker, grant.reviewer, publisher)
    if (not all(actors) or len({grant.reviewer, publisher}) != 2
            or {grant.reviewer, publisher} & {pull_request.owner, pull_request.maker}):
        raise TransferRefused("reviewer and publisher must hold independent roles")

    if not target.destination.startswith("refs/heads/") or target.destination == "refs/heads/main":
        raise TransferRefused("destination must name a pull request branch")
    _git(repo, "check-ref-format", target.destination, refuse="invalid destination branch")
    git_format = _git(repo, "rev-parse", "--show-object-format", refuse="local Git unavailable").strip()
    width = {b"sha1": 40, b"sha256": 64}.get(git_format)
    if width is None or not all(
        re.fullmatch(rf"[0-9a-f]{{{width}}}", oid)
        for oid in (candidate_commit, target.expected_head, target.tree)
    ):
        raise TransferRefused("full Git object IDs are required")

    observed = _git(repo, "show-ref", "--hash", "--verify", target.destination,
                    refuse="destination branch unavailable").strip()
    if observed != target.expected_head.encode("ascii"):
        raise TransferRefused("destination branch is no longer at the expected head")
    trees, parents = _commit_headers(repo, candidate_commit)
    if trees != [target.tree.encode("ascii")]:
        raise TransferRefused("candidate does not have the exact approved tree")
    if parents != [observed]:
        raise TransferRefused("candidate must have the expected head as its sole parent")
    head_trees, _ = _commit_headers(repo, target.expected_head)
    if len(head_trees) != 1 or not re.fullmatch(rb"[0-9a-f]{%d}" % width, head_trees[0]):
        raise TransferRefused("cannot identify the expected head's tree")
    paths = _changed_workflows(repo, head_trees[0].decode("ascii"), target.tree)

    records = tuple(registrations)
    for path in paths:
        matches = [r for r in records if (r.repository, r.path) == (target.repository, path)]
        if len(matches) != 1 or matches[0].active is not True or (
            matches[0].reviewer, matches[0].publisher,
        ) != (grant.reviewer, publisher):
            raise TransferRefused("every changed workflow needs one active registration for these roles")
    return paths
