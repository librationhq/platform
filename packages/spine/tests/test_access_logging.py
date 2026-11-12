"""E10.2's access duty, witnessed (`3_Engineering.md:409`).

Failure modes, written before the code (the testing doctrine):
  F1 a route that serves a served person's data returns without its seal;
  F2 a route seals twice, or seals on a refusal;
  F3 a seal carries the data itself (words, a contact) instead of refs;
  F4 a seal fails and the console serves anyway (fail open where it must
     fail closed), or a member's page is withheld (fail closed where it must
     fail open);
  F5 a new route joins the app unclassified, or a classification goes stale;
  F6 a card-tied seal moves a card's derived state;
  F7 the export's seal names the wrong scope (count, tenant, checkpoint).

W1 shape · W2 refusals · W3-W5 the export · W6 the census · W7 the census's
own sabotage · W8 refs only · W9 inertness · W10-W11 the member pages.
"""
import base64
import itertools
import json
import logging
import os
import pathlib
import shutil
import sys
import tempfile
import typing
import unittest
import uuid
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
import pydantic  # noqa: E402

from packages.spine import access  # noqa: E402
from packages.spine.notify.compose import record_approval  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.restore_reach import (  # noqa: E402
    open_restore_reach_tasks)
from packages.spine.pii import assert_no_person_data  # noqa: E402
from packages.spine.proof.verify import verify_export  # noqa: E402
from packages.spine.store.anchor import (  # noqa: E402
    checkpoint_card, local_tsa_signer)
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.test_console_route_guard import (  # noqa: E402
    _resolved)
from packages.spine.tests.test_proof_export import (  # noqa: E402
    _generate_local_tsa)

T1 = db_util.TENANT
#: The end-to-end campus: one card, so `verify_export`'s coverage rule holds.
TX = "00000000-0000-4000-8000-0000000067a1"
SEAT, PW = "dean-rivera", "meridian-sandbox"
#: Sentinels a seal must never carry: words in a report, and the reporter's
#: contact (fictional register, 555-01xx).
WORDS = "zq-sentinel-words-6743"
CONTACT = "+15550177"
MEMBER = "al-member-6743"
RELEASE = "access-logging-graph/v1"
NOW = datetime(2026, 8, 1, 4, 0, tzinfo=timezone.utc)
_LAMP = itertools.count(1)
#: Field names that hold a served person's ref or words. A no_person_data
#: route's response model must carry none of them, at any depth.
PERSON_FIELDS = {"member_ref", "recipient_ref", "reporter_ref",
                 "content_text", "concerns"}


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

    def setUp(self):
        os.environ["SPINE_TENANT_ID"] = T1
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

    def _sign_in(self, client=None):
        client = client or self.client
        client.cookies.clear()
        r = client.post("/api/console/session/login",
                        json={"handle": SEAT, "password": PW})
        self.assertEqual(r.status_code, 200, r.text)

    def _report(self):
        r = self.client.post("/api/reports", json={
            "reporter_ref": CONTACT,
            # Words vary per report: identical words trip the damper's
            # burst tolerance and the report is queued, not admitted.
            "content_text": f"The Access Hall lights are out {WORDS} "
                            f"(lamp {next(_LAMP)})."})
        self.assertEqual(r.json()["disposition"], "admitted", r.text)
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

    def _task(self):
        """An open restore-reach task naming MEMBER: the real assess →
        approve path, one undelivered email row, then the opener."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (T1,))
            card = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, "
                "entity_ref, relation, valid_from, source, as_of, "
                "mirrored_at) VALUES (%s,%s,'space-al-1','residence',%s,"
                "'sis.housing',%s,%s) ON CONFLICT DO NOTHING",
                (T1, MEMBER, NOW - timedelta(days=30),
                 NOW - timedelta(hours=1), NOW))
        drafted = assess_and_draft(self.conn, tenant_id=T1, card_id=card,
                                   entities=["space-al-1"],
                                   owner_ref="ops-lead", now=NOW)
        notice = drafted["notice_id"]
        record_approval(self.conn, tenant_id=T1, notice_id=notice,
                        approver_ref=SEAT, reason="the outage affects it")
        token = self._q(
            "INSERT INTO spine.delivery_projections (tenant_id, notice_id, "
            "recipient_ref, channel, endpoint, state, accepted_at) VALUES "
            "(%s,%s,%s,'email','al@example.edu','dispatched',"
            "now() - interval '61 minutes') RETURNING page_token",
            T1, notice, MEMBER)[0][0]
        opened = open_restore_reach_tasks(self.conn, tenant_id=T1,
                                          notice_id=notice)
        task = next(t for t in opened if t["member_ref"] == MEMBER)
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
            self._task()
            self._sign_in()
            return lambda: c.get("/api/console/escalations"), None, {
                "member_ref": [MEMBER]}
        if route == "POST /api/console/escalations/{task_id}/resolve":
            _card, _n, task, _t = self._task()
            self._sign_in()
            return lambda: c.post(f"/api/console/escalations/{task}/resolve",
                          json={"reason": "reached by phone"}), None, {
                "task": [task], "member_ref": [MEMBER]}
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
            return (lambda: c.get(f"/api/console/cards/{card}/evidence"), None,
                    {"card": [card]})
        if route == "GET /api/console/queue":
            return lambda: c.get("/api/console/queue"), None, {"card": [card]}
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
            human = route.startswith("GET /api/console/") and route not in (
                "GET /api/console/queue",
                "GET /api/console/cards/{card_id}/evidence") or (
                route.startswith("POST /api/console/"))
            actor = ({"type": "human", "ref": SEAT} if human
                     else {"type": "system_job", "ref": scope})
            want = {"literal": literal, "card": card, "scope": scope,
                    "route": route, "actor": actor,
                    "seat": SEAT if human else None}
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

    def test_W2_the_writer_REFUSES_each_breach_and_stages_NOTHING(self):
        # Outside 555-01xx, assembled at run time (test_pii.py's `_asm`), so
        # this source carries no literal the register guard would refuse.
        phone = "".join(("415", "-", "867", "-", "5309"))
        base = {"scope": "s", "route": "r", "purpose": "p", "seat": None,
                "subjects": {}, "count": 0, "at": "t"}
        actor = {"type": "system_job", "ref": "s"}
        card = self._report()["card_id"]
        cases = {
            "content-shaped subject": dict(
                literal=access.MEMBER_VIEW, card_id=None,
                payload={**base, "subjects": {"card": ["the lights are out"]}}),
            "contact-shaped subject": dict(
                literal=access.MEMBER_VIEW, card_id=None,
                payload={**base, "subjects": {"member_ref": [CONTACT]}}),
            "non-fictional value": dict(
                literal=access.MEMBER_VIEW, card_id=None,
                payload={**base, "purpose": f"call {phone}"}),
            "missing scope": dict(
                literal=access.MEMBER_VIEW, card_id=None,
                payload={k: v for k, v in base.items() if k != "scope"}),
            "card-free export": dict(
                literal=access.EXPORT, card_id=None,
                payload={**base, "tenant": T1, "events": 1, "as_of": "k"}),
            "card-tied member view": dict(
                literal=access.MEMBER_VIEW, card_id=card, payload=base),
            "unknown literal": dict(
                literal="access.export_superseded", card_id=card,
                payload=base),
            "an extra key": dict(
                literal=access.MEMBER_VIEW, card_id=None,
                payload={**base, "words": "x"}),
        }
        before = self._access_ids()
        for name, kw in cases.items():
            with self.subTest(name), self.conn.cursor() as cur:
                with self.assertRaises(access.Refused):
                    access.stage(cur, tenant_id=T1, actor=actor, **kw)
        with self.conn.cursor() as cur, self.assertRaises(access.Refused):
            access.seal(cur, "GET /api/console/send-posture", tenant_id=T1,
                        seat=None)
        self.assertEqual(self._new_access(before), [])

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
        for e in bundle["events"]:
            for k in ("canonical_bytes", "prev_hash", "row_hash"):
                e[k] = (None if e[k] is None
                        else base64.b64decode(e[k], validate=True))
        for m in bundle["card_merkle"]:
            m["leaf_hash"] = base64.b64decode(m["leaf_hash"], validate=True)
        for k in bundle["checkpoints"]:
            k["root_hash"] = base64.b64decode(k["root_hash"], validate=True)
        verdict = verify_export(bundle, trusted_ca_pem=self.trusted_ca)
        self.assertTrue(verdict.ok, f"{verdict.failed_layer}: "
                                    f"{verdict.detail}")

    # ── W6 · the census ─────────────────────────────────────────────────
    def test_W6a_every_SERVED_route_is_classified_EXACTLY_once(self):
        rows, unknown = _resolved()
        self.assertEqual(unknown, [], "a mount this census cannot see")
        keys = [k for k, _dep, _shape in rows]
        self.assertEqual(sorted({k for k in keys if keys.count(k) > 1}), [],
                         "a route key is served twice")
        tables = (access._SEAL, access._OWN, access._NONE)
        for i, a in enumerate(tables):
            for b in tables[i + 1:]:
                self.assertEqual(sorted(set(a) & set(b)), [],
                                 "a route is in two classes")
        self.assertEqual(sorted(set(keys) - set(access.ROUTES)), [],
                         "served and unclassified")
        self.assertEqual(sorted(set(access.ROUTES) - set(keys)), [],
                         "classified and not served (stale)")

    def test_W6b_W8_every_PERSON_DATA_route_SEALS_once_with_REFS_only(self):
        """W6's driven census and W8's refs-only check share one drive: the
        seeded report carries WORDS and the reporter's CONTACT, and no
        staged seal and no log record may carry either."""
        before = self._access_ids()
        with self.assertLogs(level="DEBUG") as logs:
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

    def test_W6c_a_REFUSED_person_data_request_seals_NOTHING(self):
        rep = self._report()
        before = self._access_ids()
        absent = "00000000-0000-4000-8000-00000000dead"
        for path in ("/api/console/escalations", "/api/console/appeals",
                     f"/api/console/cards/{rep['card_id']}/ledger",
                     f"/api/console/cards/{rep['card_id']}/export"):
            self.assertEqual(self.client.get(path).status_code, 401, path)
        self._sign_in()
        for path in (f"/api/console/cards/{absent}/ledger",
                     f"/api/console/cards/{absent}/export",
                     f"/api/console/cards/{absent}/late-disposition",
                     f"/api/console/cards/{absent}/ledger/as-recorded"
                     "?recorded_before=2026-01-01T00:00:00%2B00:00"):
            self.assertEqual(self.client.get(path).status_code, 404, path)
        self.assertEqual(self.client.get(
            f"/api/console/cards/{absent}/ledger/as-recorded").status_code,
            422)
        self.assertEqual(self.client.post(
            f"/api/console/escalations/{absent}/resolve",
            json={"reason": "x"}).status_code, 404)
        self.assertEqual(self.client.get("/r/not-a-receipt").status_code, 404)
        self.assertEqual(self.client.post(
            "/r/not-a-receipt", data={"why": "x"}).status_code, 404)
        self.assertEqual(self._new_access(before), [])

    def test_W6d_no_person_data_GETs_serve_NO_sentinel(self):
        rep = self._report()
        self._sign_in()
        filled = {"card_id": rep["card_id"], "artifact_id": str(uuid.uuid4()),
                  "token": str(uuid.uuid4())}
        for route, cls in sorted(access.ROUTES.items()):
            verb, path = route.split(" ", 1)
            if cls != access.NO_PERSON_DATA or verb != "GET":
                continue
            with self.subTest(route):
                r = self.client.get(path.format(**filled),
                                    follow_redirects=False)
                self.assertNotIn(WORDS, r.text)
                self.assertNotIn(CONTACT, r.text)

    def test_W6e_no_person_data_MODELS_carry_no_person_field(self):
        def names(t, seen):
            out = set()
            for a in typing.get_args(t):
                out |= names(a, seen)
            if (isinstance(t, type) and issubclass(t, pydantic.BaseModel)
                    and t not in seen):
                seen.add(t)
                for n, f in t.model_fields.items():
                    out |= {n} | names(f.annotation, seen)
            return out
        for route in self.app.routes:
            for r in (list(route.effective_candidates())
                      if hasattr(route, "effective_candidates") else [route]):
                rm = getattr(r, "response_model", None)
                for verb in getattr(r, "methods", ()) or ():
                    key = f"{verb} {r.path}"
                    if access.ROUTES.get(key) == access.NO_PERSON_DATA:
                        with self.subTest(key):
                            self.assertEqual(
                                sorted(names(rm, set()) & PERSON_FIELDS), [])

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

    # ── W7 · the census bites on each route ─────────────────────────────
    def test_W7_suppressing_ONE_routes_seal_turns_the_census_red_NAMING_it(
            self):
        real = access.seal
        for route in sorted(access._SEAL):
            def skip(cur, r, **kw):
                if r != route:
                    real(cur, r, **kw)
            with self.subTest(route), mock.patch.object(access, "seal", skip):
                failures = self._census_failures([route])
                self.assertTrue(any(f.startswith(route) for f in failures),
                                f"{route} unsealed and the census is green")

    # ── W9 · inertness ──────────────────────────────────────────────────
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
    def test_W10_a_rendered_page_seals_ONCE_a_refused_or_outage_page_NONE(
            self):
        rep = self._report()
        before = self._access_ids()
        with mock.patch("packages.spine.api.receipt_door.status",
                        side_effect=psycopg.OperationalError("down")):
            self.assertEqual(
                self.client.get(f"/r/{rep['receipt']}").status_code, 503)
        self.assertEqual(self.client.get("/r/forged").status_code, 404)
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


if __name__ == "__main__":
    unittest.main()
