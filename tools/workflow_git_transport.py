"""Bind the publisher's branch callbacks to one approved Git transfer."""

from collections.abc import Callable
from pathlib import Path
import re
import subprocess

from tools.workflow_publisher import ReceiptOperation
from tools.workflow_transfer import BranchUpdateRejected, ReceiptPending, Transfer, TransferRefused


def _is_stale_lease_rejection(returncode: int, stdout: bytes, candidate: str, branch: str) -> bool:
    """Return True only for a complete porcelain output proving a stale-lease rejection."""
    if returncode != 1 or not stdout.endswith(b"\n") or b"\r" in stdout:
        return False
    lines = stdout.splitlines()
    return (
        len(lines) == 3
        and lines[0].startswith(b"To ")
        and lines[1] == f"!\t{candidate}:{branch}\t[rejected] (stale info)".encode("utf-8")
        and lines[2] == b"Done"
    )


class GitBranchTransport:
    """Supply read_destination and update_branch to publish_workflow.

    The holder supplies a dedicated bare snapshot pre-staged with the
    approved expected head and candidate trees, plus a trusted Git executor
    returning captured bytes. Its authentication and configuration must
    preserve the canonical GitHub endpoint without URL rewrites and never
    download missing objects. The holder serializes use of the snapshot.
    """

    def __init__(
        self, snapshot: Path, operation: ReceiptOperation, *,
        run_git: Callable[[tuple[str, ...]], subprocess.CompletedProcess[bytes]],
    ):
        operation.binding()
        target = operation.request.transfer
        if (target != operation.grant.transfer
                or (target.repository, target.pull_request, target.destination) != (
                    operation.scope.repository, operation.scope.pull_request, operation.pull_request.destination,
                )):
            raise TransferRefused("Git destination must match the exact approved pull request")
        if (not isinstance(target.destination, str) or not target.destination.startswith("refs/heads/")
                or target.destination == "refs/heads/main"):
            raise TransferRefused("Git destination must name a pull request branch")
        if not snapshot.is_absolute():
            raise TransferRefused("publisher requires an absolute path to a bare Git snapshot")

        self._snapshot = snapshot
        self._run_git = run_git
        self._url = f"https://github.com/{operation.scope.repository}.git"
        self._target = target
        self._candidate = operation.candidate_commit

        unavailable = "publisher Git snapshot is unavailable"
        if self._git("rev-parse", "--is-bare-repository", pending=unavailable).strip() != b"true":
            raise TransferRefused("publisher requires a bare Git snapshot")
        object_format = self._git("rev-parse", "--show-object-format", pending=unavailable).strip()
        self._width = {b"sha1": 40, b"sha256": 64}.get(object_format, 0)
        if not self._width or not all(
            isinstance(oid, str) and re.fullmatch(rf"[0-9a-f]{{{self._width}}}", oid)
            for oid in (self._candidate, target.expected_head, target.tree)
        ):
            raise TransferRefused("publisher requires full Git object IDs")
        self._git("check-ref-format", target.destination, pending="exact Git destination is unavailable")

    def _git(self, *args: str, pending: str) -> bytes:
        command = ("git", "--no-replace-objects", f"--git-dir={self._snapshot}",
                   "--no-lazy-fetch", "-c", "http.followRedirects=false", *args)
        try:
            result = self._run_git(command)
        except (OSError, subprocess.SubprocessError):
            raise ReceiptPending(pending) from None
        if result.returncode != 0:
            raise ReceiptPending(pending)
        return result.stdout

    def read_destination(self) -> tuple[Path, str]:
        """Read the approved ref as metadata and reflect an approved local OID."""
        branch = self._target.destination
        unavailable = "exact Git destination could not be read"
        advertised = self._git("ls-remote", "--refs", "--exit-code", "--", self._url, branch,
                               pending=unavailable)
        head, separator, ref = advertised.removesuffix(b"\n").partition(b"\t")
        if (separator != b"\t" or ref != branch.encode("utf-8")
                or not re.fullmatch(rb"[0-9a-f]{%d}" % self._width, head)):
            raise ReceiptPending(unavailable)

        observed = head.decode("ascii")
        if observed in (self._target.expected_head, self._candidate):
            self._git("update-ref", "--no-deref", branch, observed,
                      pending="approved Git commit is unavailable in the publisher snapshot")
        return self._snapshot, observed

    def update_branch(self, approval: Transfer, candidate: str) -> None:
        """Send the prebuilt object once under the approved expected-head lease."""
        if (approval, candidate) != (self._target, self._candidate):
            raise TransferRefused("Git update differs from the bound approval or candidate")

        branch = approval.destination
        pending = "exact Git branch update could not be confirmed"
        command = (
            "git", "--no-replace-objects", f"--git-dir={self._snapshot}",
            "--no-lazy-fetch", "-c", "http.followRedirects=false",
            "push", "--porcelain", "--no-follow-tags", "--no-recurse-submodules",
            f"--force-with-lease={branch}:{approval.expected_head}", "--", self._url,
            f"{candidate}:{branch}",
        )
        try:
            result = self._run_git(command)
        except (OSError, subprocess.SubprocessError):
            raise ReceiptPending(pending) from None
        if result.returncode == 0:
            return
        if _is_stale_lease_rejection(result.returncode, result.stdout, candidate, branch):
            raise BranchUpdateRejected(pending)
        raise ReceiptPending(pending)
