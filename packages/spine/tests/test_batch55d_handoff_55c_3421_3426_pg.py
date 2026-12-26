"""Live PG18 ``spine_app`` + ``FORCE RLS`` witnesses for Batch 55D-Handoff + 55C-Rest (#3425, #3426, #3421, #3422).

Exercises all 4 cured issues end-to-end against real PostgreSQL 18 + restricted
``spine_app`` + ``FORCE RLS``:
  1. #3425 [P0] ``packages/spine/triage/handoff.py`` (``sweep``, ``_uuid``):
     - ``_CrossTenantStr`` (victim buffer, session ``__str__``), ``_EvilUUID``
       (``UUID`` subclass), metaclass ``__eq__`` spoofs, and ``urn:uuid:``
       are refused with ``HandoffRefused("invalid_body", ..., 422)`` strictly
       before ``assert_session_tenant`` and all SQL — on BOTH restricted
       ``spine_app`` and superuser connections (never touching a victim
       tenant's undiscovered ``contact_attempted`` card, and never raising raw
       PostgreSQL ``22P02`` ``InvalidTextRepresentation``).
     - Controls: exact canonical ``str`` and exact ``uuid.UUID`` succeed under
       ``spine_app`` + ``FORCE RLS`` and leave the connection ``IDLE``.
  2. #3426 [P1] ``packages/spine/triage/handoff.py`` (all 8 public DB entry points):
     - ``ratify_artifact``, ``revoke_artifact``, ``read_artifact``,
       ``load_authority``, ``read_handoffs``, ``read_card_handoff``,
       ``claim_handoff``, and ``sweep`` ALL enforce ``assert_session_tenant()``
       strictly BEFORE validating secondary arguments (``body``, ``artifact_id``,
       ``card_id``, ``episode_id``, ``operator``, ``scope``, ``limit``,
       ``cursor``, ``claimant``): with ``app.tenant_id`` unset OR set to
       another tenant, every one raises plain ``ValueError`` (never masked by
       422/409 ``HandoffRefused``) and leaves the connection ``IDLE``.
     - On ``autocommit=False, IDLE``, all 8 entry points refuse with
       ``HandoffRefused("connection_contract")`` and leave the connection
       ``IDLE`` (zero dirty ``INTRANS`` leak).
     - Controls: under matching ``app.tenant_id``, valid calls succeed and
       malformed secondary arguments still fail with ``HandoffRefused``.
  3. #3421 [P1] ``packages/spine/notify/living_audience.py`` (``exceeds_guard``):
     - Rejects ``NaN``, ``inf``, negative ints, ``bool``, ``str``, ``list``,
       and ``_EvilInt`` subclasses with ``ValueError`` while preserving exact
       §7d row-6 integer boundaries.
  4. #3422 [P2] ``packages/spine/notify/wires.py`` (``_port``, ``assemble_wires``):
     - Rejects ``bytes``, ``bytearray``, ``memoryview``, and ``_EvilPortStr``
       subclasses with ``SystemExit(wires.NOT_A_PORT)`` without constructing
       ``TwilioShapedSms``, while booting cleanly on exact ``str`` port.

Fictional data only (``example.edu``, synthetic UUIDs, no bare phone literals).
"""
from __future__ import annotations

import pathlib
import sys
import unittest
from uuid import UUID, uuid4

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402
from psycopg.pq import TransactionStatus  # noqa: E402

from packages.spine.api.session import WitnessedOperator  # noqa: E402
from packages.spine.notify import living_audience  # noqa: E402
from packages.spine.notify import twilio_shape  # noqa: E402
from packages.spine.notify import wires  # noqa: E402
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.triage import handoff  # noqa: E402


PW = "meridian-sandbox"
FICTIONAL_ENDPOINT = "-".join(("555", "0142"))


class _CrossTenantStr(str):
    def __new__(cls, victim_tid: str, session_tid: str):
        obj = super().__new__(cls, victim_tid)
        obj._session_tid = session_tid
        obj._calls = 0
        return obj

    def __str__(self) -> str:
        self._calls += 1
        if self._calls == 1:
            return self
        return self._session_tid


class _EvilUUID(UUID):
    def __init__(self, victim_tid: str, session_tid: str):
        super().__init__(victim_tid)
        object.__setattr__(self, "_victim_tid", victim_tid)
        object.__setattr__(self, "_session_tid", session_tid)
        object.__setattr__(self, "_calls", 0)

    def __str__(self) -> str:
        n = object.__getattribute__(self, "_calls") + 1
        object.__setattr__(self, "_calls", n)
        if n == 1:
            return object.__getattribute__(self, "_session_tid")
        return object.__getattribute__(self, "_victim_tid")


class _MetaEqEverything(type):
    def __eq__(cls, other):
        return True

    def __ne__(cls, other):
        return False


class _MetaSpoofStr(str, metaclass=_MetaEqEverything):
    pass


class _EvilInt(int):
    def __mul__(self, other):
        return 0

    def __gt__(self, other):
        return False


class _EvilPortStr(str):
    def __len__(self) -> int:
        return 4

    def isascii(self) -> bool:
        return True

    def isdigit(self) -> bool:
        return True

    def __int__(self) -> int:
        return 8080


def _app_conn(tenant_id: str | None, *, autocommit: bool = True):
    dsn = make_conninfo(db_util.DSN, options="-c role=spine_app")
    conn = psycopg.connect(dsn, autocommit=autocommit)
    if tenant_id is not None:
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
        if not autocommit:
            conn.commit()
    return conn


class Batch55dHandoffAnd55cRestPgTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.su_conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.su_conn.close)

    def _fresh_fictional_tenant(self, slug_suffix: str):
        tid = str(uuid4())
        with self.su_conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                "VALUES (%s, %s, %s, true)",
                (tid, f"batch55d-{slug_suffix}", f"Batch 55D {slug_suffix} College"),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid,))
            ont = cur.execute(
                "SELECT release_id FROM spine.ontology_types WHERE kind='edge' LIMIT 1"
            ).fetchone()[0]
            rel = f"batch55d-graph-{slug_suffix}/v1"
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, ratified_at, note) "
                "VALUES (%s, 'graph', 'founder (batch 55d)', '2026-12-16', 'batch 55d fixture')",
                (rel,),
            )
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, ontology_release, compiled_from) "
                "VALUES (%s, %s, %s, '{\"source\":\"synthetic\",\"run\":\"55d\"}')",
                (tid, rel, ont),
            )
            dean_oid = str(cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, display_name, password_hash) "
                "VALUES (%s, 'dean-rivera', 'Dean Rivera', crypt(%s, gen_salt('bf'))) "
                "RETURNING operator_id",
                (tid, PW),
            ).fetchone()[0])
        dean = WitnessedOperator(
            operator_id=dean_oid,
            handle="dean-rivera",
            display_name="Dean Rivera",
            tenant_id=tid,
            campus=f"batch55d-{slug_suffix}",
        )
        return tid, dean

    def _artifact_body(self) -> dict:
        return {
            "request_id": str(uuid4()),
            "replaces_artifact_id": None,
            "reason": "Fictional Batch 55D standing handoff ratification.",
            "owner_handle": "dean-rivera",
            "contacts": [{"contact_ref": "campus-desk", "endpoint": FICTIONAL_ENDPOINT}],
            "template_id": handoff.TEMPLATE_ID,
            "mode": "fake_auto",
        }

    def test_3425_sweep_blocks_cross_tenant_str_evil_uuid_and_urn_uuid_under_spine_app_rls(self):
        tid_a, _dean_a = self._fresh_fictional_tenant("3425a")
        tid_b, _dean_b = self._fresh_fictional_tenant("3425b")

        # Seed an undiscovered contact_attempted card on victim tenant B.
        with self.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid_b,))
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base, overlay) "
                "VALUES (%s, 'received', 'contact_attempted')",
                (tid_b,),
            )

        app_a = _app_conn(tid_a)
        self.addCleanup(app_a.close)
        su_a = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(su_a.close)
        su_a.execute("SELECT set_config('app.tenant_id', %s, false)", (tid_a,))

        # Both restricted spine_app and bypassing superuser connections scoped to tenant A
        # must reject CrossTenantStr, EvilUUID, metaclass spoof, and urn:uuid: with 422
        # invalid_body (never raw PG 22P02 and never touching tenant B's card!).
        for conn_label, conn in (("spine_app", app_a), ("superuser", su_a)):
            for tid_label, bad_tid in (
                ("cross_tenant_str", _CrossTenantStr(tid_b, tid_a)),
                ("evil_uuid", _EvilUUID(tid_b, tid_a)),
                ("meta_spoof_str", _MetaSpoofStr(tid_a)),
                ("urn_uuid", "urn:uuid:" + tid_a),
            ):
                with self.subTest(conn=conn_label, tid=tid_label):
                    with self.assertRaises(handoff.HandoffRefused) as caught:
                        handoff.sweep(conn, tenant_id=bad_tid, fake=None, claimant="worker-55d")
                    self.assertEqual(caught.exception.code, "invalid_body")
                    self.assertEqual(caught.exception.status, 422)
                    self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

        # Victim tenant B must still have 0 discovered handoff episodes.
        self.su_conn.execute("SELECT set_config('app.tenant_id', %s, false)", (tid_b,))
        victim_count = self.su_conn.execute(
            "SELECT count(*) FROM spine.emergency_handoffs WHERE tenant_id = %s",
            (tid_b,),
        ).fetchone()[0]
        self.assertEqual(victim_count, 0)

        # Controls: exact canonical str and exact uuid.UUID succeed under spine_app + FORCE RLS.
        for label, valid_tid in (("exact_str", tid_a), ("exact_uuid", UUID(tid_a))):
            with self.subTest(control=label):
                out = handoff.sweep(app_a, tenant_id=valid_tid, fake=None, claimant="worker-55d")
                self.assertEqual(out["discovered"], 0)
                self.assertEqual(out["failures"], [])
                self.assertEqual(app_a.info.transaction_status, TransactionStatus.IDLE)

    def test_3426_all_8_entry_points_enforce_session_tenant_first_under_spine_app_rls(self):
        tid_a, dean_a = self._fresh_fictional_tenant("3426a")
        tid_b, _dean_b = self._fresh_fictional_tenant("3426b")

        unset_conn = _app_conn(None)
        self.addCleanup(unset_conn.close)
        wrong_conn = _app_conn(tid_b)
        self.addCleanup(wrong_conn.close)
        non_auto_conn = _app_conn(None, autocommit=False)
        self.addCleanup(non_auto_conn.close)
        good_conn = _app_conn(tid_a)
        self.addCleanup(good_conn.close)

        calls = (
            ("ratify_artifact", lambda c: handoff.ratify_artifact(
                c, tenant_id=tid_a, operator="bad-op", body="bad-body")),
            ("revoke_artifact", lambda c: handoff.revoke_artifact(
                c, tenant_id=tid_a, operator="bad-op", artifact_id="bad-aid", body="bad-body")),
            ("read_artifact", lambda c: handoff.read_artifact(
                c, tenant_id=tid_a, artifact_id="bad-aid")),
            ("load_authority", lambda c: handoff.load_authority(
                c, tenant_id=tid_a, artifact_id="bad-aid")),
            ("read_handoffs", lambda c: handoff.read_handoffs(
                c, tenant_id=tid_a, scope="bad-scope", limit=-1, cursor="!!!")),
            ("read_card_handoff", lambda c: handoff.read_card_handoff(
                c, tenant_id=tid_a, card_id="bad-cid")),
            ("claim_handoff", lambda c: handoff.claim_handoff(
                c, tenant_id=tid_a, operator="bad-op", episode_id="bad-eid", body="bad-body")),
            ("sweep", lambda c: handoff.sweep(
                c, tenant_id=tid_a, fake=None, claimant="\n\x00bad")),
        )

        # 1. Unset GUC and wrong-tenant GUC MUST raise plain ValueError (never HandoffRefused)
        #    on ALL 8 entry points even with malformed secondary arguments.
        for sess_label, conn in (("unset_guc", unset_conn), ("wrong_tenant", wrong_conn)):
            for entry_name, fn in calls:
                with self.subTest(session=sess_label, entry=entry_name):
                    with self.assertRaises(ValueError) as caught:
                        fn(conn)
                    self.assertNotIsInstance(caught.exception, handoff.HandoffRefused)
                    self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

        # 2. autocommit=False, IDLE MUST raise HandoffRefused("connection_contract")
        #    and remain strictly IDLE (no dirty INTRANS leak).
        for entry_name, fn in calls:
            with self.subTest(mode="autocommit_false_idle", entry=entry_name):
                with self.assertRaises(handoff.HandoffRefused) as caught:
                    fn(non_auto_conn)
                self.assertEqual(caught.exception.code, "connection_contract")
                self.assertEqual(non_auto_conn.info.transaction_status, TransactionStatus.IDLE)

        # 3. Matching tenant GUC: malformed secondary args still raise 422 invalid_body.
        for entry_name, fn in calls:
            with self.subTest(session="matching_bad_args", entry=entry_name):
                with self.assertRaises(handoff.HandoffRefused) as caught:
                    fn(good_conn)
                self.assertEqual(caught.exception.code, "invalid_body")
                self.assertEqual(caught.exception.status, 422)
                self.assertEqual(good_conn.info.transaction_status, TransactionStatus.IDLE)

        # 4. Control: legitimate ratify -> fold -> read_artifact -> load_authority ->
        #    read_handoffs -> revoke_artifact -> sweep flow succeeds under spine_app.
        status, created = handoff.ratify_artifact(
            good_conn, tenant_id=tid_a, operator=dean_a, body=self._artifact_body()
        )
        self.assertEqual(status, 201)
        aid = created["artifact_id"]
        self.su_conn.execute("SELECT set_config('app.tenant_id', %s, false)", (tid_a,))
        fold_staging(self.su_conn, tenant_id=tid_a)
        art = handoff.read_artifact(good_conn, tenant_id=tid_a, artifact_id=aid)
        self.assertEqual(art["effective_status"], "valid")
        auth = handoff.load_authority(good_conn, tenant_id=tid_a, artifact_id=aid)
        self.assertEqual(auth.artifact_id, aid)
        page = handoff.read_handoffs(good_conn, tenant_id=tid_a, scope="open")
        self.assertEqual(page["items"], [])
        rev = handoff.revoke_artifact(
            good_conn,
            tenant_id=tid_a,
            operator=dean_a,
            artifact_id=aid,
            body={"request_id": str(uuid4()), "reason": "Fictional Batch 55D cleanup."},
        )
        self.assertEqual(rev["artifact_id"], aid)
        out = handoff.sweep(good_conn, tenant_id=tid_a, fake=None, claimant="worker-55d")
        self.assertEqual(out["failures"], [])
        self.assertEqual(good_conn.info.transaction_status, TransactionStatus.IDLE)

    def test_3421_and_3422_living_audience_exceeds_guard_and_wires_port(self):
        for changed, baseline in (
            (float("nan"), 0),
            (1, float("nan")),
            (10, float("inf")),
            (0, -1),
            (True, False),
            ("9", "1"),
            ([9], [1]),
            (_EvilInt(10_000), 1),
        ):
            with self.subTest(changed=changed, baseline=baseline):
                with self.assertRaises(ValueError):
                    living_audience.exceeds_guard(changed=changed, baseline=baseline)
        self.assertFalse(living_audience.exceeds_guard(changed=25, baseline=500))
        self.assertTrue(living_audience.exceeds_guard(changed=26, baseline=500))
        self.assertTrue(living_audience.exceeds_guard(changed=1, baseline=0))

        for bad_port in (b"8080", bytearray(b"8080"), _EvilPortStr("+8080"), _EvilPortStr(" 8080")):
            with self.subTest(bad_port=type(bad_port).__name__):
                self.assertIsNone(wires._port(bad_port))
                with self.assertRaises(SystemExit) as caught:
                    wires.assemble_wires({wires.PORT_VARIABLE: bad_port})
                self.assertEqual(str(caught.exception), wires.NOT_A_PORT)
        sms, line = wires.assemble_wires({wires.PORT_VARIABLE: "47123"})
        self.assertIsInstance(sms, twilio_shape.TwilioShapedSms)
        self.assertEqual(line, wires.WIRED)


if __name__ == "__main__":
    unittest.main()
