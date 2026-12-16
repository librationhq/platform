"""Zero-DB red-first unit tests for Batch 53D (#3161, #3162, #3163, #3164).

Classified ``--no-database`` by ``road/suite.py`` (no ``db_util`` import).
All fixtures use fictional data only (``@example.edu``, ``555-01xx``, fixed UTC
timestamps).

Covers:
  * #3161 (P1) `triage/handoff.py`:
      - `_proof_status()` recomputes the exact 20-key `0127::eh_artifact_prepare`
        `ratification_proof` payload from `row`/`snap`/`request` and checks
        `row["ratification_proof"]`, `event_staging.payload`, and
        `spine.events.payload` (minus `_actor`) with strict recursive JSON
        value + exact Python type equality (`1 != 1.0`, `True != 1`, `False != 0`).
      - `load_authority()` refuses `mode != "fake_auto"` (e.g., `"human_relay"`),
        refuses validity spans != `SETTINGS["artifact_validity_seconds"]`
        (e.g., 100-year TTL, +1s, -1s), and translates corrupt stored DB bodies
        into `HandoffRefused("store_refused", ..., 409)` (never leaking 422
        `"invalid_body"`).
  * #3162 (P2) `triage/handoff.py`:
      - `_observe()` detects whether `lookup_observations` actually grew (vs.
        `0127::eh_attempt_guard` `RETURN OLD` on repeated `unavailable`/`conflict`).
      - `_recover()` increments `out["recovered"]` ONLY when `_observe()`
        actually appended a new lookup observation.
  * #3163 (P1) `triage/ratify.py`:
      - `dispose_not_campus()` raises `ActionRefused(safe_sentence, _card,
        ("harm_correction",))` instead of bare `ValueError`.
      - `commit_action()` catches `ActionRefused`, commits the inner savepoint
        cleanly with zero writes (preserving the `FOR NO KEY UPDATE` card lock
        in nested caller transactions), and re-raises `ActionRefused`.
      - Refusal sentence NEVER reflects `card_id`, `notice_id`, or
        `correction_event_id` UUIDs and NEVER emits `"correction_unreadable 0"`
        when `people == 0`.
  * #3164 (P2) `triage/handoff.py`:
      - `sweep()` validates `claimant` at entry BEFORE any connection/DB/pass
        work (`type(claimant) is str`, `1 <= len(claimant) <= 128`,
        `is_visible_single_line(claimant)`), raising
        `HandoffRefused("invalid_body", ..., 422)` without raw reflection.
"""
from __future__ import annotations

from contextlib import contextmanager, nullcontext
import copy
from datetime import datetime, timedelta, timezone
import hashlib
import json
from types import SimpleNamespace
import unittest
from unittest import mock

import psycopg
from psycopg.pq import TransactionStatus

from packages.spine.api import console_api
from packages.spine.route.apply import ActionRefused
from packages.spine.triage import handoff, ratify as ratify_mod


TENANT_ID = "00000000-0000-4000-8000-0000000053d0"
ARTIFACT_ID = "11111111-1111-4111-8111-1111111153d1"
REQUEST_ID = "22222222-2222-4222-8222-2222222253d2"
RATIFIER_ID = "33333333-3333-4333-8333-3333333353d3"
OWNER_ID = "44444444-4444-4444-8444-4444444453d4"
EPISODE_ID = "55555555-5555-4555-8555-5555555553d5"
ATTEMPT_ID = "66666666-6666-4666-8666-6666666653d6"
STORE_UUID = "77777777-7777-4777-8777-7777777753d7"
CARD_ID = "88888888-8888-4888-8888-8888888853d8"
STAGING_ID = "99999999-9999-4999-8999-9999999953d9"
CORR_EVENT_ID = "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaa53da"
NOTICE_ID = "bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbb53db"

FIXED_NOW = datetime(2026, 8, 4, 4, 0, 0, 123450, tzinfo=timezone.utc)
FIXED_EXPIRES = FIXED_NOW + timedelta(seconds=handoff.SETTINGS["artifact_validity_seconds"])
GRAPH_REF = "meridian-ridge-graph/v0"


def _eh_time(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")


def _build_artifact_fixture(
    *,
    mode: str = "fake_auto",
    valid_from: datetime = FIXED_NOW,
    expires_at: datetime | None = None,
    contacts: list[dict] | None = None,
    reason: str = "Fictional standing emergency handoff ladder ratification.",
    revision: int = 1,
    replaces_artifact_id: str | None = None,
    ratified_by: str = "dean-rivera",
    owner_handle: str = "ops-chen",
):
    """Build an artifact row, staging row, and sealed event row matching
    `0127::eh_artifact_prepare` byte for byte."""
    if expires_at is None:
        expires_at = valid_from + timedelta(seconds=handoff.SETTINGS["artifact_validity_seconds"])
    if contacts is None:
        contacts = [
            {"contact_ref": "campus-safety-desk", "endpoint": "555-0142"},
            {"contact_ref": "campus-night-ops", "endpoint": "555-0199"},
        ]
    body = {
        "request_id": REQUEST_ID,
        "replaces_artifact_id": replaces_artifact_id,
        "reason": reason,
        "owner_handle": owner_handle,
        "contacts": contacts,
        "template_id": handoff.TEMPLATE_ID,
        "mode": mode,
    }
    req_snap = {
        "action": "ratify",
        "tenant_id": TENANT_ID,
        "actor_id": RATIFIER_ID,
        "body": body,
        "graph_release_ref": GRAPH_REF,
    }
    vf_eh = _eh_time(valid_from)
    ea_eh = _eh_time(expires_at)
    snap = {
        "schema": handoff.SCHEMA,
        "simulation": True,
        "tenant_id": TENANT_ID,
        "artifact_id": ARTIFACT_ID,
        "request_id": REQUEST_ID,
        "request_snapshot": req_snap,
        "revision": revision,
        "replaces_artifact_id": replaces_artifact_id,
        "class": "emergency_handoff",
        "mode": mode,
        "ratifier_operator_id": RATIFIER_ID,
        "ratified_by": ratified_by,
        "owner_operator_id": OWNER_ID,
        "owner_handle": owner_handle,
        "contacts": contacts,
        "template_id": handoff.TEMPLATE_ID,
        "template_text": handoff.TEMPLATE,
        "slot_types": {"card_id": "uuid", "report_id": "uuid"},
        "graph_release_ref": GRAPH_REF,
        "settings_version": 1,
        "valid_from": vf_eh,
        "expires_at": ea_eh,
    }
    snap_canon = handoff.canonical(snap)
    art_sha = hashlib.sha256(snap_canon).hexdigest()
    proof_contacts = [
        {
            "contact_ref": item["contact_ref"],
            "endpoint_sha256": hashlib.sha256(item["endpoint"].encode("utf-8")).hexdigest(),
        }
        for item in contacts
    ]
    proof = {
        "schema": handoff.SCHEMA,
        "scope": "tenant",
        "simulation": True,
        "artifact_id": ARTIFACT_ID,
        "request_id": REQUEST_ID,
        "revision": revision,
        "artifact_sha256": art_sha,
        "replaces_artifact_id": replaces_artifact_id,
        "class": "emergency_handoff",
        "mode": mode,
        "owner_operator_id": OWNER_ID,
        "contacts": proof_contacts,
        "template_sha256": hashlib.sha256(handoff.TEMPLATE.encode("utf-8")).hexdigest(),
        "slot_types": {"card_id": "uuid", "report_id": "uuid"},
        "graph_release_ref": GRAPH_REF,
        "settings_version": 1,
        "valid_from": vf_eh,
        "expires_at": ea_eh,
        "reason": reason,
        "_actor": {"type": "human", "ref": ratified_by},
    }
    row = {
        "tenant_id": TENANT_ID,
        "artifact_id": ARTIFACT_ID,
        "request_id": REQUEST_ID,
        "request_snapshot": req_snap,
        "request_canonical_hex": handoff.canonical(req_snap).hex(),
        "artifact_snapshot": snap,
        "artifact_canonical_hex": snap_canon.hex(),
        "artifact_sha256": art_sha,
        "ratification_proof": proof,
        "revision": revision,
        "replaces_artifact_id": replaces_artifact_id,
        "mode": mode,
        "ratifier_operator_id": RATIFIER_ID,
        "ratified_by": ratified_by,
        "owner_operator_id": OWNER_ID,
        "owner_handle": owner_handle,
        "graph_release_ref": GRAPH_REF,
        "settings_version": 1,
        # Simulate PostgreSQL to_jsonb(timestamptz) with +00:00 and trimmed trailing 0
        "valid_from": valid_from.isoformat().replace("123450", "12345"),
        "expires_at": expires_at.isoformat().replace("123450", "12345"),
    }
    sealed_payload = {k: v for k, v in proof.items() if k != "_actor"}
    stage_row = (STAGING_ID, None, copy.deepcopy(proof), True, FIXED_NOW)
    event_row = _build_event_row(sealed_payload, actor_ref=ratified_by)
    return row, stage_row, event_row


def _build_event_row(payload: dict, *, actor_ref: str = "dean-rivera", seq: int = 1):
    envelope = {
        "tenant_id": TENANT_ID,
        "seq": seq,
        "card_id": None,
        "literal": "emergency_handoff.artifact_ratified",
        "actor": {"type": "human", "ref": actor_ref},
        "payload": payload,
    }
    encoded = json.dumps(
        envelope, sort_keys=True, separators=(",", ":"),
        ensure_ascii=True, allow_nan=False,
    ).encode("utf-8")
    digest = hashlib.sha256(encoded).digest()
    return (seq, None, "human", actor_ref, payload, encoded, None, digest, FIXED_NOW)


class _ProofCursor:
    """Minimal cursor stub serving `_proof_status` queries."""

    def __init__(self, *, stages, events, quarantined=False):
        self._stages = stages
        self._events = events
        self._quarantined = quarantined
        self._rows = []

    def execute(self, sql: str, params=()):
        q = " ".join(sql.split())
        if "FROM spine.event_staging" in q:
            self._rows = list(self._stages)
        elif "FROM spine.staging_quarantine" in q:
            self._rows = [(1,)] if self._quarantined else []
        elif "FROM spine.events" in q:
            self._rows = list(self._events)
        else:
            raise AssertionError(f"Unexpected SQL in _ProofCursor: {q}")
        return self

    def fetchall(self):
        return list(self._rows)

    def fetchone(self):
        return self._rows[0] if self._rows else None


class _AuthorityConn:
    """Zero-DB autocommit connection double driving `load_authority` end-to-end."""

    def __init__(self, *, row, stage_row, event_row, now=FIXED_NOW):
        self.closed = False
        self.autocommit = True
        self.isolation_level = psycopg.IsolationLevel.READ_COMMITTED
        self.info = SimpleNamespace(transaction_status=TransactionStatus.IDLE)
        self._row = row
        self._stage_row = stage_row
        self._event_row = event_row
        self._now = now
        self._rows = []

    @contextmanager
    def transaction(self):
        prev = self.info.transaction_status
        self.info.transaction_status = TransactionStatus.INTRANS
        try:
            yield
        finally:
            self.info.transaction_status = prev

    def cursor(self):
        return nullcontext(self)

    def execute(self, sql: str, params=()):
        q = " ".join(sql.split())
        self._rows = []
        if q == "SHOW transaction_isolation":
            self._rows = [("read committed",)]
        elif q == "SELECT spine.current_tenant()":
            self._rows = [(TENANT_ID,)]
        elif q.startswith(("SET LOCAL ", "LOCK TABLE ")):
            pass
        elif q.startswith("SELECT synthetic FROM spine.tenants"):
            self._rows = [(True,)]
        elif q.startswith("SELECT settings FROM spine.emergency_handoff_settings"):
            self._rows = [(dict(handoff.SETTINGS),)]
        elif q.startswith("SELECT to_jsonb(a) FROM spine.emergency_handoff_artifacts"):
            self._rows = [(self._row,)]
        elif q.startswith("SELECT artifact_id FROM spine.emergency_handoff_heads"):
            self._rows = [(ARTIFACT_ID,)]
        elif q.startswith("SELECT 1 FROM spine.emergency_handoff_revocations"):
            self._rows = []
        elif q == "SELECT clock_timestamp()":
            self._rows = [(self._now,)]
        elif q.startswith("SELECT r.release_id FROM spine.graph_releases"):
            self._rows = [(GRAPH_REF,)]
        elif q.startswith("SELECT o.handle FROM spine.operators o"):
            oid = params["oid"]
            if oid == RATIFIER_ID:
                self._rows = [(self._row["ratified_by"],)]
            elif oid == OWNER_ID:
                self._rows = [(self._row["owner_handle"],)]
        elif "FROM spine.event_staging" in q:
            self._rows = [self._stage_row] if self._stage_row is not None else []
        elif "FROM spine.staging_quarantine" in q:
            self._rows = []
        elif "FROM spine.events" in q:
            self._rows = [self._event_row] if self._event_row is not None else []
        else:
            raise AssertionError(f"Unexpected SQL in _AuthorityConn: {q}")
        return self

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def fetchall(self):
        return list(self._rows)


class HandoffProofBindingAndAuthorityLoaderTest(unittest.TestCase):
    """#3161: 20-key proof recomputation, strict JSON type equality,
    mode='fake_auto', exact TTL span, and corrupt DB body 409 translation."""

    def test_genuine_20_key_proof_seals_and_loads_authority(self):
        row, stage_row, event_row = _build_artifact_fixture()
        self.assertEqual(len(row["ratification_proof"]), 20)
        cur = _ProofCursor(stages=[stage_row], events=[event_row])
        self.assertEqual(handoff._proof_status(cur, TENANT_ID, row), "sealed")

        conn = _AuthorityConn(row=row, stage_row=stage_row, event_row=event_row)
        authority = handoff.load_authority(conn, tenant_id=TENANT_ID, artifact_id=ARTIFACT_ID)
        self.assertEqual(authority.artifact_id, ARTIFACT_ID)
        self.assertEqual(authority.mode, "fake_auto")
        expected_contacts = tuple(
            (c["contact_ref"], c["endpoint"])
            for c in row["artifact_snapshot"]["contacts"]
        )
        self.assertEqual(authority.contacts, expected_contacts)

    def test_proof_status_refuses_partial_2_key_stub_even_when_all_three_copies_agree(self):
        row, _, _ = _build_artifact_fixture()
        stub = {"artifact_id": ARTIFACT_ID, "_actor": {"type": "human", "ref": "dean-rivera"}}
        row["ratification_proof"] = stub
        stage_row = (STAGING_ID, None, copy.deepcopy(stub), True, FIXED_NOW)
        event_row = _build_event_row({"artifact_id": ARTIFACT_ID})
        cur = _ProofCursor(stages=[stage_row], events=[event_row])
        self.assertEqual(handoff._proof_status(cur, TENANT_ID, row), "refused")

    def test_proof_status_and_read_artifact_refuse_tampered_row_valid_from_or_expires_at(self):
        """[P1-1]: `_expected_ratification_proof` must validate and bind
        `row['valid_from']` and `row['expires_at']` against `artifact_snapshot`
        so `read_artifact()` returns `proof_status='refused'` on any column
        tampering (2126, garbage, None, missing, naive, wrong type, or mismatch)."""
        tamper_cases = [
            ("expires_at_2126", lambda r: r.__setitem__("expires_at", "2126-08-04T04:00:00.123450+00:00")),
            ("valid_from_shifted", lambda r: r.__setitem__("valid_from", "2020-08-04T04:00:00.123450+00:00")),
            ("both_shifted_back_7d", lambda r: (
                r.__setitem__("valid_from", (FIXED_NOW - timedelta(days=7)).isoformat()),
                r.__setitem__("expires_at", (FIXED_EXPIRES - timedelta(days=7)).isoformat()),
            )),
            ("expires_at_garbage", lambda r: r.__setitem__("expires_at", "not-a-timestamp")),
            ("valid_from_garbage", lambda r: r.__setitem__("valid_from", "garbage")),
            ("expires_at_none", lambda r: r.__setitem__("expires_at", None)),
            ("valid_from_none", lambda r: r.__setitem__("valid_from", None)),
            ("expires_at_missing", lambda r: r.pop("expires_at")),
            ("valid_from_missing", lambda r: r.pop("valid_from")),
            ("expires_at_naive", lambda r: r.__setitem__(
                "expires_at", FIXED_EXPIRES.replace(tzinfo=None).isoformat())),
            ("valid_from_naive", lambda r: r.__setitem__(
                "valid_from", FIXED_NOW.replace(tzinfo=None).isoformat())),
            ("expires_at_int", lambda r: r.__setitem__("expires_at", 12345)),
            ("expires_at_raw_datetime", lambda r: r.__setitem__("expires_at", FIXED_EXPIRES)),
            ("expires_at_str_subclass", lambda r: r.__setitem__(
                "expires_at", _StrSubclass(FIXED_EXPIRES.isoformat()))),
        ]
        for label, mutate in tamper_cases:
            with self.subTest(case=label):
                row, stage_row, event_row = _build_artifact_fixture()
                mutate(row)
                cur = _ProofCursor(stages=[stage_row], events=[event_row])
                self.assertEqual(handoff._proof_status(cur, TENANT_ID, row), "refused")
                if "valid_from" in row and "expires_at" in row:
                    # Also verify through read_artifact() public entry point.
                    read_conn = _AuthorityConn(row=row, stage_row=stage_row, event_row=event_row)
                    orig_execute = read_conn.execute

                    def _exec_with_runtime_read(sql, params=(), _orig=orig_execute, _c=read_conn):
                        q = " ".join(sql.split())
                        if q.startswith("WITH m AS (SELECT clock_timestamp() AS moment)"):
                            _c._rows = [(None, None)]
                            return _c
                        return _orig(sql, params)

                    read_conn.execute = _exec_with_runtime_read
                    out = handoff.read_artifact(
                        read_conn, tenant_id=TENANT_ID, artifact_id=ARTIFACT_ID,
                    )
                    self.assertEqual(out["proof_status"], "refused")

    def test_proof_status_refuses_tampering_of_any_of_the_20_keys(self):
        tamper_cases = [
            ("schema", "emergency-handoff/v2"),
            ("scope", "global"),
            ("simulation", False),
            ("request_id", "99999999-9999-4999-8999-999999999999"),
            ("revision", 2),
            ("artifact_sha256", "0" * 64),
            ("replaces_artifact_id", "99999999-9999-4999-8999-999999999999"),
            ("class", "other_handoff"),
            ("mode", "human_relay"),
            ("owner_operator_id", RATIFIER_ID),
            ("contacts", [{"contact_ref": "campus-safety-desk", "endpoint_sha256": "0" * 64}]),
            ("template_sha256", "0" * 64),
            ("slot_types", {"card_id": "text", "report_id": "uuid"}),
            ("graph_release_ref", "meridian-ridge-graph/v99"),
            ("settings_version", 2),
            ("valid_from", _eh_time(FIXED_NOW - timedelta(seconds=1))),
            ("expires_at", _eh_time(FIXED_EXPIRES + timedelta(days=365))),
            ("reason", "Tampered reason."),
        ]
        for key, forged_value in tamper_cases:
            with self.subTest(tampered_key=key):
                row, _, _ = _build_artifact_fixture()
                forged_proof = copy.deepcopy(row["ratification_proof"])
                forged_proof[key] = forged_value
                row["ratification_proof"] = forged_proof
                stage_row = (STAGING_ID, None, copy.deepcopy(forged_proof), True, FIXED_NOW)
                sealed = {k: v for k, v in forged_proof.items() if k != "_actor"}
                event_row = _build_event_row(sealed)
                cur = _ProofCursor(stages=[stage_row], events=[event_row])
                self.assertEqual(handoff._proof_status(cur, TENANT_ID, row), "refused")

    def test_proof_status_enforces_strict_python_type_equality_across_staging_and_events(self):
        # Direct strict equality checks including False != 0 and float != int.
        self.assertFalse(handoff._json_strict_equal(1, 1.0))
        self.assertFalse(handoff._json_strict_equal(0, 0.0))
        self.assertFalse(handoff._json_strict_equal(True, 1))
        self.assertFalse(handoff._json_strict_equal(False, 0))
        self.assertFalse(handoff._json_strict_equal({"k": False}, {"k": 0}))
        self.assertTrue(handoff._json_strict_equal({"k": [1, True, False, None, "x"]}, {"k": [1, True, False, None, "x"]}))

        # In Python: 1 == 1.0, True == 1, False == 0. Strict equality MUST reject all.
        type_mutations = [
            ("revision_float_in_staging", "staging", "revision", 1.0),
            ("settings_version_bool_in_staging", "staging", "settings_version", True),
            ("simulation_int_in_staging", "staging", "simulation", 1),
            ("revision_float_in_events", "events", "revision", 1.0),
            ("settings_version_bool_in_events", "events", "settings_version", True),
            ("simulation_int_in_events", "events", "simulation", 1),
            ("revision_float_in_row_proof", "row", "revision", 1.0),
            ("simulation_int_in_row_proof", "row", "simulation", 1),
        ]
        for label, target, key, bad_val in type_mutations:
            with self.subTest(case=label):
                row, stage_row, event_row = _build_artifact_fixture()
                if target == "row":
                    row["ratification_proof"][key] = bad_val
                elif target == "staging":
                    sid, card_id, payload, folded, created_at = stage_row
                    payload[key] = bad_val
                    stage_row = (sid, card_id, payload, folded, created_at)
                else:
                    seq, card, typ, ref, payload, stored, prev, digest, rec = event_row
                    payload[key] = bad_val
                    event_row = (seq, card, typ, ref, payload, stored, prev, digest, rec)
                cur = _ProofCursor(stages=[stage_row], events=[event_row])
                self.assertEqual(handoff._proof_status(cur, TENANT_ID, row), "refused")

    def test_load_authority_refuses_human_relay_mode_while_proof_status_remains_sealed(self):
        row, stage_row, event_row = _build_artifact_fixture(mode="human_relay")
        cur = _ProofCursor(stages=[stage_row], events=[event_row])
        self.assertEqual(handoff._proof_status(cur, TENANT_ID, row), "sealed")

        conn = _AuthorityConn(row=row, stage_row=stage_row, event_row=event_row)
        with self.assertRaises(handoff.HandoffRefused) as caught:
            handoff.load_authority(conn, tenant_id=TENANT_ID, artifact_id=ARTIFACT_ID)
        self.assertEqual(caught.exception.code, "shadow_relay")
        self.assertEqual(caught.exception.status, 409)

    def test_load_authority_refuses_non_exact_validity_ttl_including_100_year_ttl(self):
        bad_spans = [
            ("100_years", timedelta(days=36525)),
            ("plus_one_second", timedelta(seconds=handoff.SETTINGS["artifact_validity_seconds"] + 1)),
            ("minus_one_second", timedelta(seconds=handoff.SETTINGS["artifact_validity_seconds"] - 1)),
        ]
        for label, span in bad_spans:
            with self.subTest(span=label):
                row, stage_row, event_row = _build_artifact_fixture(
                    valid_from=FIXED_NOW,
                    expires_at=FIXED_NOW + span,
                )
                conn = _AuthorityConn(row=row, stage_row=stage_row, event_row=event_row)
                with self.assertRaises(handoff.HandoffRefused) as caught:
                    handoff.load_authority(conn, tenant_id=TENANT_ID, artifact_id=ARTIFACT_ID)
                self.assertEqual(caught.exception.code, "store_refused")
                self.assertEqual(caught.exception.status, 409)

    def test_load_authority_translates_corrupt_stored_db_body_to_409_store_refused_never_422(self):
        corrupt_cases = [
            ("non_fictional_endpoint", lambda b: b["contacts"][0].update({"endpoint": "not-a-reserved-endpoint"})),
            ("unknown_template", lambda b: b.update({"template_id": "forged_template_v9"})),
            ("unknown_mode", lambda b: b.update({"mode": "unrestricted_auto"})),
            ("blank_reason", lambda b: b.update({"reason": "   "})),
            ("missing_key", lambda b: b.pop("reason")),
        ]
        # Also verify non-integer float in stored DB body fails as 409 store_refused, never 422.
        float_row, float_stage, float_event = _build_artifact_fixture()
        float_row["request_snapshot"]["body"]["reason"] = 1.5
        float_conn = _AuthorityConn(row=float_row, stage_row=float_stage, event_row=float_event)
        with self.assertRaises(handoff.HandoffRefused) as float_caught:
            handoff.load_authority(float_conn, tenant_id=TENANT_ID, artifact_id=ARTIFACT_ID)
        self.assertEqual(float_caught.exception.code, "store_refused")
        self.assertEqual(float_caught.exception.status, 409)
        for label, mutator in corrupt_cases:
            with self.subTest(case=label):
                row, stage_row, event_row = _build_artifact_fixture()
                corrupt_body = copy.deepcopy(row["request_snapshot"]["body"])
                mutator(corrupt_body)
                req_snap = copy.deepcopy(row["request_snapshot"])
                req_snap["body"] = corrupt_body
                snap = copy.deepcopy(row["artifact_snapshot"])
                snap["request_snapshot"] = req_snap
                if "contacts" in corrupt_body:
                    snap["contacts"] = corrupt_body["contacts"]
                if "template_id" in corrupt_body:
                    snap["template_id"] = corrupt_body["template_id"]
                if "mode" in corrupt_body:
                    snap["mode"] = corrupt_body["mode"]
                    row["mode"] = corrupt_body["mode"]
                row["request_snapshot"] = req_snap
                row["request_canonical_hex"] = handoff.canonical(req_snap).hex()
                row["artifact_snapshot"] = snap
                snap_canon = handoff.canonical(snap)
                row["artifact_canonical_hex"] = snap_canon.hex()
                row["artifact_sha256"] = hashlib.sha256(snap_canon).hexdigest()

                conn = _AuthorityConn(row=row, stage_row=stage_row, event_row=event_row)
                with self.assertRaises(handoff.HandoffRefused) as caught:
                    handoff.load_authority(conn, tenant_id=TENANT_ID, artifact_id=ARTIFACT_ID)
                self.assertEqual(caught.exception.code, "store_refused")
                self.assertEqual(caught.exception.status, 409)


class _RecoverConn:
    """Zero-DB connection double exercising `_recover()` and `_observe()`."""

    def __init__(self, *, initial_len: int, trigger_return_old: bool, state: str = "reconcile",
                 recovery_pending: bool = True):
        self.closed = False
        self.autocommit = True
        self.isolation_level = psycopg.IsolationLevel.READ_COMMITTED
        self.info = SimpleNamespace(transaction_status=TransactionStatus.IDLE)
        self.obs_len = initial_len
        self.trigger_return_old = trigger_return_old
        self.state = state
        self.recovery_pending = recovery_pending
        self._rows = []

    @contextmanager
    def transaction(self):
        prev = self.info.transaction_status
        self.info.transaction_status = TransactionStatus.INTRANS
        try:
            yield
        finally:
            self.info.transaction_status = prev

    def cursor(self):
        return nullcontext(self)

    def execute(self, sql: str, params=()):
        q = " ".join(sql.split())
        self._rows = []
        if q == "SHOW transaction_isolation":
            self._rows = [("read committed",)]
        elif q == "SELECT spine.current_tenant()":
            self._rows = [(TENANT_ID,)]
        elif q.startswith(("SET LOCAL ", "LOCK TABLE ")):
            pass
        elif q.startswith("SELECT synthetic FROM spine.tenants"):
            self._rows = [(True,)]
        elif q.startswith("SELECT settings FROM spine.emergency_handoff_settings"):
            self._rows = [(dict(handoff.SETTINGS),)]
        elif q.startswith("SELECT card_id FROM spine.emergency_handoffs"):
            self._rows = [(CARD_ID,)]
        elif q.startswith(("SELECT 1 FROM spine.cards", "SELECT 1 FROM spine.emergency_handoff_heads",
                           "SELECT 1 FROM spine.emergency_handoffs", "SELECT 1 FROM spine.emergency_handoff_outbox")):
            self._rows = [(1,)]
        elif q.startswith("SELECT o.state,a.expected_store_uuid,a.request_sha256"):
            self._rows = [(self.state, STORE_UUID, "a" * 64, self.recovery_pending, False)]
        elif "jsonb_array_length(lookup_observations)" in q and q.startswith("SELECT "):
            self._rows = [(self.obs_len,)]
        elif q.startswith("UPDATE spine.emergency_handoff_attempts SET lookup_observations="):
            if not self.trigger_return_old:
                self.obs_len += 1
            if "RETURNING" in q:
                self._rows = [(self.obs_len,)]
        elif q.startswith("SELECT spine.eh_invalid_reason(h)"):
            self._rows = [(None,)]
        elif q.startswith("UPDATE spine.emergency_handoff_outbox SET state="):
            self.state = params[0]
        elif q.startswith("UPDATE spine.emergency_handoffs SET recovery_pending=false"):
            self.recovery_pending = False
        else:
            raise AssertionError(f"Unexpected SQL in _RecoverConn: {q}")
        return self

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def fetchall(self):
        return list(self._rows)


class HandoffRecoverObserveTelemetryTest(unittest.TestCase):
    """#3162: `_recover()` increments `out['recovered']` ONLY when `_observe()`
    actually appended a new lookup observation (not on `eh_attempt_guard` `RETURN OLD`)."""

    def test_recover_does_not_increment_recovered_when_trigger_returns_old(self):
        for status in ("unavailable", "conflict"):
            with self.subTest(status=status):
                conn = _RecoverConn(initial_len=1, trigger_return_old=True)
                fake = SimpleNamespace(
                    store_uuid=STORE_UUID,
                    lookup=lambda **_kw: SimpleNamespace(status=status, receipt=None),
                )
                out = {"recovered": 0}
                handoff._recover(conn, TENANT_ID, EPISODE_ID, ATTEMPT_ID, fake, out)
                self.assertEqual(out["recovered"], 0)
                self.assertEqual(conn.obs_len, 1)

    def test_recover_increments_recovered_when_observation_is_appended(self):
        for status in ("not_seen", "accepted", "refused", "unavailable", "conflict"):
            with self.subTest(status=status):
                conn = _RecoverConn(initial_len=0, trigger_return_old=False)
                fake = SimpleNamespace(
                    store_uuid=STORE_UUID,
                    lookup=lambda **_kw: SimpleNamespace(status=status, receipt=None),
                )
                out = {"recovered": 0}
                handoff._recover(conn, TENANT_ID, EPISODE_ID, ATTEMPT_ID, fake, out)
                self.assertEqual(out["recovered"], 1)
                self.assertEqual(conn.obs_len, 1)


class _NestedDisposeStore:
    """In-memory connection double verifying savepoint commit vs rollback and
    card lock preservation inside a nested caller transaction."""

    def __init__(self, *, base: str = "triaged"):
        self.base = base
        self.info = SimpleNamespace(transaction_status=TransactionStatus.IDLE)
        self.tx_depth = 0
        self.card_lock_held = False
        self.savepoint_events: list[str] = []
        self.writes: list[str] = []
        self._rows = []
        self.rowcount = 0

    def cursor(self):
        return nullcontext(self)

    @contextmanager
    def transaction(self):
        is_savepoint = self.tx_depth > 0
        self.tx_depth += 1
        self.info.transaction_status = TransactionStatus.INTRANS
        lock_before = self.card_lock_held
        label = "savepoint" if is_savepoint else "outer"
        self.savepoint_events.append(f"enter:{label}")
        try:
            yield
        except BaseException:
            # Rolling back a savepoint releases locks acquired inside it!
            self.card_lock_held = lock_before
            self.savepoint_events.append(f"rollback:{label}")
            raise
        else:
            self.savepoint_events.append(f"commit:{label}")
        finally:
            self.tx_depth -= 1
            if self.tx_depth == 0:
                self.card_lock_held = False
                self.info.transaction_status = TransactionStatus.IDLE

    def execute(self, sql: str, params=()):
        q = " ".join(sql.split())
        self._rows = []
        self.rowcount = 0
        if q == "SELECT spine.current_tenant()":
            self._rows = [(TENANT_ID,)]
        elif q.startswith("SELECT base FROM spine.cards"):
            self._rows = [(self.base,)]
        elif q.startswith("SELECT base, resolve, protect, overlay"):
            self.card_lock_held = True
            self._rows = [(self.base, "none", "none", "none", None, False)]
        elif q.startswith(("SELECT audience_idx, status", "SELECT state, audience_idx")):
            self._rows = []
        elif q.startswith("SELECT EXISTS (SELECT 1 FROM spine.escalation_tasks"):
            self._rows = [(False,)]
        elif q.startswith(("UPDATE spine.cards", "INSERT INTO spine.event_staging")):
            self.writes.append(q)
            self.rowcount = 1
        else:
            raise AssertionError(f"Unexpected SQL in _NestedDisposeStore: {q}")
        return self

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def fetchall(self):
        return list(self._rows)


class DisposeNotCampusHarmCorrectionActionRefusedTest(unittest.TestCase):
    """#3163: `dispose_not_campus` raises `ActionRefused(..., ("harm_correction",))`,
    commits the no-write savepoint cleanly (preserving the card lock in nested
    transactions), never reflects UUIDs, and never emits `correction_unreadable 0`."""

    def test_raises_action_refused_commits_savepoint_and_preserves_card_lock_in_nested_tx(self):
        store = _NestedDisposeStore(base="triaged")
        holds = [
            {
                "correction_event_id": CORR_EVENT_ID,
                "notice_id": NOTICE_ID,
                "reason": "awaiting_confession",
                "people": 2,
            },
        ]
        with mock.patch.object(ratify_mod, "active_correction_holds", return_value=holds):
            with store.transaction():
                with self.assertRaises(ActionRefused) as caught:
                    ratify_mod.dispose_not_campus(
                        store,
                        tenant_id=TENANT_ID,
                        card_id=CARD_ID,
                        actor_ref="dean-rivera",
                        reason="not campus property",
                    )
                # Inner savepoint MUST have committed (not rolled back),
                # keeping the FOR NO KEY UPDATE card lock alive in outer tx!
                self.assertTrue(store.card_lock_held)
                self.assertIn("commit:savepoint", store.savepoint_events)
                self.assertNotIn("rollback:savepoint", store.savepoint_events)
        self.assertEqual(store.writes, [])
        self.assertEqual(caught.exception.holds, ("harm_correction",))
        self.assertIsNotNone(caught.exception.state)
        self.assertEqual(caught.exception.state.base.value, "triaged")
        msg = str(caught.exception)
        self.assertIn("harm-correction", msg)
        self.assertNotIn(CARD_ID, msg)
        self.assertNotIn(CORR_EVENT_ID, msg)
        self.assertNotIn(NOTICE_ID, msg)
        # Console 409 detail via _a_refusal must also leak zero UUIDs.
        detail = console_api._a_refusal(caught.exception)
        self.assertNotIn(CARD_ID, detail)
        self.assertNotIn(CORR_EVENT_ID, detail)
        self.assertNotIn(NOTICE_ID, detail)

    def test_unreadable_correction_with_zero_people_never_emits_correction_unreadable_0(self):
        store = _NestedDisposeStore(base="triage_review")
        holds = [
            {
                "correction_event_id": None,
                "notice_id": None,
                "reason": "correction_unreadable",
                "people": 0,
            },
            {
                "correction_event_id": CORR_EVENT_ID,
                "notice_id": None,
                "reason": "correction_unreadable",
                "people": 0,
            },
        ]
        with mock.patch.object(ratify_mod, "active_correction_holds", return_value=holds):
            with self.assertRaises(ActionRefused) as caught:
                ratify_mod.dispose_not_campus(
                    store,
                    tenant_id=TENANT_ID,
                    card_id=CARD_ID,
                    actor_ref="dean-rivera",
                    reason="not campus property",
                )
        msg = str(caught.exception)
        self.assertIn("harm-correction", msg)
        self.assertIn("correction_unreadable", msg)
        self.assertNotIn("correction_unreadable 0", msg)
        self.assertNotIn(CARD_ID, msg)
        self.assertNotIn(CORR_EVENT_ID, msg)
        self.assertEqual(caught.exception.holds, ("harm_correction",))


class _TenancyOnlySweepConn:
    """Serves ONLY the tenancy-first entry checks (SHOW transaction_isolation
    and SELECT spine.current_tenant()) and raises AssertionError on any
    business SQL, write, or transaction — proves `sweep()` validates `claimant`
    before any enclosure read, clock read, nomination, or pass work (#3164, #3426)."""

    def __init__(self, tenant_id: str = TENANT_ID):
        self.closed = False
        self.autocommit = True
        self.isolation_level = psycopg.IsolationLevel.READ_COMMITTED
        self.info = SimpleNamespace(transaction_status=TransactionStatus.IDLE)
        self._tenant_id = tenant_id
        self.queries: list[str] = []

    def cursor(self):
        return nullcontext(self)

    def execute(self, sql: str, params=()):
        q = " ".join(sql.split())
        self.queries.append(q)
        if q == "SHOW transaction_isolation":
            self._rows = [("read committed",)]
            return self
        if q == "SELECT spine.current_tenant()":
            self._rows = [(self._tenant_id,)]
            return self
        raise AssertionError(f"sweep() ran business SQL before validating claimant: {q}")

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def transaction(self):
        raise AssertionError("sweep() opened a transaction before validating claimant")


class _StrSubclass(str):
    pass


class HandoffSweepClaimantValidationTest(unittest.TestCase):
    """#3164: `sweep()` validates `claimant` at entry before any DB/pass work."""

    def test_sweep_refuses_invalid_claimants_before_touching_conn_or_db(self):
        bad_claimants = [
            ("none", None),
            ("int", 12345),
            ("bool", True),
            ("bytes", b"spine.worker:1"),
            ("list", ["spine.worker:1"]),
            ("str_subclass", _StrSubclass("spine.worker:1")),
            ("empty", ""),
            ("spaces_only", "   "),
            ("zwsp_only", "\u200b"),
            ("bom_only", "\ufeff"),
            ("ideographic_space", "\u3000"),
            ("newline", "worker-1\nworker-2"),
            ("cr", "worker-1\rworker-2"),
            ("tab", "worker-1\tworker-2"),
            ("nul", "worker-1\x00worker-2"),
            ("line_sep", "worker-1\u2028worker-2"),
            ("bidi_override", "worker-1\u202e2"),
            ("lone_surrogate", "worker-1\ud800"),
            ("too_long_129", "w" * 129),
        ]
        for label, claimant in bad_claimants:
            with self.subTest(claimant=label):
                conn = _TenancyOnlySweepConn(TENANT_ID)
                with self.assertRaises(handoff.HandoffRefused) as caught:
                    handoff.sweep(
                        conn,
                        tenant_id=TENANT_ID,
                        fake=None,
                        claimant=claimant,
                    )
                self.assertEqual(caught.exception.code, "invalid_body")
                self.assertEqual(caught.exception.status, 422)
                self.assertEqual(
                    conn.queries,
                    ["SHOW transaction_isolation", "SELECT spine.current_tenant()"],
                )
                if isinstance(claimant, str) and len(claimant) > 3:
                    self.assertNotIn(claimant, str(caught.exception))

    def test_sweep_admits_valid_single_line_claimant_up_to_128_chars_to_connection_check(self):
        class _NonFictionalSweepConn(_TenancyOnlySweepConn):
            def execute(self, sql: str, params=()):
                q = " ".join(sql.split())
                if q.startswith("SELECT synthetic FROM spine.tenants"):
                    self.queries.append(q)
                    self._rows = [(False,)]
                    return self
                return super().execute(sql, params)

        for claimant in ("w", "spine.worker:4242", "w" * 128):
            with self.subTest(claimant_len=len(claimant)):
                conn = _NonFictionalSweepConn(TENANT_ID)
                with self.assertRaises(handoff.HandoffRefused) as caught:
                    handoff.sweep(
                        conn,
                        tenant_id=TENANT_ID,
                        fake=None,
                        claimant=claimant,
                    )
                # Reached _fictional(cur, t), proving claimant validation passed!
                self.assertEqual(caught.exception.code, "not_fictional")
                self.assertTrue(
                    any(q.startswith("SELECT synthetic FROM spine.tenants") for q in conn.queries),
                    conn.queries,
                )


if __name__ == "__main__":
    unittest.main()
