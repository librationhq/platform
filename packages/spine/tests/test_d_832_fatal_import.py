import os
import sys
import unittest


def _selected():
    workflow = os.getenv("GITHUB_WORKFLOW")
    runner = {"checks": "GROUP", "ai-code-gates": "SPINE_SHARD_INDEX"}.get(workflow)
    return (
        os.getenv("GITHUB_ACTIONS") == "true"
        and os.getenv("GITHUB_REPOSITORY") == "librationhq/platform"
        and os.getenv("GITHUB_EVENT_NAME") == "pull_request"
        and os.getenv("GITHUB_HEAD_REF") == "codex/832-hosted-repair"
        and runner is not None
        and bool(os.getenv(runner))
        and bool(os.getenv("SPINE_TEST_WORKER"))
        and __name__ in sys.argv[1:]
    )


if _selected():
    raise AttributeError("FICTIONAL_832_FATAL_IMPORT_PROSE")


class HostedFatalImportDormant(unittest.TestCase):
    def test_passive_outside_the_disposable_pr(self):
        self.assertFalse(_selected())
