"""Ruling 302 end-to-end witness: complete Phase 1 paging software loop.

Ruling 302 (2026-10-16, `PRODUCT_RULINGS.md`) directs that Phase 1 complete the
software alert loop — named primary and backup, honest delivery and
acknowledgement states, timeout escalation, crash/restart recovery, and
recorded manual fallback — proved with fictional drills, while excluding actual
carrier integration and physical reach verification as Phase 2 prerequisites
before real use.

Two test classes live in this module:

1. `Ruling302OfflineContract` (fast, zero-DB):
   Pins paging/delivery retry, lease, and body constants, fake-wire honesty,
   dialable fictional phone hygiene (`is_dialable_fictional_number`,
   `pii.non_fictional_pii`), roster and manual-fallback input models, named
   human refusal guards, pass merging, and per-round wire judgment.
2. `Ruling302PagingSoftwareLoopLivePgWitness` (live Docker PostgreSQL 18):
   Drives the unbroken Phase 1 paging software loop end to end through public
   routes, `worker.beat`, `page_delivery.beat`, and the standalone third-party
   CLI verifier (`verifier/verify_libration_export.py`):
     - roster configuration (`PUT /api/console/oncall/roster`) with distinct
       fictional primary and backup seats (`201-555-01xx`, E.164), endpoint
       masking;
     - after-hours report -> `worker.beat` -> page creation -> crashing wire
       leaving durable `submitting` intent -> lease expiry -> restart recovery
       sealing `try_no=1` `unknown` -> `try_no=2` retry carrying
       `client_ref == try_1_attempt_id` via `FakeWire` (`outcome='accepted'`,
       `wire='fake'`) while `acked_at` stays NULL (honesty ceiling);
     - primary `ack_deadline` timeout -> `page.stale_escalated` (`cascade='backup'`)
       and backup delivery (`slot='backup'`, `BACKUP_BODY`, `wire='fake'`);
     - backup `backup_deadline` timeout -> `GET /api/console/pages/manual-required`
       -> `POST /api/console/pages/{page_id}/manual-fallback` sealing
       `page.manual_fallback_recorded` (`actor_type='human'`) while `acked_at`
       stays NULL;
     - authorization refusal (`403`, zero writes) for a non-addressed seat
       followed by addressed backup acknowledgement (`200`, `acked_at` set);
     - non-fictional campus enclosure (`tenants.synthetic = false`) refusing
       roster writes (`409 ROSTER_FICTIONAL_ONLY`) and making zero wire calls;
     - external CLI proof verification (`verify_libration_export.py --ca --head`)
       returning `GREEN` with zero raw phone endpoints leaked anywhere in the
       exported JSON, plus tampered-outcome rejection returning `RED`.

Declared limits (Phase 1 software-loop witness only — NOT Phase 2
carrier/physical-reach closure):

1. Fictional campus (`synthetic=true`) and in-process fake wire (`wire='fake'`);
   actual carrier integration, credentials, and physical reach verification are
   Phase 2 prerequisites explicitly excluded by Ruling 302.
2. Lease expiry and primary/backup `ack_deadline` expiration are driven by
   owner-connection DB timestamp shifts (matching `test_page_delivery_journeys.py`),
   not wall-clock sleeps.
3. Uses scripted stub understanding and local test-TSA (no live LLM or external
   TSA).
"""
from __future__ import annotations

import copy
import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest
from datetime import timedelta
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from pydantic import ValidationError  # noqa: E402

from packages.spine import page_delivery, paging, pii, worker  # noqa: E402
from packages.spine.api import console_api, oncall_roster  # noqa: E402
from packages.spine.escalation import sweep_stale  # noqa: E402
from packages.spine.notify.provider import (  # noqa: E402
    SendAmbiguous, SendRefused)
from packages.spine.notify.twilio_shape import (  # noqa: E402
    DEADLINE_FLOOR, TwilioShapedSms, is_dialable_fictional_number)
from packages.spine.tests import db_util  # noqa: E402
# Module import (not class import) so unittest does not re-collect LivingLoop.
from packages.spine.tests import test_living_loop as loop  # noqa: E402
from packages.spine.understand.health_store import (  # noqa: E402
    DbProviderHealth)
from packages.spine.window import assemble_window  # noqa: E402

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
VERIFIER = REPO_ROOT / "verifier" / "verify_libration_export.py"

PRIMARY_SEAT = "r302-primary-seat"
BACKUP_SEAT = "r302-backup-seat"
PRIMARY_EP = "+12015550171"
BACKUP_EP = "+12015550172"
REACHED_SEAT = "desk-2026"
REAL_TENANT = "00000000-0000-4000-8000-000000000302"
REAL_SEAT = "r302-real-desk"
REAL_PRIMARY_SEAT = "r302-real-oncall"

NOTHING = {
    "sent": 0,
    "accepted": 0,
    "refused": 0,
    "unknown": 0,
    "escalated": 0,
    "manual": 0,
    "failed": {},
}
_ENV_KEYS = ("SPINE_DATABASE_URL", "SPINE_TENANT_ID", "SPINE_SESSION_SECRET")


class _Crash(BaseException):
    """Simulated process death after durable intent commit and wire write."""


class _FakeWire:
    """In-process fake SMS seam (`wire='fake'`), recording every wire call."""

    wire = "fake"

    def __init__(self, *, refuse=(), ambiguous=False, crash=False):
        self.refuse = set(refuse)
        self.ambiguous = ambiguous
        self.crash = crash
        self.sent: list[tuple[str, str, str]] = []

    def send(self, *, endpoint: str, body: str, client_ref: str) -> str:
        self.sent.append((endpoint, body, client_ref))
        if endpoint in self.refuse:
            raise SendRefused("fake wire refused this endpoint")
        if self.ambiguous:
            raise SendAmbiguous("fake wire transport lost after write")
        if self.crash:
            raise _Crash("simulated worker crash mid-send")
        return f"SM-{client_ref[:8]}"


def _endpoint_needles(*endpoints: str) -> set[str]:
    """Every raw or digit-only spelling of an endpoint that must never leak."""
    needles: set[str] = set()
    for endpoint in endpoints:
        digits = "".join(ch for ch in endpoint if ch.isdigit())
        for candidate in (endpoint, digits, digits[-7:]):
            if candidate:
                needles.add(candidate)
    return needles


def _page_events(events: list[dict], page_id: str) -> list[dict]:
    return [
        e for e in events
        if e["literal"].startswith("page.")
        and e["payload"].get("page_id") == page_id
    ]


class Ruling302OfflineContract(unittest.TestCase):
    """Zero-DB contract pins for Ruling 302 paging software invariants."""

    def test_delivery_retry_lease_and_body_constants_hold(self):
        self.assertEqual(page_delivery.LEASE, timedelta(seconds=60))
        self.assertGreater(page_delivery.LEASE, timedelta(0))
        self.assertEqual(page_delivery.TRIES, 2)
        self.assertEqual(page_delivery.BACKUP_ACK, "oncall_backup_ack")
        self.assertEqual(page_delivery.WIRE_BOUND, DEADLINE_FLOOR)
        self.assertEqual(DEADLINE_FLOOR, 0.25)

        sample_id = "00000000-0000-4000-8000-000000000302"
        primary_body = page_delivery.PAGE_BODY.format(page_id=sample_id)
        backup_body = page_delivery.BACKUP_BODY.format(page_id=sample_id)
        self.assertNotEqual(primary_body, backup_body)
        self.assertIn("named backup", backup_body.lower())
        for body in (primary_body, backup_body):
            self.assertIn(sample_id, body)
            self.assertIn("acknowledge", body.lower())
            self.assertIn("No details are sent by text.", body)
            self.assertNotIn("member_ref", body)
            self.assertEqual(pii.non_fictional_pii(body), [])

    def test_fake_wire_honesty_and_dialable_fictional_hygiene(self):
        # Honesty ceiling: repository SMS adapters declare themselves fake and
        # fictional-only; no live carrier name is claimed in Phase 1.
        self.assertEqual(TwilioShapedSms.wire, "fake")
        self.assertIs(TwilioShapedSms.fictional_only, True)
        self.assertEqual(_FakeWire.wire, "fake")

        for good in (PRIMARY_EP, BACKUP_EP):
            self.assertTrue(is_dialable_fictional_number(good), good)
            self.assertEqual(pii.non_fictional_pii(good), [], good)

        # Malformed / non-dialable / non-fictional numbers constructed at
        # runtime so the source tree holds no non-dialable phone literals.
        short_e164 = "+1" + "555" + "0171"
        local_dashed = "555" + "-0171"
        off_list_area = "+1" + "911" + "555" + "0171"
        non_fiction_e164 = "+1" + "201" + "555" + "0200"
        non_fiction_dashed = "+1-" + "201-" + "555-" + "0200"
        non_fiction_email = "ops" + "@" + "not-fictional" + ".org"
        fictional_email = "oncall@example.edu"

        for bad in (short_e164, local_dashed, off_list_area,
                    non_fiction_e164, fictional_email):
            self.assertFalse(is_dialable_fictional_number(bad), bad)

        self.assertEqual(pii.non_fictional_pii(fictional_email), [])
        self.assertEqual(pii.non_fictional_pii(non_fiction_dashed), ["phone"])
        self.assertEqual(pii.non_fictional_pii(non_fiction_email), ["email"])

    def test_roster_and_manual_fallback_request_models_enforce_boundaries(self):
        roster = oncall_roster.RosterIn(
            primary_ref=PRIMARY_SEAT,
            primary_endpoint=PRIMARY_EP,
            backup_ref=BACKUP_SEAT,
            backup_endpoint=BACKUP_EP,
        )
        self.assertEqual(roster.primary_ref, PRIMARY_SEAT)
        self.assertEqual(roster.backup_ref, BACKUP_SEAT)

        masked = oncall_roster._seat(PRIMARY_SEAT, PRIMARY_EP)
        self.assertEqual(
            masked, {"seat_ref": PRIMARY_SEAT, "endpoint_tail": "71"})
        self.assertNotIn("endpoint", masked)
        self.assertNotIn(PRIMARY_EP, json.dumps(masked))

        non_fiction_ep = "+1" + "201" + "555" + "0200"
        bad_rosters = [
            {
                "primary_ref": PRIMARY_SEAT,
                "primary_endpoint": PRIMARY_EP,
                "set_by": "forged-seat",
            },
            {
                "primary_ref": PRIMARY_SEAT,
                "primary_endpoint": PRIMARY_EP,
                "backup_ref": PRIMARY_SEAT,
                "backup_endpoint": BACKUP_EP,
            },
            {
                "primary_ref": PRIMARY_SEAT,
                "primary_endpoint": PRIMARY_EP,
                "backup_ref": BACKUP_SEAT,
            },
            {
                "primary_ref": PRIMARY_SEAT,
                "primary_endpoint": non_fiction_ep,
            },
            {
                "primary_ref": PRIMARY_SEAT,
                "primary_endpoint": "oncall@example.edu",
            },
            {
                "primary_ref": "oncall@example.edu",
                "primary_endpoint": PRIMARY_EP,
            },
            {
                "primary_ref": "tel:0171",
                "primary_endpoint": PRIMARY_EP,
            },
            {
                "primary_ref": "seat-12345",
                "primary_endpoint": PRIMARY_EP,
            },
        ]
        for payload in bad_rosters:
            with self.subTest(roster=payload):
                with self.assertRaises(ValidationError):
                    oncall_roster.RosterIn(**payload)

        self.assertEqual(
            oncall_roster.ManualFallbackIn(outcome="attempted").reached_ref,
            None)
        self.assertEqual(
            oncall_roster.ManualFallbackIn(outcome="unreachable").reached_ref,
            None)
        reached = oncall_roster.ManualFallbackIn(
            outcome="reached", reached_ref=REACHED_SEAT)
        self.assertEqual(reached.reached_ref, REACHED_SEAT)

        bad_fallbacks = [
            {"outcome": "reached"},
            {"outcome": "attempted", "reached_ref": REACHED_SEAT},
            {"outcome": "unreachable", "reached_ref": REACHED_SEAT},
            {"outcome": "attempted", "actor_ref": "forged-seat"},
            {"outcome": "reached", "reached_ref": "oncall@example.edu"},
            {"outcome": "reached", "reached_ref": "seat-12345"},
        ]
        for payload in bad_fallbacks:
            with self.subTest(fallback=payload):
                with self.assertRaises(ValidationError):
                    oncall_roster.ManualFallbackIn(**payload)

    def test_named_human_guard_and_pass_merge_and_judgment_contracts(self):
        fake_page_id = "00000000-0000-4000-8000-000000000302"
        fake_tenant = "00000000-0000-4000-8000-000000000001"
        for blank in ("", "   ", "\t\n"):
            with self.assertRaises(ValueError):
                paging.acknowledge_page(
                    None, tenant_id=fake_tenant, page_id=fake_page_id,
                    actor_ref=blank)
            with self.assertRaises(ValueError):
                page_delivery.record_manual_fallback(
                    None, tenant_id=fake_tenant, page_id=fake_page_id,
                    actor_ref=blank, outcome="attempted")

        # Gate-only first pass gives way to second; event counts and failures
        # sum across passes; standing freeze state follows the later pass.
        second = {
            **NOTHING, "sent": 1, "accepted": 1, "escalated": 1,
            "failed": {"OperationalError": 1},
        }
        self.assertEqual(
            page_delivery.merge_passes(
                {"enclosure": "not_fictional"}, second),
            second)
        merged = page_delivery.merge_passes(
            {
                **NOTHING, "unknown": 1, "manual": 1,
                "failed": {"OperationalError": 1}, "frozen": "campus",
                "held": 2,
            },
            {
                **NOTHING, "sent": 1, "accepted": 1,
                "failed": {"OperationalError": 2, "TimeoutError": 1},
                "frozen": "platform", "held": 1,
            },
        )
        self.assertEqual(
            merged,
            {
                **NOTHING,
                "sent": 1,
                "accepted": 1,
                "unknown": 1,
                "manual": 1,
                "failed": {"OperationalError": 3, "TimeoutError": 1},
                "frozen": "platform",
                "held": 1,
            },
        )

        # Judgment: deterministic injected clock and stop flag, no wall clock.
        ticks = iter([0.0, 1.0])
        stopped = [False]
        j = page_delivery.Judgment(
            clock=lambda: next(ticks), stop=lambda: stopped[0])
        self.assertFalse(j.closed())
        j.judge(page_delivery.WIRE_BOUND + 1.0, answered=True)
        self.assertFalse(j.closed())
        j.judge(page_delivery.WIRE_BOUND - 0.01, answered=False)
        self.assertFalse(j.closed())
        j.judge(page_delivery.WIRE_BOUND, answered=False)
        self.assertTrue(j.found)
        self.assertTrue(j.closed())

        j_stop = page_delivery.Judgment(clock=lambda: 0.0, stop=lambda: True)
        self.assertTrue(j_stop.closed())


class Ruling302PagingSoftwareLoopLivePgWitness(unittest.TestCase):
    """Live Docker PostgreSQL 18 witness for Ruling 302's Phase 1 loop."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)

        saved_env = {k: os.environ.get(k) for k in _ENV_KEYS}

        def _restore_env():
            for key, old in saved_env.items():
                if old is None:
                    os.environ.pop(key, None)
                else:
                    os.environ[key] = old

        cls.addClassCleanup(_restore_env)

        loop.prepare_living_campus(cls)
        cls.addClassCleanup(cls.conn.close)
        cls.addClassCleanup(cls.client.close)

        with cls.conn.cursor() as cur:
            for handle in (PRIMARY_SEAT, BACKUP_SEAT):
                cur.execute(
                    "INSERT INTO spine.operators (tenant_id, handle, "
                    "display_name, password_hash) VALUES (%s, %s, %s, "
                    "crypt(%s, gen_salt('bf')))",
                    (db_util.TENANT, handle, f"Seat {handle}", loop.PW))

    def _sign_in(self, handle: str = loop.SEAT):
        self.client.cookies.clear()
        r = self.client.post(
            "/api/console/session/login",
            json={"handle": handle, "password": loop.PW},
        )
        self.assertEqual(r.status_code, 200, r.text)

    def _report(self, text: str) -> str:
        r = self.client.post(
            "/api/reports",
            json={"reporter_ref": "wren@example.edu", "content_text": text},
        )
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json()["disposition"], "admitted", r.text)
        return r.json()["card_id"]

    def _authority(self):
        from packages.spine.tests.test_proof_export import _generate_local_tsa

        tsa_dir = tempfile.mkdtemp(prefix="libration-r302-tsa-")
        self.addCleanup(shutil.rmtree, tsa_dir, True)
        _generate_local_tsa(tsa_dir)
        sign, _ = worker.assemble_signer({"SPINE_LOCAL_TSA_DIR": tsa_dir})
        ca_path = os.path.join(tsa_dir, "ca.crt")
        return sign, ca_path

    def _beat(self, *, window, sign, answers=None, wire=None, now=loop.NOW):
        mind = answers and worker.Understanding(
            call=lambda step, prompt, on_progress: answers(step),
            prompts_for=loop._scripted_prompt,
            model_for=lambda step: ("stub-model", "v0"),
            taxonomy_release="issue-taxonomy/v0",
            window_at=window,
            health=DbProviderHealth(
                lambda: psycopg.connect(db_util.DSN, autocommit=True)),
        )
        out = worker.beat(
            self.conn,
            tenant_id=db_util.TENANT,
            adapter=wire,
            understanding=mind,
            sign=sign,
            window_at=window,
            now=now,
        )
        self.assertEqual(out["errors"], {}, out)
        return out

    def _pages_of(self, card_id: str) -> list[str]:
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT page_id::text FROM spine.pages "
                "WHERE tenant_id = %s AND card_id = %s",
                (db_util.TENANT, card_id),
            )
            return [row[0] for row in cur.fetchall()]

    def _page_ack_state(self, page_id: str):
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT acked_at, acked_by FROM spine.pages "
                "WHERE tenant_id = %s AND page_id = %s",
                (db_util.TENANT, page_id),
            )
            return cur.fetchone()

    def _attempts_of(self, page_id: str):
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT attempt_id::text, slot, try_no, state, "
                "       client_ref::text, wire, provider_ref, "
                "       lease_token IS NULL "
                "FROM spine.page_delivery_attempts "
                "WHERE tenant_id = %s AND page_id = %s "
                "ORDER BY slot, try_no",
                (db_util.TENANT, page_id),
            )
            return cur.fetchall()

    def _run_verifier(self, bundle: dict, ca_path: str, head_seq: int,
                      head_hash: bytes) -> tuple[int, str]:
        work = tempfile.mkdtemp(prefix="libration-r302-verify-")
        self.addCleanup(shutil.rmtree, work, True)
        proof_path = os.path.join(work, "proof.json")
        with open(proof_path, "w", encoding="utf-8") as fh:
            json.dump(bundle, fh)
        proc = subprocess.run(
            [
                sys.executable,
                str(VERIFIER),
                proof_path,
                "--ca",
                ca_path,
                "--head",
                f"{head_seq}:{bytes(head_hash).hex()}",
            ],
            capture_output=True,
            text=True,
            timeout=600,
        )
        return proc.returncode, proc.stdout + proc.stderr

    def test_ruling_302_complete_phase_1_paging_software_loop_with_crash_recovery_and_cli_proof(  # noqa: E501
            self):
        tenant_id = db_util.TENANT
        sign, ca_path = self._authority()
        window, unconfigured = assemble_window(self.conn, tenant_id=tenant_id)
        self.assertIsNone(unconfigured)
        self.assertEqual(window(loop.NOW), "after_hours")

        # ── 1. Configure Roster (primary + backup, fictional dialable) ──
        self._sign_in(loop.SEAT)
        roster_put = self.client.put(
            "/api/console/oncall/roster",
            json={
                "primary_ref": PRIMARY_SEAT,
                "primary_endpoint": PRIMARY_EP,
                "backup_ref": BACKUP_SEAT,
                "backup_endpoint": BACKUP_EP,
            },
        )
        self.assertEqual(roster_put.status_code, 200, roster_put.text)
        roster_body = roster_put.json()
        self.assertEqual(
            roster_body["primary"],
            {"seat_ref": PRIMARY_SEAT, "endpoint_tail": PRIMARY_EP[-2:]},
        )
        self.assertEqual(
            roster_body["backup"],
            {"seat_ref": BACKUP_SEAT, "endpoint_tail": BACKUP_EP[-2:]},
        )
        for needle in _endpoint_needles(PRIMARY_EP, BACKUP_EP):
            self.assertNotIn(needle, roster_put.text)

        roster_get = self.client.get("/api/console/oncall/roster")
        self.assertEqual(roster_get.status_code, 200, roster_get.text)
        self.assertEqual(roster_get.json(), roster_body)

        # ── 2. Report -> Page -> Crash/Restart Recovery on Primary ──────
        card = self._report(
            "The east corridor of Loop Hall lost power and "
            "the exit signs are dark."
        )
        # Run worker with adapter=None so the report is understood, routed,
        # stale-escalated, and paged cleanly before we inject the wire crash.
        b1 = self._beat(
            window=window, sign=sign, answers=loop._confident,
            wire=None, now=loop.NOW,
        )
        later = loop.past_the_sealed_ack_deadline(self.conn, card)
        b1_past = self._beat(
            window=window, sign=sign, answers=None, wire=None, now=later,
        )
        self.assertEqual(
            sorted(b["stale"]["routed_tasks"] for b in (b1, b1_past)),
            [0, 1],
            (b1["stale"], b1_past["stale"]),
        )
        [opened] = [b for b in (b1, b1_past) if b["stale"]["routed_tasks"]]
        self.assertEqual(opened["page"]["pages_sent"], 1, opened["page"])
        self.assertEqual(
            opened["page_delivery"],
            {"unconfigured": "adapter (the SMS seam)"},
            opened["page_delivery"],
        )

        [page] = self._pages_of(card)
        self.assertEqual(self._attempts_of(page), [])

        # Crash inside send() AFTER durable `submitting` intent commits.
        crashing_wire = _FakeWire(crash=True)
        with self.assertRaises(_Crash):
            page_delivery.beat(
                self.conn, tenant_id=tenant_id, wire=crashing_wire)
        self.assertEqual(len(crashing_wire.sent), 1)

        [(try_1_id, slot, try_no, state, client_ref, wire_name, prov_ref,
          lease_cleared)] = self._attempts_of(page)
        self.assertEqual(
            (slot, try_no, state, client_ref, wire_name, prov_ref,
             lease_cleared),
            ("primary", 1, "submitting", try_1_id, "fake", None, False),
        )
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT count(*) FROM spine.event_staging "
                "WHERE tenant_id = %s AND literal = 'page.delivery_attempted' "
                "  AND payload->>'page_id' = %s",
                (tenant_id, page),
            )
            self.assertEqual(cur.fetchone()[0], 0)

        # Shift attempt lease past expiry (owner DB shift, matching journeys).
        with self.conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.page_delivery_attempts "
                "SET lease_until = now() - interval '1 second' "
                "WHERE tenant_id = %s AND attempt_id = %s",
                (tenant_id, try_1_id),
            )

        # Recovery Pass A: declares expired submitting attempt `unknown` and
        # seals `page.delivery_attempted` (`try_no=1`, `outcome='unknown'`),
        # making no wire call on the same pass (one send per page per pass).
        recover_wire = _FakeWire()
        rec_out = page_delivery.beat(
            self.conn, tenant_id=tenant_id, wire=recover_wire)
        self.assertEqual(rec_out, {**NOTHING, "unknown": 1})
        self.assertEqual(recover_wire.sent, [])

        [(try_1_after, _, _, state_after, _, _, _, cleared_after)] = (
            self._attempts_of(page))
        self.assertEqual(
            (try_1_after, state_after, cleared_after),
            (try_1_id, "unknown", True),
        )

        # Recovery Pass B: retries `try_no=2` with `client_ref == try_1_id`
        # over `FakeWire` (`outcome='accepted'`, `wire='fake'`).
        retry_wire = _FakeWire()
        retry_out = page_delivery.beat(
            self.conn, tenant_id=tenant_id, wire=retry_wire)
        self.assertEqual(retry_out, {**NOTHING, "sent": 1, "accepted": 1})
        self.assertEqual(
            retry_wire.sent,
            [(PRIMARY_EP, page_delivery.PAGE_BODY.format(page_id=page),
              try_1_id)],
        )
        attempts = self._attempts_of(page)
        self.assertEqual(len(attempts), 2)
        try_2_id = attempts[1][0]
        self.assertEqual(
            attempts[1][1:],
            ("primary", 2, "accepted", try_1_id, "fake",
             f"SM-{try_1_id[:8]}", True),
        )

        # Honesty ceiling: wire `accepted` NEVER sets `acked_at`.
        self.assertEqual(self._page_ack_state(page), (None, None))

        # ── 3. Primary Ack Timeout -> Backup Escalation ─────────────────
        with self.conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.pages "
                "SET ack_deadline = now() - interval '1 minute' "
                "WHERE tenant_id = %s AND page_id = %s",
                (tenant_id, page),
            )
        backup_wire = _FakeWire()
        b_esc = self._beat(
            window=window, sign=sign, wire=backup_wire, now=later)
        self.assertEqual(b_esc["page"]["stale_pages"], 1, b_esc["page"])
        self.assertEqual(
            b_esc["page_delivery"],
            {**NOTHING, "sent": 1, "accepted": 1, "escalated": 1},
            b_esc["page_delivery"],
        )
        backup_sends = [s for s in backup_wire.sent if s[0] == BACKUP_EP]
        self.assertEqual(len(backup_sends), 1, backup_wire.sent)
        self.assertEqual(
            backup_sends[0][1],
            page_delivery.BACKUP_BODY.format(page_id=page),
        )
        self.assertEqual(
            [s for s in backup_wire.sent if s[0] == PRIMARY_EP], [])

        backup_attempts = [a for a in self._attempts_of(page)
                           if a[1] == "backup"]
        self.assertEqual(len(backup_attempts), 1)
        backup_attempt_id = backup_attempts[0][0]
        self.assertEqual(backup_sends[0][2], backup_attempt_id)
        self.assertEqual(
            backup_attempts[0][1:],
            ("backup", 1, "accepted", backup_attempt_id, "fake",
             f"SM-{backup_attempt_id[:8]}", True),
        )
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT phase, sealed_cascade, backup_slot, "
                "       backup_deadline IS NOT NULL "
                "FROM spine.page_deliveries "
                "WHERE tenant_id = %s AND page_id = %s",
                (tenant_id, page),
            )
            self.assertEqual(
                cur.fetchone(), ("backup", "backup", "backup", True))
        # Honesty ceiling still holds after backup delivery.
        self.assertEqual(self._page_ack_state(page), (None, None))

        # ── 4. Backup Timeout -> Manual Fallback (`actor_type='human'`) ─
        # Shift both `escalated_at` and `backup_deadline` by the same delta so
        # migration 0136's `backup_deadline = escalated_at + ack_minutes` CHECK
        # continues to hold (matching `test_page_delivery.py:_backdate_backup`).
        with self.conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.page_deliveries "
                "SET escalated_at = escalated_at - interval '2 hours', "
                "    backup_deadline = backup_deadline - interval '2 hours' "
                "WHERE tenant_id = %s AND page_id = %s",
                (tenant_id, page),
            )
            self.assertEqual(cur.rowcount, 1)
        manual_wire = _FakeWire()
        b_manual = self._beat(
            window=window, sign=sign, wire=manual_wire, now=later)
        self.assertEqual(
            b_manual["page_delivery"],
            {**NOTHING, "manual": 1},
            b_manual["page_delivery"],
        )
        self.assertEqual(manual_wire.sent, [])

        self._sign_in(loop.SEAT)
        listed = self.client.get("/api/console/pages/manual-required")
        self.assertEqual(listed.status_code, 200, listed.text)
        self.assertEqual(
            listed.json()["prompt"], oncall_roster.MANUAL_PATH_PROMPT)
        self.assertEqual(
            [(p["page_id"], p["cascade"]) for p in listed.json()["pages"]],
            [(page, "backup")],
        )

        fb = self.client.post(
            f"/api/console/pages/{page}/manual-fallback",
            json={"outcome": "reached", "reached_ref": REACHED_SEAT},
        )
        self.assertEqual(fb.status_code, 200, fb.text)
        self.assertEqual(
            fb.json(),
            {
                "page_id": page,
                "outcome": "reached",
                "recorded_by": loop.SEAT,
                "reached_ref": REACHED_SEAT,
            },
        )
        self.assertEqual(
            self.client.get("/api/console/pages/manual-required")
            .json()["pages"],
            [],
        )
        dup = self.client.post(
            f"/api/console/pages/{page}/manual-fallback",
            json={"outcome": "attempted"},
        )
        self.assertEqual(dup.status_code, 409, dup.text)

        # Honesty ceiling: manual fallback claim NEVER sets `acked_at`.
        self.assertEqual(self._page_ack_state(page), (None, None))

        # ── 5. Authorization & Honesty Ceiling (`403` vs `200`) ─────────
        self._sign_in(loop.SEAT)
        refused = self.client.post(
            f"/api/console/pages/{page}/acknowledge", json={})
        self.assertEqual(refused.status_code, 403, refused.text)
        self.assertEqual(
            refused.json()["detail"],
            console_api.PAGE_NOT_ADDRESSED_TO_THIS_SEAT,
        )
        for hidden in (PRIMARY_SEAT, BACKUP_SEAT, PRIMARY_EP, BACKUP_EP):
            self.assertNotIn(hidden, refused.text)
        self.assertEqual(self._page_ack_state(page), (None, None))
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT (SELECT count(*) FROM spine.event_staging "
                "        WHERE tenant_id = %s AND literal = 'page.acknowledged' "
                "          AND payload->>'page_id' = %s) + "
                "       (SELECT count(*) FROM spine.events "
                "        WHERE tenant_id = %s AND literal = 'page.acknowledged' "
                "          AND payload->>'page_id' = %s)",
                (tenant_id, page, tenant_id, page),
            )
            self.assertEqual(cur.fetchone()[0], 0)

        self._sign_in(BACKUP_SEAT)
        acked = self.client.post(
            f"/api/console/pages/{page}/acknowledge", json={})
        self.assertEqual(acked.status_code, 200, acked.text)
        self.assertEqual(
            acked.json(),
            {"page_id": page, "acknowledged_by": BACKUP_SEAT},
        )
        acked_at, acked_by = self._page_ack_state(page)
        self.assertIsNotNone(acked_at)
        self.assertEqual(acked_by, BACKUP_SEAT)

        # Final beat folds `page.manual_fallback_recorded` and
        # `page.acknowledged`, anchors the card, and delivers nothing further.
        quiet_wire = _FakeWire()
        b_final = self._beat(
            window=window, sign=sign, wire=quiet_wire, now=later)
        self.assertEqual(b_final["page_delivery"], NOTHING)
        self.assertEqual(quiet_wire.sent, [])

        # ── 7. Stranger CLI Proof Verification + Tamper Rejection ───────
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT head_seq, head_hash FROM spine.chain_state "
                "WHERE tenant_id = %s",
                (tenant_id,),
            )
            head_seq, head_hash = cur.fetchone()

        self._sign_in(loop.SEAT)
        exported = self.client.get(f"/api/console/cards/{card}/export")
        self.assertEqual(exported.status_code, 200, exported.text)
        bundle = exported.json()

        code, words = self._run_verifier(bundle, ca_path, head_seq, head_hash)
        self.assertEqual(code, 0, words)
        self.assertTrue(words.startswith("GREEN:"), words)

        events = sorted(bundle["events"], key=lambda e: e["seq"])
        chain = _page_events(events, page)
        self.assertEqual(
            [
                (
                    e["literal"],
                    e["payload"].get("slot"),
                    e["payload"].get("try_no"),
                    e["payload"].get("outcome"),
                    e["payload"].get("wire"),
                    e["payload"].get("cascade"),
                    e["actor_type"],
                    e["actor_ref"],
                )
                for e in chain
            ],
            [
                ("page.sent", None, None, None, None, None,
                 "system_job", "paging.sweep"),
                ("page.delivery_attempted", "primary", 1, "unknown", "fake",
                 None, "system_job", "page_delivery.beat"),
                ("page.delivery_attempted", "primary", 2, "accepted", "fake",
                 None, "system_job", "page_delivery.beat"),
                ("page.stale_escalated", None, None, None, None, "backup",
                 "system_job", "paging.sweep"),
                ("page.delivery_attempted", "backup", 1, "accepted", "fake",
                 None, "system_job", "page_delivery.beat"),
                ("page.manual_fallback_recorded", None, None, "reached", None,
                 None, "human", loop.SEAT),
                ("page.acknowledged", None, None, None, None, None,
                 "human", BACKUP_SEAT),
            ],
        )
        self.assertEqual(chain[1]["payload"]["attempt_id"], try_1_id)
        self.assertEqual(chain[1]["payload"]["seat_ref"], PRIMARY_SEAT)
        self.assertEqual(chain[2]["payload"]["attempt_id"], try_2_id)
        self.assertEqual(chain[2]["payload"]["seat_ref"], PRIMARY_SEAT)
        self.assertEqual(chain[4]["payload"]["attempt_id"], backup_attempt_id)
        self.assertEqual(chain[4]["payload"]["seat_ref"], BACKUP_SEAT)
        self.assertEqual(
            chain[5]["payload"],
            {"page_id": page, "outcome": "reached",
             "reached_ref": REACHED_SEAT},
        )

        # Zero raw phone endpoints anywhere in the exported proof JSON, and
        # zero `member_ref` keys in any `page.*` event payload.
        for needle in _endpoint_needles(PRIMARY_EP, BACKUP_EP):
            self.assertNotIn(
                needle, exported.text,
                "a raw phone endpoint leaked into the exported proof JSON",
            )
        for ev in chain:
            self.assertNotIn("member_ref", ev["payload"])

        # Mutate a delivery outcome byte in a copied bundle -> CLI returns RED.
        forged = copy.deepcopy(bundle)
        [target] = [
            e for e in forged["events"]
            if e["literal"] == "page.delivery_attempted"
            and e["payload"].get("page_id") == page
            and e["payload"].get("slot") == "primary"
            and e["payload"].get("try_no") == 2
        ]
        target["payload"]["outcome"] = "refused"
        forged_code, forged_words = self._run_verifier(
            forged, ca_path, head_seq, head_hash)
        self.assertNotEqual(forged_code, 0, forged_words)
        self.assertTrue(forged_words.startswith("RED"), forged_words)

    def test_non_fictional_campus_enclosure_blocks_roster_and_delivery(self):
        # ── 6. Non-Fictional Campus Enclosure (`tenants.synthetic=false`) ─
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s, 'r302-real', 'R302 Non-Fictional', "
                "false) ON CONFLICT DO NOTHING",
                (REAL_TENANT,),
            )
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, "
                "display_name, password_hash) VALUES (%s, %s, 'R302 Desk', "
                "crypt(%s, gen_salt('bf'))) ON CONFLICT DO NOTHING",
                (REAL_TENANT, REAL_SEAT, loop.PW),
            )

        self.addCleanup(self.client.cookies.clear)
        with mock.patch.dict(os.environ, {"SPINE_TENANT_ID": REAL_TENANT}):
            self._sign_in(REAL_SEAT)
            refused = self.client.put(
                "/api/console/oncall/roster",
                json={
                    "primary_ref": REAL_PRIMARY_SEAT,
                    "primary_endpoint": PRIMARY_EP,
                },
            )
            self.assertEqual(refused.status_code, 409, refused.text)
            self.assertEqual(
                refused.json()["detail"]["code"], "ROSTER_FICTIONAL_ONLY")
        self.client.cookies.clear()

        real_conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(real_conn.close)
        real_conn.execute(
            "SELECT set_config('app.tenant_id', %s, false)", (REAL_TENANT,))
        with real_conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.oncall_contacts (tenant_id, contact_ref) "
                "VALUES (%s, %s) ON CONFLICT DO NOTHING",
                (REAL_TENANT, REAL_PRIMARY_SEAT),
            )
            cur.execute(
                "INSERT INTO spine.oncall_roster (tenant_id, revision, slot, "
                "seat_ref, endpoint, set_by) VALUES (%s, 1, 'primary', %s, "
                "%s, 'fixture') ON CONFLICT DO NOTHING",
                (REAL_TENANT, REAL_PRIMARY_SEAT, PRIMARY_EP),
            )
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base) "
                "VALUES (%s, 'received') RETURNING card_id",
                (REAL_TENANT,),
            )
            real_card = str(cur.fetchone()[0])
            cur.execute(
                "UPDATE spine.cards "
                "SET created_at = now() - interval '300 minutes' "
                "WHERE tenant_id = %s AND card_id = %s",
                (REAL_TENANT, real_card),
            )
        sweep_stale(real_conn, tenant_id=REAL_TENANT)
        paging.sweep_pages(
            real_conn,
            tenant_id=REAL_TENANT,
            window_at=lambda now: "after_hours",
        )
        with real_conn.cursor() as cur:
            cur.execute(
                "SELECT count(*) FROM spine.pages WHERE tenant_id = %s",
                (REAL_TENANT,),
            )
            self.assertGreaterEqual(cur.fetchone()[0], 1)

        enclosure_wire = _FakeWire()
        out = page_delivery.beat(
            real_conn, tenant_id=REAL_TENANT, wire=enclosure_wire)
        self.assertEqual(out, {"enclosure": "not_fictional"})
        self.assertEqual(enclosure_wire.sent, [])
        with real_conn.cursor() as cur:
            cur.execute(
                "SELECT count(*) FROM spine.page_delivery_attempts "
                "WHERE tenant_id = %s",
                (REAL_TENANT,),
            )
            self.assertEqual(cur.fetchone()[0], 0)


if __name__ == "__main__":
    unittest.main()
