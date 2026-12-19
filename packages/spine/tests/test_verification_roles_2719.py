"""Offline zero-DB regression witnesses for #2719 (Wave L-2b):
verification.attest_verification & roles.require_active_non_shield_operator.

Defects witnessed (red-first -> green):
  1. Missing 0107/0109 clause-(2) control, line/paragraph separator, Unicode
     bidi override/embedding/isolate, lone UTF-16 surrogate, and exact-`str`
     validation on `evidence` and `override_reason` (plus exact-`str` on
     `actor_ref` and `reason_code`) in `verification.attest_verification()`.
  2. Ruling-140 ordering inversion in `verification.attest_verification()`:
     tenant guard + `roles.require_active_non_shield_operator()` must execute
     BEFORE body-content validation (`evidence`, `override_reason`,
     `reason_code`) so a seated shield operator ALWAYS receives
     `ShieldSeatRefused`, never `ValueError`.
  3. Uncanonicalized `card_id` return and raw reflection in
     `verification.attest_verification()`: canonical lowercase RFC-4122 UUID
     returned across UPPERCASE, 32-hex, `{braced}`, and `uuid.UUID` inputs;
     malformed inputs and `str`/`UUID` subclasses fail cleanly without
     reflecting untrusted input.
  4. `roles.require_active_non_shield_operator()` `lock_row=True,
     lock_roles=False` isolation gap: `SHOW transaction_isolation ==
     'read committed'` must be enforced whenever `lock_row or lock_roles` is
     true, preventing a stale `REPEATABLE READ` / `SERIALIZABLE` snapshot from
     hiding a concurrent deactivation behind `FOR SHARE`.

All fixtures use fictional data only.
"""
from __future__ import annotations

import json
import pathlib
import sys
import unittest
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine import roles  # noqa: E402
from packages.spine.roles import (  # noqa: E402
    ShieldSeatRefused,
    is_canonical_operator_handle,
    require_active_non_shield_operator,
)
from packages.spine.verification import attest_verification  # noqa: E402

TENANT_ID = "00000000-0000-4000-8000-000000002719"
CARD_ID = "aa11bb22-cc33-4dd4-8ee5-ff6677882719"
STAGING_ID = "bb22cc33-dd44-4ee5-8ff6-001122332719"
FIXED_NOW = datetime(2026, 12, 14, 11, 0, tzinfo=timezone.utc)
VALID_CODE = "effect_requires_instrumented_or_regulated_test"
EVIDENCE = "Fictional regulated functional test confirmed at aspen west entrance."
WEAKENING = "Fictional: affected people unreachable this term; day seat verified."


class _StrSub(str):
    """Exact-`str` bypass probe (`isinstance(x, str)` is True, `type(x) is str` is False)."""


class _UuidSub(uuid.UUID):
    """Exact-`UUID` bypass probe that also spoofs `__str__`."""

    def __str__(self) -> str:
        return "SPOOFED-UUID-SUBCLASS-OUTPUT"


FORBIDDEN_SINGLE_LINE: dict[str, str] = {
    "nul": "checked\x00ok",
    "tab": "checked\tok",
    "lf": "checked\nok",
    "cr": "checked\rok",
    "crlf": "checked\r\nok",
    "ansi_esc": "checked\x1b[31mok",
    "us": "checked\x1fok",
    "del": "checked\x7fok",
    "c1_pad": "checked\x80ok",
    "c1_nel": "checked\x85ok",
    "c1_apc": "checked\x9fok",
    "line_sep": "checked\u2028ok",
    "para_sep": "checked\u2029ok",
    "bidi_lre": "checked\u202aok",
    "bidi_rle": "checked\u202bok",
    "bidi_pdf": "checked\u202cok",
    "bidi_lro": "checked\u202dok",
    "bidi_rlo": "checked\u202eok",
    "bidi_lri": "checked\u2066ok",
    "bidi_rli": "checked\u2067ok",
    "bidi_fsi": "checked\u2068ok",
    "bidi_pdi": "checked\u2069ok",
    "surrogate_hi": "checked\ud800ok",
    "surrogate_lo": "checked\udfffok",
}

INVISIBLE_ONLY: dict[str, str] = {
    "empty": "",
    "spaces": "   ",
    "zwsp": "\u200b",
    "zwj": "\u200d",
    "bom": "\ufeff",
    "ideographic_space": "\u3000",
}


def _default_directory() -> dict[str, dict]:
    return {
        "dean-rivera": {"active": True, "shield": False},
        "shield-officer": {"active": True, "shield": True},
        "shield-backup": {"active": True, "shield": True},
        "fictional-retired": {"active": False, "shield": False},
    }


class _FakeCursor:
    def __init__(self, handler, state):
        self._handler = handler
        self._state = state
        self._result = None

    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        return False

    def execute(self, sql, params=None):
        self._state["queries"].append((sql, params, self._state["tx_depth"]))
        compact = " ".join(sql.split()).upper()
        if any(compact.startswith(verb) for verb in ("INSERT ", "UPDATE ", "DELETE ")):
            self._state["writes"].append((sql, params))
        self._result = self._handler(sql, params, self._state)

    def fetchone(self):
        if isinstance(self._result, tuple) and len(self._result) == 2 and self._result[0] == "__rows__":
            rows = self._result[1]
            return rows[0] if rows else None
        return self._result

    def fetchall(self):
        if isinstance(self._result, tuple) and len(self._result) == 2 and self._result[0] == "__rows__":
            return list(self._result[1])
        return [] if self._result is None else [self._result]


class _FakeConn:
    def __init__(self, handler):
        self._handler = handler
        self.state = {
            "tx_depth": 0,
            "queries": [],
            "writes": [],
            "staged": [],
            "card_locks": [],
        }

    def cursor(self):
        return _FakeCursor(self._handler, self.state)

    @contextmanager
    def transaction(self):
        self.state["tx_depth"] += 1
        try:
            yield
        finally:
            self.state["tx_depth"] -= 1


def _make_conn(
    *,
    directory: dict | None = None,
    isolation: str = "read committed",
    session_tenant: str = TENANT_ID,
    card_tuple: tuple[str, str] | None = ("active", "work_done"),
) -> _FakeConn:
    directory = directory or _default_directory()

    def handler(sql, params, state):
        compact = " ".join(sql.split())
        upper = compact.upper()
        if compact == "SELECT spine.current_tenant()":
            return (session_tenant,)
        if upper == "SHOW TRANSACTION_ISOLATION":
            return (isolation,)
        if "LOCK TABLE SPINE.OPERATOR_ROLES IN SHARE MODE" in upper:
            return None
        if "FROM SPINE.OPERATOR_ROLES" in upper and "SHIELD_OFFICER" in upper:
            handle = params["h"] if isinstance(params, dict) else params[-1]
            entry = directory.get(handle)
            return (bool(entry and entry["shield"]),)
        if "FROM SPINE.OPERATORS" in upper:
            handle = params["h"] if isinstance(params, dict) else params[-1]
            entry = directory.get(handle)
            return None if entry is None else (entry["active"],)
        if compact.startswith("SELECT base, resolve FROM spine.cards"):
            state["card_locks"].append(params)
            return card_tuple
        if compact.startswith("SELECT key FROM spine.verification_params"):
            return ("__rows__", [(VALID_CODE,), ("affected_people_unreachable",)])
        if compact.startswith("INSERT INTO spine.event_staging"):
            state["staged"].append((params[1], json.loads(params[2])))
            return (STAGING_ID, FIXED_NOW)
        raise AssertionError(f"Unexpected SQL in 2719 offline test: {compact}")

    return _FakeConn(handler)


class VerificationRoles2719OfflineTest(unittest.TestCase):
    """Offline zero-DB witnesses for #2719 defects 1-4."""

    # ── Defect 1: 0107/0109 single-line + exact-str validation ───────────

    def test_attest_refuses_0107_0109_controls_bidi_surrogates_in_evidence(self):
        for label, bad_evidence in FORBIDDEN_SINGLE_LINE.items():
            with self.subTest(evidence=label):
                conn = _make_conn()
                with mock.patch(
                    "packages.spine.verification.leaf_class_and_source",
                    return_value=("condition.security_hardware", "ratified", "operator_attestation", {}),
                ), mock.patch("packages.spine.verification.commit_action") as m_commit:
                    with self.assertRaises(ValueError) as caught:
                        attest_verification(
                            conn,
                            tenant_id=TENANT_ID,
                            card_id=CARD_ID,
                            actor_ref="dean-rivera",
                            reason_code=VALID_CODE,
                            evidence=bad_evidence,
                        )
                self.assertIn("evidence", str(caught.exception))
                self.assertEqual(conn.state["writes"], [])
                self.assertEqual(conn.state["card_locks"], [])
                m_commit.assert_not_called()

    def test_attest_refuses_blank_invisible_and_non_exact_str_evidence(self):
        bad_cases = {
            **INVISIBLE_ONLY,
            "none": None,
            "int": 42,
            "list": ["checked ok"],
            "bytes": b"checked ok",
            "str_subclass": _StrSub(EVIDENCE),
        }
        for label, bad_evidence in bad_cases.items():
            with self.subTest(evidence=label):
                conn = _make_conn()
                with mock.patch(
                    "packages.spine.verification.leaf_class_and_source",
                    return_value=("condition.security_hardware", "ratified", "operator_attestation", {}),
                ), mock.patch("packages.spine.verification.commit_action") as m_commit:
                    with self.assertRaises(ValueError) as caught:
                        attest_verification(
                            conn,
                            tenant_id=TENANT_ID,
                            card_id=CARD_ID,
                            actor_ref="dean-rivera",
                            reason_code=VALID_CODE,
                            evidence=bad_evidence,
                        )
                self.assertIn("evidence", str(caught.exception))
                self.assertEqual(conn.state["writes"], [])
                self.assertEqual(conn.state["card_locks"], [])
                m_commit.assert_not_called()

    def test_attest_refuses_0107_0109_controls_bidi_surrogates_and_subclasses_in_override_reason(self):
        bad_overrides = {
            **FORBIDDEN_SINGLE_LINE,
            "standalone_crlf": "\r\n",
            "standalone_rlo": "\u202e",
            "int": 42,
            "list": [WEAKENING],
            "bytes": b"unreachable",
            "str_subclass": _StrSub(WEAKENING),
        }
        for label, bad_override in bad_overrides.items():
            with self.subTest(override_reason=label):
                conn = _make_conn()
                with mock.patch(
                    "packages.spine.verification.leaf_class_and_source",
                    return_value=("utility.thermal", "ratified", "affected_sample", {}),
                ), mock.patch("packages.spine.verification.commit_action") as m_commit:
                    with self.assertRaises(ValueError):
                        attest_verification(
                            conn,
                            tenant_id=TENANT_ID,
                            card_id=CARD_ID,
                            actor_ref="dean-rivera",
                            reason_code="affected_people_unreachable",
                            evidence=EVIDENCE,
                            override_reason=bad_override,
                        )
                self.assertEqual(conn.state["writes"], [])
                self.assertEqual(conn.state["card_locks"], [])
                m_commit.assert_not_called()

    def test_weakening_blank_override_reason_preserves_covenant_sentence(self):
        for missing in (None, "", "   ", "\u200b"):
            with self.subTest(override_reason=repr(missing)):
                conn = _make_conn()
                with mock.patch(
                    "packages.spine.verification.leaf_class_and_source",
                    return_value=("utility.thermal", "ratified", "affected_sample", {}),
                ), mock.patch("packages.spine.verification.commit_action") as m_commit:
                    with self.assertRaises(ValueError) as caught:
                        attest_verification(
                            conn,
                            tenant_id=TENANT_ID,
                            card_id=CARD_ID,
                            actor_ref="dean-rivera",
                            reason_code="affected_people_unreachable",
                            evidence=EVIDENCE,
                            override_reason=missing,
                        )
                self.assertIn("WEAKENING", str(caught.exception))
                self.assertIn("affected_sample", str(caught.exception))
                self.assertEqual(conn.state["writes"], [])
                m_commit.assert_not_called()

    def test_attest_refuses_str_subclass_actor_ref_and_reason_code(self):
        conn = _make_conn()
        with mock.patch("packages.spine.verification.commit_action") as m_commit:
            with self.assertRaises(ValueError):
                attest_verification(
                    conn,
                    tenant_id=TENANT_ID,
                    card_id=CARD_ID,
                    actor_ref=_StrSub("dean-rivera"),
                    reason_code=VALID_CODE,
                    evidence=EVIDENCE,
                )
        self.assertEqual(
            [q for q, _, _ in conn.state["queries"]],
            ["SELECT spine.current_tenant()"],
        )
        self.assertEqual(conn.state["writes"], [])
        m_commit.assert_not_called()

        conn2 = _make_conn()
        with mock.patch(
            "packages.spine.verification.leaf_class_and_source",
            return_value=("condition.security_hardware", "ratified", "operator_attestation", {}),
        ), mock.patch("packages.spine.verification.commit_action") as m_commit:
            with self.assertRaises(ValueError):
                attest_verification(
                    conn2,
                    tenant_id=TENANT_ID,
                    card_id=CARD_ID,
                    actor_ref="dean-rivera",
                    reason_code=_StrSub(VALID_CODE),
                    evidence=EVIDENCE,
                )
        self.assertEqual(conn2.state["writes"], [])
        m_commit.assert_not_called()

    def test_attest_accepts_lawful_bidi_marks_and_visible_plus_zwsp_verbatim(self):
        lawful_evidence = "Hall A\u200e cleared\u200f and\u061c checked\u200b"
        lawful_override = "Residents away\u200e this term\u200b"
        conn = _make_conn()
        with mock.patch(
            "packages.spine.verification.leaf_class_and_source",
            return_value=("utility.thermal", "ratified", "affected_sample", {}),
        ), mock.patch("packages.spine.verification.commit_action") as m_commit:
            result = attest_verification(
                conn,
                tenant_id=TENANT_ID,
                card_id=CARD_ID,
                actor_ref="dean-rivera",
                reason_code="affected_people_unreachable",
                evidence=lawful_evidence,
                override_reason=lawful_override,
            )
        self.assertEqual(result["card_id"], CARD_ID)
        self.assertEqual(len(conn.state["staged"]), 1)
        staged_card_id, payload = conn.state["staged"][0]
        self.assertEqual(staged_card_id, CARD_ID)
        self.assertEqual(payload["evidence"], lawful_evidence)
        self.assertEqual(payload["override"]["reason"], lawful_override)
        self.assertEqual(payload["override"]["evidence"], lawful_evidence)
        m_commit.assert_called_once()

    # ── Defect 2: Ruling-140 ordering inversion ──────────────────────────

    def test_ruling_140_shield_seats_refused_before_evidence_and_override_validation(self):
        bad_payloads = (
            ("blank_evidence", "", None),
            ("zwsp_evidence", "\u200b", None),
            ("newline_evidence", "ok\nline", None),
            ("ansi_evidence", "ok\x1b[31mred", None),
            ("bidi_rlo_evidence", "ok\u202ereversed", None),
            ("bidi_lri_evidence", "ok\u2066isolated", None),
            ("surrogate_evidence", "ok\ud800tail", None),
            ("none_evidence", None, None),
            ("int_evidence", 99, None),
            ("subclass_evidence", _StrSub(EVIDENCE), None),
            ("blank_override", EVIDENCE, ""),
            ("newline_override", EVIDENCE, "ok\nline"),
            ("bidi_override", EVIDENCE, "ok\u202eline"),
            ("subclass_override", EVIDENCE, _StrSub(WEAKENING)),
        )
        for seat in ("shield-officer", "shield-backup"):
            for label, bad_ev, bad_ov in bad_payloads:
                with self.subTest(seat=seat, case=label):
                    conn = _make_conn()
                    with mock.patch(
                        "packages.spine.verification.leaf_class_and_source",
                        side_effect=AssertionError("leaf read must not run for shield seat"),
                    ), mock.patch("packages.spine.verification.commit_action") as m_commit:
                        with self.assertRaises(ShieldSeatRefused):
                            attest_verification(
                                conn,
                                tenant_id=TENANT_ID,
                                card_id=CARD_ID,
                                actor_ref=seat,
                                reason_code="not_a_real_code",
                                evidence=bad_ev,
                                override_reason=bad_ov,
                            )
                    self.assertEqual(conn.state["writes"], [])
                    self.assertEqual(conn.state["card_locks"], [])
                    m_commit.assert_not_called()

    # ── Defect 3: Canonical RFC-4122 card_id & no reflection ─────────────

    def test_attest_canonicalizes_card_id_across_all_pg_uuid_forms(self):
        variants = {
            "canonical": CARD_ID,
            "uppercase": CARD_ID.upper(),
            "hex32_lower": CARD_ID.replace("-", ""),
            "hex32_upper": CARD_ID.replace("-", "").upper(),
            "braced_lower": "{" + CARD_ID + "}",
            "braced_upper": "{" + CARD_ID.upper() + "}",
            "braced_hex32": "{" + CARD_ID.replace("-", "").upper() + "}",
            "uuid_obj": uuid.UUID(CARD_ID),
        }
        for label, variant in variants.items():
            with self.subTest(variant=label):
                conn = _make_conn()
                with mock.patch(
                    "packages.spine.verification.leaf_class_and_source",
                    return_value=("condition.security_hardware", "ratified", "operator_attestation", {}),
                ), mock.patch("packages.spine.verification.commit_action") as m_commit:
                    result = attest_verification(
                        conn,
                        tenant_id=TENANT_ID,
                        card_id=variant,
                        actor_ref="dean-rivera",
                        reason_code=VALID_CODE,
                        evidence=EVIDENCE,
                    )
                self.assertIs(type(result["card_id"]), str)
                self.assertEqual(result["card_id"], CARD_ID)
                self.assertEqual(conn.state["card_locks"], [(TENANT_ID, CARD_ID)])
                self.assertEqual(conn.state["staged"][0][0], CARD_ID)
                m_commit.assert_called_once()
                self.assertEqual(m_commit.call_args.args[2], CARD_ID)

    def test_attest_refuses_malformed_and_subclass_card_id_without_reflection(self):
        sentinel = "SENTINEL-UNTRUSTED-CARD-REF"
        bad_ids = {
            "empty": "",
            "sentinel": sentinel,
            "urn_prefix": f"urn:uuid:{CARD_ID}",
            "trailing_newline": f"{CARD_ID}\n",
            "leading_space": f" {CARD_ID}",
            "none": None,
            "int": 12345,
            "str_subclass": _StrSub(CARD_ID),
            "uuid_subclass": _UuidSub(CARD_ID),
        }
        for label, bad_id in bad_ids.items():
            with self.subTest(card_id=label):
                conn = _make_conn()
                with mock.patch("packages.spine.verification.commit_action") as m_commit:
                    with self.assertRaises(ValueError) as caught:
                        attest_verification(
                            conn,
                            tenant_id=TENANT_ID,
                            card_id=bad_id,
                            actor_ref="dean-rivera",
                            reason_code=VALID_CODE,
                            evidence=EVIDENCE,
                        )
                msg = str(caught.exception)
                self.assertNotIn(sentinel, msg)
                self.assertNotIn(CARD_ID, msg)
                self.assertNotIn("SPOOFED-UUID-SUBCLASS-OUTPUT", msg)
                self.assertEqual(conn.state["writes"], [])
                self.assertEqual(conn.state["card_locks"], [])
                m_commit.assert_not_called()

    # ── Defect 4: roles.require_active_non_shield_operator isolation ─────

    def test_require_active_non_shield_operator_checks_isolation_when_lock_row_true_and_lock_roles_false(self):
        for iso in ("repeatable read", "serializable"):
            for lock_row, lock_roles in ((True, False), (True, True), (False, True)):
                with self.subTest(isolation=iso, lock_row=lock_row, lock_roles=lock_roles):
                    conn = _make_conn(isolation=iso)
                    with conn.transaction(), conn.cursor() as cur:
                        with self.assertRaises(ValueError) as caught:
                            require_active_non_shield_operator(
                                cur,
                                TENANT_ID,
                                "dean-rivera",
                                lock_row=lock_row,
                                lock_roles=lock_roles,
                            )
                    self.assertIn("READ COMMITTED", str(caught.exception))
                    op_queries = [
                        q for q, _, _ in conn.state["queries"]
                        if "SPINE.OPERATORS" in " ".join(q.split()).upper()
                    ]
                    self.assertEqual(
                        op_queries,
                        [],
                        "must fail closed on isolation before locking spine.operators",
                    )

        # Positive control: lock_row=True, lock_roles=False under READ COMMITTED
        # checks SHOW transaction_isolation, locks spine.operators FOR SHARE,
        # skips LOCK TABLE spine.operator_roles, and enforces shield/active checks.
        conn_ok = _make_conn(isolation="read committed")
        with conn_ok.transaction(), conn_ok.cursor() as cur:
            require_active_non_shield_operator(
                cur, TENANT_ID, "dean-rivera", lock_row=True, lock_roles=False
            )
        sqls = [" ".join(q.split()).upper() for q, _, _ in conn_ok.state["queries"]]
        self.assertIn("SHOW TRANSACTION_ISOLATION", sqls)
        self.assertTrue(
            any("SPINE.OPERATORS" in s and "FOR SHARE" in s for s in sqls),
            sqls,
        )
        self.assertFalse(
            any("LOCK TABLE SPINE.OPERATOR_ROLES" in s for s in sqls),
            sqls,
        )

        # Shield seat still refused with lock_row=True, lock_roles=False
        conn_shield = _make_conn(isolation="read committed")
        with conn_shield.transaction(), conn_shield.cursor() as cur:
            with self.assertRaises(ShieldSeatRefused):
                require_active_non_shield_operator(
                    cur, TENANT_ID, "shield-officer", lock_row=True, lock_roles=False
                )

        # lock_row=False, lock_roles=False requests no locks and does not gate on isolation
        conn_unlocked = _make_conn(isolation="repeatable read")
        with conn_unlocked.transaction(), conn_unlocked.cursor() as cur:
            require_active_non_shield_operator(
                cur, TENANT_ID, "dean-rivera", lock_row=False, lock_roles=False
            )
        self.assertNotIn(
            "SHOW TRANSACTION_ISOLATION",
            [" ".join(q.split()).upper() for q, _, _ in conn_unlocked.state["queries"]],
        )

    def test_is_canonical_operator_handle_rejects_str_subclass(self):
        self.assertTrue(is_canonical_operator_handle("dean-rivera"))
        self.assertFalse(is_canonical_operator_handle(_StrSub("dean-rivera")))
        conn = _make_conn()
        with conn.transaction(), conn.cursor() as cur:
            with self.assertRaises(ValueError):
                require_active_non_shield_operator(cur, TENANT_ID, _StrSub("dean-rivera"))
        # #3296: tenancy runs strictly before handle validation; zero domain SQL/writes occur.
        self.assertEqual(
            [q for q, _, _ in conn.state["queries"]],
            ["SELECT spine.current_tenant()"],
        )
        self.assertEqual(conn.state["writes"], [])


if __name__ == "__main__":
    unittest.main()
