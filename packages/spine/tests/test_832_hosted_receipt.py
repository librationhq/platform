"""A disposable timeout witness for issue #832."""
import os
import time
import unittest


def _hosted_timeout_probe():
    if (
        os.getenv("GITHUB_ACTIONS") != "true"
        or os.getenv("GITHUB_REPOSITORY") != "librationhq/platform"
        or os.getenv("GITHUB_EVENT_NAME") != "pull_request"
        or os.getenv("GITHUB_BASE_REF") != "main"
        or os.getenv("GITHUB_HEAD_REF") != "consolidation-832-final-interruption-20261125"
    ):
        return False

    workflow = os.getenv("GITHUB_WORKFLOW")
    worker = os.getenv("SPINE_TEST_WORKER")
    if workflow == "checks":
        return (
            os.getenv("GROUP") in {f"{group}/8" for group in range(1, 9)}
            and os.getenv("ROAD_JOB_CHECKPOINT", "").isdigit()
            and worker in {"1", "2"}
        )
    if workflow == "ai-code-gates":
        return (
            os.getenv("SPINE_SHARDS") == "6"
            and worker in {"1", "2", "3", "4", "5", "6"}
            and worker == os.getenv("SPINE_SHARD_INDEX")
        )
    return False


def setUpModule():
    if not _hosted_timeout_probe():
        raise unittest.SkipTest("disposable #832 cancellation probe")
    time.sleep(35 * 60)


class HostedReceiptProbe(unittest.TestCase):
    def test_waited_for_probe(self):
        pass
