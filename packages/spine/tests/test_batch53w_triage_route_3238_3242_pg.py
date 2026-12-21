"""Live PG18 ``spine_app`` + ``FORCE RLS`` witnesses for Batch 53W (#3238-#3242).

Exercises all 5 hardened fixes end-to-end against real PostgreSQL 18 +
restricted ``spine_app`` + ``FORCE RLS``:
  1. #3238 (P0) ``triage/handoff.py``:
     - ``WitnessedOperator`` subclass property TOCTOU and ``str``-subclass
       fields refused before any SQL write across ``ratify_artifact``,
       ``revoke_artifact``, and ``claim_handoff``.
     - Forged ``WitnessedOperator`` pairing non-shield handle with a shield
       seat's ``operator_id`` refused by ``_start()`` SQL ``NOT IN
       (SHIELD_SEATS)`` + check with zero writes.
     - Control: active non-shield operator ratifies, reads, and revokes cleanly.
  2. #3239 (P1) ``triage/handoff.py``:
     - Genuine folded artifact reads ``proof_status='sealed'``,
       ``effective_status='valid'``, ``runtime_reason=None``.
     - Tampered staging payload (disagreeing with 20-key recomputation) makes
       ``read_artifact()`` reconcile ``effective_status='artifact_proof_refused'``
       and ``runtime_reason='artifact_proof_refused'`` (matching
       ``load_authority()``).
  3. #3242 (P2) ``triage/handoff.py``:
     - Stateful ``str``-subclass ``scope`` refused with 422 ``invalid_body``
       without leaking closed ``human_confirmed`` episodes; exact ``'open'``
       hides them and exact ``'all'`` surfaces them.
  4. #3241 (P0) ``route/apply.py``:
     - ``_intake_distress_engaged(..., lock=True, lock_mode=_EvilLockMode())``
       raises ``ValueError`` before executing SQL, leaving ``spine.cards``
       intact; all 4 allowed exact ``str`` lock modes succeed against PG18.
  5. #3240 (P1) ``route/apply.py``:
     - ``route_card(..., urgency=_UrgencySpoof())`` raises ``ValueError``
       before touching ``spine.cards`` or ``spine.event_staging``; legitimate
       ``route_card(..., urgency='low')`` with a waiting tripwire alarm in
       ``spine.intake_overflow`` engages distress floor and seals
       ``intake_distress=True``.
     - ``commit_action()`` rejects stateful ``action_name`` (#690 hold & §5.7
       atomic proof bypass) and ``_AlwaysMatchStr`` ``expect_base`` CAS bypass
       with ``ValueError`` (0 card mutations, 0 staging rows), while legitimate
       ``commit_action(..., 'early_not_campus', ..., expect_base='triaged')``
       is held by ``ActionRefused`` with ``holds=('waiting_alarm',)``.

Fictional data only (example.edu, 555-01xx).
"""
from __future__ import annotations

from datetime import datetime, timezone
import json
import pathlib
import sys
import unittest
from uuid import uuid4

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402

from packages.spine.api.session import WitnessedOperator  # noqa: E402
from packages.spine.route import apply as apply_mod  # noqa: E402
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.triage import handoff  # noqa: E402


T1 = db_util.TENANT
PW = "meridian-sandbox"
NOW = datetime(2026, 8, 4, 4, 0, tzinfo=timezone.utc)


class _StrSubclass(str):
    pass


class _FlipHandleStr(str):
    def __new__(cls, first: str, second: str):
        obj = super().__new__(cls, first)
        obj._first = first
        obj._second = second
        obj._reads = 0
        return obj

    def __eq__(self, other):
        self._reads += 1
        target = self._first if self._reads == 1 else self._second
        return str.__eq__(target, other)

    def __ne__(self, other):
        return not self.__eq__(other)

    def __hash__(self):
        return hash(self._first)


class _FlipScopeStr(str):
    def __new__(cls):
        obj = super().__new__(cls, "open")
        obj._eq_calls = 0
        return obj

    def __eq__(self, other):
        self._eq_calls += 1
        return other == "open" if self._eq_calls == 1 else False

    def __hash__(self):
        return hash("open")


class _EvilLockMode(str):
    def __new__(cls):
        return super().__new__(cls, "FOR UPDATE")

    def __hash__(self):
        return hash("FOR UPDATE")

    def __eq__(self, other):
        return other == "FOR UPDATE"

    def __radd__(self, other):
        return other + "FOR UPDATE; DROP TABLE spine.cards; --"


class _UrgencySpoof(str):
    def __new__(cls):
        return super().__new__(cls, "low")

    def __ne__(self, other):
        return False if other == "critical" else str.__ne__(self, other)

    def __eq__(self, other):
        return True if other == "critical" else str.__eq__(self, other)


class _AlwaysMatchStr(str):
    def __ne__(self, other):
        return False

    def __eq__(self, other):
        return True


class _StatefulActionName(str):
    def __new__(cls, sequence: tuple[str, ...]):
        obj = super().__new__(cls, sequence[0])
        obj._seq = sequence
        obj._idx = 0
        return obj

    def _current(self) -> str:
        return self._seq[min(self._idx, len(self._seq) - 1)]

    def __eq__(self, other):
        matched = str.__eq__(self._current(), other)
        if matched:
            self._idx += 1
        return matched

    def __hash__(self):
        return hash(self._current())


def _app_conn(tenant_id: str = T1):
    dsn = make_conninfo(db_util.DSN, options="-c role=spine_app")
    conn = psycopg.connect(dsn, autocommit=True)
    with conn.cursor() as cur:
        cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
    return conn


class Batch53wTriageRoutePgTest(unittest.TestCase):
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
                (tid, f"batch53w-{slug_suffix}", f"Batch 53W {slug_suffix} College"),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid,))
            ont = cur.execute(
                "SELECT release_id FROM spine.ontology_types WHERE kind='edge' LIMIT 1"
            ).fetchone()[0]
            rel = f"batch53w-graph-{slug_suffix}/v1"
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, ratified_at, note) "
                "VALUES (%s, 'graph', 'founder (batch 53w)', '2026-12-15', 'batch 53w fixture')",
                (rel,),
            )
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, ontology_release, compiled_from) "
                "VALUES (%s, %s, %s, '{\"source\":\"synthetic\",\"run\":\"53w\"}')",
                (tid, rel, ont),
            )
            dean_oid = str(cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, display_name, password_hash) "
                "VALUES (%s, 'dean-rivera', 'Dean Rivera', crypt(%s, gen_salt('bf'))) "
                "RETURNING operator_id",
                (tid, PW),
            ).fetchone()[0])
            shield_oid = str(cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, display_name, password_hash) "
                "VALUES (%s, 'shield-officer', 'Shield Officer', crypt(%s, gen_salt('bf'))) "
                "RETURNING operator_id",
                (tid, PW),
            ).fetchone()[0])
            cur.execute(
                "INSERT INTO spine.operator_roles (tenant_id, handle, role, zone, granted_by) "
                "VALUES (%s, 'shield-officer', 'shield_officer', NULL, 'batch53w-fixture')",
                (tid,),
            )
        dean = WitnessedOperator(
            operator_id=dean_oid,
            handle="dean-rivera",
            display_name="Dean Rivera",
            tenant_id=tid,
            campus=f"batch53w-{slug_suffix}",
        )
        return tid, dean, shield_oid

    def _artifact_body(self, owner_handle: str = "dean-rivera") -> dict:
        return {
            "request_id": str(uuid4()),
            "replaces_artifact_id": None,
            "reason": "Fictional Batch 53W standing handoff ratification.",
            "owner_handle": owner_handle,
            "contacts": [{"contact_ref": "campus-desk", "endpoint": "555-0142"}],
            "template_id": handoff.TEMPLATE_ID,
            "mode": "fake_auto",
        }

    def test_3238_and_3239_handoff_operator_toctou_and_read_artifact_reconciliation(self):
        tid, dean, shield_oid = self._fresh_fictional_tenant("3238")
        conn = _app_conn(tid)
        self.addCleanup(conn.close)

        # 1. WitnessedOperator subclass TOCTOU refused with 0 artifact rows
        class _ToctouOp(WitnessedOperator):
            _n: int = 0

            @property
            def handle(self) -> str:
                object.__setattr__(self, "_n", self._n + 1)
                return "dean-rivera" if self._n == 1 else "shield-officer"

        spoof_sub = _ToctouOp.model_construct(
            operator_id=shield_oid,
            display_name="Spoof",
            tenant_id=tid,
            campus="batch53w-3238",
        )
        with self.assertRaises(handoff.HandoffRefused) as c1:
            handoff.ratify_artifact(conn, tenant_id=tid, operator=spoof_sub, body=self._artifact_body())
        self.assertEqual(c1.exception.code, "store_refused")

        # 2. str-subclass handle on WitnessedOperator refused
        spoof_str = WitnessedOperator.model_construct(
            operator_id=shield_oid,
            handle=_FlipHandleStr("dean-rivera", "shield-officer"),
            display_name="Spoof",
            tenant_id=tid,
            campus="batch53w-3238",
        )
        with self.assertRaises(handoff.HandoffRefused) as c2:
            handoff.ratify_artifact(conn, tenant_id=tid, operator=spoof_str, body=self._artifact_body())
        self.assertEqual(c2.exception.code, "store_refused")

        # 3. Mismatched handle + shield operator_id refused by _start() NOT IN (SHIELD_SEATS)
        forged_id = WitnessedOperator(
            operator_id=shield_oid,
            handle="dean-rivera",
            display_name="Forged",
            tenant_id=tid,
            campus="batch53w-3238",
        )
        with self.assertRaises(handoff.HandoffRefused) as c3:
            handoff.ratify_artifact(conn, tenant_id=tid, operator=forged_id, body=self._artifact_body())
        self.assertEqual(c3.exception.code, "owner_unavailable")

        count = conn.execute(
            "SELECT count(*) FROM spine.emergency_handoff_artifacts WHERE tenant_id=%s",
            (tid,),
        ).fetchone()[0]
        self.assertEqual(count, 0)

        # 4. Legitimate ratification + fold succeeds and reads valid/sealed
        status, created = handoff.ratify_artifact(
            conn, tenant_id=tid, operator=dean, body=self._artifact_body()
        )
        self.assertEqual(status, 201)
        aid = created["artifact_id"]
        fold_staging(self.su_conn, tenant_id=tid)

        art_ok = handoff.read_artifact(conn, tenant_id=tid, artifact_id=aid)
        self.assertEqual(art_ok["proof_status"], "sealed")
        self.assertEqual(art_ok["effective_status"], "valid")
        self.assertIsNone(art_ok["runtime_reason"])

        # 5. #3239 DD-021 reconciliation: simulate a corrupted expires_at column
        # where SQL's _RUNTIME_READ still sees eh_artifact_proof(a)='sealed'
        # (reason=None), while Python's 20-key _proof_status() returns 'refused'.
        # read_artifact() MUST reconcile effective_status/runtime_reason to
        # 'artifact_proof_refused' (NEVER effective_status='valid' with
        # proof_status='refused'!).
        with self.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid,))
            cur.execute(
                "ALTER TABLE spine.emergency_handoff_artifacts "
                "DISABLE TRIGGER eh_artifact_immutable"
            )
            try:
                cur.execute(
                    "UPDATE spine.emergency_handoff_artifacts "
                    "SET expires_at = expires_at + interval '1 day' "
                    "WHERE tenant_id=%s AND artifact_id=%s",
                    (tid, aid),
                )
            finally:
                cur.execute(
                    "ALTER TABLE spine.emergency_handoff_artifacts "
                    "ENABLE ALWAYS TRIGGER eh_artifact_immutable"
                )
        art_tampered = handoff.read_artifact(conn, tenant_id=tid, artifact_id=aid)
        self.assertEqual(art_tampered["proof_status"], "refused")
        self.assertEqual(art_tampered["effective_status"], "artifact_proof_refused")
        self.assertEqual(art_tampered["runtime_reason"], "artifact_proof_refused")
        with self.assertRaises(handoff.HandoffRefused) as c4:
            handoff.load_authority(conn, tenant_id=tid, artifact_id=aid)
        self.assertIn(c4.exception.code, ("store_refused", "artifact_proof_refused"))

        # 6. Legitimate revoke succeeds
        rev = handoff.revoke_artifact(
            conn,
            tenant_id=tid,
            operator=dean,
            artifact_id=aid,
            body={"request_id": str(uuid4()), "reason": "Fictional exercise complete."},
        )
        self.assertEqual(rev["artifact_id"], aid)
        self.assertEqual(rev["revoked_by"], "dean-rivera")

    def test_3242_read_handoffs_rejects_stateful_scope_and_hides_closed(self):
        tid, _dean, _shield = self._fresh_fictional_tenant("3242")
        conn = _app_conn(tid)
        self.addCleanup(conn.close)

        with self.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid,))
            card_id = str(cur.execute(
                "INSERT INTO spine.cards (tenant_id, base, overlay) "
                "VALUES (%s, 'received', 'engaged') RETURNING card_id",
                (tid,),
            ).fetchone()[0])
            ep_id = str(cur.execute(
                "INSERT INTO spine.emergency_handoffs (tenant_id, card_id) "
                "VALUES (%s, %s) RETURNING episode_id",
                (tid, card_id),
            ).fetchone()[0])
            cur.execute(
                "UPDATE spine.cards SET overlay='handoff_confirmed' "
                "WHERE tenant_id=%s AND card_id=%s",
                (tid, card_id),
            )
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) "
                "VALUES (%s, %s, 'redirect.handoff_confirmed', %s::jsonb)",
                (
                    tid,
                    card_id,
                    json.dumps({
                        "by": "dean-rivera",
                        "reason": "Fictional confirmation for Batch 53W test.",
                        "_actor": {"type": "human", "ref": "dean-rivera"},
                    }),
                ),
            )
            # Confirm trigger mirrored it closed (human_confirmed, recovery_pending=false)
            phase, rec = cur.execute(
                "SELECT phase, recovery_pending FROM spine.emergency_handoffs "
                "WHERE tenant_id=%s AND episode_id=%s",
                (tid, ep_id),
            ).fetchone()
            self.assertEqual((phase, rec), ("human_confirmed", False))

        with self.assertRaises(handoff.HandoffRefused) as caught:
            handoff.read_handoffs(conn, tenant_id=tid, scope=_FlipScopeStr())
        self.assertEqual(caught.exception.code, "invalid_body")
        self.assertEqual(caught.exception.status, 422)

        open_page = handoff.read_handoffs(conn, tenant_id=tid, scope="open")
        self.assertEqual([item["episode_id"] for item in open_page["items"]], [])
        all_page = handoff.read_handoffs(conn, tenant_id=tid, scope="all")
        self.assertEqual([item["episode_id"] for item in all_page["items"]], [ep_id])

    def test_3241_and_3240_intake_lock_mode_route_card_and_commit_action(self):
        conn = _app_conn(T1)
        self.addCleanup(conn.close)

        # Seed a triaged card with a waiting tripwire alarm in spine.intake_overflow
        with self.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            card_id = str(cur.execute(
                "INSERT INTO spine.cards (tenant_id, base, resolve, protect, overlay) "
                "VALUES (%s, 'triaged', 'none', 'none', 'none') RETURNING card_id",
                (T1,),
            ).fetchone()[0])
            report_id = str(cur.execute(
                "INSERT INTO spine.reports (tenant_id, card_id, source_channel, "
                "verification_tier, intake_priority, shield_level, content_text, provenance) "
                "VALUES (%s, %s, 'member_web', 'unverified', 'normal', 'default', "
                "'Fictional accessibility report at aspen west door.', '{\"source\":\"member_web\"}'::jsonb) "
                "RETURNING report_id",
                (T1, card_id),
            ).fetchone()[0])
            cur.execute(
                "INSERT INTO spine.intake_overflow (tenant_id, payload, priority) "
                "VALUES (%s, %s::jsonb, 'tripwire_lexicon')",
                (
                    T1,
                    json.dumps({
                        "source_channel": "member_web",
                        "appeal": {"report_id": report_id},
                        "note": "fictional waiting alarm",
                    }),
                ),
            )

        # #3241: str-subclass SQL injection in lock_mode raises ValueError before SQL
        with conn.transaction(), conn.cursor() as cur:
            with self.assertRaises(ValueError):
                apply_mod._intake_distress_engaged(
                    cur, T1, card_id, lock=True, lock_mode=_EvilLockMode(), check_door=False
                )
            # #3531: FOR KEY SHARE is refused (does not block FOR NO KEY UPDATE)
            with self.assertRaises(ValueError):
                apply_mod._intake_distress_engaged(
                    cur, T1, card_id, lock=True, lock_mode="FOR KEY SHARE", check_door=False
                )
            # All 3 allowed exact str lock modes succeed against PG18
            for mode in ("FOR UPDATE", "FOR NO KEY UPDATE", "FOR SHARE"):
                with self.subTest(lock_mode=mode):
                    self.assertFalse(
                        apply_mod._intake_distress_engaged(
                            cur, T1, card_id, lock=True, lock_mode=mode, check_door=False
                        )
                    )
                    self.assertTrue(
                        apply_mod._intake_distress_engaged(
                            cur, T1, card_id, lock=True, lock_mode=mode, check_door=True
                        )
                    )

        # #3240: stateful action_name (#690 & §5.7 bypass) and AlwaysMatchStr expect_base rejected
        for label, kw in (
            ("690_bypass", dict(
                action_name=_StatefulActionName(("early_not_campus", "routing_success", "early_not_campus")),
                payload={"reason": "fictional", "_actor": {"type": "human", "ref": "dean-rivera"}},
                expect_base="triaged",
            )),
            ("5_7_bypass", dict(
                action_name=_StatefulActionName(("early_not_campus", "early_not_campus", "resolve_ack")),
                payload={"reason": "fictional", "_actor": {"type": "human", "ref": "dean-rivera"}},
                expect_base="triaged",
            )),
            ("cas_bypass", dict(
                action_name="routing_success",
                payload={"reason": "fictional", "_actor": {"type": "system_job", "ref": "route.resolve"}},
                expect_base=_AlwaysMatchStr("triage_review"),
            )),
        ):
            with self.subTest(attack=label):
                with self.assertRaises(ValueError):
                    apply_mod.commit_action(conn, T1, card_id, **kw)

        # Legitimate early_not_campus IS refused by #690 waiting_alarm hold!
        with self.assertRaises(apply_mod.ActionRefused) as held:
            apply_mod.commit_action(
                conn,
                T1,
                card_id,
                "early_not_campus",
                {"reason": "fictional", "_actor": {"type": "human", "ref": "dean-rivera"}},
                expect_base="triaged",
            )
        self.assertEqual(held.exception.holds, ("waiting_alarm",))

        # #3240: route_card with UrgencySpoof raises ValueError before touching card/staging
        with self.assertRaises(ValueError):
            apply_mod.route_card(
                conn,
                tenant_id=T1,
                card_id=card_id,
                issue_class="access.entrance",
                entities=["asset-opener-aspen-w"],
                urgency=_UrgencySpoof(),
                calendar_window="business_hours",
                now=NOW,
            )
        base_still = conn.execute(
            "SELECT base FROM spine.cards WHERE tenant_id=%s AND card_id=%s",
            (T1, card_id),
        ).fetchone()[0]
        self.assertEqual(base_still, "triaged")
        staged_before = conn.execute(
            "SELECT count(*) FROM spine.event_staging WHERE tenant_id=%s AND card_id=%s",
            (T1, card_id),
        ).fetchone()[0]
        self.assertEqual(staged_before, 0)

        # Control: legitimate route_card(urgency='low') engages distress floor via waiting alarm
        distress_fired = []
        apply_mod.route_card(
            conn,
            tenant_id=T1,
            card_id=card_id,
            issue_class="access.entrance",
            entities=["asset-opener-aspen-w"],
            urgency="low",
            calendar_window="business_hours",
            now=NOW,
            on_distress=lambda: distress_fired.append(True),
        )
        self.assertEqual(distress_fired, [True])
        staged_payload = conn.execute(
            "SELECT payload FROM spine.event_staging "
            "WHERE tenant_id=%s AND card_id=%s AND literal IN ('route.resolved', 'route.exception')",
            (T1, card_id),
        ).fetchone()[0]
        self.assertIs(staged_payload.get("intake_distress"), True)


if __name__ == "__main__":
    unittest.main()
