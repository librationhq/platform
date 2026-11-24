import os
import time
import unittest


def setUpModule():
    runner = (
        (os.getenv("GITHUB_WORKFLOW") == "checks" and bool(os.getenv("GROUP")))
        or (os.getenv("GITHUB_WORKFLOW") == "ai-code-gates" and bool(os.getenv("SPINE_SHARD_INDEX")))
    )
    if (
        os.getenv("GITHUB_ACTIONS") != "true"
        or os.getenv("GITHUB_REPOSITORY") != "librationhq/platform"
        or os.getenv("GITHUB_EVENT_NAME") != "pull_request"
        or os.getenv("GITHUB_HEAD_REF") != "diagnostic/832-hosted-cancel"
        or not runner
    ):
        raise unittest.SkipTest("disposable #832 cancellation probe")
    time.sleep(35 * 60)


class HostedReceiptProbe(unittest.TestCase):
    def test_waited_for_probe(self):
        pass
