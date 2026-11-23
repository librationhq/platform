"""The attack on the access records, brought from #646 (round one, at
cbcba27f) to its successor #702 (round two, at 5ba791e6, composed on main
d7cc3b2e).

Each test drives the public entries against a fictional database. B1, B2
and B3 were round one's BLOCKING tests and are kept as the witnesses of
their cures: they pass on this commit (B1 with the anchor REHEARSAL.md now
documents). The OPEN tests are documented expected failures in main's form
(`road/expected_failures.py`): each names the issue the pull request's
papers give it, what it waits for and the paths that would bring it about.
O6, O7 and O8 are new in round two; round two's review was finished by the
fallback reviewer that took it over whole, which re-ran every test here.
"""
import itertools
import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
import uuid
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.notify.compose import record_approval  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.restore_reach import (  # noqa: E402
    open_restore_reach_tasks)
from packages.spine.store.anchor import (  # noqa: E402
    checkpoint_card, checkpoint_tenant, local_tsa_signer)
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.test_proof_export import (  # noqa: E402
    _generate_local_tsa)

T1 = db_util.TENANT
SEAT, PW = "dean-rivera", "meridian-sandbox"
RELEASE = "attack-646-graph/v1"
NOW = datetime(2026, 8, 1, 4, 0, tzinfo=timezone.utc)
_LAMP = itertools.count(1)
#: The published verifier a stranger runs: no database, none of our code.
VERIFIER = (pathlib.Path(__file__).resolve().parents[3]
            / "verifier/verify_libration_export.py")


class AccessRecordsAttack(unittest.TestCase):
    maxDiff = None

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = T1
        os.environ["SPINE_SESSION_SECRET"] = "test-session-secret"
        from fastapi.testclient import TestClient

        from packages.spine.api.app import app
        cls.client = TestClient(app)
        cls.lenient = TestClient(app, raise_server_exceptions=False)
        #: a caller who never signs in
        cls.anon = TestClient(app, raise_server_exceptions=False)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.tsa_dir = tempfile.mkdtemp(prefix="libration-attack-646-tsa-")
        _generate_local_tsa(cls.tsa_dir)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
            cur.execute("SELECT release_id FROM spine.ontology_types "
                        "WHERE kind='edge' LIMIT 1")
            ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s,'graph','founder (fixture)',"
                "'2026-08-11','the attack campus')", (RELEASE,))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,%s)",
                (T1, RELEASE, ontology,
                 '{"source":"synthetic fixture","ingestion_run":"a646"}'))
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, "
                "epistemic_class, provenance) VALUES (%s,%s,%s,"
                "'space-a646-1','space','Attack Hall','asserted_fact',"
                "'{\"source_document\":\"plan.pdf\"}')",
                (T1, RELEASE, ontology))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        shutil.rmtree(cls.tsa_dir, ignore_errors=True)
        db_util.stop_db()

    def setUp(self):
        os.environ["SPINE_TENANT_ID"] = T1
        for client in (self.client, self.lenient, self.anon):
            client.cookies.clear()
        from packages.spine.intake import damper
        self.enterContext(mock.patch.dict(
            damper.ADMISSION, {"unverified_per_window": 500}))

    # ── fixtures (the shapes of test_access_logging's own) ──────────────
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
            "reporter_ref": "+15550177",
            "content_text": f"The Attack Hall lights are out "
                            f"(lamp {next(_LAMP)})."})
        self.assertEqual(r.json()["disposition"], "admitted", r.text)
        fold_staging(self.conn, tenant_id=T1)
        return r.json()

    def _campus(self, tenant, slug):
        """A fictional campus of its own, one card with one sealed act and
        the seat, so its chain is exactly what the test puts in it."""
        self._q("INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s,%s,'Attack College',true) "
                "ON CONFLICT DO NOTHING", tenant, slug, tenant=tenant)
        card = str(self._q("INSERT INTO spine.cards (tenant_id, base) VALUES "
                           "(%s,'triaged') RETURNING card_id", tenant,
                           tenant=tenant)[0][0])
        self._q("INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) VALUES (%s,%s,'notice.approved',%s)",
                tenant, card, json.dumps({"notice_id": "n-1", "_actor": {
                    "type": "human", "ref": SEAT}}), tenant=tenant)
        self._q("INSERT INTO spine.operators (tenant_id, handle, "
                "display_name, password_hash) VALUES (%s,%s,'Dean Rivera',"
                "crypt(%s,gen_salt('bf'))) ON CONFLICT DO NOTHING",
                tenant, SEAT, PW, tenant=tenant)
        os.environ["SPINE_TENANT_ID"] = tenant
        self.addCleanup(os.environ.__setitem__, "SPINE_TENANT_ID", T1)
        return card

    def _hand_anchor(self, card, tenant=T1):
        """REHEARSAL.md's own python and the oracle's step 10
        (`test_full_loop_rehearsal.py`) as they stand since #702: fold, then
        `checkpoint_card`, then `checkpoint_tenant`."""
        conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(conn.close)
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                        (tenant,))
        fold_staging(conn, tenant_id=tenant)
        sign = local_tsa_signer(self.tsa_dir)
        checkpoint_card(conn, tenant_id=tenant, card_id=card, sign=sign)
        checkpoint_tenant(conn, tenant_id=tenant, sign=sign)

    def _task(self, member):
        """An open restore-reach task naming `member`: assess, approve, one
        undelivered email row, then the opener."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (T1,))
            card = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, "
                "entity_ref, relation, valid_from, source, as_of, "
                "mirrored_at) VALUES (%s,%s,'space-a646-1','residence',%s,"
                "'sis.housing',%s,%s) ON CONFLICT DO NOTHING",
                (T1, member, NOW - timedelta(days=30),
                 NOW - timedelta(hours=1), NOW))
        notice = assess_and_draft(self.conn, tenant_id=T1, card_id=card,
                                  entities=["space-a646-1"],
                                  owner_ref="ops-lead", now=NOW)["notice_id"]
        record_approval(self.conn, tenant_id=T1, notice_id=notice,
                        approver_ref=SEAT, reason="the outage affects it")
        self._q(
            "INSERT INTO spine.delivery_projections (tenant_id, notice_id, "
            "recipient_ref, channel, endpoint, state, accepted_at) VALUES "
            "(%s,%s,%s,'email','a646@example.edu','dispatched',"
            "now() - interval '61 minutes')", T1, notice, member)
        opened = open_restore_reach_tasks(self.conn, tenant_id=T1,
                                          notice_id=notice)
        return next(t for t in opened if t["member_ref"] == member)["task_id"]

    def _verdict(self, bundle):
        """The stranger's verdict on the bytes the export route served."""
        with tempfile.TemporaryDirectory(prefix="attack-646-proof-") as d:
            file = pathlib.Path(d) / "proof.json"
            file.write_text(json.dumps(bundle), encoding="utf8")
            return subprocess.run(
                [sys.executable, str(VERIFIER), str(file), "--ca",
                 os.path.join(self.tsa_dir, "ca.crt")],
                capture_output=True, text=True, timeout=60)

    # ── round one's BLOCKING tests, kept as the witnesses of their cures ─
    def test_B1_the_hand_anchored_proof_stays_GREEN_after_a_gated_read(self):
        """Finding 1's witness (BLOCKING at cbcba27f; cured at 5ba791e6). A
        campus anchored the way REHEARSAL.md and the oracle's step 10 anchor
        it exports GREEN; a witnessed seat reads the card's ledger once; the
        same anchor runs again; the export must still be GREEN for a
        stranger. In round one the documented anchor was fold then
        `checkpoint_card`, no checkpoint could cover the read's card-free
        `access.member_view`, and the export was RED [coverage]. The
        document and the oracle now sign the tenant checkpoint too
        (`_hand_anchor` follows them), which is the cure. The worker's leg
        of the same fault is O5."""
        card = self._campus("00000000-0000-4000-8000-0000000646a1",
                            "attack-646-b1")
        tenant = os.environ["SPINE_TENANT_ID"]
        self._hand_anchor(card, tenant=tenant)
        self._sign_in()
        first = self.client.get(f"/api/console/cards/{card}/export")
        self.assertEqual(first.status_code, 200, first.text)
        control = self._verdict(first.json())
        self.assertEqual(control.returncode, 0,
                         "the control is not GREEN: " + control.stdout)
        self.assertEqual(self.client.get(
            f"/api/console/cards/{card}/ledger").status_code, 200)
        self._hand_anchor(card, tenant=tenant)
        served = self.client.get(f"/api/console/cards/{card}/export")
        self.assertEqual(served.status_code, 200, served.text)
        verdict = self._verdict(served.json())
        self.assertEqual(
            verdict.returncode, 0,
            "one gated read of the card's ledger turned the campus's proof "
            "RED for a stranger, with nothing rewritten: " + verdict.stdout)

    def test_B2_her_status_page_served_on_a_422_leaves_its_record(self):
        """Finding 4's witness (BLOCKING at cbcba27f; cured at 5ba791e6).
        `access.py` says every response that hands a served person's data
        to a human stages one row. A POST to her receipt with no words
        answers 422 and carries her whole status page, byte for byte the
        page a GET serves; in round one it staged nothing, so whoever held
        her link read her status as often as they liked and the access
        record showed no read. `api/app.py::_served_receipt_page` now seals
        every status page the route serves."""
        rep = self._report()
        page = self.client.get(f"/r/{rep['receipt']}")
        self.assertEqual(page.status_code, 200, page.text)
        before = self._access_ids()
        again = self.client.post(f"/r/{rep['receipt']}", data={"why": ""})
        self.assertEqual(
            (again.status_code, again.content), (422, page.content),
            "the control moved: the refused contest no longer carries her "
            "status page, so this test proves nothing")
        self.assertEqual(
            len(self._new_access(before)), 1,
            "her status page left the building on a 422 and no access "
            "record says anyone read it")

    def test_B3_the_ledger_names_the_seat_that_exported(self):
        """Finding 5's witness (BLOCKING on round one's composition with
        main; cured at 5ba791e6, which is composed on main). The export's
        own record is the one access record a card's ledger shows. Main's
        #675 serves a human act's actor only when `console/ledger.py`
        classifies its literal; round one's change classified neither
        literal it seals, so the ledger served the export's record with
        `actor_ref` null and `actor_kind` `unclassified`. Both now sit in
        `console/ledger.py::SEAT_ACT_LITERALS`, and the ledger names the
        seat that exported."""
        card = self._campus("00000000-0000-4000-8000-0000000646a3",
                            "attack-646-b3")
        tenant = os.environ["SPINE_TENANT_ID"]
        self._hand_anchor(card, tenant=tenant)
        self._sign_in()
        self.assertEqual(self.client.get(
            f"/api/console/cards/{card}/export").status_code, 200)
        conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(conn.close)
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                        (tenant,))
        fold_staging(conn, tenant_id=tenant)
        ledger = self.client.get(f"/api/console/cards/{card}/ledger").json()
        [record] = [e for e in ledger["entries"]
                    if e["literal"] == "access.export_generated"]
        self.assertEqual(
            record["actor_ref"], SEAT,
            "the card's ledger shows that its proof was exported and does "
            "not say by whom")

    # ── OPEN: documented expected failures ──────────────────────────────
    @unittest.expectedFailure
    def test_O1_a_ten_digit_member_reference_leaves_the_unreached_queue_up(
            self):
        """OPEN (finding 6; the pull request's papers keep it under #618 as
        "references that require private representation"). A campus whose
        roster keys members by a bare ten-digit number starting 2 to 9: the
        memberships mirror's own CHECK admits it (`^[!-~]{1,64}$`), the
        fictional campus uses words, and nobody has said such a roster is
        supported. One such member with an open restore-reach task makes
        `access.stage` refuse the seal as a telephone number, so GET
        /api/console/escalations answers 500 for every seat and the task
        can never be resolved: the read itself, without the seal, serves
        the list. Fault: `access.py:322-323`, reached from
        `api/console_api.py:712` and `:2359`.
        EXPECTED_FAILURE: #618, a member reference shaped like a telephone number (a bare ten-digit run starting 2 to 9) is recorded without refusing the read, or such a roster is refused where it is mirrored, so one unreached member cannot take the unreached queue from every seat
        EXPECTED_FAILURE_PATH: packages/spine/access.py
        EXPECTED_FAILURE_PATH: packages/spine/pii.py
        EXPECTED_FAILURE_PATH: packages/spine/api/console_api.py
        EXPECTED_FAILURE_PATH: db/fixtures/FICTIONAL_CAMPUS_REGISTRY.md
        """
        # built, never written: the tree's own register scan refuses a bare
        # ten-digit run in source, which is the over-refusal under test
        task = self._task(str(9 * 10 ** 9 + 12345))
        self.addCleanup(
            self._q, "UPDATE spine.restore_reach_tasks SET resolved_at = "
            "now(), resolved_by = 'attack-646', resolved_reason = 'cleanup' "
            "WHERE tenant_id = %s AND task_id = %s AND resolved_at IS NULL",
            T1, task)
        self._sign_in(self.lenient)
        listed = self.lenient.get("/api/console/escalations")
        self.assertEqual(
            listed.status_code, 200,
            "one unreached member's reference took the whole unreached "
            "queue away from every seat")
        closed = self.lenient.post(
            f"/api/console/escalations/{task}/resolve",
            json={"reason": "reached by phone"})
        self.assertEqual(closed.status_code, 200, closed.text)

    @unittest.expectedFailure
    def test_O2_an_evidence_read_that_serves_nothing_records_no_read(self):
        """OPEN (finding 8; the pull request's papers keep it under #618 as
        "the meaning of an empty read"). A caller of the open evidence read
        (no session, the posture Q-13 declares) asks for a card that does
        not exist on the campus. The answer is `[]` and the staged record
        names that card as one subject read, so the access record says a
        read of a card happened where nothing of anyone was served, at any
        id a stranger chooses. Fault: `api/app.py:828-830`.
        EXPECTED_FAILURE: #618, an evidence read that serves nothing either stages no access record or stages one that says nothing was served, so the record never names a card nobody was shown
        EXPECTED_FAILURE_PATH: packages/spine/api/app.py
        EXPECTED_FAILURE_PATH: packages/spine/access.py
        EXPECTED_FAILURE_PATH: packages/spine/console/queue.py
        """
        ghost = str(uuid.uuid4())
        before = self._access_ids()
        answered = self.anon.get(f"/api/console/cards/{ghost}/evidence")
        self.assertEqual((answered.status_code, answered.json()), (200, []))
        self.assertEqual(
            [(r[3]["subjects"], r[3]["count"])
             for r in self._new_access(before)], [],
            "a read that served nothing left a record of a card read")

    @unittest.expectedFailure
    def test_O3_sessionless_reads_do_not_each_add_a_permanent_event(self):
        """OPEN (finding 9; the pull request's papers give it to #534,
        "durable read volume and session posture"). The open queue and
        evidence reads take no session (Q-13, the Phase-1-local posture);
        since this change each such GET adds one event to the campus's
        append-only, signed chain, which every ledger read walks whole and
        every export carries whole, and which nothing can shorten. Reports
        are damped at the door (20 a minute a campus); these writes are
        not, and the change brings no bound of any kind (any bound passes
        this test). Measured in round two, one caller, one request after
        another through her receipt page (O7, the same writer): 75 a
        second; each of its records 392 canonical bytes, an 856-byte event
        row and a 432-byte staged copy that is also kept (a queue read's
        record grows with the cards it lists); with 50,000 in the chain
        every export is 55 MB and every ledger read 0.61 s (0.02 s before),
        with 100,000 111 MB and 1.34 s. Under the application's own role
        these two reads answer 500 before any seal (older than the change),
        so this leg is live on the owner's connection, O7's everywhere.
        Fault: `api/app.py:793` and `:828`.
        EXPECTED_FAILURE: #534, the two console reads open to a caller with no session are witnessed like the others, or what such a caller can add to the campus's permanent chain is bounded as the report door's is, before anyone but the campus's own staff can reach them
        EXPECTED_FAILURE_PATH: packages/spine/api/app.py
        EXPECTED_FAILURE_PATH: packages/spine/access.py
        EXPECTED_FAILURE_PATH: packages/spine/api/session.py
        EXPECTED_FAILURE_PATH: packages/spine/intake/damper.py
        EXPECTED_FAILURE_PATH: infra/apprunner.tf
        EXPECTED_FAILURE_PATH: .github/workflows/deploy-gate-a.yml
        """
        self._report()
        fold_staging(self.conn, tenant_id=T1)
        chain = self._q("SELECT count(*) FROM spine.events WHERE tenant_id "
                        "= %s", T1)[0][0]
        asked = 40
        for _ in range(asked):
            # whatever it answers: a gate (401) and a bound both cure this
            self.anon.get("/api/console/queue")
        fold_staging(self.conn, tenant_id=T1)
        grown = self._q("SELECT count(*) FROM spine.events WHERE tenant_id "
                        "= %s", T1)[0][0] - chain
        self.assertLess(
            grown, asked,
            f"{asked} requests from nobody added {grown} permanent events "
            "to the campus's sealed chain")

    @unittest.expectedFailure
    def test_O7_one_receipt_holder_does_not_add_a_permanent_event_a_view(
            self):
        """OPEN (finding 9's second leg, new in round two; the pull
        request's papers give "durable read volume" to #534). Gating the
        two console reads does not close finding 9: her receipt page is
        public by ruling 144 (whoever holds the link, any day), anyone gets
        a receipt by filing one report, and every view of that page, the
        422 included since #702, adds one event to the campus's permanent
        chain. Forty views by one holder, forty events; nothing bounds it
        (any bound passes this test), and it works under the application's
        own database role (run in round two; O3 has the measured sizes and
        costs). Fault: `api/app.py:606`.
        EXPECTED_FAILURE: #534, what one receipt's holder can add to the campus's permanent chain by viewing her own page is bounded (one record a window, a count, or a record kept outside the chain), before anyone but the campus's own staff can reach the door
        EXPECTED_FAILURE_PATH: packages/spine/api/app.py
        EXPECTED_FAILURE_PATH: packages/spine/access.py
        EXPECTED_FAILURE_PATH: packages/spine/api/receipt_door.py
        EXPECTED_FAILURE_PATH: infra/apprunner.tf
        EXPECTED_FAILURE_PATH: .github/workflows/deploy-gate-a.yml
        """
        receipt = self._report()["receipt"]
        fold_staging(self.conn, tenant_id=T1)
        chain = self._q("SELECT count(*) FROM spine.events WHERE tenant_id "
                        "= %s", T1)[0][0]
        asked = 40
        for _ in range(asked):
            self.assertEqual(self.anon.get(f"/r/{receipt}").status_code, 200)
        fold_staging(self.conn, tenant_id=T1)
        grown = self._q("SELECT count(*) FROM spine.events WHERE tenant_id "
                        "= %s", T1)[0][0] - chain
        self.assertLess(
            grown, asked,
            f"{asked} views of one receipt page added {grown} permanent "
            "events to the campus's sealed chain")

    @unittest.expectedFailure
    def test_O4_the_applications_role_cannot_keep_a_read_out_of_the_chain(
            self):
        """OPEN (finding 10; the pull request's papers keep it under #618 as
        "the existing staging-role hardening"; migration 0131's own header
        names the work FOLD-ROLE-1, ruling 262: the fold under its own
        role). A fault that was there before this change, which neither
        touches it nor makes it newly reachable: the application's role may
        flip `folded` on an unfolded staged row (0131's HIDE), and the fold
        then never seals it. Since this change it reaches the access
        record: rewriting and deleting one are refused (run: 23514
        `staging_rows_are_kept`, 42501), hiding one is admitted, and the
        chain and every export then show no read.
        EXPECTED_FAILURE: #618, the staging guard admits the flip of `folded` only when an event or a quarantine row names the staged row, or the fold runs under its own role with the chain closed to the application's (FOLD-ROLE-1, ruling 262)
        EXPECTED_FAILURE_PATH: packages/spine/store/fold.py
        EXPECTED_FAILURE_PATH: packages/spine/access.py
        """
        card = self._report()["card_id"]
        self._sign_in()
        before = self._access_ids()
        self.assertEqual(self.client.get(
            f"/api/console/cards/{card}/ledger").status_code, 200)
        [(staged, _literal, _card, payload)] = self._new_access(before)
        with psycopg.connect(db_util.DSN, autocommit=True) as app:
            app.execute("SET ROLE spine_app")
            app.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
            try:
                app.execute(
                    "UPDATE spine.event_staging SET folded = true WHERE "
                    "tenant_id = %s AND staging_id = %s", (T1, staged))
            except psycopg.Error:
                pass  # refused: the record cannot be hidden
        fold_staging(self.conn, tenant_id=T1)
        self.assertEqual(
            self._q("SELECT count(*) FROM spine.events WHERE tenant_id = %s "
                    "AND literal = 'access.member_view' AND actor_ref = %s "
                    "AND payload->>'at' = %s", T1, SEAT, payload["at"]),
            [(1,)],
            "the application's role kept a witnessed read out of the chain")

    @unittest.expectedFailure
    def test_O5_a_read_while_the_authority_is_down_keeps_the_proof_GREEN(
            self):
        """OPEN (finding 7; the pull request's papers give it to #720, "the
        interval before a new checkpoint is verifiable"). The timestamp
        authority refuses or loses a signature while the worker runs (no
        real authority is wired; the local one never refuses). B1's fault
        under the worker's own beat, which #702 does not touch: before the
        change a campus on which nobody acted kept a GREEN export through
        such an outage, because nothing moved its chain; now one witnessed
        read folds a card-free event the refused tenant signature cannot
        cover, and every export of the campus is RED for a stranger until
        the authority signs again. Fault: `api/console_api.py:967`.
        EXPECTED_FAILURE: #720, an export served while a tenant checkpoint is owed stays verifiable (it carries the chain as of the last verified checkpoint, or the verifier names the events past it as pending and not as a failure)
        EXPECTED_FAILURE_PATH: packages/spine/worker.py
        EXPECTED_FAILURE_PATH: packages/spine/store/anchor.py
        EXPECTED_FAILURE_PATH: packages/spine/proof/export.py
        EXPECTED_FAILURE_PATH: packages/spine/proof/verify.py
        EXPECTED_FAILURE_PATH: verifier/verify_libration_export.py
        EXPECTED_FAILURE_PATH: packages/spine/api/console_api.py
        """
        from packages.spine import worker
        card = self._campus("00000000-0000-4000-8000-0000000646a5",
                            "attack-646-o5")
        tenant = os.environ["SPINE_TENANT_ID"]
        conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(conn.close)
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                        (tenant,))
        sign = local_tsa_signer(self.tsa_dir)
        with open(os.path.join(self.tsa_dir, "ca.crt"), "rb") as f:
            pinned = f.read()

        def down(_query):
            raise ValueError("the fictional authority is down")

        def export():
            """The bundle the route serves, its own record left out so the
            only thing that moves the chain here is the read under test."""
            from packages.spine import access
            with mock.patch.object(access, "seal"):
                served = self.client.get(f"/api/console/cards/{card}/export")
            self.assertEqual(served.status_code, 200, served.text)
            return self._verdict(served.json())

        worker.beat(conn, tenant_id=tenant, sign=sign, trusted_ca_pem=pinned)
        self._sign_in()
        quiet = worker.beat(conn, tenant_id=tenant, sign=down,
                            trusted_ca_pem=pinned)
        self.assertEqual(quiet["errors"], {}, "the control beat owed a "
                         "signature: the campus was not quiet")
        self.assertEqual(export().returncode, 0,
                         "the control is not GREEN while the authority is "
                         "down and nobody has read anything")
        self.assertEqual(self.client.get(
            f"/api/console/cards/{card}/ledger").status_code, 200)
        worker.beat(conn, tenant_id=tenant, sign=down, trusted_ca_pem=pinned)
        verdict = export()
        self.assertEqual(
            verdict.returncode, 0,
            "with the authority down, one witnessed read turned the "
            "campus's proof RED for a stranger: " + verdict.stdout)

    @unittest.expectedFailure
    def test_O8_an_export_while_the_authority_is_down_keeps_the_next_GREEN(
            self):
        """OPEN (finding 7's second leg, new in round two; the pull
        request's papers give "the interval before a new checkpoint is
        verifiable" to #720). The export's own record is card-tied
        (`access.export_generated` names the exported card), so while the
        timestamp authority refuses, the worker folds it under the card and
        cannot anchor it, and the card's next export is RED for a stranger
        at MERKLE ("a stored leaf does not equal ..."), the words of a
        tampered leaf. Before the change an export moved nothing and the
        next one stayed GREEN. No real authority is wired; the local one
        never refuses. Fault: `api/console_api.py:1739-1749`, under
        `worker.py`'s chain organ.
        EXPECTED_FAILURE: #720, an export served while a card or tenant checkpoint is owed stays verifiable (it carries the chain as of the last verified checkpoint, or the verifier names the events past it as pending and not as a failure)
        EXPECTED_FAILURE_PATH: packages/spine/worker.py
        EXPECTED_FAILURE_PATH: packages/spine/store/anchor.py
        EXPECTED_FAILURE_PATH: packages/spine/proof/export.py
        EXPECTED_FAILURE_PATH: packages/spine/proof/verify.py
        EXPECTED_FAILURE_PATH: verifier/verify_libration_export.py
        EXPECTED_FAILURE_PATH: packages/spine/api/console_api.py
        """
        from packages.spine import worker
        card = self._campus("00000000-0000-4000-8000-0000000646a8",
                            "attack-646-o8")
        tenant = os.environ["SPINE_TENANT_ID"]
        conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(conn.close)
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                        (tenant,))
        sign = local_tsa_signer(self.tsa_dir)
        with open(os.path.join(self.tsa_dir, "ca.crt"), "rb") as f:
            pinned = f.read()

        def down(_query):
            raise ValueError("the fictional authority is down")

        worker.beat(conn, tenant_id=tenant, sign=sign, trusted_ca_pem=pinned)
        quiet = worker.beat(conn, tenant_id=tenant, sign=down,
                            trusted_ca_pem=pinned)
        self.assertEqual(quiet["errors"], {}, "the control beat owed a "
                         "signature: the campus was not quiet")
        self._sign_in()
        first = self.client.get(f"/api/console/cards/{card}/export")
        self.assertEqual(first.status_code, 200, first.text)
        self.assertEqual(self._verdict(first.json()).returncode, 0,
                         "the control is not GREEN while the authority is "
                         "down and nobody has exported anything")
        worker.beat(conn, tenant_id=tenant, sign=down, trusted_ca_pem=pinned)
        served = self.client.get(f"/api/console/cards/{card}/export")
        self.assertEqual(served.status_code, 200, served.text)
        verdict = self._verdict(served.json())
        self.assertEqual(
            verdict.returncode, 0,
            "with the authority down, one export turned the card's next "
            "proof RED for a stranger: " + verdict.stdout)

    @unittest.expectedFailure
    def test_O6_her_page_is_answered_while_its_seal_waits_on_a_lock(self):
        """OPEN (finding 11, new in round two; no owning issue yet). The
        receipt page stages its access record before it answers
        (`api/app.py::_served_receipt_page`, `access.py::seal_page`), on a
        connection with no timeout of any kind. A write that FAILS leaves
        her page served (run in both rounds). A write that WAITS holds her
        page for as long as the wait lasts, though her status was already
        read: here a second session keeps the campus's tenant row FOR
        UPDATE, as `triage/handoff.py`'s ratify and revoke do, and the
        seal's foreign-key check waits behind it. With the product's own
        writers that lock is short; it grows with any transaction on the
        campus's row that stays open. The pull request says the member's
        receipt remains available through an audit-store outage: true of a
        store that refuses, not of one that stalls.
        EXPECTED_FAILURE: no owning issue yet, the receipt page's access record cannot hold her page: its write is bounded by a timeout or made after the answer, so a held lock on the campus's row or on staging never keeps her status from her
        EXPECTED_FAILURE_PATH: packages/spine/access.py
        EXPECTED_FAILURE_PATH: packages/spine/api/app.py
        EXPECTED_FAILURE_PATH: packages/spine/triage/handoff.py
        """
        from fastapi.testclient import TestClient

        from packages.spine.api.app import app
        receipt = self._report()["receipt"]
        self.assertEqual(self.client.get(f"/r/{receipt}").status_code, 200,
                         "the control: her page is served")
        held = psycopg.connect(db_util.DSN)
        with held.cursor() as cur:
            cur.execute("SELECT 1 FROM spine.tenants WHERE tenant_id = %s "
                        "FOR UPDATE", (T1,))
        answered = []
        reader = threading.Thread(target=lambda: answered.append(
            TestClient(app, raise_server_exceptions=False).get(
                f"/r/{receipt}").status_code))
        reader.start()
        try:
            # until she is answered, or her page is seen parked on its seal
            parked = False
            while reader.is_alive() and not parked:
                parked = self._q(
                    "SELECT count(*) FROM pg_stat_activity WHERE "
                    "wait_event_type = 'Lock' AND query LIKE "
                    "'%%INSERT INTO spine.event_staging%%'")[0][0] > 0
                reader.join(0.05)
            # parked: the lock is still held; a bounded write lets go of her
            reader.join(10)
            held_her = reader.is_alive()
        finally:
            held.rollback()
            held.close()
            reader.join(30)
        self.assertEqual(answered, [200])
        self.assertFalse(
            held_her, "her status, already read, was kept from her for as "
            "long as another session held the campus's row")


if __name__ == "__main__":
    unittest.main()
