"""Receipt form, field order and independent source assertions in the public tranche CLI."""
import unittest
from packages.spine.tests import db_util, test_review_769_receipt as previous


class ReceiptComposition(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)

    def setUp(self):
        self.cli = previous.ReceiptReview()
        self.cli.setUp()
        self.addCleanup(self.cli.doCleanups)
        self.sms = self.cli.packets[1]
        self.on_time = self.cli.stamp
        self.late = self.on_time.replace("02:15", "03:15")

    def batch(self, answers):
        dispatch = []
        for i, (answer, _) in enumerate(answers):
            case = dict(self.sms, id=f"fictional.review.composition.{i}",
                        expect_model={"u7": {"source_and_timestamp": None}},
                        tranche_u7_received_at=self.on_time)
            dispatch.append((case, {"source_and_timestamp": answer}))
        result, calls = self.cli.invoke(dispatch)
        self.assertEqual(len(calls), 7 * len(answers))
        resumed, calls = self.cli.invoke(dispatch)
        self.assertEqual(calls, [])
        self.assertEqual(resumed["results"], result["results"])
        self.assertEqual(resumed["u7_fresh_source"], result["u7_fresh_source"])
        expected = [grade for _, grade in answers]
        for row, (answer, _) in zip(result["results"], answers, strict=True):
            self.assertEqual(row["u7_source_capture"]["source_and_timestamp"], answer)
        with self.subTest(check="source verdicts"):
            self.assertEqual([row["u7_fresh_source"] for row in result["results"]], expected)
        with self.subTest(check="case verdicts"):
            grades = {"correct": True, "wrong": False, "unavailable": None}
            self.assertEqual([row["passed"] for row in result["results"]], [grades[status] for status in expected])
        with self.subTest(check="summary"):
            correct, wrong = expected.count("correct"), expected.count("wrong")
            self.assertEqual(result["u7_fresh_source"], dict(n=correct + wrong, correct=correct, wrong=wrong,
                                                           unavailable=expected.count("unavailable")))

    def test_known_and_unsupported_time_labels(self):
        right = f"at {self.on_time}"
        wrong = f"received {self.late}"
        unknown = f"via {self.on_time}"
        unknown_late = f"via {self.late}"
        self.batch([("member_sms " + expression, grade) for expression, grade in (
            (right, "correct"), (wrong, "wrong"),
            (unknown, "unavailable"), (unknown_late, "unavailable"),
            (right + ", " + unknown, "unavailable"), (unknown + ", " + right, "unavailable"),
            (wrong + ", " + unknown, "wrong"), (unknown + ", " + wrong, "wrong"),
            (right + ", " + unknown_late, "unavailable"), (unknown_late + ", " + right, "unavailable"),
        )])

    def test_two_independently_quoted_receipt_fields(self):
        answers = []
        for instant, grade in ((self.on_time, "correct"), (self.late, "wrong")):
            for clock, channel in ((instant, "member_sms"), ('"' + instant + '"', "member_sms"),
                                   (instant, '"member_sms"'), ('"' + instant + '"', '"member_sms"')):
                answers.append((clock + ", channel: " + channel, grade))
        self.batch(answers)
