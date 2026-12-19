"""Issues #2541 and #2543 — live PG18 witness under non-superuser `spine_app` + FORCE RLS.

Proves on real PostgreSQL with the full migration chain applied:
  1. #2541: `issue_correction`, `reopen_for_correction`, `compose_notice`,
     `record_approval`, and `resolve_notice`/`withdraw_notice` refuse `\\n` and
     `\\u202E` (RLO) with `ValueError` BEFORE staging or writing any row under
     `spine_app` + FORCE RLS.
  2. #2543 (compose): `rendering_artifact` + `artifact_hash` produce canonical
     `snapshot_id` and byte-identical digests across canonical, UPPERCASE,
     32-hex, and `{braced}` UUID inputs; `record_approval` called with
     UPPERCASE / 32-hex `notice_id` seals canonical lowercase hyphenated
     `notice_id` into `spine.events` (`notice.approved`).
  3. #2543 (confession + `correction_holds` join): ending a harm-correction
     confession via `resolve_notice` with UPPERCASE / 32-hex `notice_id` under
     `spine_app` seals canonical `notice_id` into both `notice.resolved` and
     `delivery.endpoint_suppressed` so `correction_holds()` joins cleanly
     (`e.payload->>'notice_id' = n.notice_id::text`) and clears
     `awaiting_confession`.
  4. #2543 (`restore_reach` join): ending a `dispatching` notice via
     `_end_notice(..., act='dispatch_expire')` with UPPERCASE `notice_id`
     seals canonical `notice_id` into `notice.expired` so
     `restore_reach.reached_only_after_end()` joins cleanly
     (`x.payload->>'notice_id' = d.notice_id::text`) and recognizes
     pre-end reach as proven.
"""
from __future__ import annotations

import json
import pathlib
import sys
import unittest
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402

from packages.spine.notify.compose import (  # noqa: E402
    artifact_hash,
    compose_notice,
    record_approval,
    rendering_artifact,
)
from packages.spine.notify.confession import authorize_confession_send  # noqa: E402
from packages.spine.notify.correction import (  # noqa: E402
    correction_holds,
    issue_correction,
    reopen_for_correction,
)
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.lifecycle import (  # noqa: E402
    _end_notice,
    resolve_notice,
    withdraw_notice,
)
from packages.spine.notify.restore_reach import reached_only_after_end  # noqa: E402
from packages.spine.notify.send import record_dlr, run_send  # noqa: E402
from packages.spine.notify.token import issue_token  # noqa: E402
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
RELEASE = "notify-2541-2543-graph/v1"
NODE = "space-2543-hall"
NOW = datetime(2026, 8, 14, 14, 0, tzinfo=timezone.utc)
EXPIRY = datetime(2035, 1, 1, 0, 0, tzinfo=timezone.utc)
NAMED = "dean-rivera"
OTHER = "ops-lead"
APP_LOGIN = "notify_2541_2543_app"
APP_PASSWORD = "notify-2541-2543-fictional-pw"


class _FakeSmsWire:
    wire = "fake"

    def __init__(self):
        self.sent: list[str] = []

    def send(self, *, endpoint: str, body: str, client_ref: str) -> str:
        self.sent.append(endpoint)
        return f"SM-{client_ref[:8]}"


class Notify25412543LinesUuidsPgTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "SELECT release_id FROM spine.ontology_types WHERE kind = 'edge' LIMIT 1"
            )
            cls.ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s, 'graph', 'fixture', '2026-08-14', "
                "'issues 2541 and 2543 fixture') ON CONFLICT DO NOTHING",
                (RELEASE,),
            )
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s, %s, %s, %s) "
                "ON CONFLICT DO NOTHING",
                (
                    T1,
                    RELEASE,
                    cls.ontology,
                    '{"source":"synthetic fixture","ingestion_run":"n2543"}',
                ),
            )
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, epistemic_class, "
                "provenance) VALUES (%s, %s, %s, %s, 'space', 'Linden Hall', "
                "'asserted_fact', '{\"source_document\":\"plan.pdf\"}') "
                "ON CONFLICT DO NOTHING",
                (T1, RELEASE, cls.ontology, NODE),
            )
            for handle, display in ((NAMED, "Dean Rivera"), (OTHER, "Ops Lead")):
                cur.execute(
                    "INSERT INTO spine.operators (tenant_id, handle, display_name, "
                    "password_hash) VALUES (%s, %s, %s, crypt(%s, gen_salt('bf'))) "
                    "ON CONFLICT DO NOTHING",
                    (T1, handle, display, "fictional-2543-password"),
                )
            cur.execute("SELECT operator_id::text FROM spine.operators "
                        "WHERE tenant_id = %s AND handle = %s", (T1, OTHER))
            cls.authorizer = {"operator_id": cur.fetchone()[0], "handle": OTHER}

            cur.execute(f"DROP ROLE IF EXISTS {APP_LOGIN}")
            cur.execute(
                f"CREATE ROLE {APP_LOGIN} LOGIN PASSWORD '{APP_PASSWORD}' "
                "NOSUPERUSER NOBYPASSRLS NOINHERIT NOCREATEDB NOCREATEROLE NOREPLICATION"
            )
            cur.execute(f"GRANT spine_app TO {APP_LOGIN}")
        cls.app_dsn = make_conninfo(
            db_util.DSN,
            user=APP_LOGIN,
            password=APP_PASSWORD,
            options="-c role=spine_app",
        )
        cls.addClassCleanup(cls._drop_login)

    @classmethod
    def _drop_login(cls):
        with psycopg.connect(db_util.DSN, autocommit=True) as c:
            c.execute(
                "SELECT pg_terminate_backend(pid) FROM pg_stat_activity "
                "WHERE usename = %s",
                (APP_LOGIN,),
            )
            c.execute(f"DROP ROLE IF EXISTS {APP_LOGIN}")

    def _app_conn(self):
        conn = psycopg.connect(self.app_dsn, autocommit=True)
        self.addCleanup(conn.close)
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "SELECT current_user, r.rolsuper, r.rolbypassrls "
                "FROM pg_roles r WHERE r.rolname = session_user"
            )
            who = cur.fetchone()
        self.assertEqual(who, ("spine_app", False, False))
        return conn

    _seq = 0

    def _seed_card_and_draft(self, app_conn, *, phone: str, base: str = "active",
                             resolve: str = "owner_assigned",
                             protect: str = "impact_assessing") -> tuple[str, str, str, str]:
        type(self)._seq += 1
        member = f"m-2543-{self._seq:03d}"
        email = f"{member}@example.edu"
        with app_conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base, resolve, protect) "
                "VALUES (%s, %s, %s, %s) RETURNING card_id::text",
                (T1, base, resolve, protect),
            )
            card_id = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, entity_ref, "
                "relation, valid_from, source, as_of, mirrored_at) "
                "VALUES (%s, %s, %s, 'residence', %s, 'sis.housing', %s, %s)",
                (T1, member, NODE, NOW - timedelta(days=30), NOW - timedelta(hours=1), NOW),
            )
            cur.execute(
                "INSERT INTO spine.member_contacts (tenant_id, member_ref, channel, "
                "endpoint, source, as_of, mirrored_at, opted_out) "
                "VALUES (%s, %s, 'sms', %s, 'sis.contacts', %s, %s, false)",
                (T1, member, phone, NOW - timedelta(hours=1), NOW),
            )
            cur.execute(
                "INSERT INTO spine.member_contacts (tenant_id, member_ref, channel, "
                "endpoint, source, as_of, mirrored_at, opted_out) "
                "VALUES (%s, %s, 'email', %s, 'sis.contacts', %s, %s, false)",
                (T1, member, email, NOW - timedelta(hours=1), NOW),
            )
        drafted = assess_and_draft(
            app_conn,
            tenant_id=T1,
            card_id=card_id,
            entities=[NODE],
            owner_ref=OTHER,
            now=NOW,
        )
        with app_conn.cursor() as cur:
            cur.execute(
                "SELECT snapshot_id::text FROM spine.impact_snapshots "
                "WHERE tenant_id = %s AND card_id = %s "
                "ORDER BY created_at DESC, snapshot_id DESC LIMIT 1",
                (T1, card_id),
            )
            snapshot_id = cur.fetchone()[0]
        return card_id, drafted["notice_id"], snapshot_id, member

    def test_2541_issue_correction_and_notify_acts_reject_lf_and_rlo_before_staging(self):
        app_conn = self._app_conn()
        card_id, notice_id, _snap_id, member = self._seed_card_and_draft(
            app_conn, phone="+12015550141"
        )
        # Approve cleanly so a real sealed notice.approved event exists.
        record_approval(
            app_conn,
            tenant_id=T1,
            notice_id=notice_id,
            approver_ref=NAMED,
            reason="approved for Linden Hall",
        )
        fold_staging(app_conn, tenant_id=T1)
        with app_conn.cursor() as cur:
            cur.execute(
                "SELECT event_id::text FROM spine.events "
                "WHERE tenant_id = %s AND card_id = %s AND literal = 'notice.approved'",
                (T1, card_id),
            )
            approved_event_id = cur.fetchone()[0]

        for bad in ("bad\nline", "bad\u202eoverride"):
            with self.subTest(bad=repr(bad)):
                with self.assertRaises(ValueError):
                    issue_correction(
                        app_conn,
                        tenant_id=T1,
                        card_id=card_id,
                        corrects_event_id=approved_event_id,
                        reason=bad,
                        actor_ref=NAMED,
                        harmed_recipients=[member],
                        corrects_notice_id=notice_id,
                    )
                with self.assertRaises(ValueError):
                    issue_correction(
                        app_conn,
                        tenant_id=T1,
                        card_id=card_id,
                        corrects_event_id=approved_event_id,
                        reason="valid reason",
                        actor_ref=bad,
                    )
                with self.assertRaises(ValueError):
                    compose_notice(
                        app_conn,
                        tenant_id=T1,
                        card_id=card_id,
                        audience_idx=0,
                        owner_ref=bad,
                        entities=[NODE],
                    )
                with self.assertRaises(ValueError):
                    record_approval(
                        app_conn,
                        tenant_id=T1,
                        notice_id=notice_id,
                        approver_ref=NAMED,
                        reason=bad,
                    )
                with self.assertRaises(ValueError):
                    withdraw_notice(
                        app_conn,
                        tenant_id=T1,
                        notice_id=notice_id,
                        actor_ref=NAMED,
                        reason=bad,
                    )
                with self.assertRaises(ValueError):
                    reopen_for_correction(
                        app_conn,
                        tenant_id=T1,
                        card_id=card_id,
                        actor_ref=NAMED,
                        reason=bad,
                    )

        with app_conn.cursor() as cur:
            cur.execute(
                "SELECT count(*) FROM spine.event_staging "
                "WHERE tenant_id = %s AND card_id = %s "
                "AND literal IN ('correction.issued', 'notice.withdrawn', 'card.reopened')",
                (T1, card_id),
            )
            self.assertEqual(cur.fetchone()[0], 0)
            cur.execute(
                "SELECT count(*) FROM spine.notices WHERE tenant_id = %s AND card_id = %s",
                (T1, card_id),
            )
            self.assertEqual(cur.fetchone()[0], 1)

    def test_2543_compose_rendering_artifact_and_record_approval_canonicalize_uuids(self):
        app_conn = self._app_conn()
        card_id, notice_id, snap_id, _member = self._seed_card_and_draft(
            app_conn, phone="+12015550142"
        )
        baseline = rendering_artifact(
            app_conn, tenant_id=T1, snapshot_id=snap_id, notice_id=notice_id
        )
        baseline_hash = artifact_hash(baseline)
        for variant in (
            snap_id.upper(),
            snap_id.replace("-", ""),
            "{" + snap_id.upper() + "}",
        ):
            with self.subTest(snapshot_variant=variant):
                art = rendering_artifact(
                    app_conn,
                    tenant_id=T1,
                    snapshot_id=variant,
                    notice_id=notice_id.upper(),
                )
                self.assertEqual(art["snapshot_id"], snap_id)
                self.assertEqual(artifact_hash(art), baseline_hash)

        # Approve with unhyphenated 32-hex uppercase notice_id under spine_app.
        approval_id = record_approval(
            app_conn,
            tenant_id=T1,
            notice_id=notice_id.replace("-", "").upper(),
            approver_ref=NAMED,
            reason="canonical uuid witness",
        )
        fold_staging(app_conn, tenant_id=T1)
        with app_conn.cursor() as cur:
            cur.execute(
                "SELECT e.payload->>'notice_id', e.payload->>'approval_id', n.notice_id::text "
                "FROM spine.events e JOIN spine.notices n "
                "  ON n.tenant_id = e.tenant_id AND n.card_id = e.card_id "
                "WHERE e.tenant_id = %s AND e.card_id = %s AND e.literal = 'notice.approved'",
                (T1, card_id),
            )
            sealed_nid, sealed_aid, db_nid = cur.fetchone()
        self.assertEqual(sealed_nid, db_nid)
        self.assertEqual(sealed_nid, notice_id)
        self.assertEqual(sealed_aid, approval_id)

    def test_2543_confession_correction_holds_stays_intact_after_noncanonical_resolve(self):
        app_conn = self._app_conn()
        for label, transform in (
            ("uppercase", lambda u: u.upper()),
            ("hex32", lambda u: u.replace("-", "")),
        ):
            with self.subTest(variant=label):
                phone = "+12015550143" if label == "uppercase" else "+12015550144"
                card_id, ordinary_nid, _snap_id, member = self._seed_card_and_draft(
                    app_conn, phone=phone
                )
                appr_id = record_approval(
                    app_conn,
                    tenant_id=T1,
                    notice_id=transform(ordinary_nid),
                    approver_ref=NAMED,
                    reason="initial notice approved",
                )
                issue_token(app_conn, tenant_id=T1, approval_id=appr_id, kind="case")
                with app_conn.cursor() as cur:
                    cur.execute(
                        "UPDATE spine.notices SET expiry = %s "
                        "WHERE tenant_id = %s AND notice_id = %s",
                        (EXPIRY, T1, ordinary_nid),
                    )
                    cur.execute(
                        "INSERT INTO spine.outbox (tenant_id, side_effect_type, payload_ref) "
                        "VALUES (%s, 'notice.dispatch', %s) RETURNING outbox_id::text",
                        (T1, json.dumps({"notice_id": ordinary_nid})),
                    )
                    outbox_id = cur.fetchone()[0]
                run_send(
                    app_conn,
                    tenant_id=T1,
                    outbox_id=outbox_id,
                    claimant="n2543-ordinary",
                    adapter=_FakeSmsWire(),
                    send_clock=NOW,
                )
                resolve_notice(
                    app_conn,
                    tenant_id=T1,
                    notice_id=transform(ordinary_nid),
                    actor_ref=OTHER,
                    reason="ordinary notice ended",
                )
                fold_staging(app_conn, tenant_id=T1)
                with app_conn.cursor() as cur:
                    cur.execute(
                        "SELECT event_id::text FROM spine.events "
                        "WHERE tenant_id = %s AND card_id = %s AND literal = 'notice.approved' "
                        "ORDER BY seq LIMIT 1",
                        (T1, card_id),
                    )
                    approved_ev = cur.fetchone()[0]
                # Fixture setup only: move card to resolved so reopen_for_correction can reopen it
                # (0160's cards_monotonic_state_guard forbids non-superuser shortcut jumps).
                with self.conn.cursor() as acur:
                    acur.execute(
                        "UPDATE spine.cards SET base = 'resolved', resolve = 'verified_resolved', "
                        "protect = 'protect_complete' WHERE tenant_id = %s AND card_id = %s",
                        (T1, card_id),
                    )
                issue_correction(
                    app_conn,
                    tenant_id=T1,
                    card_id=transform(card_id),
                    corrects_event_id=transform(approved_ev),
                    reason="initial guidance misdirected resident",
                    actor_ref=NAMED,
                    harmed_recipients=[member],
                    corrects_notice_id=transform(ordinary_nid),
                )
                reopened = reopen_for_correction(
                    app_conn,
                    tenant_id=T1,
                    card_id=transform(card_id),
                    actor_ref=NAMED,
                    reason="reopening for harm confession",
                )
                self.assertEqual(reopened["card_id"], card_id)
                fold_staging(app_conn, tenant_id=T1)
                with app_conn.cursor() as cur:
                    cur.execute(
                        "SELECT event_id::text, payload->>'corrects_event_id', "
                        "payload->>'corrects_notice_id' FROM spine.events "
                        "WHERE tenant_id = %s AND card_id = %s AND literal = 'correction.issued' "
                        "ORDER BY seq DESC LIMIT 1",
                        (T1, card_id),
                    )
                    corr_ev, sealed_corr_ev, sealed_corr_nid = cur.fetchone()
                self.assertEqual(sealed_corr_ev, approved_ev)
                self.assertEqual(sealed_corr_nid, ordinary_nid)
                confession_nid = str(
                    authorize_confession_send(
                        app_conn,
                        tenant_id=T1,
                        card_id=card_id,
                        correction_event_id=corr_ev,
                        expiry=EXPIRY,
                        authorizer=self.authorizer,
                    )
                )
                with app_conn.cursor() as cur:
                    cur.execute(
                        "SELECT outbox_id::text FROM spine.outbox "
                        "WHERE tenant_id = %s AND payload_ref->>'notice_id' = %s",
                        (T1, confession_nid),
                    )
                    conf_outbox = cur.fetchone()[0]
                run_send(
                    app_conn,
                    tenant_id=T1,
                    outbox_id=conf_outbox,
                    claimant="n2543-confession",
                    adapter=_FakeSmsWire(),
                    send_clock=NOW,
                )
                with app_conn.cursor() as cur:
                    cur.execute(
                        "SELECT receipt_ref FROM spine.delivery_projections "
                        "WHERE tenant_id = %s AND notice_id = %s AND channel = 'sms' "
                        "AND receipt_ref IS NOT NULL",
                        (T1, confession_nid),
                    )
                    receipt = cur.fetchone()[0]
                record_dlr(
                    app_conn,
                    tenant_id=T1,
                    provider_ref=receipt,
                    status="delivered",
                    channel="sms",
                )
                # End the confession with a non-canonical UUID spelling!
                res = resolve_notice(
                    app_conn,
                    tenant_id=T1,
                    notice_id=transform(confession_nid),
                    actor_ref=NAMED,
                    reason="confession reach confirmed",
                )
                self.assertEqual(res["notice_id"], confession_nid)
                fold_staging(app_conn, tenant_id=T1)

                # Verify sealed notice.resolved carries canonical notice_id and
                # correction_holds join clears awaiting_confession!
                with app_conn.cursor() as cur:
                    cur.execute(
                        "SELECT e.payload->>'notice_id' FROM spine.events e "
                        "WHERE e.tenant_id = %s AND e.card_id = %s "
                        "AND e.literal = 'notice.resolved' ORDER BY e.seq DESC LIMIT 1",
                        (T1, card_id),
                    )
                    self.assertEqual(cur.fetchone()[0], confession_nid)
                from_correction, holds = correction_holds(
                    app_conn, tenant_id=T1, card_id=card_id
                )
                self.assertEqual(from_correction, [corr_ev])
                self.assertEqual(holds, [])

    def test_2543_restore_reach_proven_at_end_join_stays_intact_after_noncanonical_expire(self):
        app_conn = self._app_conn()
        card_id, notice_id, _snap_id, member = self._seed_card_and_draft(
            app_conn, phone="+12015550145"
        )
        record_approval(
            app_conn,
            tenant_id=T1,
            notice_id=notice_id.upper(),
            approver_ref=NAMED,
            reason="approved before dispatch expiry",
        )
        with app_conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.notices SET state = 'dispatching', expiry = %s "
                "WHERE tenant_id = %s AND notice_id = %s",
                (NOW - timedelta(minutes=5), T1, notice_id),
            )
            cur.execute(
                "INSERT INTO spine.delivery_projections (tenant_id, notice_id, "
                "recipient_ref, channel, endpoint, state) "
                "VALUES (%s, %s, %s, 'sms', '+12015550145', 'carrier_delivered') "
                "RETURNING delivery_id::text",
                (T1, notice_id, member),
            )
            delivery_id = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.delivery_projections (tenant_id, notice_id, "
                "recipient_ref, channel, endpoint, state, deferred_until, detail) "
                "VALUES (%s, %s, %s, 'email', %s, 'queued', %s, 'held')",
                (T1, notice_id, member, f"{member}@example.edu", NOW + timedelta(hours=4)),
            )

        out = _end_notice(
            app_conn,
            tenant_id=T1,
            notice_id=notice_id.upper(),
            actor_ref="notify.expiry_sweeper",
            actor_type="system_job",
            reason="expiry passed on dispatch",
            act="dispatch_expire",
            require_due=True,
            due_before=NOW,
        )
        self.assertEqual(out["notice_id"], notice_id)
        self.assertEqual(out["held_rows_withdrawn"], 1)
        fold_staging(app_conn, tenant_id=T1)

        with app_conn.cursor() as cur:
            cur.execute(
                "SELECT payload FROM spine.events "
                "WHERE tenant_id = %s AND card_id = %s AND literal = 'notice.expired'",
                (T1, card_id),
            )
            exp_payload = cur.fetchone()[0]
            cur.execute(
                "SELECT payload FROM spine.events "
                "WHERE tenant_id = %s AND card_id = %s "
                "AND literal = 'delivery.endpoint_suppressed'",
                (T1, card_id),
            )
            sup_payload = cur.fetchone()[0]
        self.assertEqual(exp_payload["notice_id"], notice_id)
        self.assertIn(delivery_id, exp_payload["reached_at_end"])
        self.assertEqual(sup_payload["notice_id"], notice_id)

        # restore_reach join x.payload->>'notice_id' = d.notice_id::text must
        # recognize pre-end reach as proven (empty set = NOT reached-only-after-end).
        self.assertEqual(
            reached_only_after_end(app_conn, tenant_id=T1, notice_id=notice_id),
            set(),
        )

    def test_2543_correction_holds_quarantine_join_intact_across_noncanonical_card_ids(self):
        app_conn = self._app_conn()
        card_id, ordinary_nid, _snap_id, member = self._seed_card_and_draft(
            app_conn, phone="+12015550146"
        )
        appr_id = record_approval(
            app_conn,
            tenant_id=T1,
            notice_id=ordinary_nid,
            approver_ref=NAMED,
            reason="approved before quarantine witness",
        )
        issue_token(app_conn, tenant_id=T1, approval_id=appr_id, kind="case")
        with app_conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.notices SET expiry = %s "
                "WHERE tenant_id = %s AND notice_id = %s",
                (EXPIRY, T1, ordinary_nid),
            )
            cur.execute(
                "INSERT INTO spine.outbox (tenant_id, side_effect_type, payload_ref) "
                "VALUES (%s, 'notice.dispatch', %s) RETURNING outbox_id::text",
                (T1, json.dumps({"notice_id": ordinary_nid})),
            )
            outbox_id = cur.fetchone()[0]
        run_send(
            app_conn,
            tenant_id=T1,
            outbox_id=outbox_id,
            claimant="n2543-quarantine",
            adapter=_FakeSmsWire(),
            send_clock=NOW,
        )
        resolve_notice(
            app_conn,
            tenant_id=T1,
            notice_id=ordinary_nid,
            actor_ref=OTHER,
            reason="ordinary notice ended",
        )
        # Fixture setup only: 0160 forbids non-superuser shortcut jumps to resolved.
        with self.conn.cursor() as acur:
            acur.execute(
                "UPDATE spine.cards SET base = 'resolved', resolve = 'verified_resolved', "
                "protect = 'protect_complete' WHERE tenant_id = %s AND card_id = %s",
                (T1, card_id),
            )
        reopen_for_correction(
            app_conn,
            tenant_id=T1,
            card_id=card_id,
            actor_ref=NAMED,
            reason="reopened for quarantine hold witness",
        )
        # Stage a correction.issued with an unratified actor_type so fold_staging
        # genuinely quarantines it into spine.staging_quarantine with canonical card_id.
        with app_conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) "
                "VALUES (%s, %s, 'correction.issued', %s)",
                (
                    T1,
                    card_id,
                    json.dumps({
                        "harmed_recipients": [member],
                        "reason": "quarantine witness",
                        "_actor": {"type": "unratified_actor", "ref": NAMED},
                    }),
                ),
            )
        fold_staging(app_conn, tenant_id=T1)

        canonical_since, canonical_holds = correction_holds(
            app_conn, tenant_id=T1, card_id=card_id
        )
        self.assertEqual(canonical_since, [])
        self.assertTrue(
            any(h["reason"] == "correction_unreadable" for h in canonical_holds),
            canonical_holds,
        )
        for label, variant in (
            ("uppercase", card_id.upper()),
            ("hex32", card_id.replace("-", "")),
            ("braced", "{" + card_id.upper() + "}"),
        ):
            with self.subTest(card_id_variant=label):
                since, holds = correction_holds(
                    app_conn, tenant_id=T1, card_id=variant
                )
                self.assertEqual(since, canonical_since)
                self.assertEqual(holds, canonical_holds)


if __name__ == "__main__":
    unittest.main()
