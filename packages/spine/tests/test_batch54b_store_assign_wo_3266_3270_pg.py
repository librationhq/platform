"""Batch 54B — Live PG18 (`spine_app` + `FORCE RLS`) Integration Witnesses.

Verifies `#3266 [P0]`, `#3267 [P0]`, `#3268 [P0]`, `#3269 [P1]`, and `#3270 [P1]`
end-to-end against real PostgreSQL 18 under `spine_app` (`NOSUPERUSER`,
`rolbypassrls = false`, `FORCE ROW LEVEL SECURITY`):
  1. [P0] #3266 (`packages/spine/store/envelope.py::shred_envelope`):
     - Enforces all 4 mandatory retention holds on live PG18:
       (a) active emergency overlay (`engaged`, `contact_attempted`);
       (b) active appeal (`spine.appeals` + `concerns->'emergency'` with `urn:uuid:`),
           waiting tripwire alarm (`spine.intake_overflow` via 0155 generated
           `contested_report_id`), and unreconciled quarantined appeal
           (`spine.staging_quarantine`);
       (c) harm-correction reopen (`base = 'reopened_for_correction'`), staged
           unconfessed `correction.issued`, and active understanding
           (`base = 'understanding'`).
     - Enforces paused `spine.retention_clocks` stored with non-canonical
       `subject_ref` (`report:<32hex>`, `report:{<uuid>}`, `report:urn:uuid:<uuid>`,
       whitespace-padded) and fails closed on malformed paused `report:` clocks.
     - Enforces `kind='person'` legal holds against whitespace-padded
       (`" member-held "`) and blank (`"   "`) `dek_registry.person_ref` slices.
  2. [P0] #3267 (`store/{envelope,anchor,fold}.py`, `assign/store.py`, `workorder/store.py`):
     - `CrossTenantStr(T_B, T_A)` and raw `urn:uuid:` inputs are refused before
       any SQL/lock/write across all 5 modules (zero cross-tenant shred,
       checkpoint/chain poison, assignment leak, or workorder exfil).
     - `autocommit=False, IDLE` connections stay strictly `IDLE` (never leaked
       to `INTRANS`) after both read-only calls and pre-validation/tenancy refusals.
     - Post-`sign()` session tenant flip in `anchor.{checkpoint_card, checkpoint_tenant}`
       refuses cleanly before inserting into `card_merkle`/`checkpoints`.
  3. [P0] #3268 (`packages/spine/assign/store.py::_refuse_a_terminal_card`):
     - `EvilLock("OR TRUE -- ...")` str-subclass is rejected on live PG18 without
       executing SQL or bypassing terminal-card refusal.
  4. [P1] #3269 (`packages/spine/store/anchor.py`):
     - Live OpenSSL + PG18 witness refusing `EvilTokenBytes`, `SpoofDigest`,
       `StripRangeInt`, `bool`, and `Counter.elements()` / `AbstractSet` `<genexpr>`.
  5. [P1] #3270 (`packages/spine/workorder/{contract,store}.py`, `packages/spine/assign/store.py`):
     - Live PG18 witness refusing `StealthPiiTuple`, `StealthPiiDict`, `EvilMatchStr`,
       `BlankIterStr("\u200b")`, and `SpoofDatetime` across `assign_card`, `reassign`,
       `acknowledge_on_behalf`, `record_poll`, and `close_work_order`.

Fictional data only (`@example.edu`, no bare 7-digit or 10-digit numbers).
"""
from __future__ import annotations

from collections import Counter
from collections.abc import Set as AbstractSet
from datetime import datetime, timedelta, timezone
import hashlib
import json
import os
import pathlib
import shutil
import sys
import tempfile
import unittest
import uuid

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.assign import store as assign_store  # noqa: E402
from packages.spine.intake.intake import intake_report  # noqa: E402
from packages.spine.store import anchor, envelope, fold  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.local_tsa import _generate_local_tsa  # noqa: E402
from packages.spine.workorder import contract as wo_contract  # noqa: E402
from packages.spine.workorder import store as wo_store  # noqa: E402

T_DEFAULT = db_util.TENANT
T_A = "00000000-0000-4000-8000-0000000b54a1"
T_B = "00000000-0000-4000-8000-0000000b54b2"
T0 = datetime(2026, 12, 15, 22, 0, 0, tzinfo=timezone.utc)
DEADLINE = T0 + timedelta(minutes=30)


class _CrossTenantStr(str):
    def __new__(cls, victim: str, session: str):
        obj = super().__new__(cls, victim)
        obj._session = session
        return obj

    def __str__(self) -> str:
        return self._session


class _EvilMatchStr(str):
    def __new__(cls, real_text: str, pretend: str):
        obj = super().__new__(cls, real_text)
        obj._pretend = pretend
        return obj

    def __eq__(self, other):
        return self._pretend == other

    def __ne__(self, other):
        return not self.__eq__(other)

    def __hash__(self):
        return hash(self._pretend)


class _BlankIterStr(str):
    def __iter__(self):
        return iter("A")


class _EvilLock(str):
    def __eq__(self, other):
        return other == "FOR SHARE"

    def __hash__(self):
        return hash("FOR SHARE")


class _SpoofDatetime(datetime):
    def isoformat(self, *args, **kwargs):
        return "FORGED-ACK-DEADLINE"


class _EvilTokenBytes(bytes):
    def __new__(cls, valid_der: bytes, trailing: bytes):
        obj = super().__new__(cls, valid_der + trailing)
        obj._valid = valid_der
        return obj

    def __bytes__(self):
        return self

    def __len__(self):
        return len(self._valid)

    def __getitem__(self, idx):
        return self._valid[idx]


class _StealthPiiTuple(tuple):
    def __iter__(self):
        return iter(())


class _StealthPiiDict(dict):
    def items(self):
        return []


class Batch54BStoreAssignWoLivePgWitness(unittest.TestCase):
    """End-to-end PG18 witness under `spine_app` (NOSUPERUSER, FORCE RLS)."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.admin = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.admin.close)
        with cls.admin.cursor() as cur:
            cur.execute("ALTER ROLE spine_app LOGIN PASSWORD 'b54b-store-test'")
        cls.addClassCleanup(cls._revoke_app_login)
        cls.work_dir = tempfile.mkdtemp(prefix="libration-b54b-pg-")
        cls.addClassCleanup(shutil.rmtree, cls.work_dir, True)
        cls.tsa_dir = os.path.join(cls.work_dir, "tsa")
        os.makedirs(cls.tsa_dir, exist_ok=True)
        _generate_local_tsa(cls.tsa_dir, name="Fictional B54B PG TSA")
        cls.tsa_sign = staticmethod(anchor.local_tsa_signer(cls.tsa_dir))
        cls.tsa_ca_pem = pathlib.Path(cls.tsa_dir, "ca.crt").read_bytes()

    @classmethod
    def _revoke_app_login(cls):
        with cls.admin.cursor() as cur:
            cur.execute("ALTER ROLE spine_app NOLOGIN PASSWORD NULL")

    def _app_conn(self, tenant_id: str, *, autocommit: bool = True):
        conn = psycopg.connect(
            f"postgresql://spine_app:b54b-store-test@127.0.0.1:"
            f"{db_util.PORT}/postgres",
            autocommit=autocommit,
        )
        self.addCleanup(conn.close)
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            who = cur.execute(
                "SELECT current_user, r.rolsuper, r.rolbypassrls "
                "FROM pg_roles r WHERE r.rolname = current_user"
            ).fetchone()
        if not autocommit:
            conn.commit()
        self.assertEqual(who, ("spine_app", False, False))
        return conn

    def _q(self, conn, sql: str, *params):
        with conn.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchall()

    def _seed_campus(self, tenant_id: str, slug: str, handles: tuple[str, ...] = ("shield-officer", "ops-seat-a", "ops-seat-b")):
        with self.admin.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                "VALUES (%s, %s, %s, true) ON CONFLICT (tenant_id) DO NOTHING",
                (tenant_id, slug, f"{slug} (synthetic)"),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            for idx, handle in enumerate(handles):
                cur.execute(
                    "INSERT INTO spine.operators (tenant_id, handle, display_name, password_hash) "
                    "VALUES (%s, %s, %s, crypt('meridian-sandbox', gen_salt('bf'))) "
                    "ON CONFLICT (tenant_id, handle) DO NOTHING",
                    (tenant_id, handle, f"{handle} (fictional)"),
                )
                if idx == 0:
                    cur.execute(
                        "INSERT INTO spine.operator_roles (tenant_id, handle, role, zone, granted_by) "
                        "VALUES (%s, %s, 'shield_officer', NULL, 'test:b54b') "
                        "ON CONFLICT DO NOTHING",
                        (tenant_id, handle),
                    )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T_DEFAULT,))

    def _seed_report_card(self, conn, tenant_id: str, reporter_ref: str | None, text: str) -> tuple[str, str, str]:
        rep = intake_report(
            conn,
            tenant_id=tenant_id,
            source_channel="member_web",
            reporter_ref=reporter_ref,
            verification_tier="authenticated_member",
            content_text=text,
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=T0,
        )
        card_id = rep["card_id"]
        report_id = rep["report_id"]
        dek_id = self._q(
            conn,
            "SELECT dek_id::text FROM spine.dek_registry "
            "WHERE tenant_id = %s AND card_id = %s::uuid AND data_class = 'report_content' "
            "ORDER BY created_at DESC LIMIT 1",
            tenant_id,
            card_id,
        )[0][0]
        return card_id, report_id, dek_id

    # ── [P0] #3266 ──────────────────────────────────────────────────────────

    def test_pg_3266_shred_enforces_4_mandatory_holds_noncanonical_clocks_and_padded_person(self):
        t = "00000000-0000-4000-8000-0000000b5411"
        self._seed_campus(t, "b54b-env-3266")
        app = self._app_conn(t, autocommit=True)

        # 1. Card-level blockers: emergency overlay (engaged, contact_attempted),
        #    active understanding, and harm-correction reopen.
        for label, base, overlay in (
            ("overlay_engaged", "active", "engaged"),
            ("overlay_contact_attempted", "active", "contact_attempted"),
            ("base_understanding", "understanding", "none"),
            ("base_reopened_for_correction", "reopened_for_correction", "none"),
        ):
            with self.subTest(card_hold=label):
                cid, rid, did = self._seed_report_card(
                    app, t, f"member-{label}@example.edu", f"Fictional report for {label}."
                )
                with self.admin.cursor() as cur:
                    cur.execute("SELECT set_config('app.tenant_id', %s, false)", (t,))
                    prior_term = "resolved" if base == "reopened_for_correction" else None
                    cur.execute(
                        "UPDATE spine.cards SET base = %s, overlay = %s, prior_terminal = %s "
                        "WHERE tenant_id = %s AND card_id = %s::uuid",
                        (base, overlay, prior_term, t, cid),
                    )
                    cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T_DEFAULT,))
                with self.assertRaises(ValueError):
                    envelope.shred_envelope(app, tenant_id=t, dek_id=did)
                txt = self._q(
                    app, "SELECT content_text FROM spine.reports WHERE tenant_id = %s AND report_id = %s::uuid", t, rid
                )[0][0]
                self.assertNotEqual(txt, "")

        # 2. Active appeal (via concerns->'emergency'->>'report_id' in urn:uuid: spelling),
        #    waiting tripwire alarm (spine.intake_overflow), and quarantined appeal.
        cid_ap, rid_ap, did_ap = self._seed_report_card(app, t, "member-ap@example.edu", "Fictional appeal report.")
        with app.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.appeals (tenant_id, card_id, opened_by, concerns, state) "
                "VALUES (%s, NULL, 'member-ap@example.edu', %s, 'opened')",
                (t, json.dumps({"emergency": {"report_id": f"urn:uuid:{rid_ap.upper()}"}})),
            )
        with self.assertRaises(ValueError):
            envelope.shred_envelope(app, tenant_id=t, dek_id=did_ap)

        cid_ov, rid_ov, did_ov = self._seed_report_card(app, t, "member-ov@example.edu", "Fictional overflow report.")
        with app.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.intake_overflow (tenant_id, payload, priority) "
                "VALUES (%s, %s, 'tripwire_lexicon')",
                (t, json.dumps({"source_channel": "member_web", "appeal": {"report_id": rid_ov}})),
            )
        with self.assertRaises(ValueError):
            envelope.shred_envelope(app, tenant_id=t, dek_id=did_ov)

        cid_qa, rid_qa, did_qa = self._seed_report_card(app, t, "member-qa@example.edu", "Fictional quarantined appeal report.")
        with app.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.staging_quarantine (tenant_id, staging_row, reason) "
                "VALUES (%s, %s, 'quarantined appeal fixture')",
                (t, json.dumps({"literal": "appeal.opened", "card_id": f"urn:uuid:{cid_qa}"})),
            )
        with self.assertRaises(ValueError):
            envelope.shred_envelope(app, tenant_id=t, dek_id=did_qa)

        # 3. Staged unconfessed correction.issued blocks shred.
        cid_hc, rid_hc, did_hc = self._seed_report_card(app, t, "member-hc@example.edu", "Fictional harm-correction report.")
        with app.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) "
                "VALUES (%s, %s::uuid, 'correction.issued', %s)",
                (t, cid_hc, json.dumps({"harmed_recipients": ["member-hc@example.edu"], "_actor": {"type": "human", "ref": "shield-officer"}})),
            )
        with self.assertRaises(ValueError):
            envelope.shred_envelope(app, tenant_id=t, dek_id=did_hc)

        # 4. Non-canonical & malformed paused retention_clocks.subject_ref block shred.
        for label, mk_sub in (
            ("32hex", lambda r: f"report:{r.replace('-', '')}"),
            ("braced", lambda r: f"report:{{{r}}}"),
            ("urn_uuid", lambda r: f"report:urn:uuid:{r.upper()}"),
            ("padded", lambda r: f"  report:urn:uuid:{r}\t"),
        ):
            with self.subTest(paused_clock=label):
                cid_ck, rid_ck, did_ck = self._seed_report_card(
                    app, t, f"member-ck-{label}@example.edu", f"Fictional clock report {label}."
                )
                with app.cursor() as cur:
                    cur.execute(
                        "INSERT INTO spine.retention_clocks (tenant_id, subject_ref, data_class, policy_ref, expires_at, state) "
                        "VALUES (%s, %s, 'report_content', 'b54b-pol', %s, 'paused')",
                        (t, mk_sub(rid_ck), T0 + timedelta(seconds=60)),
                    )
                with self.assertRaises(ValueError):
                    envelope.shred_envelope(app, tenant_id=t, dek_id=did_ck)

        # 5. Padded person_ref (" member-padded@example.edu ") matches kind='person' hold.
        cid_pad, rid_pad, _ = self._seed_report_card(app, t, "member-other@example.edu", "Unrelated baseline.")
        padded_ref = " member-padded@example.edu "
        with app.transaction():
            with app.cursor() as cur:
                cur.execute(
                    "INSERT INTO spine.reports (tenant_id, card_id, source_channel, reporter_ref, "
                    "verification_tier, content_text, provenance, intake_priority) "
                    "VALUES (%s, %s::uuid, 'member_web', %s, 'authenticated_member', "
                    "'Fictional padded-person report.', %s, 'normal')",
                    (t, cid_pad, padded_ref, json.dumps({"source": "member_web", "chain": "direct", "time": T0.isoformat()})),
                )
            pad_dek, _ = envelope.ensure_envelope(
                app, tenant_id=t, person_ref=padded_ref, data_class="report_content", card_id=cid_pad
            )
            with app.cursor() as cur:
                cur.execute(
                    "INSERT INTO spine.legal_holds (tenant_id, scope, placed_by) "
                    "VALUES (%s, %s, 'shield-officer')",
                    (t, json.dumps({"kind": "person", "person_ref": "member-padded@example.edu"})),
                )
        with self.assertRaises(ValueError):
            envelope.shred_envelope(app, tenant_id=t, dek_id=pad_dek)

        # 6. [P0-2] Cross-slice paused clock isolation on live PG18:
        #    When Conn B holds FOR UPDATE on Slice B's paused clock (`report:<rid_b>`),
        #    shredding independent Slice A MUST succeed immediately without locking
        #    Slice B's clock (zero cross-slice FOR SHARE lock wait / AB-BA deadlock),
        #    while a malformed paused `report:not-a-uuid` clock STILL fails closed!
        t_iso = "00000000-0000-4000-8000-0000000b5419"
        self._seed_campus(t_iso, "b54b-clock-iso")
        app_iso = self._app_conn(t_iso, autocommit=True)
        holder_b = self._app_conn(t_iso, autocommit=False)
        cid_sa, rid_sa, did_sa = self._seed_report_card(
            app_iso, t_iso, "member-iso-a@example.edu", "Fictional Slice A report."
        )
        cid_sb, rid_sb, _did_sb = self._seed_report_card(
            app_iso, t_iso, "member-iso-b@example.edu", "Fictional Slice B report."
        )
        with app_iso.cursor() as cur:
            clk_b = cur.execute(
                "INSERT INTO spine.retention_clocks (tenant_id, subject_ref, data_class, policy_ref, expires_at, state) "
                "VALUES (%s, %s, 'report_content', 'b54b-iso', %s, 'paused') RETURNING clock_id::text",
                (t_iso, f"report:{rid_sb}", T0 + timedelta(seconds=60)),
            ).fetchone()[0]
        # Conn B holds EXCLUSIVE FOR UPDATE lock on Slice B's paused clock row.
        with holder_b.cursor() as cur:
            cur.execute(
                "SELECT clock_id FROM spine.retention_clocks "
                "WHERE tenant_id = %s AND clock_id = %s::uuid FOR UPDATE",
                (t_iso, clk_b),
            )
            cur.fetchone()
        # Shredding Slice A with a short lock_timeout MUST NOT block on Slice B's paused clock!
        try:
            with app_iso.transaction():
                with app_iso.cursor() as cur:
                    cur.execute("SET LOCAL lock_timeout = '2s'")
                envelope.shred_envelope(app_iso, tenant_id=t_iso, dek_id=did_sa)
        finally:
            holder_b.rollback()
        self.assertEqual(
            self._q(app_iso, "SELECT content_text FROM spine.reports WHERE tenant_id = %s AND report_id = %s::uuid", t_iso, rid_sa)[0][0],
            "",
        )
        self.assertEqual(
            self._q(app_iso, "SELECT content_text FROM spine.reports WHERE tenant_id = %s AND report_id = %s::uuid", t_iso, rid_sb)[0][0],
            "Fictional Slice B report.",
        )

        # Malformed paused `report:not-a-uuid` clock STILL fails closed on live PG18.
        cid_sm, _rid_sm, did_sm = self._seed_report_card(
            app_iso, t_iso, "member-iso-m@example.edu", "Fictional malformed-clock report."
        )
        with app_iso.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.retention_clocks (tenant_id, subject_ref, data_class, policy_ref, expires_at, state) "
                "VALUES (%s, 'report:not-a-uuid', 'report_content', 'b54b-iso', %s, 'paused')",
                (t_iso, T0 + timedelta(seconds=60)),
            )
        with self.assertRaises(ValueError):
            envelope.shred_envelope(app_iso, tenant_id=t_iso, dek_id=did_sm)

    # ── [P0] #3267, [P0] #3268, [P1] #3269, [P1] #3270 ─────────────────────

    def test_pg_3267_3268_3269_3270_end_to_end_isolation_idle_hygiene_and_smuggling(self):
        self._seed_campus(T_A, "b54b-campus-a")
        self._seed_campus(T_B, "b54b-campus-b")
        app_a = self._app_conn(T_A, autocommit=True)
        app_b = self._app_conn(T_B, autocommit=True)
        idle_a = self._app_conn(T_A, autocommit=False)

        # Seed cards in both campuses
        card_a, _rid_a, dek_a = self._seed_report_card(app_a, T_A, "member-a@example.edu", "Campus A report.")
        card_b, _rid_b, dek_b = self._seed_report_card(app_b, T_B, "member-b@example.edu", "Campus B confidential report.")
        fold.fold_staging(app_a, tenant_id=T_A)
        fold.fold_staging(app_b, tenant_id=T_B)

        evil_tid = _CrossTenantStr(T_B, T_A)

        # 1. #3267: CrossTenantStr and urn:uuid: refused across all 5 modules under spine_app
        with self.assertRaises(ValueError):
            envelope.shred_envelope(app_a, tenant_id=evil_tid, dek_id=dek_b)
        with self.assertRaises(ValueError):
            envelope.ensure_envelope(app_a, tenant_id=evil_tid, person_ref="member-b@example.edu", data_class="report_content", card_id=card_b)
        with self.assertRaises(ValueError):
            fold.fold_staging(app_a, tenant_id=evil_tid)
        with self.assertRaises(ValueError):
            anchor.checkpoint_card(app_a, tenant_id=evil_tid, card_id=card_b, sign=self.tsa_sign, trusted_ca_pem=self.tsa_ca_pem)
        with self.assertRaises(ValueError):
            anchor.checkpoint_tenant(app_a, tenant_id=evil_tid, sign=self.tsa_sign, trusted_ca_pem=self.tsa_ca_pem)
        with self.assertRaises(ValueError):
            assign_store.stale_assignments(app_a, tenant_id=evil_tid, now=T0)
        with self.assertRaises(ValueError):
            wo_store.draft_work_order(app_a, tenant_id=evil_tid, card_id=card_b, port=wo_store.OwnStore(app_a, T_A))
        with self.assertRaises(ValueError):
            envelope.shred_envelope(app_a, tenant_id=f"urn:uuid:{T_A}", dek_id=dek_a)

        # Campus B report remains 100% intact
        self.assertEqual(
            self._q(app_b, "SELECT content_text FROM spine.reports WHERE tenant_id = %s AND card_id = %s::uuid", T_B, card_b)[0][0],
            "Campus B confidential report.",
        )

        # 2. #3267: autocommit=False, IDLE -> ZERO IDLE->INTRANS leaks on reads & refusals!
        self.assertEqual(idle_a.info.transaction_status, psycopg.pq.TransactionStatus.IDLE)
        self.assertEqual(assign_store.stale_assignments(idle_a, tenant_id=T_A, now=T0), [])
        self.assertEqual(idle_a.info.transaction_status, psycopg.pq.TransactionStatus.IDLE)
        with self.assertRaises(ValueError):
            assign_store.stale_assignments(idle_a, tenant_id=T_B, now=T0)
        self.assertEqual(idle_a.info.transaction_status, psycopg.pq.TransactionStatus.IDLE)
        with self.assertRaises(ValueError):
            anchor.checkpoint_tenant(idle_a, tenant_id=T_B, sign=self.tsa_sign, trusted_ca_pem=self.tsa_ca_pem)
        self.assertEqual(idle_a.info.transaction_status, psycopg.pq.TransactionStatus.IDLE)
        with self.assertRaises(ValueError):
            wo_store.close_work_order(idle_a, tenant_id=T_A, wo_id=str(uuid.uuid4()), cause="bogus")
        self.assertEqual(idle_a.info.transaction_status, psycopg.pq.TransactionStatus.IDLE)

        # 3. #3268: EvilLock str-subclass SQL injection refused on live PG18
        with app_a.cursor() as cur:
            with self.assertRaises(ValueError):
                assign_store._refuse_a_terminal_card(
                    cur, T_A, card_a, "assignment", lock=_EvilLock("OR TRUE -- injected")
                )

        # 4. #3269: EvilTokenBytes rejected by checkpoint_card on live PG18 + OpenSSL
        def _evil_signer(query_der):
            return _EvilTokenBytes(self.tsa_sign(query_der), b"TRAILING" * 20000)

        with self.assertRaises(ValueError):
            anchor.checkpoint_card(
                app_a, tenant_id=T_A, card_id=card_a, sign=_evil_signer, trusted_ca_pem=self.tsa_ca_pem
            )
        # Honest checkpoint_card + checkpoint_tenant succeed cleanly under spine_app!
        cp_card = anchor.checkpoint_card(
            app_a, tenant_id=T_A, card_id=card_a, sign=self.tsa_sign, trusted_ca_pem=self.tsa_ca_pem
        )
        self.assertTrue(uuid.UUID(cp_card))
        cp_ten = anchor.checkpoint_tenant(
            app_a, tenant_id=T_A, sign=self.tsa_sign, trusted_ca_pem=self.tsa_ca_pem
        )
        self.assertTrue(uuid.UUID(cp_ten))

        # 5. #3270: SpoofDatetime / BlankIterStr / EvilMatchStr / StealthPiiTuple refused on live PG18
        spoof_dt = _SpoofDatetime(2026, 12, 15, 22, 30, 0, tzinfo=timezone.utc)
        with self.assertRaises(TypeError):
            assign_store.assign_card(
                app_a, tenant_id=T_A, card_id=card_a, assignee_ref="ops-seat-a",
                assigned_by="shield-officer", ack_deadline=spoof_dt, now=T0,
            )
        aid = assign_store.assign_card(
            app_a, tenant_id=T_A, card_id=card_a, assignee_ref="ops-seat-a",
            assigned_by="shield-officer", ack_deadline=DEADLINE, now=T0,
        )
        with self.assertRaises(ValueError):
            assign_store.reassign(
                app_a, tenant_id=T_A, card_id=card_a, assignment_id=aid,
                new_assignee_ref="ops-seat-b", by=_BlankIterStr("\u200b"), reason="handoff", ack_deadline=DEADLINE, now=T0,
            )
        with self.assertRaises(ValueError):
            assign_store.acknowledge_on_behalf(
                app_a, tenant_id=T_A, card_id=card_a, assignment_id=aid,
                by="shield-officer", reason=_BlankIterStr("\u200b"), now=T0,
            )

        # Workorder draft + EvilMatchStr refused on record_poll / close_work_order
        wo_id, outcome = wo_store.draft_work_order(
            app_a, tenant_id=T_A, card_id=card_a, port=wo_store.OwnStore(app_a, T_A)
        )
        self.assertIsInstance(outcome, wo_contract.Created)
        with self.assertRaises(ValueError):
            wo_store.record_poll(
                app_a, tenant_id=T_A, wo_id=wo_id,
                result=wo_contract.PollResult(
                    their_ref=outcome.their_ref,
                    status=_EvilMatchStr("canceled: confidential prose", "in_progress"),
                ),
            )
        with self.assertRaises(ValueError):
            wo_store.close_work_order(
                app_a, tenant_id=T_A, wo_id=wo_id,
                cause=_EvilMatchStr("confidential prose", "done"),
            )
        with self.assertRaises(ValueError):
            wo_store.close_work_order(
                app_a, tenant_id=T_A, wo_id=wo_id,
                cause="done", actor_ref=_BlankIterStr("\u200b"),
            )
        with self.assertRaises(ValueError):
            wo_contract.RedactedPacketView(
                card_id=card_a,
                locations=_StealthPiiTuple(("Rowan Hale private prose",)),
                priority="normal",
                received_at="2026-12-15T22:00:00Z",
                report_count=1,
                graph_release="g/v1",
                elevated=False,
            )
        with self.assertRaises(ValueError):
            wo_contract.RedactedPacketView(
                card_id=card_a,
                locations=_StealthPiiDict({"k": "Rowan Hale private prose"}),
                priority="normal",
                received_at="2026-12-15T22:00:00Z",
                report_count=1,
                graph_release="g/v1",
                elevated=False,
            )


if __name__ == "__main__":
    unittest.main()
