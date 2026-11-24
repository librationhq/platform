import json
import unittest


class RunnerAcceptanceFixtureTests(unittest.TestCase):
    def test_fictional_receipt_records_completion(self):
        receipt = json.loads('{"scenario": "fictional campus walkthrough", "status": "queued"}')

        self.assertEqual(receipt["status"], "completed", "The fictional run receipt must record completion.")
