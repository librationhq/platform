"""Live PostgreSQL 18 witnesses for Floor-2 [P0] W6-3 reporter-shield on
`spine.card_triage_signals`, `console.queue`, and `triage_order()` (migration
0171, issue #2252).

Exercises restricted `spine_app` + `FORCE RLS`, `spine_console_reader`,
`security_barrier = true` leaky-qual immunity, hostile `pg_temp.=` hijack
immunity, `standard_conforming_strings = off` immunity, full Unicode 16.0
canonicalization parity, corrupted `implicated_refs` fail-closed handling,
and `spine.operators` `handle` <-> `operator_id` alias expansion across IDLE
and INTRANS connections.
All fixtures use fictional data only (`@example.edu`, synthetic UUIDs).
"""
from __future__ import annotations

import pathlib
import sys
import unicodedata
import unittest
import uuid

import psycopg
from psycopg.pq import TransactionStatus

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.tests import db_util  # noqa: E402
from packages.spine.triage.order import (  # noqa: E402
    canonical_operator_ref,
    triage_order,
)

T1 = db_util.TENANT
T2 = "00000000-0000-4000-8000-000000002259"

OP_LEAD_ID = "11111111-1111-4111-8111-111111112252"
OP_LEAD_HANDLE = "dean-rivera-2252"
OP_BYSTANDER_ID = "22222222-2222-4222-8222-222222222252"
OP_BYSTANDER_HANDLE = "seat-grounds-2252"
OP_T2_ID = "33333333-3333-4333-8333-333333332252"
FICTIONAL_BCRYPT = (
    "$2b$12$fictional2252hashplaceholder00000000000000000000000000"
)


class TriageSignalsW63PgTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.su = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.su.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name) "
                "VALUES (%s, 'fictional-t2-2252', 'Fictional T2 2252') "
                "ON CONFLICT (tenant_id) DO NOTHING",
                (T2,),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "INSERT INTO spine.operators (operator_id, tenant_id, handle, "
                "display_name, password_hash, active) VALUES "
                "(%s, %s, %s, 'Dean Rivera (Fictional)', %s, true), "
                "(%s, %s, %s, 'Grounds Night (Fictional)', %s, true) "
                "ON CONFLICT (tenant_id, handle) DO NOTHING",
                (
                    OP_LEAD_ID, T1, OP_LEAD_HANDLE, FICTIONAL_BCRYPT,
                    OP_BYSTANDER_ID, T1, OP_BYSTANDER_HANDLE, FICTIONAL_BCRYPT,
                ),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T2,))
            cur.execute(
                "INSERT INTO spine.operators (operator_id, tenant_id, handle, "
                "display_name, password_hash, active) VALUES "
                "(%s, %s, %s, 'Other Campus Lead (Fictional)', %s, true) "
                "ON CONFLICT (tenant_id, handle) DO NOTHING",
                (OP_T2_ID, T2, OP_LEAD_HANDLE, FICTIONAL_BCRYPT),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

    @classmethod
    def tearDownClass(cls):
        cls.su.close()
        db_util.stop_db()

    def _app_conn(self, tenant_id: str = T1, *, autocommit: bool = False):
        conn = psycopg.connect(db_util.DSN, autocommit=True)
        with conn.cursor() as cur:
            cur.execute("SET ROLE spine_app")
            cur.execute(
                "SELECT set_config('app.tenant_id', %s, false)", (tenant_id,)
            )
        conn.autocommit = autocommit
        self.addCleanup(conn.close)
        return conn

    def _seed_card(
        self,
        *,
        tenant_id: str = T1,
        base: str = "triage_review",
        shield_level: str = "elevated",
        implicated_refs: list[str | None] | None = None,
        intake_priority: str = "normal",
    ) -> str:
        with self.su.cursor() as cur:
            cur.execute(
                "SELECT set_config('app.tenant_id', %s, false)", (tenant_id,)
            )
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base, implicated_refs) "
                "VALUES (%s, %s, %s::text[]) RETURNING card_id",
                (tenant_id, base, implicated_refs),
            )
            card_id = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.reports (tenant_id, card_id, "
                "source_channel, reporter_ref, verification_tier, "
                "shield_level, content_text, provenance, intake_priority) "
                "VALUES (%s, %s, 'member_web', 'reporter2252@example.edu', "
                "'authenticated_member', %s, 'fictional report body', '{}', %s)",
                (tenant_id, card_id, shield_level, intake_priority),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        return card_id

    def test_pg_canonical_operator_ref_unicode16_parity_and_scs_off_immunity(self):
        samples = [
            None,
            "",
            "   \t\r\n  ",
            "\u200b\u200d\ufeff\u2800\u3164\uffa0\u034f\ufe0f\x1b\x7f\U00013441",
            "Dean-Rivera-2252",
            "  \u200bＤｅａｎ\u2800－Ｒｉｖｅｒａ\u3164-2252\ufe0f ",
            "ﬁre-desk",
            "straße-seat",
            "STRASSE-SEAT",
            "a\u00a8b",
            OP_LEAD_ID.upper(),
            OP_LEAD_ID.replace("-", "").upper(),
            f"{{{OP_LEAD_ID.upper()}}}",
            f"urn:uuid:{OP_LEAD_ID.upper()}",
            f"uuid:{OP_LEAD_ID.replace('-', '')}",
            "{" * 25 + f"urn:uuid:uuid:urn:{{{OP_LEAD_ID.upper()}" + "}" * 3,
            "{" * 20 + OP_LEAD_ID.replace("-", "").upper(),
            "{dean-rivera-2252}",
            "urn:ops-desk",
            OP_LEAD_ID[:8] + "{}" + OP_LEAD_ID[8:],
        ]
        # Include all 170 Cf chars and all 29 Python str.isspace() chars.
        cf_chars = [
            chr(cp)
            for cp in range(0x110000)
            if unicodedata.category(chr(cp)) == "Cf"
        ]
        ws_chars = [chr(cp) for cp in range(0x110000) if chr(cp).isspace()]
        for ch in cf_chars:
            samples.append(f"{ch}Dean{ch}-Rivera{ch}")
            samples.append(ch * 2)
        for ch in ws_chars:
            samples.append(f"{ch}Dean-Rivera{ch}")

        app = self._app_conn(T1, autocommit=False)
        with app.transaction():
            with app.cursor() as cur:
                # Verify immunity under standard_conforming_strings = off as well.
                cur.execute("SET LOCAL standard_conforming_strings = off")
                cur.execute(
                    "SELECT v.i, spine.canonical_operator_ref(v.s) "
                    "FROM unnest(%s::text[]) WITH ORDINALITY AS v(s, i) "
                    "ORDER BY v.i",
                    (samples,),
                )
                pg_rows = [row[1] for row in cur.fetchall()]
        self.assertEqual(len(pg_rows), len(samples))
        for raw, pg_val in zip(samples, pg_rows, strict=True):
            py_val = canonical_operator_ref(raw)
            self.assertEqual(
                pg_val,
                py_val,
                f"PG18/Python canonical_operator_ref mismatch for {raw!r}: "
                f"pg={pg_val!r}, py={py_val!r}",
            )

    def test_pg_card_triage_signals_w6_3_four_gucs_corrupted_refs_and_catalog(self):
        elev_handle = self._seed_card(
            shield_level="elevated",
            implicated_refs=[f" \u200b{OP_LEAD_HANDLE.upper()}\u2800 "],
        )
        elev_uuid = self._seed_card(
            shield_level="elevated",
            implicated_refs=[f"urn:uuid:{{{OP_LEAD_ID.upper()}}}"],
        )
        elev_corrupt_null = self._seed_card(
            shield_level="elevated",
            implicated_refs=[OP_BYSTANDER_HANDLE, None],
        )
        elev_corrupt_blank = self._seed_card(
            shield_level="elevated",
            implicated_refs=["\u200b\u2800"],
        )
        default_card = self._seed_card(
            shield_level="default",
            implicated_refs=[OP_LEAD_HANDLE],
        )

        # 1) Unset system caller retains aging visibility (0038 COALESCE(..., false)).
        fresh = self._app_conn(T1, autocommit=True)
        with fresh.cursor() as cur:
            cur.execute("SELECT card_id::text FROM spine.card_triage_signals")
            unset_ids = {r[0] for r in cur.fetchall()}
        for cid in (
            elev_handle,
            elev_uuid,
            elev_corrupt_null,
            elev_corrupt_blank,
            default_card,
        ):
            self.assertIn(cid, unset_ids)

        # 2) All 4 W6-3 session GUCs hide matching elevated cards (handle & UUID)
        #    and keep default-shield card visible.
        for guc, val, hidden_card, visible_card in (
            ("app.reader_seat", f"\u3164{OP_LEAD_HANDLE}\ufe0f", elev_handle, elev_uuid),
            ("app.operator_ref", OP_LEAD_HANDLE.upper(), elev_handle, elev_uuid),
            ("app.reader_operator_id", OP_LEAD_ID.replace("-", ""), elev_uuid, elev_handle),
            ("app.operator_id", "{" * 18 + OP_LEAD_ID.upper() + "}", elev_uuid, elev_handle),
        ):
            with self.subTest(guc=guc):
                conn = self._app_conn(T1, autocommit=False)
                with conn.transaction():
                    with conn.cursor() as cur:
                        cur.execute(
                            "SELECT set_config(%s, %s, true)", (guc, val)
                        )
                        cur.execute(
                            "SELECT card_id::text FROM spine.card_triage_signals"
                        )
                        seen = {r[0] for r in cur.fetchall()}
                self.assertNotIn(hidden_card, seen)
                self.assertIn(visible_card, seen)
                # Corrupted implicated_refs fail CLOSED whenever any reader claim is set.
                self.assertNotIn(elev_corrupt_null, seen)
                self.assertNotIn(elev_corrupt_blank, seen)
                # Elevation re-check belt: non-elevated card stays visible.
                self.assertIn(default_card, seen)

        # 3) Bystander sees normal elevated cards, but corrupted ones still fail closed.
        bystander = self._app_conn(T1, autocommit=False)
        with bystander.transaction():
            with bystander.cursor() as cur:
                cur.execute(
                    "SELECT set_config('app.reader_seat', %s, true)",
                    ("unimplicated-seat-2252",),
                )
                cur.execute("SELECT card_id::text FROM spine.card_triage_signals")
                seen_b = {r[0] for r in cur.fetchall()}
        self.assertIn(elev_handle, seen_b)
        self.assertIn(elev_uuid, seen_b)
        self.assertNotIn(elev_corrupt_null, seen_b)
        self.assertNotIn(elev_corrupt_blank, seen_b)

        # 4) Catalog pins: owner, reloptions, exact 7 columns, and console reader denied.
        with self.su.cursor() as cur:
            cur.execute(
                "SELECT pg_get_userbyid(relowner), reloptions "
                "FROM pg_class WHERE oid = 'spine.card_triage_signals'::regclass"
            )
            owner, reloptions = cur.fetchone()
            cur.execute(
                "SELECT attname FROM pg_attribute "
                "WHERE attrelid = 'spine.card_triage_signals'::regclass "
                "AND attnum > 0 AND NOT attisdropped ORDER BY attnum"
            )
            cols = [row[0] for row in cur.fetchall()]
            cur.execute(
                "SELECT has_table_privilege("
                "'spine_console_reader', 'spine.card_triage_signals', 'SELECT')"
            )
            reader_can_select = cur.fetchone()[0]
        self.assertEqual(owner, "spine_console_owner")
        self.assertIn("security_invoker=false", reloptions or [])
        self.assertIn("security_barrier=true", reloptions or [])
        self.assertEqual(
            cols,
            [
                "tenant_id",
                "card_id",
                "base",
                "created_at",
                "tier_rank",
                "degraded",
                "refused",
            ],
        )
        self.assertFalse(reader_can_select)

    def test_pg_triage_order_alias_expansion_cross_tenant_and_tx_hygiene(self):
        elev_by_handle = self._seed_card(
            shield_level="elevated",
            implicated_refs=[OP_LEAD_HANDLE],
            intake_priority="tripwire_lexicon",
        )
        elev_by_uuid = self._seed_card(
            shield_level="elevated",
            implicated_refs=[OP_LEAD_ID],
            intake_priority="tripwire_lexicon",
        )
        elev_other = self._seed_card(
            shield_level="elevated",
            implicated_refs=[OP_BYSTANDER_HANDLE],
            intake_priority="normal",
        )

        # 1) Caller claims operator_id via GUC -> hides card implicating handle AND UUID!
        app = self._app_conn(T1, autocommit=False)
        with app.transaction():
            with app.cursor() as cur:
                cur.execute(
                    "SELECT set_config('app.operator_id', %s, true)",
                    (f"urn:uuid:{OP_LEAD_ID.upper()}",),
                )
            rows = triage_order(app, tenant_id=T1)
            self.assertEqual(app.info.transaction_status, TransactionStatus.INTRANS)
        seen = {r["card_id"] for r in rows}
        self.assertNotIn(elev_by_handle, seen)
        self.assertNotIn(elev_by_uuid, seen)
        self.assertIn(elev_other, seen)

        # 2) Caller claims handle via explicit reader_seat kwarg on IDLE autocommit=False
        #    -> hides card implicating UUID AND handle, returns IDLE!
        app_idle = self._app_conn(T1, autocommit=False)
        rows2 = triage_order(
            app_idle,
            tenant_id=T1,
            reader_seat=f"\u2800{OP_LEAD_HANDLE.upper()}\u200b",
        )
        self.assertEqual(app_idle.info.transaction_status, TransactionStatus.IDLE)
        seen2 = {r["card_id"] for r in rows2}
        self.assertNotIn(elev_by_handle, seen2)
        self.assertNotIn(elev_by_uuid, seen2)
        self.assertIn(elev_other, seen2)

        # 3) Explicit operator_id=UUID kwarg hides handle-implicated elevated card.
        rows3 = triage_order(
            app_idle, tenant_id=T1, operator_id=uuid.UUID(OP_LEAD_ID)
        )
        seen3 = {r["card_id"] for r in rows3}
        self.assertNotIn(elev_by_handle, seen3)
        self.assertNotIn(elev_by_uuid, seen3)
        self.assertIn(elev_other, seen3)

        # 4) Cross-tenant isolation: T2 operator OP_T2_ID shares handle OP_LEAD_HANDLE
        #    in T2, so claiming OP_T2_ID in T1 must NOT alias T1's OP_LEAD_HANDLE.
        rows4 = triage_order(app_idle, tenant_id=T1, operator_id=OP_T2_ID)
        seen4 = {r["card_id"] for r in rows4}
        self.assertIn(elev_by_handle, seen4)
        self.assertIn(elev_by_uuid, seen4)

    def test_pg_security_barrier_and_hostile_pg_temp_hijack_immunity(self):
        elev_secret = self._seed_card(
            shield_level="elevated",
            implicated_refs=[OP_LEAD_HANDLE],
        )
        visible_card = self._seed_card(
            shield_level="default",
            implicated_refs=None,
        )
        foreign_card = self._seed_card(
            tenant_id=T2,
            shield_level="default",
            implicated_refs=None,
        )

        # 1) security_barrier keeps cheap leaky qual above W6-3 shield AND tenant belt.
        with self.su.cursor() as cur:
            cur.execute("ALTER ROLE spine_console_owner BYPASSRLS")
        notices: list[str] = []
        try:
            probe = psycopg.connect(db_util.DSN, autocommit=True)
            probe.add_notice_handler(lambda d: notices.append(d.message_primary or ""))
            try:
                with probe.cursor() as cur:
                    cur.execute(
                        "CREATE FUNCTION pg_temp.leak_2252(t text) RETURNS boolean "
                        "LANGUAGE plpgsql COST 0.0000001 AS "
                        "$$ BEGIN RAISE NOTICE 'LEAK2252:%', t; RETURN true; END $$"
                    )
                with probe.transaction():
                    with probe.cursor() as cur:
                        cur.execute("SET LOCAL ROLE spine_app")
                        cur.execute(
                            "SELECT set_config('app.tenant_id', %s, true)", (T1,)
                        )
                        cur.execute(
                            "SELECT set_config('app.reader_seat', %s, true)",
                            (OP_LEAD_HANDLE,),
                        )
                        cur.execute(
                            "SELECT card_id::text FROM spine.card_triage_signals "
                            "WHERE pg_temp.leak_2252(card_id::text)"
                        )
                        cur.fetchall()
            finally:
                probe.close()
        finally:
            with self.su.cursor() as cur:
                cur.execute("ALTER ROLE spine_console_owner NOBYPASSRLS")

        joined = "\n".join(notices)
        self.assertIn(f"LEAK2252:{visible_card}", joined)
        self.assertNotIn(f"LEAK2252:{elev_secret}", joined)
        self.assertNotIn(f"LEAK2252:{foreign_card}", joined)

        # 2) Hostile pg_temp.= under search_path = pg_temp, pg_catalog cannot
        #    hijack canonical_operator_ref, card_triage_signals, or triage_order
        #    (including _ORDER_SQL's caller_claims / op_aliases alias expansion).
        hijack = psycopg.connect(db_util.DSN, autocommit=True)
        try:
            with hijack.cursor() as cur:
                cur.execute(
                    "CREATE FUNCTION pg_temp.bad_eq(text, text) RETURNS boolean "
                    "LANGUAGE sql IMMUTABLE AS $$ SELECT false $$"
                )
                cur.execute(
                    "CREATE OPERATOR pg_temp.= ("
                    "LEFTARG = text, RIGHTARG = text, FUNCTION = pg_temp.bad_eq)"
                )
                cur.execute("SET ROLE spine_app")
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
                cur.execute(
                    "SELECT set_config('app.reader_seat', %s, false)",
                    (OP_LEAD_HANDLE,),
                )
                cur.execute("SET search_path = pg_temp, pg_catalog")
                cur.execute(
                    "SELECT spine.canonical_operator_ref(%s)",
                    (f"{{{OP_LEAD_ID.upper()}}}",),
                )
                self.assertEqual(cur.fetchone()[0], OP_LEAD_ID)
            hijack.autocommit = False
            got = triage_order(hijack, tenant_id=T1)
            seen = {r["card_id"] for r in got}
            self.assertNotIn(elev_secret, seen)
            self.assertIn(visible_card, seen)

            # Reset app.reader_seat so spine.card_triage_signals alone admits
            # elev_secret, and verify _ORDER_SQL's caller_claims / op_aliases
            # handle <-> operator_id alias expansion still hides elev_secret
            # under hostile pg_temp.=.
            hijack.autocommit = True
            with hijack.cursor() as cur:
                cur.execute("SELECT set_config('app.reader_seat', '', false)")
            hijack.autocommit = False
            got_alias = triage_order(
                hijack, tenant_id=T1, operator_id=OP_LEAD_ID
            )
            seen_alias = {r["card_id"] for r in got_alias}
            self.assertNotIn(elev_secret, seen_alias)
            self.assertIn(visible_card, seen_alias)
        finally:
            hijack.close()

    def test_pg_console_queue_inherits_w6_3_four_gucs_and_corrupted_ref_shield(self):
        elev_card = self._seed_card(
            shield_level="elevated",
            implicated_refs=[f"\u200b{OP_LEAD_HANDLE.upper()}"],
        )
        elev_corrupt = self._seed_card(
            shield_level="elevated",
            implicated_refs=[None],
        )
        visible_card = self._seed_card(
            shield_level="default",
            implicated_refs=None,
        )
        conn = psycopg.connect(db_util.DSN, autocommit=True)
        try:
            with conn.transaction():
                with conn.cursor() as cur:
                    cur.execute("SET LOCAL ROLE spine_console_reader")
                    cur.execute(
                        "SELECT set_config('app.tenant_id', %s, true)", (T1,)
                    )
                    cur.execute(
                        "SELECT set_config('app.operator_ref', %s, true)",
                        (OP_LEAD_HANDLE,),
                    )
                    cur.execute("SELECT card_id::text FROM console.queue")
                    seen = {r[0] for r in cur.fetchall()}
            self.assertIn(visible_card, seen)
            self.assertNotIn(elev_card, seen)
            self.assertNotIn(elev_corrupt, seen)
        finally:
            conn.close()


if __name__ == "__main__":
    unittest.main()
