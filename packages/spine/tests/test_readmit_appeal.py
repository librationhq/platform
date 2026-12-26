"""Re-admitting a dead-lettered appeal, without a database.

Three choices `damper.readmit_quarantined` makes: the appeal organ and never
`submit_report`; a payload that is no appeal is refused; and so is one that
would fold into an open appeal without its words. The connection is a
stand-in, so what is written is `test_readmit_appeal_pg`'s to prove.
"""
import contextlib
import json
import pathlib
import sys
import unittest
import uuid
from datetime import datetime, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine import appeal  # noqa: E402
from packages.spine.intake import damper  # noqa: E402

TENANT = "00000000-0000-4000-8000-000000000001"
QID = "00000000-0000-4000-8000-0000000000a1"
APPEAL, CARD, REPORT = (str(uuid.UUID(int=n)) for n in (1, 2, 3))
WHEN = datetime(2026, 12, 1, tzinfo=timezone.utc)
PROVENANCE = {"source": "member_web", "chain": "direct",
              "time": "2026-12-01T00:00:00+00:00"}


class _Row:
    """A connection that hands back one open quarantine row, and the words of
    her open appeal, and records what is written."""
    autocommit = True

    def __init__(self, payload, open_appeal):
        self.open_appeal = open_appeal
        self.row = ({"source": damper.INTAKE_SOURCE, "overflow_id": QID,
                     "payload": payload}, WHEN, WHEN, "the machine's reason")
        self.sql, self.answer = [], None

    @contextlib.contextmanager
    def transaction(self):
        yield self

    @contextlib.contextmanager
    def cursor(self):
        yield self

    def execute(self, sql, params=()):
        self.sql.append((sql, params))
        self.answer = ((uuid.UUID(TENANT),) if "current_tenant" in sql
                       else self.open_appeal if "spine.appeals" in sql
                       else self.row)

    def fetchone(self):
        return self.answer


def _payload(**extra):
    return {"source_channel": "member_web",
            "reporter_ref": "member@example.edu",
            "verification_tier": "unverified",
            "content_text": "Nobody told me the fictional annex was shut.",
            "provenance": PROVENANCE, "occurred_at": None, **extra}


class ReadmittedWithoutADatabase(unittest.TestCase):

    def _readmit(self, said, opened, open_appeal=None):
        """(the answer or its refusal, the seal, was the copy cut)"""
        conn = _Row(_payload(appeal=said), open_appeal)
        with mock.patch.object(damper, "submit_report", return_value={
                "disposition": "admitted", "card_id": CARD,
                "report_id": REPORT}) as filed, \
                mock.patch.object(appeal, "_open_or_queue", create=True,
                                  **opened):
            try:
                out = damper.readmit_quarantined(
                    conn, tenant_id=TENANT, quarantine_id=QID,
                    operator_ref="dean-rivera", reason="Fictional: cured.")
            except ValueError as exc:
                out = exc
        filed.assert_not_called()
        return (out,
                [json.loads(p[-1]) for s, p in conn.sql
                 if "INSERT INTO spine.event_staging" in s],
                any("jsonb_build_object" in s for s, _ in conn.sql))

    def _opened(self, **over):
        return {"return_value": {
            "disposition": "appealed", "appeal_id": APPEAL, "card_id": CARD,
            "report_id": REPORT, "held_by": "ops-lead", "collapsed": False,
            "emergency": None, **over}}

    def test_an_appeal_never_reaches_submit_report(self):
        out, [seal], cut = self._readmit(
            {"where": None, "when": None, "report_id": REPORT},
            self._opened())
        self.assertEqual(set(out), {"quarantine_id", "readmitted_by",
                                    "readmitted_at", "disposition"})
        self.assertEqual(seal["appeal_id"], APPEAL)
        self.assertNotIn("report_id", seal)
        self.assertTrue(cut)

    def test_a_malformed_or_unprovable_appeal_is_a_ValueError(self):
        """The route answers a `ValueError` 409; a `LookupError` would be its
        flat 404, which says there is no such row."""
        for said, opened in (
                (None, {}), ("words", {}), ({"report_id": 12345}, {}),
                ({"report_id": REPORT},
                 {"side_effect": appeal.NotYours("not hers")})):
            with self.subTest(said=said):
                out, seals, cut = self._readmit(said, opened)
                self.assertIsInstance(out, ValueError)
                self.assertEqual((seals, cut), ([], False))

    def test_a_fold_is_refused_unless_the_open_appeal_holds_the_words(self):
        said = {"where": "The annex", "when": "Monday", "report_id": None}
        queued = {"return_value": {"disposition": "queued",
                                   "overflow_id": QID}}
        for opened in (self._opened(collapsed=True), queued):
            for words, refused in (("Something else.", True),
                                   (_payload()["content_text"], False)):
                with self.subTest(opened=opened, refused=refused):
                    out, seals, _ = self._readmit(said, opened, (
                        {"uncovered_claim": {
                            "description": words, "where": "The annex",
                            "when": "Monday"}},))
                    if refused:
                        self.assertEqual(str(out), appeal.HAS_AN_OPEN_APPEAL)
                        self.assertEqual(seals, [])
                    else:
                        self.assertIsInstance(out, dict)


if __name__ == "__main__":
    unittest.main()
