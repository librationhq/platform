"""Ruling 83 (2026-09-24) — In-Triage Bounded Current Replacement Witnesses.

Scope:
  This module witnesses the **in-triage (`triage_review` / `triaged`) bounded
  current replacement leg** of Founder Ruling 83 (2026-09-24, D-11): a present
  operator's judgment replaces an earlier ratification as its own dated act
  (`claim.reratified`), while the earlier act (`claim.ratified`) is never
  backdated, rewritten, or deleted, both acts remain transparently visible on
  the card ledger, and the resulting sealed chain passes standalone proof
  verification.

Declared non-closure (NOT whole-ruling closure for Ruling 83):
  Two other legs named in Ruling 83 remain unbuilt on `main` and are NOT
  closed by this test module:
    1. Structural "bound to the reviewed sources" enforcement (reviewed-source
       IDs, evidence digests, or read-precondition checks on
       `packages/spine/triage/ratify.py`).
    2. `M-6`/`M-7`, `terminal-quarantine`, and post-triage recovery discharge
       (`spine.staging_quarantine`).

Kill table (each claim and the mutation that turns its witness red):
  1. Exact allowlisted signatures on `ratify()` and `console_ratify_card`:
     Adding ANY extra parameter to `ratify()` (e.g. `staged_at`, `ratified_at`,
     `as_of`, `now`, `created_at`, or `*args`/`**kwargs`), adding ANY query or
     extra parameter to `console_ratify_card` (e.g. `staged_at`), dropping a
     mandatory keyword-only judgment parameter, detaching `require_operator` or
     `read_command_id` (`#619`/DD-051), or
     removing `claim.ratified`/`claim.reratified` from `HUMAN_ACT_LITERALS`
     fails
     `Ruling83OfflineContract.test_ratify_and_route_signatures_forbid_backdating_and_require_present_judgment`.
  2. Exact allowlisted schema and closed urgency vocabulary on `RatifyIn`:
     Adding any timestamp/backdate or actor field to `RatifyIn`, relaxing
     `extra="forbid"`, widening `urgency` from U4's closed `Literal` to `str`,
     defaulting `safety_adjacent`, or stripping whitespace from `reason` fails
     `Ruling83OfflineContract.test_ratify_request_model_forbids_backdating_and_body_actor`.
  3. Empty/invisible judgment refused before card/event/staging DB access:
     Accepting blank/zero-width `actor_ref`, `reason`, `entity_ref`, or
     `issue_class`, accepting an urgency outside U4's closed vocabulary, or
     executing any non-tenancy SQL prior to validation (`_FailIfTouchedConn`
     permits only `SELECT spine.current_tenant()` for tenancy-first `#3319`)
     fails
     `Ruling83OfflineContract.test_ratify_refuses_blank_invisible_or_invalid_inputs_before_db`.
  4. In-triage bounded current replacement end-to-end via
     `POST /api/console/cards/{card_id}/ratify`:
     Allowing unauthenticated ratification (non-401), accepting smuggled
     `created_at`/`actor_ref` (non-422), allowing cross-tenant ratification on
     a foreign card (non-409) or dropping `AND card_id = %s` / `AND tenant_id = %s`
     on `spine.events`, mutating/backdating/deleting the original
     `claim.ratified` row at `seq_1`, failing to advance `recorded_at` strictly
     (`recorded_at_2 > recorded_at_1 >= test_start_now`), failing to seal
     `claim.reratified` at `seq_2 > seq_1` with `supersedes_seq == seq_1`
     resolving directly to `seq_1` in SQL, stripping whitespace from
     `ratification_reason`, hiding either act from `GET /api/console/cards/{id}/ledger`,
     or failing standalone `packages.spine.proof.verify.verify_export` fails
     `Ruling83BoundedReplacementLivePgWitness.test_bounded_current_replacement_via_api_preserves_original_and_verifies_chain`.
  5. Honest `supersedes_seq = None` on rapid double replacement in one beat
     (with sibling/foreign unfolded staging isolation):
     Pointing replacement #3 at stale folded `seq_1` while replacement #2 on
     the same card is still unfolded (`folded = false`), letting an unfolded
     staging row on a sibling card or foreign tenant poison replacement #2's
     `supersedes_seq` to `None`, or losing any prior act in the chain fails
     `Ruling83BoundedReplacementLivePgWitness.test_two_rapid_replacements_in_one_beat_record_honest_null_pointer`.
  6. Storage-layer immutability guard on `spine.events`:
     Dropping or disabling `events_insert_only` (migration `0002`, `ENABLE ALWAYS`)
     so SQL `UPDATE` (backdating `recorded_at` or editing `payload`) or `DELETE`
     succeeds on `spine.events` fails
     `Ruling83BoundedReplacementLivePgWitness.test_storage_trigger_refuses_backdating_rewriting_or_deleting_ratification`.

Fictional data only (synthetic campus fixtures).
"""
from __future__ import annotations

import contextlib
import copy
import inspect
import os
import pathlib
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from pydantic import ValidationError  # noqa: E402

from packages.spine.api.console_api import RatifyIn, console_ratify_card  # noqa: E402
from packages.spine.api.operator_commands import read_command_id  # noqa: E402
from packages.spine.api.session import require_operator  # noqa: E402
from packages.spine.store.fold import HUMAN_ACT_LITERALS  # noqa: E402
from packages.spine.triage.ratify import (  # noqa: E402
    RATIFICATION_LITERALS,
    URGENCIES,
    ratify,
)

TENANT = "00000000-0000-4000-8000-0000000083a1"
TENANT_FOREIGN = "00000000-0000-4000-8000-0000000083a2"
OP_A = "dean-rivera"
OP_B = "ops-lead"
OP_FOREIGN = "foreign-seat"
PW = "meridian-sandbox"


class _FailIfTouchedConn:
    """Stub connection that serves only `SELECT spine.current_tenant()` for
    tenancy-first enforcement (#3319) and fails immediately if any card/event/
    staging query or write executes before input validation completes."""

    @contextlib.contextmanager
    def transaction(self):
        yield

    def cursor(self):
        return self

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def execute(self, sql: str, params=()):
        if " ".join(sql.split()) == "SELECT spine.current_tenant()":
            return self
        raise AssertionError(
            f"ratify() executed non-tenancy SQL before validating inputs: {sql!r}"
        )

    def fetchone(self):
        return (TENANT,)


class Ruling83OfflineContract(unittest.TestCase):
    """Fast, zero-DB contract checks for Ruling 83's in-triage replacement leg."""

    def test_ratify_and_route_signatures_forbid_backdating_and_require_present_judgment(self):
        sig = inspect.signature(ratify)
        params = sig.parameters
        param_names = set(params)

        required_kwonly = (
            "tenant_id",
            "card_id",
            "issue_class",
            "entity_ref",
            "urgency",
            "safety_adjacent",
            "actor_ref",
            "reason",
        )
        # Exact allowlist equality: any added backdate/clock parameter (e.g.
        # staged_at, ratified_at, as_of, now, created_at) or escape hatch fails.
        self.assertEqual(
            param_names,
            {"conn", *required_kwonly},
            f"ratify() parameter set drifted from exact allowlist: {sorted(param_names)}",
        )
        for name, param in params.items():
            self.assertNotIn(
                param.kind,
                (inspect.Parameter.VAR_POSITIONAL, inspect.Parameter.VAR_KEYWORD),
                f"ratify() must not accept variadic parameter {name!r}",
            )
        self.assertIs(
            params["conn"].default,
            inspect.Parameter.empty,
            "ratify() conn parameter must be mandatory",
        )
        for name in required_kwonly:
            self.assertIs(
                params[name].kind,
                inspect.Parameter.KEYWORD_ONLY,
                f"ratify() parameter {name!r} must be keyword-only",
            )
            self.assertIs(
                params[name].default,
                inspect.Parameter.empty,
                f"ratify() parameter {name!r} must be mandatory (no default)",
            )

        # Exact allowlist on the HTTP route handler too: blocks any optional
        # query parameter (e.g. ?staged_at=, ?as_of=) and pins require_operator.
        route_sig = inspect.signature(console_ratify_card)
        route_params = route_sig.parameters
        self.assertEqual(
            set(route_params),
            {"card_id", "body", "operator", "command_id"},
            f"console_ratify_card parameter set drifted: {sorted(route_params)}",
        )
        for name, param in route_params.items():
            self.assertNotIn(
                param.kind,
                (inspect.Parameter.VAR_POSITIONAL, inspect.Parameter.VAR_KEYWORD),
                f"console_ratify_card must not accept variadic parameter {name!r}",
            )
        self.assertIs(
            getattr(route_params["operator"].default, "dependency", None),
            require_operator,
            "console_ratify_card must derive operator exclusively from require_operator",
        )
        self.assertIs(
            getattr(route_params["command_id"].default, "dependency", None),
            read_command_id,
            "console_ratify_card must derive command_id exclusively from read_command_id (DD-051)",
        )

        self.assertEqual(RATIFICATION_LITERALS, ("claim.ratified", "claim.reratified"))
        for literal in RATIFICATION_LITERALS:
            self.assertIn(
                literal,
                HUMAN_ACT_LITERALS,
                f"{literal!r} must require a named human at fold time",
            )

    def test_ratify_request_model_forbids_backdating_and_body_actor(self):
        fields = RatifyIn.model_fields
        field_names = set(fields)

        self.assertEqual(
            RatifyIn.model_config.get("extra"),
            "forbid",
            "RatifyIn must forbid unknown body fields",
        )
        self.assertEqual(
            field_names,
            {"issue_class", "entity_ref", "urgency", "safety_adjacent", "reason"},
        )
        self.assertTrue(
            fields["safety_adjacent"].is_required(),
            "safety_adjacent must be explicitly answered by the present operator",
        )

        padded = "  Initial triage reading from reviewed report  "
        base_body = {
            "issue_class": "condition.accessibility_barrier",
            "entity_ref": "space-science-east-ramp",
            "urgency": "routine",
            "safety_adjacent": False,
            "reason": padded,
        }
        parsed = RatifyIn.model_validate(base_body)
        self.assertEqual(
            parsed.reason,
            padded,
            "RatifyIn must preserve the operator's typed reason verbatim",
        )

        # Every band in U4's closed vocabulary is accepted; anything outside it
        # fails validation (kills widening Literal[...] to str).
        for valid_urgency in URGENCIES:
            with self.subTest(valid_urgency=valid_urgency):
                ok = RatifyIn.model_validate({**base_body, "urgency": valid_urgency})
                self.assertEqual(ok.urgency, valid_urgency)
        for invalid_urgency in ("not_a_real_urgency", "high", "emergency", "ROUTINE", ""):
            with self.subTest(invalid_urgency=invalid_urgency):
                with self.assertRaises(ValidationError):
                    RatifyIn.model_validate({**base_body, "urgency": invalid_urgency})

        for forbidden_key, forbidden_val in (
            ("created_at", "2026-08-01T00:00:00Z"),
            ("staged_at", "2026-08-01T00:00:00Z"),
            ("ratified_at", "2026-08-01T00:00:00Z"),
            ("as_of", "2026-08-01T00:00:00Z"),
            ("backdate", "2026-08-01T00:00:00Z"),
            ("timestamp", "2026-08-01T00:00:00Z"),
            ("actor_ref", "dean-rivera"),
            ("actor", "dean-rivera"),
        ):
            with self.subTest(extra_field=forbidden_key):
                with self.assertRaises(ValidationError):
                    RatifyIn.model_validate({**base_body, forbidden_key: forbidden_val})

        without_safety = {k: v for k, v in base_body.items() if k != "safety_adjacent"}
        with self.assertRaises(ValidationError):
            RatifyIn.model_validate(without_safety)

    def test_ratify_refuses_blank_invisible_or_invalid_inputs_before_db(self):
        conn = _FailIfTouchedConn()
        valid = dict(
            tenant_id=TENANT,
            card_id="00000000-0000-4000-8000-0000000083c1",
            issue_class="condition.accessibility_barrier",
            entity_ref="space-science-east-ramp",
            urgency=URGENCIES[0],
            safety_adjacent=False,
            actor_ref=OP_A,
            reason="present operator judgment bound to reviewed report",
        )
        invisible_values = ("", "   ", "\t\n", "\u200b", "\ufeff", "\u200d")

        for bad_actor in invisible_values:
            with self.subTest(field="actor_ref", value=repr(bad_actor)):
                with self.assertRaises(ValueError):
                    ratify(conn, **{**valid, "actor_ref": bad_actor})

        for bad_reason in invisible_values:
            with self.subTest(field="reason", value=repr(bad_reason)):
                with self.assertRaises(ValueError):
                    ratify(conn, **{**valid, "reason": bad_reason})

        for bad_urgency in ("", "high", "emergency", "ROUTINE", "low"):
            with self.subTest(field="urgency", value=repr(bad_urgency)):
                with self.assertRaises(ValueError):
                    ratify(conn, **{**valid, "urgency": bad_urgency})

        for bad_entity in ("", "   ", "\u200b"):
            with self.subTest(field="entity_ref", value=repr(bad_entity)):
                with self.assertRaises(ValueError):
                    ratify(conn, **{**valid, "entity_ref": bad_entity})

        for bad_class in ("", "   ", "\u200b"):
            with self.subTest(field="issue_class", value=repr(bad_class)):
                with self.assertRaises(ValueError):
                    ratify(conn, **{**valid, "issue_class": bad_class})


class Ruling83BoundedReplacementLivePgWitness(unittest.TestCase):
    """Live Docker PostgreSQL 18 witnesses for Ruling 83's in-triage leg."""

    @classmethod
    def setUpClass(cls):
        import psycopg
        from fastapi.testclient import TestClient

        from packages.spine.tests import db_util
        from packages.spine.tests.local_tsa import _generate_local_tsa

        cls._psycopg = psycopg
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()

        env = patch.dict(
            os.environ,
            SPINE_DATABASE_URL=db_util.DSN,
            SPINE_TENANT_ID=TENANT,
            SPINE_SESSION_SECRET="test-ruling-83-session-secret",
        )
        env.start()
        cls.addClassCleanup(env.stop)

        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)

        with cls.conn.cursor() as cur:
            for tid, slug, display in (
                (TENANT, "ruling-83-college", "Ruling 83 College"),
                (TENANT_FOREIGN, "ruling-83-foreign", "Ruling 83 Foreign College"),
            ):
                cur.execute(
                    "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                    "VALUES (%s, %s, %s, true) ON CONFLICT DO NOTHING",
                    (tid, slug, display),
                )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (TENANT,))
            for handle, display in ((OP_A, "Dean Rivera"), (OP_B, "Operations Lead")):
                cur.execute(
                    "INSERT INTO spine.operators (tenant_id, handle, display_name, password_hash) "
                    "VALUES (%s, %s, %s, crypt(%s, gen_salt('bf'))) "
                    "ON CONFLICT DO NOTHING",
                    (TENANT, handle, display, PW),
                )

        cls.tsa_dir = tempfile.mkdtemp(prefix="libration-r83-tsa-")
        cls.addClassCleanup(shutil.rmtree, cls.tsa_dir, True)
        _generate_local_tsa(cls.tsa_dir, name="Ruling 83 Test TSA")
        with open(os.path.join(cls.tsa_dir, "ca.crt"), "rb") as fh:
            cls.trusted_ca = fh.read()

        from packages.spine.api.app import app

        cls.client = TestClient(app)
        cls.addClassCleanup(cls.client.close)

    def setUp(self):
        self.client.cookies.clear()
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (TENANT,))

    @contextlib.contextmanager
    def _with_tenant(self, tenant_id: str):
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
        try:
            yield
        finally:
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (TENANT,))

    def _db_now(self):
        with self.conn.cursor() as cur:
            cur.execute("SELECT now()")
            return cur.fetchone()[0]

    def _card(self, base: str = "triage_review", *, tenant_id: str = TENANT) -> str:
        with self._with_tenant(tenant_id), self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base) VALUES (%s, %s) "
                "RETURNING card_id",
                (tenant_id, base),
            )
            return str(cur.fetchone()[0])

    def _seed_pre_ratified_card(
        self, *, tenant_id: str, actor_ref: str, fold: bool, reason: str
    ) -> str:
        from packages.spine.store.fold import fold_staging

        card_id = self._card(base="triage_review", tenant_id=tenant_id)
        with self._with_tenant(tenant_id):
            ratify(
                self.conn,
                tenant_id=tenant_id,
                card_id=card_id,
                issue_class="condition.accessibility_barrier",
                entity_ref="space-sibling-wing",
                urgency="elevated",
                safety_adjacent=False,
                actor_ref=actor_ref,
                reason=reason,
            )
            if fold:
                result = fold_staging(self.conn, tenant_id=tenant_id)
                self.assertEqual(result["quarantined"], 0, f"unexpected quarantine: {result}")
        return card_id

    def _base(self, card_id: str, *, tenant_id: str = TENANT) -> str:
        with self._with_tenant(tenant_id), self.conn.cursor() as cur:
            cur.execute(
                "SELECT base FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
                (tenant_id, card_id),
            )
            return cur.fetchone()[0]

    def _sign_in(self, handle: str) -> None:
        self.client.cookies.clear()
        response = self.client.post(
            "/api/console/session/login",
            json={"handle": handle, "password": PW},
        )
        self.assertEqual(response.status_code, 200, response.text)

    def _staged_rows(self, card_id: str, *, tenant_id: str = TENANT) -> list[dict]:
        with self._with_tenant(tenant_id), self.conn.cursor() as cur:
            cur.execute(
                "SELECT staging_id, literal, payload, created_at, folded "
                "FROM spine.event_staging "
                "WHERE tenant_id = %s AND card_id = %s "
                "ORDER BY staging_seq",
                (tenant_id, card_id),
            )
            return [
                {
                    "staging_id": str(sid),
                    "literal": lit,
                    "payload": payload,
                    "created_at": created_at,
                    "folded": folded,
                }
                for sid, lit, payload, created_at, folded in cur.fetchall()
            ]

    def _event_rows(self, card_id: str, *, tenant_id: str = TENANT) -> list[dict]:
        with self._with_tenant(tenant_id), self.conn.cursor() as cur:
            cur.execute(
                "SELECT event_id, seq, literal, actor_type, actor_ref, payload, "
                "canonical_bytes, prev_hash, row_hash, recorded_at "
                "FROM spine.events "
                "WHERE tenant_id = %s AND card_id = %s "
                "ORDER BY seq",
                (tenant_id, card_id),
            )
            return [
                {
                    "event_id": str(eid),
                    "seq": seq,
                    "literal": lit,
                    "actor_type": atype,
                    "actor_ref": aref,
                    "payload": payload,
                    "canonical_bytes": bytes(canon),
                    "prev_hash": bytes(prev) if prev is not None else None,
                    "row_hash": bytes(rhash),
                    "recorded_at": rec_at,
                }
                for (
                    eid,
                    seq,
                    lit,
                    atype,
                    aref,
                    payload,
                    canon,
                    prev,
                    rhash,
                    rec_at,
                ) in cur.fetchall()
            ]

    def _anchor_all_and_verify(self, card_id: str) -> None:
        from packages.spine.proof.export import export_card, read_export, write_export
        from packages.spine.proof.verify import verify_export
        from packages.spine.store.anchor import (
            checkpoint_card,
            checkpoint_tenant,
            local_tsa_signer,
        )

        signer = local_tsa_signer(self.tsa_dir)
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT DISTINCT card_id FROM spine.events "
                "WHERE tenant_id = %s AND card_id IS NOT NULL "
                "ORDER BY card_id",
                (TENANT,),
            )
            card_ids = [str(row[0]) for row in cur.fetchall()]
        for cid in card_ids:
            checkpoint_card(self.conn, tenant_id=TENANT, card_id=cid, sign=signer)
        checkpoint_tenant(self.conn, tenant_id=TENANT, sign=signer)

        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT seq, row_hash FROM spine.events "
                "WHERE tenant_id = %s ORDER BY seq DESC LIMIT 1",
                (TENANT,),
            )
            head_seq, head_hash = cur.fetchone()

        bundle = export_card(self.conn, tenant_id=TENANT, card_id=card_id)
        scratch = tempfile.mkdtemp(prefix="libration-r83-export-")
        self.addCleanup(shutil.rmtree, scratch, True)
        export_path = os.path.join(scratch, "proof.json")
        write_export(export_path, bundle)

        verdict = verify_export(
            read_export(export_path),
            trusted_ca_pem=self.trusted_ca,
            expected_head={"seq": head_seq, "row_hash": bytes(head_hash)},
        )
        self.assertTrue(verdict.ok, f"chain verification failed: {verdict.detail}")
        self.assertIsNone(verdict.failed_layer)
        self.assertIn("head pinned and reached", verdict.detail)

    def test_bounded_current_replacement_via_api_preserves_original_and_verifies_chain(self):
        from packages.spine.store.fold import fold_staging

        # Pre-seed a ratified sibling card in TENANT and a ratified card in a
        # foreign tenant to prove cross-card and cross-tenant isolation.
        sibling_card = self._seed_pre_ratified_card(
            tenant_id=TENANT,
            actor_ref=OP_A,
            fold=True,
            reason="Pre-existing sibling card ratification in same campus",
        )
        foreign_card = self._seed_pre_ratified_card(
            tenant_id=TENANT_FOREIGN,
            actor_ref=OP_FOREIGN,
            fold=True,
            reason="Pre-existing foreign campus ratification",
        )
        sibling_base_before = self._base(sibling_card, tenant_id=TENANT)
        sibling_events_before = copy.deepcopy(self._event_rows(sibling_card, tenant_id=TENANT))
        foreign_base_before = self._base(foreign_card, tenant_id=TENANT_FOREIGN)
        foreign_events_before = copy.deepcopy(
            self._event_rows(foreign_card, tenant_id=TENANT_FOREIGN)
        )

        test_start_now = self._db_now()
        card_id = self._card(base="triage_review")

        # Unauthenticated POST must be refused with 401 before touching state.
        unauth = self.client.post(
            f"/api/console/cards/{card_id}/ratify",
            json={
                "issue_class": "condition.accessibility_barrier",
                "entity_ref": "space-science-east-ramp",
                "urgency": "routine",
                "safety_adjacent": False,
                "reason": "unauthenticated attempt",
            },
        )
        self.assertEqual(unauth.status_code, 401, unauth.text)
        self.assertEqual(self._base(card_id), "triage_review")
        self.assertEqual(self._staged_rows(card_id), [])

        # Operator A signs in; cross-tenant card is refused (409) and untouched.
        self._sign_in(OP_A)
        cross = self.client.post(
            f"/api/console/cards/{foreign_card}/ratify",
            json={
                "issue_class": "condition.accessibility_barrier",
                "entity_ref": "space-science-east-ramp",
                "urgency": "routine",
                "safety_adjacent": False,
                "reason": "cross-tenant probe",
            },
        )
        self.assertEqual(cross.status_code, 409, cross.text)
        self.assertEqual(self._base(foreign_card, tenant_id=TENANT_FOREIGN), foreign_base_before)
        self.assertEqual(
            self._event_rows(foreign_card, tenant_id=TENANT_FOREIGN),
            foreign_events_before,
        )

        # Backdating or body actor_ref must be rejected (422).
        for smuggled in (
            {"created_at": "2026-08-01T00:00:00Z"},
            {"staged_at": "2026-08-01T00:00:00Z"},
            {"actor_ref": OP_B},
        ):
            bad = self.client.post(
                f"/api/console/cards/{card_id}/ratify",
                json={
                    "issue_class": "condition.accessibility_barrier",
                    "entity_ref": "space-science-east-ramp",
                    "urgency": "routine",
                    "safety_adjacent": False,
                    "reason": "smuggled field test",
                    **smuggled,
                },
            )
            self.assertEqual(bad.status_code, 422, bad.text)

        # Operator A ratifies target card with verbatim padded reason.
        # Sibling & foreign ratifications must NOT make this look like claim.reratified.
        reason_a = "  Initial triage reading from reviewed report  "
        res_a = self.client.post(
            f"/api/console/cards/{card_id}/ratify",
            json={
                "issue_class": "condition.accessibility_barrier",
                "entity_ref": "space-science-east-ramp",
                "urgency": "routine",
                "safety_adjacent": False,
                "reason": reason_a,
            },
        )
        self.assertEqual(res_a.status_code, 200, res_a.text)
        self.assertEqual(res_a.json(), {"ratified": True, "card_id": card_id})
        self.assertEqual(self._base(card_id), "triaged")

        staged_after_a = self._staged_rows(card_id)
        self.assertEqual([r["literal"] for r in staged_after_a], ["claim.ratified"])
        self.assertEqual(
            staged_after_a[0]["payload"]["_actor"],
            {"type": "human", "ref": OP_A},
        )
        self.assertEqual(staged_after_a[0]["payload"]["ratification_reason"], reason_a)
        self.assertNotIn("supersedes_seq", staged_after_a[0]["payload"])

        fold_a = fold_staging(self.conn, tenant_id=TENANT)
        self.assertEqual(fold_a["quarantined"], 0, f"unexpected quarantine: {fold_a}")

        events_after_a = self._event_rows(card_id)
        self.assertEqual(len(events_after_a), 1)
        orig_snapshot = copy.deepcopy(events_after_a[0])
        seq_1 = orig_snapshot["seq"]
        recorded_at_1 = orig_snapshot["recorded_at"]
        self.assertGreaterEqual(
            recorded_at_1,
            test_start_now,
            "claim.ratified recorded_at predates the test's own DB clock",
        )
        self.assertNotEqual(seq_1, sibling_events_before[0]["seq"])
        self.assertEqual(orig_snapshot["literal"], "claim.ratified")
        self.assertEqual(orig_snapshot["actor_type"], "human")
        self.assertEqual(orig_snapshot["actor_ref"], OP_A)
        self.assertEqual(orig_snapshot["payload"]["urgency"], "routine")
        self.assertIs(orig_snapshot["payload"]["safety_adjacent"], False)
        self.assertEqual(orig_snapshot["payload"]["ratification_reason"], reason_a)

        # Operator B signs in (separate auth round-trip + distinct transaction)
        # and submits a bounded current replacement.
        self._sign_in(OP_B)
        reason_b = "Bounded replacement after re-reading source report"
        res_b = self.client.post(
            f"/api/console/cards/{card_id}/ratify",
            json={
                "issue_class": "condition.accessibility_barrier",
                "entity_ref": "space-science-east-ramp",
                "urgency": "urgent",
                "safety_adjacent": True,
                "reason": reason_b,
            },
        )
        self.assertEqual(res_b.status_code, 200, res_b.text)
        self.assertEqual(res_b.json(), {"ratified": True, "card_id": card_id})
        self.assertEqual(self._base(card_id), "triaged")

        staged_after_b = self._staged_rows(card_id)
        self.assertEqual(
            [r["literal"] for r in staged_after_b],
            ["claim.ratified", "claim.reratified"],
        )
        self.assertEqual(
            staged_after_b[1]["payload"]["_actor"],
            {"type": "human", "ref": OP_B},
        )
        self.assertEqual(staged_after_b[1]["payload"]["supersedes_seq"], seq_1)

        fold_b = fold_staging(self.conn, tenant_id=TENANT)
        self.assertEqual(fold_b["quarantined"], 0, f"unexpected quarantine: {fold_b}")

        events_after_b = self._event_rows(card_id)
        self.assertEqual(len(events_after_b), 2)

        # Earlier claim.ratified row is 100% immutable (never backdated, rewritten, or deleted).
        self.assertEqual(events_after_b[0], orig_snapshot)

        # Replacement is sealed as its own strictly later dated claim.reratified act.
        replacement = events_after_b[1]
        self.assertEqual(replacement["literal"], "claim.reratified")
        self.assertGreater(replacement["seq"], seq_1)
        self.assertGreater(
            replacement["recorded_at"],
            recorded_at_1,
            "replacement claim.reratified must carry a strictly newer recorded_at than claim.ratified",
        )
        self.assertEqual(replacement["actor_type"], "human")
        self.assertEqual(replacement["actor_ref"], OP_B)
        self.assertEqual(replacement["payload"]["supersedes_seq"], seq_1)
        self.assertEqual(replacement["payload"]["urgency"], "urgent")
        self.assertIs(replacement["payload"]["safety_adjacent"], True)
        self.assertEqual(
            replacement["payload"]["issue_class"],
            "condition.accessibility_barrier",
        )
        self.assertEqual(
            replacement["payload"]["entities"],
            ["space-science-east-ramp"],
        )
        self.assertEqual(replacement["payload"]["ratification_reason"], reason_b)

        # Direct SQL resolution of supersedes_seq back to the immutable original row.
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT event_id, card_id, literal, actor_ref, payload "
                "FROM spine.events WHERE tenant_id = %s AND seq = %s",
                (TENANT, replacement["payload"]["supersedes_seq"]),
            )
            resolved = cur.fetchone()
        self.assertIsNotNone(resolved)
        self.assertEqual(str(resolved[0]), orig_snapshot["event_id"])
        self.assertEqual(str(resolved[1]), card_id)
        self.assertEqual(resolved[2], "claim.ratified")
        self.assertEqual(resolved[3], OP_A)
        self.assertEqual(resolved[4]["urgency"], "routine")
        self.assertIs(resolved[4]["safety_adjacent"], False)

        # Sibling card and foreign tenant card remain completely untouched.
        self.assertEqual(self._base(sibling_card, tenant_id=TENANT), sibling_base_before)
        self.assertEqual(
            self._event_rows(sibling_card, tenant_id=TENANT),
            sibling_events_before,
        )
        self.assertEqual(self._base(foreign_card, tenant_id=TENANT_FOREIGN), foreign_base_before)
        self.assertEqual(
            self._event_rows(foreign_card, tenant_id=TENANT_FOREIGN),
            foreign_events_before,
        )

        # Ledger exposes both the original act and its dated replacement transparently.
        ledger_resp = self.client.get(f"/api/console/cards/{card_id}/ledger")
        self.assertEqual(ledger_resp.status_code, 200, ledger_resp.text)
        ledger_body = ledger_resp.json()
        self.assertEqual(ledger_body["card_id"], card_id)
        self.assertEqual(ledger_body["chain"]["breaks"], 0)
        self.assertIsNone(ledger_body["chain"]["first_break"])

        entries = ledger_body["entries"]
        self.assertEqual(
            [e["literal"] for e in entries],
            ["claim.ratified", "claim.reratified"],
        )
        self.assertEqual([e["seq"] for e in entries], [seq_1, replacement["seq"]])
        self.assertEqual(entries[0]["actor_type"], "human")
        self.assertEqual(entries[0]["actor_ref"], OP_A)
        self.assertEqual(entries[0]["actor_kind"], "seat")
        self.assertNotIn("supersedes_seq", entries[0]["payload_keys"])
        self.assertEqual(entries[1]["actor_type"], "human")
        self.assertEqual(entries[1]["actor_ref"], OP_B)
        self.assertEqual(entries[1]["actor_kind"], "seat")
        self.assertIn("supersedes_seq", entries[1]["payload_keys"])
        self.assertIn("ratification_reason", entries[0]["payload_keys"])
        self.assertIn("ratification_reason", entries[1]["payload_keys"])

        # Fold any access seal emitted by /ledger, anchor, and verify canonical,
        # chain, Merkle, TSA, coverage, head pin, and leaf-source layers.
        fold_c = fold_staging(self.conn, tenant_id=TENANT)
        self.assertEqual(fold_c["quarantined"], 0, f"unexpected quarantine: {fold_c}")
        self._anchor_all_and_verify(card_id)

    def test_two_rapid_replacements_in_one_beat_record_honest_null_pointer(self):
        from packages.spine.store.fold import fold_staging

        # Seed a folded sibling in TENANT and an UNFOLDED foreign-tenant card so
        # any missing tenant_id/card_id filter on events or staging is caught.
        sibling_folded = self._seed_pre_ratified_card(
            tenant_id=TENANT,
            actor_ref=OP_A,
            fold=True,
            reason="Folded sibling card isolation sentinel",
        )
        foreign_unfolded = self._seed_pre_ratified_card(
            tenant_id=TENANT_FOREIGN,
            actor_ref=OP_FOREIGN,
            fold=False,
            reason="Unfolded foreign tenant isolation sentinel",
        )
        sibling_folded_events_before = copy.deepcopy(
            self._event_rows(sibling_folded, tenant_id=TENANT)
        )
        foreign_staged_before = copy.deepcopy(
            self._staged_rows(foreign_unfolded, tenant_id=TENANT_FOREIGN)
        )

        card_id = self._card(base="triage_review")

        self._sign_in(OP_A)
        r1 = self.client.post(
            f"/api/console/cards/{card_id}/ratify",
            json={
                "issue_class": "condition.accessibility_barrier",
                "entity_ref": "space-science-east-ramp",
                "urgency": "routine",
                "safety_adjacent": False,
                "reason": "First folded reading from initial report",
            },
        )
        self.assertEqual(r1.status_code, 200, r1.text)
        fold_1 = fold_staging(self.conn, tenant_id=TENANT)
        self.assertEqual(fold_1["quarantined"], 0)
        seq_1 = self._event_rows(card_id)[0]["seq"]

        # Stage an unfolded ratification on ANOTHER sibling card in TENANT
        # right before replacement #2: kills dropping AND card_id = %s on
        # spine.event_staging (which would falsely null out replacement #2's pointer).
        sibling_unfolded = self._seed_pre_ratified_card(
            tenant_id=TENANT,
            actor_ref=OP_B,
            fold=False,
            reason="Unfolded sibling in same campus during rapid replacement",
        )

        # Replacement #2 is staged while #1 on card_id is folded -> supersedes_seq == seq_1.
        self._sign_in(OP_B)
        r2 = self.client.post(
            f"/api/console/cards/{card_id}/ratify",
            json={
                "issue_class": "condition.accessibility_barrier",
                "entity_ref": "space-science-east-ramp",
                "urgency": "critical",
                "safety_adjacent": True,
                "reason": "Second reading escalates to critical before fold",
            },
        )
        self.assertEqual(r2.status_code, 200, r2.text)

        # Replacement #3 is staged immediately before folding #2 -> must record None,
        # honestly refusing to point at stale seq_1 while #2 is still unfolded.
        self._sign_in(OP_A)
        r3 = self.client.post(
            f"/api/console/cards/{card_id}/ratify",
            json={
                "issue_class": "condition.accessibility_barrier",
                "entity_ref": "space-science-east-ramp",
                "urgency": "elevated",
                "safety_adjacent": False,
                "reason": "Third reading inside same fold beat",
            },
        )
        self.assertEqual(r3.status_code, 200, r3.text)

        staged = self._staged_rows(card_id)
        self.assertEqual(
            [r["literal"] for r in staged],
            ["claim.ratified", "claim.reratified", "claim.reratified"],
        )
        self.assertEqual(staged[1]["payload"]["supersedes_seq"], seq_1)
        self.assertIsNone(staged[2]["payload"]["supersedes_seq"])

        fold_23 = fold_staging(self.conn, tenant_id=TENANT)
        self.assertEqual(fold_23["quarantined"], 0)

        chain = self._event_rows(card_id)
        self.assertEqual(
            [e["literal"] for e in chain],
            ["claim.ratified", "claim.reratified", "claim.reratified"],
        )
        self.assertEqual(chain[0]["seq"], seq_1)
        self.assertEqual(chain[0]["payload"]["urgency"], "routine")
        self.assertIs(chain[0]["payload"]["safety_adjacent"], False)

        self.assertEqual(chain[1]["payload"]["supersedes_seq"], seq_1)
        self.assertEqual(chain[1]["payload"]["urgency"], "critical")
        self.assertIs(chain[1]["payload"]["safety_adjacent"], True)
        self.assertEqual(chain[1]["actor_ref"], OP_B)

        self.assertIsNone(chain[2]["payload"]["supersedes_seq"])
        self.assertNotEqual(chain[2]["payload"]["supersedes_seq"], seq_1)
        self.assertEqual(chain[2]["payload"]["urgency"], "elevated")
        self.assertIs(chain[2]["payload"]["safety_adjacent"], False)
        self.assertEqual(chain[2]["actor_ref"], OP_A)

        # Sibling cards and foreign tenant remain isolated and intact.
        self.assertEqual(
            self._event_rows(sibling_folded, tenant_id=TENANT),
            sibling_folded_events_before,
        )
        self.assertEqual(
            [e["literal"] for e in self._event_rows(sibling_unfolded, tenant_id=TENANT)],
            ["claim.ratified"],
        )
        self.assertEqual(
            self._staged_rows(foreign_unfolded, tenant_id=TENANT_FOREIGN),
            foreign_staged_before,
        )
        self.assertEqual(self._event_rows(foreign_unfolded, tenant_id=TENANT_FOREIGN), [])

    def test_storage_trigger_refuses_backdating_rewriting_or_deleting_ratification(self):
        from packages.spine.store.fold import fold_staging

        card_id = self._card(base="triage_review")
        self._sign_in(OP_A)
        r = self.client.post(
            f"/api/console/cards/{card_id}/ratify",
            json={
                "issue_class": "condition.accessibility_barrier",
                "entity_ref": "space-science-east-ramp",
                "urgency": "urgent",
                "safety_adjacent": True,
                "reason": "Sealed ratification guarded at storage layer",
            },
        )
        self.assertEqual(r.status_code, 200, r.text)
        fold_result = fold_staging(self.conn, tenant_id=TENANT)
        self.assertEqual(fold_result["quarantined"], 0)

        before = copy.deepcopy(self._event_rows(card_id)[0])
        event_id = before["event_id"]

        # Confirm the immutability trigger is ENABLE ALWAYS ('A') on spine.events.
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT tgenabled FROM pg_trigger "
                "WHERE tgrelid = 'spine.events'::regclass "
                "  AND tgname = 'events_insert_only' AND NOT tgisinternal"
            )
            row = cur.fetchone()
        self.assertIsNotNone(row, "events_insert_only trigger is missing on spine.events")
        self.assertEqual(row[0], "A", "events_insert_only trigger must be ENABLE ALWAYS")

        # 1. Attempting to backdate recorded_at directly in SQL is refused.
        with self.assertRaises(self._psycopg.errors.RaiseException) as backdate_exc:
            with self.conn.cursor() as cur:
                cur.execute(
                    "UPDATE spine.events "
                    "SET recorded_at = recorded_at - interval '1 day' "
                    "WHERE tenant_id = %s AND event_id = %s",
                    (TENANT, event_id),
                )
        self.assertIn("INSERT-only", str(backdate_exc.exception))

        # 2. Attempting to rewrite payload directly in SQL is refused.
        with self.assertRaises(self._psycopg.errors.RaiseException) as rewrite_exc:
            with self.conn.cursor() as cur:
                cur.execute(
                    "UPDATE spine.events "
                    "SET payload = jsonb_set(payload, '{urgency}', '\"routine\"') "
                    "WHERE tenant_id = %s AND event_id = %s",
                    (TENANT, event_id),
                )
        self.assertIn("INSERT-only", str(rewrite_exc.exception))

        # 3. Attempting to DELETE the earlier ratification is refused.
        with self.assertRaises(self._psycopg.errors.RaiseException) as delete_exc:
            with self.conn.cursor() as cur:
                cur.execute(
                    "DELETE FROM spine.events "
                    "WHERE tenant_id = %s AND event_id = %s",
                    (TENANT, event_id),
                )
        self.assertIn("INSERT-only", str(delete_exc.exception))

        # Row remains completely intact after all three refused mutations.
        after = self._event_rows(card_id)[0]
        self.assertEqual(after, before)


if __name__ == "__main__":
    unittest.main()
