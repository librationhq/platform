"""Which door a re-admitted dead letter is handed to, without a database.

`damper.readmit_quarantined` must hand a payload that carries `appeal` to the
appeal organ and never to `submit_report`, which would file a member's appeal
as a new report. Only that choice, and what the seat is answered, is claimed
here: what each door writes, and that it lands with the row's mark, is
`test_readmit_appeal_pg`'s, on a real database.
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
    """A connection that hands back one open quarantine row and records what
    is written after it."""
    autocommit = True

    def __init__(self, payload):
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
                       else self.row)

    def fetchone(self):
        return self.answer


def _payload(**extra):
    return {"source_channel": "member_web",
            "reporter_ref": "member@example.edu",
            "verification_tier": "unverified",
            "content_text": "Nobody told me the fictional annex was shut.",
            "provenance": PROVENANCE, "occurred_at": None, **extra}


class TheDoorARowIsHandedTo(unittest.TestCase):

    def _readmit(self, payload, opened):
        conn = _Row(payload)
        report = {"disposition": "admitted", "card_id": CARD,
                  "report_id": REPORT}
        with mock.patch.object(damper, "submit_report",
                               return_value=report) as filed, \
                mock.patch.object(appeal, "_open_or_queue", create=True,
                                  **opened) as entered:
            try:
                out = damper.readmit_quarantined(
                    conn, tenant_id=TENANT, quarantine_id=QID,
                    operator_ref="dean-rivera", reason="Fictional: cured.")
            except ValueError as exc:
                out = exc
        seals = [json.loads(p[-1]) for s, p in conn.sql
                 if "quarantine.readmitted" in s]
        cut = any("jsonb_build_object" in s for s, _ in conn.sql)
        return out, filed, entered, seals, cut

    def test_an_appeal_never_reaches_submit_report(self):
        out, filed, entered, [seal], cut = self._readmit(
            _payload(reporter_ref=None, appeal={
                "where": None, "when": None, "report_id": REPORT}),
            {"return_value": {
                "disposition": "appealed", "appeal_id": APPEAL,
                "card_id": CARD, "report_id": REPORT, "held_by": "ops-lead",
                "collapsed": False, "emergency": None}})
        filed.assert_not_called()
        said = entered.call_args.kwargs
        self.assertEqual(
            (said["by"], said["words"], said["report_id"],
             said["provenance"]),
            (None, _payload()["content_text"], REPORT, PROVENANCE))
        self.assertEqual({k for k in out},
                         {"quarantine_id", "readmitted_by", "readmitted_at",
                          "disposition", "appeal_id"})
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
                out, filed, _, seals, cut = self._readmit(
                    _payload(appeal=said), opened)
                self.assertIsInstance(out, ValueError)
                filed.assert_not_called()
                self.assertEqual((seals, cut), ([], False))

    def test_CONTROL_a_report_still_goes_to_submit_report(self):
        out, filed, entered, [seal], cut = self._readmit(_payload(), {})
        filed.assert_called_once()
        entered.assert_not_called()
        self.assertEqual((out["disposition"], seal["report_id"], cut),
                         ("admitted", REPORT, True))
        self.assertNotIn("appeal_id", seal)


if __name__ == "__main__":
    unittest.main()
