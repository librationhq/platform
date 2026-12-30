"""An injected beat time must identify the same email release in every timezone."""
from datetime import datetime, timedelta, timezone
import unittest
from unittest.mock import DEFAULT, MagicMock, patch
from zoneinfo import ZoneInfo

from packages.spine import worker
from packages.spine.notify import send
from packages.spine.notify.locking import LockedNotice
from packages.spine.tests import test_worker_send_clock as fixture
from packages.spine.tests.mint_statement import minted_rows
from packages.spine.tests.test_worker_send_clock import TENANT


class CascadeElapsed(unittest.TestCase):
    setUp = fixture.WorkerNoticeClock.setUp

    def email_due(self, instant):
        # Use the existing in-memory worker boundaries. Keep the normal
        # dispatch, send, planner and the delivery insert in the call path.
        self.organs["run_send"].side_effect = send.run_send
        self.cur.execute.reset_mock()
        self.cur.fetchone.side_effect = [
            (TENANT,), (TENANT,), ({"notice_id": fixture.NOTICE},),
            (fixture.NOTICE, ["fictional trace"], "elevated", False, False),
            ("America/Los_Angeles",), (TENANT,), None, (0,), (1,),
        ]
        self.cur.fetchall.side_effect = [
            [("quiet_hours", {"start": "21:00", "end": "08:00"}),
             ("fallback_cascade_window", {"minutes": 15})],
            [(instant + timedelta(days=7),)],
        ]
        person = "fictional member"
        contact = {(person, "sms"): ("+12015550101", None),
                   (person, "email"): ("member@example.edu", None)}
        with patch.object(worker, "_resume_stranded", return_value={}), patch.multiple(
                send, claim_for_send=DEFAULT, prepare_proceed_to_wire=DEFAULT,
                lock_notice_parent=DEFAULT, proceed_to_wire_in_tx=DEFAULT,
                _activate=DEFAULT, _signed_audience=DEFAULT, _consent_why=DEFAULT,
                _drive_queued=DEFAULT, _seal=DEFAULT) as ports:
            ports["prepare_proceed_to_wire"].return_value = (fixture.NOTICE, {})
            ports["lock_notice_parent"].return_value = LockedNotice(
                card_id=fixture.NOTICE, audience_idx=0, harm_correction=False,
                state="approved", approval_id=None, base="triaged",
                protect="protect_none")
            ports["proceed_to_wire_in_tx"].return_value = None
            ports["_signed_audience"].return_value = ([person], [person], [])
            ports["_consent_why"].return_value = contact
            ports["_drive_queued"].return_value = {}
            wire = MagicMock(wire="fake")
            report = worker.beat(self.conn, tenant_id=TENANT, adapter=wire,
                                 email_adapter=wire, send_clock=instant)
        self.assertEqual(report["errors"], {})
        rows = [row for call in self.cur.execute.call_args_list
                if call.args[0].startswith("INSERT INTO spine.delivery_projections")
                for row in minted_rows(*call.args)]
        self.assertEqual([(row["channel"], row["state"]) for row in rows],
                         [("sms", "queued"), ("email", "queued")])
        self.assertIsNone(rows[0]["deferred_until"])
        return rows[1]["deferred_until"].astimezone(timezone.utc)

    def test_fifteen_minutes_elapsed_from_both_sides_of_the_repeated_hour(self):
        campus = ZoneInfo("America/Los_Angeles")
        for minute, fold in ((55, 0), (10, 1)):
            local = datetime(2026, 11, 1, 1, minute, tzinfo=campus, fold=fold)
            utc = local.astimezone(timezone.utc)
            expected = utc + timedelta(minutes=15)
            with self.subTest(local=local.isoformat()):
                self.assertEqual(self.email_due(utc), expected)
                self.assertEqual(self.email_due(local), expected)
