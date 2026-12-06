#!/usr/bin/env python3
"""road/verify_checkout.py: deterministic local verifier for bounded non-wall,
non-floor, non-migration single-PR landings when the merge queue is disabled.

Verifies via git in the local clone:
  1. `git cat-file -t` == `"commit"` for `checks_tested_sha`, `main_sha`, and `pr_head`
  2. `checks_tested_sha == pr_merge_sha`
  3. `checks_tested_sha` is a 2-parent merge with `parent1 == main_sha` and `parent2 == pr_head`
  4. `checks_tested_sha^{tree}` equals `git merge-tree --write-tree --no-messages main_sha pr_head`
  5. `main_checks_conclusion == "success"` and `road_status == "success"`
  6. Zero `WALL-*`, `FLOOR`, `FLOOR-TEST`, `INSTRUMENT`, `UNKNOWN`, `approval`-tier, or
     `db/migrations/**` paths in `changed_paths` or `git diff main_sha..checks_tested_sha`,
     non-empty diff, and zero merge conflict indicators

Standard library only; Python 3.12+.
"""
import argparse
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import tier  # noqa: E402

_SHA40_RE = re.compile(r"[0-9a-f]{40}")
_CONFLICT_ENTRY_RE = re.compile(r"^(?:[UD]{2}|AU|UA|DU|UD|AA|U)\s+|CONFLICT\b|<{7}|>{7}")
ALLOWED_CHECKOUT_CLASSES = frozenset({"PRODUCT", "TEST", "PROSE", "TOOL"})
_MIGRATION_PATTERNS = tuple(tier._glob_re(g, True) for g in ("db/migrations", "db/migrations/**"))


class CheckoutVerificationError(ValueError):
    """Fail-closed checkout verification error with a machine-readable reason code."""

    def __init__(self, code, message):
        super().__init__(f"{code}: {message}")
        self.code = code
        self.message = message


def _git(repo, *args, env=None):
    return subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True, env=env)


def _merge_tree_env():
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_CONFIG")}
    env["GIT_CONFIG_NOSYSTEM"] = "1"
    env["GIT_CONFIG_GLOBAL"] = "/dev/null"
    return env


def _require_sha40(name, value):
    if not isinstance(value, str) or not _SHA40_RE.fullmatch(value):
        raise CheckoutVerificationError("INVALID_SHA", f"{name} must be a 40-character lowercase hex commit SHA")
    return value


def _check_paths(paths, path_map):
    for raw in paths:
        if not isinstance(raw, str) or not raw.strip():
            raise CheckoutVerificationError("MERGE_CONFLICT", "empty path entry in changed_paths")
        if _CONFLICT_ENTRY_RE.search(raw):
            raise CheckoutVerificationError("MERGE_CONFLICT", "merge conflict indicator found in changed_paths")
        try:
            klass, _rule, needs = tier.measure(raw, path_map)
        except tier.PortableNameError:
            raise CheckoutVerificationError(
                "WALL_PATH_FORBIDDEN",
                "changed path refused by portable-name or wall guard; requires manual cross-session checkout receipt",
            ) from None
        if klass == "WALL-FOUNDER":
            raise CheckoutVerificationError(
                "WALL_PATH_FORBIDDEN",
                "WALLED path (WALL-FOUNDER) requires manual cross-session checkout receipt",
            )
        normed = tier._norm(raw)
        if not normed:
            raise CheckoutVerificationError(
                "WALL_PATH_FORBIDDEN",
                f"changed path {raw!r} normalizes outside repository tree; requires manual checkout receipt",
            )
        if klass not in ALLOWED_CHECKOUT_CLASSES or "founder" in needs or "approval" in needs:
            raise CheckoutVerificationError(
                "WALL_PATH_FORBIDDEN",
                f"{klass} path {normed!r} requires manual cross-session checkout receipt",
            )
        folded = tier.fold(normed)
        if any(pat.fullmatch(folded) for pat in _MIGRATION_PATTERNS):
            raise CheckoutVerificationError(
                "WALL_PATH_FORBIDDEN",
                f"migration path {normed!r} requires manual cross-session checkout receipt",
            )


def verify_checkout(
    repo,
    main_sha,
    main_checks_conclusion,
    pr_merge_sha,
    checks_tested_sha,
    road_status,
    changed_paths,
    pr_head=None,
    has_conflict=False,
    path_map=None,
):
    """Verify single-PR non-wall integration and status invariants; return receipt dict."""
    if has_conflict:
        raise CheckoutVerificationError("MERGE_CONFLICT", "merge conflict indicator present")
    if not isinstance(changed_paths, (list, tuple)):
        raise CheckoutVerificationError("INVALID_METADATA", "changed_paths must be a list of path strings")

    main_sha = _require_sha40("main_sha", main_sha)
    pr_head = _require_sha40("pr_head", pr_head)
    pr_merge_sha = _require_sha40("pr_merge_sha", pr_merge_sha)
    checks_tested_sha = _require_sha40("checks_tested_sha", checks_tested_sha)

    if checks_tested_sha != pr_merge_sha:
        raise CheckoutVerificationError(
            "SHA_MISMATCH",
            f"checks_tested_sha {checks_tested_sha} != pr_merge_sha {pr_merge_sha}",
        )

    for label, sha in (("checks_tested_sha", checks_tested_sha), ("main_sha", main_sha), ("pr_head", pr_head)):
        kind = _git(repo, "cat-file", "-t", sha)
        if kind.returncode != 0 or kind.stdout.strip() != "commit":
            raise CheckoutVerificationError(
                "MISSING_OR_INVALID_COMMIT",
                f"{label} {sha} is not a commit object in {repo}",
            )

    parent1 = _git(repo, "rev-parse", "--verify", "--quiet", f"{checks_tested_sha}^1")
    if parent1.returncode != 0 or not _SHA40_RE.fullmatch(parent1.stdout.strip()):
        raise CheckoutVerificationError("STALE_PARENT1", f"{checks_tested_sha}^1 could not be resolved")
    parent1_sha = parent1.stdout.strip()
    if parent1_sha != main_sha:
        raise CheckoutVerificationError(
            "STALE_PARENT1",
            f"checks_tested_sha^1 {parent1_sha} != current main_sha {main_sha}",
        )

    parent2 = _git(repo, "rev-parse", "--verify", "--quiet", f"{checks_tested_sha}^2")
    if parent2.returncode != 0 or not _SHA40_RE.fullmatch(parent2.stdout.strip()):
        raise CheckoutVerificationError(
            "STALE_PARENT2",
            f"checks_tested_sha {checks_tested_sha} is not a 2-parent merge commit (missing ^2)",
        )
    parent2_sha = parent2.stdout.strip()
    if parent2_sha != pr_head:
        raise CheckoutVerificationError(
            "STALE_PARENT2",
            f"checks_tested_sha^2 {parent2_sha} != pr_head {pr_head}",
        )
    parent3 = _git(repo, "rev-parse", "--verify", "--quiet", f"{checks_tested_sha}^3")
    if parent3.returncode == 0:
        raise CheckoutVerificationError("STALE_PARENT2", f"checks_tested_sha {checks_tested_sha} has more than 2 parents")

    checks_tree = _git(repo, "rev-parse", "--verify", "--quiet", f"{checks_tested_sha}^{{tree}}")
    if checks_tree.returncode != 0 or not _SHA40_RE.fullmatch(checks_tree.stdout.strip()):
        raise CheckoutVerificationError("TREE_MISMATCH", f"could not resolve tree of {checks_tested_sha}")
    checks_tree_sha = checks_tree.stdout.strip()

    merged = _git(
        repo,
        "-c", "merge.renames=true",
        "-c", "merge.directoryRenames=conflict",
        "merge-tree", "--write-tree", "--no-messages", main_sha, pr_head,
        env=_merge_tree_env(),
    )
    if merged.returncode == 1:
        raise CheckoutVerificationError("MERGE_CONFLICT", "git merge-tree reported a conflict between main_sha and pr_head")
    if merged.returncode != 0:
        raise CheckoutVerificationError("GIT_MERGE_TREE_ERROR", "git merge-tree --write-tree failed")
    merge_tree_sha = (merged.stdout.splitlines()[0] if merged.stdout else "").strip()
    if not _SHA40_RE.fullmatch(merge_tree_sha) or merge_tree_sha != checks_tree_sha:
        raise CheckoutVerificationError(
            "TREE_MISMATCH",
            f"checks_tested_sha tree {checks_tree_sha} != merge-tree(main_sha, pr_head) {merge_tree_sha}",
        )

    if main_checks_conclusion != "success":
        raise CheckoutVerificationError(
            "MAIN_CHECKS_NOT_SUCCESS",
            f"main_checks_conclusion is {main_checks_conclusion!r}, expected 'success'",
        )
    if road_status != "success":
        raise CheckoutVerificationError(
            "ROAD_NOT_SUCCESS",
            f"road_status is {road_status!r}, expected 'success'",
        )

    if not changed_paths:
        raise CheckoutVerificationError("NO_CHANGED_PATHS", "changed_paths must be non-empty")

    git_diff = subprocess.run(
        ["git", "-C", repo, "diff", "--name-only", "--no-renames", "-z", main_sha, checks_tested_sha],
        capture_output=True,
    )
    if git_diff.returncode != 0:
        raise CheckoutVerificationError("GIT_DIFF_ERROR", "could not diff main_sha..checks_tested_sha")
    git_paths = [os.fsdecode(p) for p in git_diff.stdout.split(b"\0") if p]
    if not git_paths:
        raise CheckoutVerificationError("EMPTY_DIFF", "git diff main_sha..checks_tested_sha produced zero changed paths")

    m = path_map or tier.load_map()
    combined = list(dict.fromkeys([*changed_paths, *git_paths]))
    _check_paths(combined, m)

    return {
        "changed_paths_count": len(combined),
        "checks_tested_sha": checks_tested_sha,
        "main_checks_conclusion": main_checks_conclusion,
        "main_sha": main_sha,
        "parent1": parent1_sha,
        "parent2": parent2_sha,
        "pr_head": pr_head,
        "pr_merge_sha": pr_merge_sha,
        "road_status": road_status,
        "tree_sha": checks_tree_sha,
        "verdict": "VERIFIED",
    }


def _load_inputs(args):
    meta = {}
    if args.metadata:
        try:
            with open(args.metadata, encoding="utf-8") as fh:
                meta = json.load(fh)
        except (OSError, json.JSONDecodeError) as exc:
            raise CheckoutVerificationError("INVALID_METADATA", f"cannot read --metadata JSON: {exc}") from None
        if not isinstance(meta, dict):
            raise CheckoutVerificationError("INVALID_METADATA", "--metadata must hold a JSON object")

    def pick(flag_val, key, default=""):
        return flag_val if flag_val is not None else meta.get(key, default)

    changed = args.changed_paths
    if changed is None and args.changed_paths_file:
        try:
            with open(args.changed_paths_file, encoding="utf-8") as fh:
                changed = [line.strip() for line in fh.read().splitlines() if line.strip()]
        except OSError as exc:
            raise CheckoutVerificationError("INVALID_METADATA", f"cannot read --changed-paths-file: {exc}") from None
    if changed is None:
        if "changed_paths" not in meta:
            changed = []
        else:
            changed = meta["changed_paths"]
            if not isinstance(changed, list):
                raise CheckoutVerificationError("INVALID_METADATA", "changed_paths in metadata must be a JSON array")

    has_conflict = bool(
        args.conflict_indicator
        or meta.get("has_conflicts")
        or meta.get("has_conflict")
        or meta.get("merge_conflict")
        or meta.get("conflicts")
        or meta.get("mergeable") is False
        or str(meta.get("mergeable_state", "")).casefold() in ("dirty", "conflicting")
    )

    return {
        "repo": args.repo,
        "main_sha": pick(args.main_sha, "main_sha"),
        "main_checks_conclusion": pick(args.main_checks_conclusion, "main_checks_conclusion"),
        "pr_head": pick(args.pr_head, "pr_head"),
        "pr_merge_sha": pick(args.pr_merge_sha, "pr_merge_sha"),
        "checks_tested_sha": pick(args.checks_tested_sha, "checks_tested_sha"),
        "road_status": pick(args.road_status, "road_status"),
        "changed_paths": changed,
        "has_conflict": has_conflict,
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--repo", default=".")
    ap.add_argument("--metadata")
    ap.add_argument("--main-sha")
    ap.add_argument("--main-checks-conclusion")
    ap.add_argument("--pr-head")
    ap.add_argument("--pr-merge-sha")
    ap.add_argument("--checks-tested-sha")
    ap.add_argument("--road-status")
    ap.add_argument("--changed-paths", nargs="+")
    ap.add_argument("--changed-paths-file")
    ap.add_argument("--conflict-indicator", action="store_true")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)

    try:
        params = _load_inputs(args)
        receipt = verify_checkout(**params)
    except CheckoutVerificationError as exc:
        if args.json:
            print(json.dumps({"verdict": "REJECTED", "reason_code": exc.code, "reason": exc.message}, sort_keys=True, indent=2))
        print(f"REJECTED: {exc}", file=sys.stderr)
        return 1

    if args.json:
        print(json.dumps(receipt, sort_keys=True, indent=2))
    else:
        for key in ("verdict", "main_sha", "pr_head", "checks_tested_sha", "parent1", "parent2", "tree_sha",
                    "road_status", "main_checks_conclusion"):
            print(f"{key}: {receipt[key]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
