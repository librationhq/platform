import os
import sys
import unittest


ATTEMPTED = "FICTIONAL_832_HANDLED_IMPORT_ATTEMPTED"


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
        and ATTEMPTED not in os.environ
    )


if _selected():
    # Later suite-integrity inventory reads still see the dormant TestCase.
    os.environ[ATTEMPTED] = "yes"
    raise ImportError("FICTIONAL_832_HANDLED_IMPORT_PROSE")


class HostedHandledImportDormant(unittest.TestCase):
    def test_passive_outside_the_disposable_pr(self):
        self.assertFalse(_selected())
