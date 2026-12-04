"""Ruling 83 (2026-09-24) — Ratification Recovery by Bounded Current Replacement.

Founder ruling 83 settles D-11 (ratification recovery) with option A: a present
operator's judgment, bound to the reviewed sources, replaces an earlier
ratification as its own dated act (`claim.reratified`), and the earlier act
(`claim.ratified`) is never backdated, rewritten, or deleted.

Kill table (each claim and the mutation that turns its witness red):
  1. No backdating parameter on `packages.spine.triage.ratify.ratify`:
     Adding a timestamp/backdate parameter (`created_at`, `at`, `occurred_at`,
     `timestamp`, `backdate`, `recorded_at`, `effective_at`, `when`) or
     `**kwargs`, or dropping mandatory `actor_ref`/`reason`/`issue_class`/
     `entity_ref`/`urgency`/`safety_adjacent` fails
     `Ruling83OfflineContract.test_ratify_signature_forbids_backdating_and_requires_present_judgment`.
  2. No backdating or caller-supplied actor on `RatifyIn`:
     Adding any timestamp/backdate or actor field to `RatifyIn`, relaxing
     `extra="forbid"`, defaulting `safety_adjacent`, or stripping `reason` fails
     `Ruling83OfflineContract.test_ratify_request_model_forbids_backdating_and_body_actor`.
  3. Empty/invisible judgment refused before DB access:
     Accepting blank/zero-width `actor_ref`, `reason`, `entity_ref`, or
     `issue_class`, or an urgency outside U4's closed vocabulary, or touching
     the DB cursor prior to validation fails
     `Ruling83OfflineContract.test_ratify_refuses_blank_invisible_or_invalid_inputs_before_db`.
  4. Bounded current replacement end-to-end via `POST /api/console/cards/{id}/ratify`:
     Allowing unauthenticated ratification (non-401), mutating/backdating/
     deleting the original `claim.ratified` row at `seq_1`, failing to seal
     `claim.reratified` at `seq_2 > seq_1` with `supersedes_seq == seq_1` and
     the replacing operator's session handle, stripping whitespace from
     `ratification_reason`, hiding either act from `GET /api/console/cards/{id}/ledger`,
     or breaking standalone `packages.spine.proof.verify.verify_export` fails
     `Ruling83BoundedReplacementLivePgWitness.test_bounded_current_replacement_via_api_preserves_original_and_verifies_chain`.
  5. Honest `supersedes_seq = None` on rapid double replacement in one beat:
     Pointing a third ratification at stale folded `seq_1` while the second
     replacement is still unfolded (`folded = false`) instead of recording
     `supersedes_seq is None`, or dropping any prior act, fails
     `Ruling83BoundedReplacementLivePgWitness.test_two_rapid_replacements_in_one_beat_record_honest_null_pointer`.
  6. Storage-layer immutability guard on `spine.events`:
     Dropping or disabling `events_insert_only` (migration 0002, `ENABLE ALWAYS`)
     so `UPDATE` (backdating `recorded_at` or editing `payload`) or `DELETE`
     succeeds on `spine.events` fails
     `Ruling83BoundedReplacementLivePgWitness.test_storage_trigger_refuses_backdating_rewriting_or_deleting_ratification`.

Fictional data only (`example.edu`, synthetic campus fixture).
"""
from __future__ import annotations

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

from packages.spine.api.console_api import RatifyIn  # noqa: E402
from packages.spine.store.fold import HUMAN_ACT_LITERALS  # noqa: E402
from packages.spine.triage.ratify import (  # noqa: E402
    RATIFICATION_LITERALS,
    URGENCIES,
    ratify,
)

TENANT = "00000000-0000-4000-8000-0000000083a1"
OP_A = "dean-rivera"
OP_B = "ops-lead"
PW = "meridian-sandbox"

_FORBIDDEN_TIME_NAMES = frozenset({
    "created_at",
    "at",
    "occurred_at",
    "timestamp",
    "backdate",
    "backdated_at",
    "recorded_at",
    "effective_at",
    "when",
})
_FORBIDDEN_ACTOR_FIELDS = frozenset({
    "actor_ref",
    "actor",
    "operator",
    "operator_ref",
    "ratified_by",
    "by",
})


class _FailIfTouchedConn:
    """Stub connection that fails immediately if validation touches the DB."""

    def transaction(self):
        raise AssertionError("ratify() opened a DB transaction before validating inputs")

    def cursor(self):
        raise AssertionError("ratify() opened a DB cursor before validating inputs")


class Ruling83OfflineContract(unittest.TestCase):
    """Fast, zero-DB contract checks for Ruling 83's bounded current replacement."""

    def test_ratify_signature_forbids_backdating_and_requires_present_judgment(self):
        sig = inspect.signature(ratify)
        params = sig.parameters
        param_names = set(params)

        # No backdating or caller-supplied clock parameter may exist.
        self.assertEqual(
            param_names & _FORBIDDEN_TIME_NAMES,
            set(),
            f"ratify() exposes a timestamp/backdate parameter: {param_names & _FORBIDDEN_TIME_NAMES}",
        )
        # No *args or **kwargs escape hatch that could smuggle a backdate argument.
        for name, param in params.items():
            self.assertNotIn(
                param.kind,
                (inspect.Parameter.VAR_POSITIONAL, inspect.Parameter.VAR_KEYWORD),
                f"ratify() must not accept variadic parameter {name!r}",
            )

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
        for name in required_kwonly:
            self.assertIn(name, params, f"ratify() is missing mandatory parameter {name!r}")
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
        self.assertEqual(field_names & _FORBIDDEN_TIME_NAMES, set())
        self.assertEqual(field_names & _FORBIDDEN_ACTOR_FIELDS, set())
        self.assertTrue(
            fields["safety_adjacent"].is_required(),
            "safety_adjacent must be explicitly answered by the present operator",
        )

        padded = "  Initial triage reading from reviewed report  "
        parsed = RatifyIn.model_validate({
            "issue_class": "condition.accessibility_barrier",
            "entity_ref": "space-science-east-ramp",
            "urgency": "routine",
            "safety_adjacent": False,
            "reason": padded,
        })
        self.assertEqual(
            parsed.reason,
            padded,
            "RatifyIn must preserve the operator's typed reason verbatim",
        )

        base_body = {
            "issue_class": "condition.accessibility_barrier",
            "entity_ref": "space-science-east-ramp",
            "urgency": "urgent",
            "safety_adjacent": True,
            "reason": "reviewed report",
        }
        for forbidden_key, forbidden_val in (
            ("created_at", "2026-08-01T00:00:00Z"),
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
    """Live Docker PostgreSQL 18 witnesses for Ruling 83 bounded replacement."""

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
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                "VALUES (%s, 'ruling-83-college', 'Ruling 83 College', true) "
                "ON CONFLICT DO NOTHING",
                (TENANT,),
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

    def _card(self, base: str = "triage_review") -> str:
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base) VALUES (%s, %s) "
                "RETURNING card_id",
                (TENANT, base),
            )
            card_id = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.reports (tenant_id, card_id, source_channel, "
                "reporter_ref, verification_tier, shield_level, content_text, "
                "provenance, intake_priority) VALUES "
                "(%s, %s, 'member_web', 'reporter.r83@example.edu', 'unverified', "
                "'default', 'The east ramp handrail is loose near Science Hall.', "
                "'{}', 'normal')",
                (TENANT, card_id),
            )
            return card_id

    def _base(self, card_id: str) -> str:
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT base FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
                (TENANT, card_id),
            )
            return cur.fetchone()[0]

    def _sign_in(self, handle: str) -> None:
        self.client.cookies.clear()
        response = self.client.post(
            "/api/console/session/login",
            json={"handle": handle, "password": PW},
        )
        self.assertEqual(response.status_code, 200, response.text)

    def _staged_rows(self, card_id: str) -> list[dict]:
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT staging_id, literal, payload, created_at, folded "
                "FROM spine.event_staging "
                "WHERE tenant_id = %s AND card_id = %s "
                "ORDER BY staging_seq",
                (TENANT, card_id),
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

    def _event_rows(self, card_id: str) -> list[dict]:
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT event_id, seq, literal, actor_type, actor_ref, payload, "
                "canonical_bytes, prev_hash, row_hash, recorded_at "
                "FROM spine.events "
                "WHERE tenant_id = %s AND card_id = %s "
                "ORDER BY seq",
                (TENANT, card_id),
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

        # Operator A signs in; backdating or body actor_ref must be rejected (422).
        self._sign_in(OP_A)
        for smuggled in (
            {"created_at": "2026-08-01T00:00:00Z"},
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

        # Operator A ratifies with verbatim padded reason.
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
        self.assertEqual(orig_snapshot["literal"], "claim.ratified")
        self.assertEqual(orig_snapshot["actor_type"], "human")
        self.assertEqual(orig_snapshot["actor_ref"], OP_A)
        self.assertEqual(orig_snapshot["payload"]["urgency"], "routine")
        self.assertIs(orig_snapshot["payload"]["safety_adjacent"], False)
        self.assertEqual(orig_snapshot["payload"]["ratification_reason"], reason_a)

        # Operator B signs in and submits a bounded current replacement.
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

        # Replacement is sealed as its own dated claim.reratified act.
        replacement = events_after_b[1]
        self.assertEqual(replacement["literal"], "claim.reratified")
        self.assertGreater(replacement["seq"], seq_1)
        self.assertGreaterEqual(replacement["recorded_at"], recorded_at_1)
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

        # Fold any access seal emitted by /ledger, anchor, and verify with the real verifier.
        fold_c = fold_staging(self.conn, tenant_id=TENANT)
        self.assertEqual(fold_c["quarantined"], 0, f"unexpected quarantine: {fold_c}")
        self._anchor_all_and_verify(card_id)

    def test_two_rapid_replacements_in_one_beat_record_honest_null_pointer(self):
        from packages.spine.store.fold import fold_staging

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

        # Replacement #2 is staged while #1 is folded -> supersedes_seq == seq_1.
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
