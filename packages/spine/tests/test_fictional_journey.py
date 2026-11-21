"""One report through the fictional campus served by the development harness."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from urllib.parse import urlsplit

from fastapi.testclient import TestClient

from packages.spine.tests import db_util


class FictionalJourney(unittest.TestCase):
    def read(self, response):
        self.assertEqual(response.status_code, 200, response.text)
        return response.json()

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)

    def test_member_reports_the_desk_gets_it_a_recipient_gets_guidance_and_proof_verifies(self):
        from tools.fictional_journey import FictionalCampus

        with tempfile.TemporaryDirectory() as directory:
            workdir = Path(directory)
            campus = FictionalCampus(db_util.DSN, workdir)
            environment = {"PATH": os.environ["PATH"], "HOME": directory, **campus.api_environment}
            with patch.dict(os.environ, environment, clear=True):
                from packages.spine.api.app import app

                with TestClient(app) as member, TestClient(app) as operator:
                    self.walk(campus, workdir, member, operator)

    def walk(self, campus, workdir, member, operator):
        # The member keeps the receipt returned by the same endpoint the form uses.
        report = self.read(member.post("/api/reports", json={
            "reporter_ref": "member-demo@example.edu",
            "content_text": "Aspen elevator 3 is out of service. The doors stay closed.",
        }))
        self.assertEqual(report["disposition"], "admitted")
        self.assertIsNotNone(report["receipt"])
        receipt = f"/r/{report['receipt']}"
        pending = member.get(receipt)
        self.assertEqual(pending.status_code, 200, pending.text)
        self.assertIn("We have your report.", pending.text)

        self.read(operator.post("/api/console/session/login", json={
            "handle": "dean-rivera", "password": "meridian-sandbox",
        }))
        card_id = report["card_id"]
        card = f"/api/console/cards/{card_id}"
        queue = self.read(operator.get("/api/console/queue"))["rows"]
        [row] = [r for r in queue if r["report_id"] == report["report_id"]]
        self.assertEqual((row["card_id"], row["base"]), (card_id, "received"))

        # Run the same beat used by the launcher, then observe its work from both doors.
        campus.beat()
        routed = member.get(receipt)
        self.assertEqual(routed.status_code, 200, routed.text)
        self.assertIn("Aspen elevator 3", routed.text)
        self.assertIn("Vertical transport duty desk", routed.text)
        [draft] = self.read(operator.get(f"{card}/notices"))["notices"]
        self.assertEqual(draft["owner_ref"], "seat-vertical-transport")
        self.assertEqual(draft["state"], "draft")
        self.assertEqual(draft["recipient_count"], 1)
        self.assertEqual(campus.sms.messages, [])

        notice = f"/api/console/notices/{draft['notice_id']}"
        approval = self.read(operator.post(f"{notice}/approve", json={
            "reason": "The elevator is out of service for the affected resident.",
        }))
        self.assertEqual(approval["approved_by"], "dean-rivera")
        campus.beat()

        [sent] = self.read(operator.get(f"{card}/notices"))["notices"]
        self.assertEqual(sent["notice_id"], draft["notice_id"])
        self.assertEqual(sent["state"], "notice_active")
        self.assertEqual(sent["approval"]["approver_ref"], "dean-rivera")
        [delivery] = [r for r in sent["deliveries"] if r["channel"] == "sms"]
        self.assertEqual((delivery["state"], delivery["count"], delivery["claims_read"]),
                         ("gateway_accepted", 1, False))
        [(recipient, body)] = campus.sms.messages
        self.assertEqual(recipient, "+15550152")
        signed_words, link = body.rsplit("\n", 1)
        self.assertEqual(signed_words, sent["words"]["body"])
        self.assertIn("Aspen elevator 3", signed_words)
        path = urlsplit(link).path
        self.assertTrue(path.startswith("/n/"), path)
        guidance = member.get(path)
        self.assertEqual(guidance.status_code, 200, guidance.text)
        self.assertIn("Owner: seat-vertical-transport.", guidance.text)
        self.assertIn("Approved by dean-rivera", guidance.text)

        # The stranger pins the test CA and the store's head independently of the export.
        proof = operator.get(f"{card}/export")
        bundle = self.read(proof)
        self.assertEqual({event["tenant_id"] for event in bundle["events"]},
                         {db_util.TENANT})
        artifact = workdir / "proof.json"
        artifact.write_bytes(proof.content)
        verdict = subprocess.run(
            [sys.executable, "verifier/verify_libration_export.py", str(artifact),
             "--ca", str(campus.ca_path), "--head", campus.proof_head()],
            capture_output=True, text=True, timeout=60,
        )
        self.assertEqual(verdict.returncode, 0, verdict.stdout + verdict.stderr)
        self.assertIn("head pinned and reached", verdict.stdout)

        events = [event for event in bundle["events"] if event["card_id"] == card_id]
        milestones = ("report.received", "route.resolved", "notice.approved",
                      "notice.dispatched")
        self.assertEqual([event["literal"] for event in events
                          if event["literal"] in milestones], list(milestones))
        [dispatched] = [event for event in events if event["literal"] == "notice.dispatched"]
        self.assertEqual(dispatched["payload"]["notice_id"], draft["notice_id"])
        self.assertEqual(dispatched["payload"]["recipient_count"], 1)
        [accepted] = [
            event for event in events
            if event["literal"] == "delivery.state_changed"
            and event["payload"].get("to") == "gateway_accepted"
        ]
        self.assertGreater(accepted["seq"], dispatched["seq"])
