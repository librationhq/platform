"""Founder-authorized metadata-only rewrite of three unpublished commits.

No checkout, staging, rebase, push, hook execution or product-tree change.
The compare-and-swap ref update refuses an unexpectedly moved branch.
"""
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[2]
PACKET = Path(__file__).resolve().parent


def git(*args, env=None, data=None):
    return subprocess.check_output(
        ["git", *args], cwd=ROOT, env=env, input=data)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def identity(line):
    match = re.fullmatch(r"(.*) <([^>]*)> (\d+ [+-]\d{4})", line)
    assert match, "Unexpected commit identity shape"
    return match.groups()


before = json.loads((PACKET / "before.json").read_text())
plan = json.loads((PACKET / "commit-plan.json").read_text())
assert git("symbolic-ref", "HEAD").decode().strip() == before["branch"]
assert git("rev-parse", "HEAD").decode().strip() == before["head"]
assert digest(git("ls-files", "--stage", "-z")) == before["index_entries_sha256"]
assert not git("diff", "--cached", "--name-only")
backup = "refs/codex/backups/approval-review-regression-pre-trailers-20260915"
existing = subprocess.run(
    ["git", "rev-parse", "--verify", "--quiet", backup], cwd=ROOT,
    stdout=subprocess.PIPE, check=False)
if existing.returncode == 0:
    assert existing.stdout.decode().strip() == before["head"]
else:
    assert existing.returncode == 1
    git("update-ref", backup, before["head"], "0" * 40)

parent = before["base"]
old_parent = parent
results = []
for item in plan:
    raw = git("cat-file", "commit", item["old"]).decode()
    header, original_message = raw.split("\n\n", 1)
    headers = {}
    for line in header.splitlines():
        key, value = line.split(" ", 1)
        assert key not in headers, "Unexpected duplicate or merge header"
        headers[key] = value
    assert set(headers) == {"tree", "parent", "author", "committer"}
    assert headers["tree"] == item["tree"]
    assert headers["parent"] == old_parent
    message = (ROOT / item["message"]).read_bytes()
    assert message.decode().startswith(original_message.rstrip() + "\n\n")
    parsed = git("interpret-trailers", "--parse", data=message).decode()
    assert parsed == message.decode().rsplit("\n\n", 1)[-1]
    assert [line.split(":", 1)[0] for line in parsed.splitlines()] == [
        "Landing-Basis", "Co-Authored-By", "Codex-Session"]
    author_name, author_email, author_date = identity(headers["author"])
    committer_name, committer_email, _ = identity(headers["committer"])
    commit_env = os.environ.copy()
    commit_env.update({
        "GIT_AUTHOR_NAME": author_name,
        "GIT_AUTHOR_EMAIL": author_email,
        "GIT_AUTHOR_DATE": author_date,
        "GIT_COMMITTER_NAME": committer_name,
        "GIT_COMMITTER_EMAIL": committer_email,
        "GIT_COMMITTER_DATE": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    })
    replacement = git("commit-tree", item["tree"], "-p", parent,
                      "-F", str(ROOT / item["message"]), env=commit_env).decode().strip()
    replacement_raw = git("cat-file", "commit", replacement).decode()
    assert "\nauthor " + headers["author"] + "\n" in replacement_raw
    assert git("rev-parse", replacement + "^{tree}").decode().strip() == item["tree"]
    assert git("show", "-s", "--format=%B", replacement).rstrip() == message.rstrip()
    results.append({"old": item["old"], "new": replacement,
                    "tree": item["tree"], "trailers": parsed})
    parent, old_parent = replacement, item["old"]

# Save recovery information before moving the one branch ref.
(PACKET / "replacement-commits.json").write_text(
    json.dumps({"backup_ref": backup, "commits": results}, indent=2) + "\n")
git("update-ref", "-m", "founder 2026-09-15: add attribution trailers only",
    before["branch"], parent, before["head"])
assert git("rev-parse", "HEAD").decode().strip() == parent
assert digest(git("ls-files", "--stage", "-z")) == before["index_entries_sha256"]
assert not git("diff", before["head"], parent, "--stat")
assert not git("diff", "--cached", "--name-only")
print(json.dumps({"head": parent, "backup_ref": backup,
                  "trees_unchanged": True, "index_unchanged": True,
                  "commits": [{"old": r["old"], "new": r["new"]} for r in results]}, indent=2))
