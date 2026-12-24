"""PostgreSQL witnesses for the ordinary access-record paths."""
import itertools
import json
import logging
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import access  # noqa: E402
from packages.spine.notify.compose import record_approval  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.restore_reach import (  # noqa: E402
    open_restore_reach_tasks)
from packages.spine.pii import assert_no_person_data  # noqa: E402
from packages.spine.proof.export import read_export  # noqa: E402
from packages.spine.proof.verify import verify_export  # noqa: E402
from packages.spine.store.anchor import (  # noqa: E402
    checkpoint_card, local_tsa_signer)
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests._approver_seed import seed_approver  # noqa: E402
from packages.spine.tests.test_proof_export import (  # noqa: E402
    _generate_local_tsa)

T1 = db_util.TENANT
#: The end-to-end campus: one card, so `verify_export`'s coverage rule holds.
TX = "00000000-0000-4000-8000-0000000067a1"
SEAT, SHIELD_SEAT, PW = "dean-rivera", "shield-officer", "meridian-sandbox"
#: Sentinels a seal must never carry: words in a report, and the reporter's
#: contact (dialable fictional register, 555-01xx).
WORDS = "zq-sentinel-words-6743"
CONTACT = "+12015550177"
MEMBER = "al-member-6743"
RELEASE = "access-logging-graph/v1"
NOW = datetime(2026, 8, 1, 4, 0, tzinfo=timezone.utc)
_LAMP = itertools.count(1)


class AccessLogging(unittest.TestCase):
    #: The census names every route it refuses; a truncated diff would
    #: hide all but the first.
    maxDiff = None

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = T1
        os.environ["SPINE_SESSION_SECRET"] = "test-session-secret"
        from fastapi.testclient import TestClient

        from packages.spine.api.app import app
        cls.app = app
        cls.client = TestClient(app)
        cls.lenient = TestClient(app, raise_server_exceptions=False)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.tsa_dir = tempfile.mkdtemp(prefix="libration-access-tsa-")
        _generate_local_tsa(cls.tsa_dir)
        with open(os.path.join(cls.tsa_dir, "ca.crt"), "rb") as f:
            cls.trusted_ca = f.read()
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
            cur.execute("SELECT release_id FROM spine.ontology_types "
                        "WHERE kind='edge' LIMIT 1")
            ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s,'graph','founder (fixture)',"
                "'2026-08-11','the access-logging campus')", (RELEASE,))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,%s)",
                (T1, RELEASE, ontology,
                 '{"source":"synthetic fixture","ingestion_run":"al"}'))
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, "
                "epistemic_class, provenance) VALUES (%s,%s,%s,'space-al-1',"
                "'space','Access Hall','asserted_fact',"
                "'{\"source_document\":\"plan.pdf\"}')",
                (T1, RELEASE, ontology))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        shutil.rmtree(cls.tsa_dir, ignore_errors=True)
        db_util.stop_db()

    def _set_session_tenant(self, tenant=T1):
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (tenant,))

    def setUp(self):
        os.environ["SPINE_TENANT_ID"] = T1
        self._set_session_tenant(T1)
        self.client.cookies.clear()
        from packages.spine.intake import damper
        self.enterContext(mock.patch.dict(
            damper.ADMISSION, {"unverified_per_window": 500}))

    # ── fixtures ────────────────────────────────────────────────────────
    def _q(self, sql, *params, tenant=T1):
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (tenant,))
            cur.execute(sql, params)
            return cur.fetchall() if cur.description else None

    def _access_ids(self, tenant=T1) -> set:
        return {r[0] for r in self._q(
            "SELECT staging_id FROM spine.event_staging WHERE tenant_id = %s "
            "AND literal LIKE 'access.%%'", tenant, tenant=tenant)}

    def _new_access(self, before, tenant=T1) -> list:
        return [r for r in self._q(
            "SELECT staging_id, literal, card_id::text, payload "
            "FROM spine.event_staging WHERE tenant_id = %s "
            "AND literal LIKE 'access.%%'", tenant, tenant=tenant)
            if r[0] not in before]

    def _sign_in(self, client=None, handle=SEAT):
        client = client or self.client
        client.cookies.clear()
        r = client.post("/api/console/session/login",
                        json={"handle": handle, "password": PW})
        self.assertEqual(r.status_code, 200, r.text)

    def _report(self):
        r = self.client.post("/api/reports", json={
            "reporter_ref": CONTACT,
            # Words vary per report: identical words trip the damper's
            # burst tolerance and the report is queued, not admitted.
            "content_text": f"The Access Hall lights are out {WORDS} "
                            f"(lamp {next(_LAMP)})."})
        self.assertEqual(r.json()["disposition"], "admitted", r.text)
        self._set_session_tenant(T1)
        fold_staging(self.conn, tenant_id=T1)
        return r.json()

    def _anchor(self, card, tenant=T1):
        conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(conn.close)
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                        (tenant,))
        fold_staging(conn, tenant_id=tenant)
        checkpoint_card(conn, tenant_id=tenant, card_id=card,
                        sign=local_tsa_signer(self.tsa_dir))

    def _task(self, member_ref=MEMBER, tenant=T1, release=RELEASE,
              node_id="space-al-1", approver_ref=SEAT):
        """An open restore-reach task naming `member_ref`: the real assess →
        approve path, one undelivered email row, then the opener."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (tenant,))
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (tenant,))
            card = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, "
                "entity_ref, relation, valid_from, source, as_of, "
                "mirrored_at) VALUES (%s,%s,%s,'residence',%s,"
                "'sis.housing',%s,%s) ON CONFLICT DO NOTHING",
                (tenant, member_ref, node_id, NOW - timedelta(days=30),
                 NOW - timedelta(hours=1), NOW))
        drafted = assess_and_draft(self.conn, tenant_id=tenant, card_id=card,
                                   entities=[node_id],
                                   owner_ref="ops-lead", now=NOW)
        notice = drafted["notice_id"]
        record_approval(self.conn, tenant_id=tenant, notice_id=notice,
                        approver_ref=approver_ref,
                        reason="the outage affects it")
        token = self._q(
            "INSERT INTO spine.delivery_projections (tenant_id, notice_id, "
            "recipient_ref, channel, endpoint, state, accepted_at) VALUES "
            "(%s,%s,%s,'email','al@example.edu','dispatched',"
            "now() - interval '61 minutes') RETURNING page_token",
            tenant, notice, member_ref, tenant=tenant)[0][0]
        opened = open_restore_reach_tasks(self.conn, tenant_id=tenant,
                                          notice_id=notice)
        task = next(t for t in opened if t["member_ref"] == member_ref)
        return card, notice, task["task_id"], str(token)

    # ── the census's drivers: one per person_data route ─────────────────
    def _drive(self, route):
        """Seed what `route` reads and return (the request, as a callable,
        the card the row must carry or None, subjects the row must name).
        The caller snapshots the staged rows AFTER this setup and BEFORE
        the call, so a setup request that seals (a contest page) is never
        counted against the route."""
        c = self.client
        if route.startswith("GET /api/console/cards/") or route in (
                "GET /api/console/queue", "GET /r/{receipt}",
                "POST /r/{receipt}"):
            rep = self._report()
            card = rep["card_id"]
        if route == "GET /api/console/escalations":
            _card, notice, task, _t = self._task()
            self._sign_in()
            return lambda: c.get("/api/console/escalations"), None, {
                "task": [task], "notice": [notice]}
        if route == "POST /api/console/escalations/{task_id}/resolve":
            _card, notice, task, _t = self._task()
            self._sign_in()
            return lambda: c.post(f"/api/console/escalations/{task}/resolve",
                          json={"reason": "reached by phone"}), None, {
                "task": [task], "notice": [notice]}
        if route == "GET /api/console/cards/{card_id}/ledger":
            self._sign_in()
            return (lambda: c.get(f"/api/console/cards/{card}/ledger"), None,
                    {"card": [card]})
        if route == "GET /api/console/cards/{card_id}/ledger/as-recorded":
            self._sign_in()
            when = (datetime.now(timezone.utc) + timedelta(days=1)).isoformat()
            return (lambda: c.get(f"/api/console/cards/{card}/ledger/as-recorded",
                          params={"recorded_before": when}), None,
                    {"card": [card]})
        if route == "GET /api/console/cards/{card_id}/late-disposition":
            self._sign_in()
            return (lambda: c.get(f"/api/console/cards/{card}/late-disposition"),
                    None, {"card": [card]})
        if route == "GET /api/console/cards/{card_id}/export":
            self._anchor(card)
            self._sign_in()
            return (lambda: c.get(f"/api/console/cards/{card}/export"), card,
                    {"card": [card]})
        if route == "GET /api/console/cards/{card_id}/evidence":
            self._sign_in()
            return (lambda: c.get(f"/api/console/cards/{card}/evidence"), None,
                    {"card": [card]})
        if route == "GET /api/console/queue":
            self._sign_in()
            return lambda: c.get("/api/console/queue"), None, {"card": [card]}
        if route == "GET /api/console/record-requests":
            from packages.spine import record_requests
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                            (T1,))
            _tok, rid = record_requests.file_request(
                self.conn, tenant_id=T1,
                words=f"What does campus hold {WORDS}?", tripwire=False)
            [(salt,)] = self._q(
                "SELECT seal_salt FROM spine.record_requests WHERE "
                "tenant_id = %s AND request_id = %s", T1, rid)
            tie = record_requests.seal_ref(bytes(salt), T1, rid)
            self._sign_in(handle=SHIELD_SEAT)
            return (lambda: c.get("/api/console/record-requests"), None,
                    {"record_request": [tie]})
        if route == "GET /api/console/retention":
            self._sign_in(handle=SHIELD_SEAT)
            return lambda: c.get("/api/console/retention"), None, {}
        if route == "GET /api/console/appeals":
            rep = self._report()
            self.client.post(f"/r/{rep['receipt']}",
                             data={"why": "The fix did not hold."})
            self._sign_in()
            return lambda: c.get("/api/console/appeals"), None, {}
        if route == "GET /r/{receipt}":
            return (lambda: c.get(f"/r/{rep['receipt']}"), None,
                    {"report": [rep["report_id"]]})
        if route == "POST /r/{receipt}":
            return (lambda: c.post(f"/r/{rep['receipt']}",
                           data={"why": "The fix did not hold."}), None,
                    {"report": [rep["report_id"]]})
        if route == "GET /ask/{token}":
            from packages.spine import record_requests
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                            (T1,))
            tok, rid = record_requests.file_request(
                self.conn, tenant_id=T1,
                words=f"What does campus hold {WORDS}?", tripwire=False)
            [(salt,)] = self._q(
                "SELECT seal_salt FROM spine.record_requests WHERE "
                "tenant_id = %s AND request_id = %s", T1, rid)
            tie = record_requests.seal_ref(bytes(salt), T1, rid)
            return (lambda: c.get(f"/ask/{tok}"), None,
                    {"record_request": [tie]})
        raise AssertionError(f"no driver for {route}")

    def _census_failures(self, routes) -> list[str]:
        """Drive each person_data route once; name every route whose 2xx did
        not stage exactly one correct access row."""
        failures = []
        for route in routes:
            literal, scope, _purpose = access._SEAL[route]
            call, card, must = self._drive(route)
            before = self._access_ids()
            r = call()
            if not 200 <= r.status_code < 300:
                failures.append(f"{route}: answered {r.status_code}")
                continue
            rows = self._new_access(before)
            if len(rows) != 1:
                failures.append(f"{route}: staged {len(rows)} access rows")
                continue
            _sid, lit, row_card, payload = rows[0]
            human = route.startswith(("GET /api/console/", "POST /api/console/"))
            seat_ref = (SHIELD_SEAT
                        if route in ("GET /api/console/record-requests",
                                     "GET /api/console/retention")
                        else SEAT)
            actor = ({"type": "human", "ref": seat_ref} if human
                     else {"type": "system_job", "ref": scope})
            want = {"literal": literal, "card": card, "scope": scope,
                    "route": route, "actor": actor,
                    "seat": seat_ref if human else None}
            got = {"literal": lit, "card": row_card,
                   "scope": payload["scope"], "route": payload["route"],
                   "actor": payload["_actor"], "seat": payload["seat"]}
            if got != want:
                failures.append(f"{route}: {got} != {want}")
            for kind, ids in must.items():
                if not set(ids) <= set(payload["subjects"].get(kind, ())):
                    failures.append(f"{route}: subjects miss {kind}")
            if payload["count"] != sum(
                    len(v) for v in payload["subjects"].values()):
                failures.append(f"{route}: count is not the subjects'")
        return failures

    # ── W1 · W2 · the writer ────────────────────────────────────────────
    def test_W1_a_staged_seal_FOLDS_with_its_literal_actor_and_keys(self):
        card = self._report()["card_id"]
        before = self._access_ids()
        seat = mock.Mock(handle=SEAT)
        with self.conn.cursor() as cur:
            access.seal(cur, "GET /api/console/cards/{card_id}/ledger",
                        tenant_id=T1, seat=seat, subjects={"card": [card]})
            access.seal(cur, "GET /api/console/cards/{card_id}/export",
                        tenant_id=T1, seat=seat, card_id=card,
                        subjects={"card": [card]},
                        extra={"tenant": T1, "events": 3, "as_of": "k-1"})
        self.assertEqual(len(self._new_access(before)), 2)
        self.assertEqual(fold_staging(self.conn, tenant_id=T1),
                         {"sealed": 2, "quarantined": 0})
        rows = self._q(
            "SELECT literal, actor_type, actor_ref, card_id::text, payload "
            "FROM spine.events WHERE tenant_id = %s AND literal LIKE "
            "'access.%%' ORDER BY seq DESC LIMIT 2", T1)
        got = {r[0]: r[1:] for r in rows}
        mv, ex = got["access.member_view"], got["access.export_generated"]
        self.assertEqual(mv[:3], ("human", SEAT, None))
        self.assertEqual(ex[:3], ("human", SEAT, card))
        common = {"scope", "route", "purpose", "seat", "subjects", "count",
                  "at"}
        self.assertEqual(set(mv[3]), common)
        self.assertEqual(set(ex[3]), common | {"tenant", "events", "as_of"})
        self.assertEqual(mv[3]["subjects"], {"card": [card]})
        self.assertEqual(mv[3]["count"], 1)


    # ── W3 · W4 · W5 · the export ───────────────────────────────────────
    def test_W3_ONE_seal_per_served_export_and_NONE_on_a_refusal(self):
        card = self._report()["card_id"]
        self._anchor(card)
        before = self._access_ids()
        r = self.client.get(f"/api/console/cards/{card}/export")
        self.assertEqual(r.status_code, 401)
        self._sign_in()
        r = self.client.get(
            "/api/console/cards/00000000-0000-4000-8000-00000000dead/export")
        self.assertEqual(r.status_code, 404)
        self.assertEqual(self._new_access(before), [],
                         "a refused export staged an access row")
        r = self.client.get(f"/api/console/cards/{card}/export")
        self.assertEqual(r.status_code, 200, r.text)
        bundle = r.json()
        rows = self._new_access(before)
        self.assertEqual(len(rows), 1)
        _sid, literal, row_card, payload = rows[0]
        self.assertEqual((literal, row_card),
                         ("access.export_generated", card))
        self.assertEqual(payload["events"], len(bundle["events"]))
        self.assertEqual(payload["tenant"], T1)
        self.assertEqual(payload["as_of"],
                         bundle["checkpoints"][-1]["checkpoint_id"])
        self.assertEqual(payload["_actor"], {"type": "human", "ref": SEAT})

    def test_W4_a_failed_seal_FAILS_the_export_CLOSED(self):
        card = self._report()["card_id"]
        self._anchor(card)
        self._sign_in(self.lenient)
        with mock.patch.object(access, "stage",
                               side_effect=psycopg.OperationalError("fault")):
            r = self.lenient.get(f"/api/console/cards/{card}/export")
        self.assertEqual(r.status_code, 500)
        self.assertNotIn("events", r.text,
                         "the bundle left without its seal")

    def test_W5_read_stage_fold_chain_export_VERIFY_end_to_end(self):
        self.addCleanup(self._set_session_tenant, T1)
        self._q("INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s,'access-e2e','Access E2E College',"
                "true) ON CONFLICT DO NOTHING", TX, tenant=TX)
        card = self._q("INSERT INTO spine.cards (tenant_id, base) VALUES "
                       "(%s,'triaged') RETURNING card_id", TX,
                       tenant=TX)[0][0]
        card = str(card)
        self._q("INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) VALUES (%s,%s,'notice.approved',%s)",
                TX, card, json.dumps({"notice_id": "n-1", "_actor": {
                    "type": "human", "ref": SEAT}}), tenant=TX)
        self._q("INSERT INTO spine.operators (tenant_id, handle, "
                "display_name, password_hash) VALUES (%s,%s,'Dean Rivera',"
                "crypt(%s,gen_salt('bf'))) ON CONFLICT DO NOTHING",
                TX, SEAT, PW, tenant=TX)
        self._set_session_tenant(TX)
        seed_approver(self.conn, TX, SEAT)
        self._anchor(card, tenant=TX)
        os.environ["SPINE_TENANT_ID"] = TX
        self.addCleanup(os.environ.__setitem__, "SPINE_TENANT_ID", T1)
        self._sign_in()
        self.assertEqual(self.client.get(
            f"/api/console/cards/{card}/ledger").status_code, 200)
        self.assertEqual(self.client.get(
            f"/api/console/cards/{card}/export").status_code, 200)
        conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(conn.close)
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (TX,))
        self.assertEqual(fold_staging(conn, tenant_id=TX),
                         {"sealed": 2, "quarantined": 0})
        # the beat's own chain organ: the card's anchor, then the tenant's
        from packages.spine.worker import _seal
        _seal(conn, tenant_id=TX, sign=local_tsa_signer(self.tsa_dir))
        r = self.client.get(f"/api/console/cards/{card}/export")
        self.assertEqual(r.status_code, 200, r.text)
        bundle = r.json()
        self.assertEqual(
            sorted(e["literal"] for e in bundle["events"]
                   if e["literal"].startswith("access.")),
            ["access.export_generated", "access.member_view"])
        with tempfile.TemporaryDirectory(prefix="access-proof-") as directory:
            file = pathlib.Path(directory) / "access-proof.json"
            file.write_text(json.dumps(bundle), encoding="utf8")
            verdict = verify_export(read_export(file), trusted_ca_pem=self.trusted_ca)
            self.assertTrue(verdict.ok, f"{verdict.failed_layer}: {verdict.detail}")
            verifier = pathlib.Path(__file__).resolve().parents[3] / "verifier/verify_libration_export.py"
            result = subprocess.run(
                [sys.executable, str(verifier), str(file), "--ca",
                 os.path.join(self.tsa_dir, "ca.crt")],
                capture_output=True, text=True, timeout=30)
            self.assertEqual(result.returncode, 0, result.stdout)

        ledger = self.client.get(f"/api/console/cards/{card}/ledger")
        self.assertEqual(ledger.status_code, 200)
        [export] = [e for e in ledger.json()["entries"] if e["literal"] == access.EXPORT]
        self.assertEqual((export["actor_kind"], export["actor_ref"]), ("seat", SEAT))

    def test_the_receipt_holder_reads_her_status_after_filing_a_contest(self):
        report = self._report()
        before = self._access_ids()
        response = self.client.post(f"/r/{report['receipt']}", data={"why": "The fix did not hold."})
        self.assertEqual(response.status_code, 200)
        self.assertIn("You said this was wrong.", response.text)
        [(_sid, literal, card, payload)] = self._new_access(before)
        self.assertEqual((literal, card), (access.MEMBER_VIEW, None))
        self.assertEqual(payload["route"], "POST /r/{receipt}")
        self.assertEqual(payload["purpose"], "serve the reporter's status after a contest form submission")
        self.assertEqual(payload["subjects"], {"report": [report["report_id"]]})
        self.assertEqual(payload["count"], 1)

    def test_W6b_W8_every_PERSON_DATA_route_SEALS_once_with_REFS_only(self):
        """W6's driven census and W8's refs-only check share one drive: the
        seeded report carries WORDS and the reporter's CONTACT, and no
        staged seal and no log record may carry either."""
        before = self._access_ids()
        with self.assertLogs("packages.spine.access", level="DEBUG") as logs:
            logging.getLogger("packages.spine.access").debug("drive")
            self.assertEqual(self._census_failures(sorted(access._SEAL)), [])
        # Every seal staged in the drive, the drivers' own setup seals
        # included (the appeals driver files a contest from her page); the
        # exact one-per-route count is the census's, asserted above.
        rows = self._new_access(before)
        self.assertGreaterEqual(len(rows), len(access._SEAL))
        for _sid, literal, _card, payload in rows:
            text = json.dumps(payload)
            self.assertNotIn(WORDS, text, literal)
            self.assertNotIn(CONTACT, text, literal)
            assert_no_person_data({"payload": text}, [])
        for line in logs.output:
            self.assertNotIn(WORDS, line)
            self.assertNotIn(CONTACT, line)


    def test_W6f_the_notice_page_keeps_its_OWN_seal_and_adds_NO_access(self):
        _card, _notice, _task, token = self._task()
        fetched = len(self._q(
            "SELECT 1 FROM spine.event_staging WHERE tenant_id=%s AND "
            "literal='delivery.page_fetched'", T1))
        before = self._access_ids()
        r = self.client.get(f"/n/{token}")
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(len(self._q(
            "SELECT 1 FROM spine.event_staging WHERE tenant_id=%s AND "
            "literal='delivery.page_fetched'", T1)), fetched + 1)
        self.assertEqual(self._new_access(before), [])


    def test_W9_a_sealed_read_and_its_fold_move_NO_cards_derived_state(self):
        card = self._report()["card_id"]
        self._anchor(card)
        self._sign_in()

        def state():
            return (self.client.get(
                        f"/api/console/cards/{card}/holds").json(),
                    self.client.get(
                        f"/api/console/cards/{card}/late-disposition").json(),
                    self._q("SELECT to_jsonb(c) FROM spine.cards c WHERE "
                            "tenant_id = %s AND card_id = %s", T1, card),
                    [row for row in self.client.get(
                        "/api/console/queue").json()["rows"]
                     if row["card_id"] == card],
                    self.client.get("/api/console/stale").json())
        before = state()
        fold_staging(self.conn, tenant_id=T1)
        self.assertEqual(self.client.get(
            f"/api/console/cards/{card}/export").status_code, 200)
        self.assertEqual(self.client.get(
            f"/api/console/cards/{card}/ledger").status_code, 200)
        self.assertEqual(fold_staging(self.conn, tenant_id=T1)["quarantined"],
                         0)
        self.assertEqual(state(), before)

    # ── W10 · W11 · the member pages ────────────────────────────────────
    def test_W10_a_rendered_page_seals_once_an_outage_page_does_not(
            self):
        rep = self._report()
        before = self._access_ids()
        with mock.patch("packages.spine.api.receipt_door.status",
                        side_effect=psycopg.OperationalError("down")):
            self.assertEqual(
                self.client.get(f"/r/{rep['receipt']}").status_code, 503)
        self.assertEqual(self._new_access(before), [])
        self.assertEqual(self.client.get(f"/r/{rep['receipt']}").status_code,
                         200)
        rows = self._new_access(before)
        self.assertEqual(len(rows), 1)
        payload = rows[0][3]
        self.assertEqual(payload["subjects"], {"report": [rep["report_id"]]})
        self.assertEqual(payload["_actor"],
                         {"type": "system_job", "ref": "receipt_door"})

    def test_W11_a_failed_page_seal_still_RENDERS_the_page_byte_identical(
            self):
        rep = self._report()
        sealed = self.client.get(f"/r/{rep['receipt']}")
        before = self._access_ids()
        with mock.patch.object(access, "stage",
                               side_effect=psycopg.OperationalError("x")), \
                self.assertLogs("packages.spine.access", "WARNING") as logs:
            r = self.client.get(f"/r/{rep['receipt']}")
        self.assertEqual((r.status_code, r.content),
                         (sealed.status_code, sealed.content))
        self.assertEqual(self._new_access(before), [])
        self.assertEqual(len(logs.output), 1)
        for secret in (rep["receipt"], rep["report_id"], WORDS):
            self.assertNotIn(secret, logs.output[0])
        self.assertIn("OperationalError", logs.output[0])


    def test_resolve_and_its_access_record_commit_together(self):
        _card, _notice, task, _token = self._task()
        self._sign_in(self.lenient)
        route = f"/api/console/escalations/{task}/resolve"
        before = self._access_ids()
        with mock.patch.object(access, "stage",
                               side_effect=psycopg.OperationalError("fictional storage failure")):
            result = self.lenient.post(route, json={"reason": "walked the manual path"})
        self.assertEqual(result.status_code, 500)
        self.assertEqual(self._q(
            "SELECT resolved_at FROM spine.restore_reach_tasks WHERE tenant_id = %s "
            "AND task_id = %s", T1, task), [(None,)])
        self.assertEqual(self._new_access(before), [])

        result = self.lenient.post(route, json={"reason": "walked the manual path"})
        self.assertEqual(result.status_code, 200, result.text)
        self.assertEqual(result.json()["resolved_by"], SEAT)
        [row] = self._new_access(before)
        self.assertEqual(row[1], "access.member_view")
        self.assertEqual(row[3]["subjects"]["task"], [task])

    def test_schema_valid_member_refs_seal_without_deadlock_omission_or_raw_staging(self):
        """Schema-valid member_ref tokens (10-digit 2-9, slashes, leading
        underscore, 555-01xx) never deadlock /escalations or /resolve, never
        drop out of subjects/count, and never stage raw member_ref values."""
        from packages.spine.pii import addresses_a_person
        ten_digit = "23456" + "78901"
        fictional_phone = "555-" + "0142"
        dialable_phone = "+12015550142"
        self._sign_in(self.lenient)
        for member_ref in (ten_digit, "sis/42", "_mem42", fictional_phone, dialable_phone):
            with self.subTest(member_ref=member_ref):
                _card, notice, task, _token = self._task(member_ref=member_ref)
                before_get = self._access_ids()
                listed = self.lenient.get("/api/console/escalations")
                self.assertEqual(listed.status_code, 200, listed.text)
                self.assertIn(task, {e["task_id"] for e in listed.json()["escalations"]})
                [(_sid, lit, row_card, payload)] = self._new_access(before_get)
                self.assertEqual((lit, row_card), (access.MEMBER_VIEW, None))
                self.assertIn(task, payload["subjects"].get("task", ()))
                self.assertIn(notice, payload["subjects"].get("notice", ()))
                self.assertNotIn("member_ref", payload["subjects"])
                self.assertEqual(payload["count"],
                                 sum(len(v) for v in payload["subjects"].values()))
                self.assertGreaterEqual(payload["count"], 2)
                raw = json.dumps(payload)
                self.assertNotIn(member_ref, raw)
                self.assertFalse(addresses_a_person(raw))

                before_post = self._access_ids()
                resolved = self.lenient.post(
                    f"/api/console/escalations/{task}/resolve",
                    json={"reason": "reached by manual campus check"})
                self.assertEqual(resolved.status_code, 200, resolved.text)
                self.assertEqual(resolved.json()["task_id"], task)
                [(_sid, lit, row_card, payload)] = self._new_access(before_post)
                self.assertEqual((lit, row_card), (access.MEMBER_VIEW, None))
                self.assertEqual(payload["subjects"],
                                 {"notice": [notice], "task": [task]})
                self.assertEqual(payload["count"], 2)
                raw = json.dumps(payload)
                self.assertNotIn(member_ref, raw)
                self.assertFalse(addresses_a_person(raw))

    def test_ten_digit_operator_handle_seals_across_all_ten_console_person_data_routes(self):
        """A schema-valid 10-digit operator.handle starting 2-9 does not
        false-positive against pii.PHONE on any console person-data route."""
        from packages.spine import record_requests
        tp1 = "00000000-0000-4000-8000-0000000067a2"
        num_shield_seat = "23456" + "78901"
        num_op_seat = "34567" + "89012"
        rel = "access-logging-tp1/v1"
        self.addCleanup(self._set_session_tenant, T1)
        ontology = self._q(
            "SELECT release_id FROM spine.ontology_types "
            "WHERE kind='edge' LIMIT 1")[0][0]
        self._q(
            "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
            "synthetic) VALUES (%s,'access-p1-num','Access Numeric Seat College',"
            "true) ON CONFLICT DO NOTHING", tp1, tenant=tp1)
        for handle, display in (
            (num_shield_seat, "Numeric Shield Seat"),
            (num_op_seat, "Numeric Operational Seat"),
        ):
            self._q(
                "INSERT INTO spine.operators (tenant_id, handle, display_name, "
                "password_hash) VALUES (%s,%s,%s,"
                "crypt(%s,gen_salt('bf'))) ON CONFLICT DO NOTHING",
                tp1, handle, display, PW, tenant=tp1)
        self._q(
            "INSERT INTO spine.operator_roles (tenant_id, handle, role, zone, "
            "granted_by) VALUES (%s,%s,'shield_officer',NULL,'hand:test') "
            "ON CONFLICT DO NOTHING", tp1, num_shield_seat, tenant=tp1)
        self._set_session_tenant(tp1)
        seed_approver(self.conn, tp1, num_op_seat)
        self._q(
            "INSERT INTO spine.releases (release_id, kind, ratified_by, "
            "ratified_at, note) VALUES (%s,'graph','founder (fixture)',"
            "'2026-08-11','numeric seat fixture') ON CONFLICT DO NOTHING",
            rel, tenant=tp1)
        self._q(
            "INSERT INTO spine.graph_releases (tenant_id, release_id, "
            "ontology_release, compiled_from) VALUES (%s,%s,%s,%s) "
            "ON CONFLICT DO NOTHING",
            tp1, rel, ontology,
            '{"source":"synthetic fixture","ingestion_run":"tp1"}',
            tenant=tp1)
        self._q(
            "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
            "ontology_release, node_id, node_type, label, epistemic_class, "
            "provenance) VALUES (%s,%s,%s,'space-tp1-1','space','TP1 Hall',"
            "'asserted_fact','{\"source_document\":\"plan.pdf\"}') "
            "ON CONFLICT DO NOTHING",
            tp1, rel, ontology, tenant=tp1)

        os.environ["SPINE_TENANT_ID"] = tp1
        self.addCleanup(os.environ.__setitem__, "SPINE_TENANT_ID", T1)
        rep = self.client.post("/api/reports", json={
            "reporter_ref": CONTACT,
            "content_text": f"The TP1 Hall lights are out {WORDS} "
                            f"(lamp {next(_LAMP)})."})
        self.assertEqual(rep.json()["disposition"], "admitted", rep.text)
        rep_data = rep.json()
        card = rep_data["card_id"]
        self._anchor(card, tenant=tp1)
        self.client.post(f"/r/{rep_data['receipt']}",
                         data={"why": "The fix did not hold."})
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tp1,))
        record_requests.file_request(
            self.conn, tenant_id=tp1,
            words=f"What does TP1 hold {WORDS}?", tripwire=False)
        _tcard, _notice, task, _tok = self._task(
            member_ref="tp1-member-1", tenant=tp1, release=rel,
            node_id="space-tp1-1", approver_ref=num_op_seat)

        when = (datetime.now(timezone.utc) + timedelta(days=1)).isoformat()
        console_routes = sorted(
            r for r in access._SEAL if " /api/console/" in r)
        self.assertEqual(len(console_routes), 11, console_routes)
        for route in console_routes:
            expected_seat = (
                num_shield_seat
                if route in ("GET /api/console/record-requests",
                             "GET /api/console/retention")
                else num_op_seat
            )
            self._sign_in(self.lenient, handle=expected_seat)
            method, template = route.split(" ", 1)
            path = (template.replace("{card_id}", card)
                    .replace("{task_id}", task))
            kwargs = {}
            if route.endswith("/as-recorded"):
                kwargs["params"] = {"recorded_before": when}
            if method == "POST":
                kwargs["json"] = {"reason": "reached by manual check"}
            with self.subTest(route=route):
                before = self._access_ids(tenant=tp1)
                r = getattr(self.lenient, method.lower())(path, **kwargs)
                self.assertEqual(r.status_code, 200, f"{route}: {r.text}")
                rows = self._new_access(before, tenant=tp1)
                self.assertEqual(len(rows), 1, route)
                _sid, _lit, _rc, payload = rows[0]
                self.assertEqual(payload["seat"], expected_seat, route)
                self.assertEqual(payload["_actor"],
                                 {"type": "human", "ref": expected_seat}, route)


if __name__ == "__main__":
    unittest.main()
