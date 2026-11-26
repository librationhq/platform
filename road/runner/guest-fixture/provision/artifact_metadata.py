"""Recover the inner bundle SHA-256 from an exact completed provisioning run."""

import argparse
import json
from pathlib import Path
import re


REPOSITORY = "librationhq/platform"
WORKFLOW = ".github/workflows/runner-fixture-provision.yml"


def positive_id(value):
    return type(value) is int and value > 0


def receipt(run_id, squash, run, listing):
    if not positive_id(run_id) or not re.fullmatch(r"[0-9a-f]{40}", squash):
        raise ValueError("expected the run ID and protected squash SHA")
    repo = run["repository"]
    head_repo = run["head_repository"]
    repo_id = repo["id"]
    attempt = run["run_attempt"]
    if (run["id"] != run_id or not positive_id(attempt) or not positive_id(repo_id) or
            run["event"] != "push" or run["path"] != WORKFLOW or run["head_branch"] != "main" or
            run["head_sha"] != squash or run["status"] != "completed" or run["conclusion"] != "success" or
            repo["full_name"] != REPOSITORY or repo["private"] is not True or
            head_repo["id"] != repo_id or head_repo["full_name"] != REPOSITORY or
            head_repo["private"] is not True):
        raise ValueError("run does not identify the completed protected provisioning push")

    artifacts = listing["artifacts"]
    count = listing["total_count"]
    if not isinstance(artifacts, list) or type(count) is not int or count != len(artifacts):
        raise ValueError("incomplete artifact listing")
    prefix = f"guest-fixture-arm64-{squash}-{attempt}-"
    matches = [item for item in artifacts if item["name"].startswith(prefix)]
    if len(matches) != 1:
        raise ValueError("expected exactly one artifact for this squash and run attempt")
    artifact = matches[0]
    digest = artifact["name"].removeprefix(prefix)
    linked = artifact["workflow_run"]
    if (not re.fullmatch(r"[0-9a-f]{64}", digest) or not positive_id(artifact["id"]) or
            artifact["expired"] is not False or linked["id"] != run_id or
            linked["repository_id"] != repo_id or linked["head_repository_id"] != repo_id or
            linked["head_branch"] != "main" or linked["head_sha"] != squash):
        raise ValueError("artifact does not match the run or name a valid inner SHA-256")
    return {
        "artifact_id": artifact["id"], "artifact_name": artifact["name"],
        "head_sha": squash, "run_id": run_id, "run_attempt": attempt, "inner_sha256": digest,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run_id", type=int)
    parser.add_argument("squash")
    parser.add_argument("run_metadata", type=Path)
    parser.add_argument("artifact_listing", type=Path)
    args = parser.parse_args()
    try:
        result = receipt(args.run_id, args.squash, json.loads(args.run_metadata.read_bytes()),
                         json.loads(args.artifact_listing.read_bytes()))
    except (OSError, ValueError, TypeError, AttributeError, KeyError) as error:
        parser.exit(1, f"guest-provision metadata: {error}\n")
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
