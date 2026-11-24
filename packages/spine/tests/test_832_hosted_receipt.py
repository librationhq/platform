import os
import sys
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
        or os.getenv("GITHUB_HEAD_REF") != "codex/832-hosted-repair"
        or not (runner and os.getenv("SPINE_TEST_WORKER") and __name__ in sys.argv[1:])
    ):
        raise unittest.SkipTest("disposable #832 red probe")


class HostedReceiptProbe(unittest.TestCase):
    def test_fictional_outer_failure(self):
        self.assertEqual("fictional observed", "fictional expected")


class HostedClassSetupProbe(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        raise RuntimeError("FICTIONAL_832_CLASS_SETUP_PROSE")

    def test_setup_should_stop_before_this(self):
        self.fail("FICTIONAL_832_SETUP_DID_NOT_FAIL")
