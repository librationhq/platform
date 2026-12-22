"""Round 4 adversarial attack witness for PR #3810 (operator commands 0165, #619).

Zero-DB witness driving the real FastAPI HTTP routes (all six declared triage
POST routes with `X-Command-Id` and `GET /api/console/commands/{command_id}`)
and unmodified `packages/spine/triage/operator_commands.py` with fictional data.

Witnesses one blocking Ruling 312 / DD-053 existence-oracle defect on PR #3810
head `512dc32c` in `packages/spine/triage/operator_commands.py`:
  - In `submit()` (lines 308-318) and `_recorded()` (lines 247-281), during a
    replay-only tail window (`issue_from <= issued_at < issue_until <= now <
    replay_until`, `accepting=False`), `_recorded()` runs before
    `if not accepting: raise WindowUnavailable` and raises `Unavailable`
    (HTTP 404, `REFUSAL_UNAVAILABLE`) for another operator's committed command
    ID or a caller's own command ID on a now-implicated W6-3 elevated card,
    whereas an uncommitted command ID from the same closed issue window falls
    through to `WindowUnavailable` (HTTP 409, `REFUSAL_WINDOW_UNAVAILABLE`).
  - Any signed-in operator can therefore probe a candidate command ID against a
    nonexistent target UUID with zero database writes and distinguish a
    committed command (404) from an uncommitted one (409) — disclosing another
    operator's command existence or a revoked W6-3 elevated-card association
    forbidden by Ruling 312 (`PRODUCT_RULINGS.md:1494`).
  - In `_recorded()` (lines 271-279), the owner and `_visible_card` checks also
    precede the `clock_timestamp() < deadline AND clock_timestamp() < expires_at`
    check, producing the same 404-vs-409 split for an unscrubbed expired row.
"""
from __future__ import annotations

from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
import os
import pathlib
import sys
import unittest
import uuid
from unittest.mock import patch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from fastapi.testclient import TestClient  # noqa: E402

from packages.spine.api import (  # noqa: E402
    app as api_app,
    console_api,
    operator_commands as api_oc,
    session as api_session,
)
from packages.spine.triage import operator_commands as store  # noqa: E402

TENANT_A = "00000000-0000-4000-8000-0000a0003810"
OP_A_ID = "00000000-0000-4000-8000-0000a0000101"
OP_B_ID = "00000000-0000-4000-8000-0000a0000102"
CARD_OK = "00000000-0000-4000-8000-0000a0000201"
CARD_ELEVATED_B = "00000000-0000-4000-8000-0000a0000202"
CARD_ELEVATED_A = "00000000-0000-4000-8000-0000a0000203"
DUMMY_TARGET = "00000000-0000-4000-8000-0000a0000999"


def _uuidv7_at(at: datetime) -> str:
    ms = int(at.timestamp() * 1000)
    ent = uuid.uuid4().int & ((1 << 74) - 1)
    return str(
        uuid.UUID(
            int=(ms << 80)
            | (7 << 76)
            | (2 << 62)
            | ((ent >> 62) << 64)
            | (ent & ((1 << 62) - 1))
        )
    )


class _Tx:
    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        return False


class _ReplayTailDB:
    """Minimal stateful SQL backing matching 0165 window & command queries."""

    def __init__(self, *, now: datetime | None = None) -> None:
        self.now = now or datetime.now(timezone.utc)
        self.operators = {
            (TENANT_A, OP_A_ID): "dean-rivera",
            (TENANT_A, OP_B_ID): "ops-colleague",
        }
        self.cards = {
            (TENANT_A, CARD_OK): ([], False),
            (TENANT_A, CARD_ELEVATED_B): (["ops-colleague"], True),
            (TENANT_A, CARD_ELEVATED_A): (["dean-rivera"], True),
        }
        # Mirror test_operator_commands.py:482-498:
        #   (1) replay-only tail window (issue_until past, replay_until open)
        #   (2) currently active window (issue_until and replay_until open)
        self.tail_from = self.now - timedelta(hours=2)
        self.tail_issue_until = self.now - timedelta(hours=1)
        self.tail_replay_until = self.now + timedelta(hours=1)
        self.active_from = self.now - timedelta(hours=1)
        self.active_issue_until = self.now + timedelta(hours=1)
        self.active_replay_until = self.now + timedelta(hours=2)
        self.windows = [
            (
                TENANT_A,
                self.tail_from,
                self.tail_issue_until,
                self.tail_replay_until,
            ),
            (
                TENANT_A,
                self.active_from,
                self.active_issue_until,
                self.active_replay_until,
            ),
        ]
        self.commands: dict[tuple[str, str], tuple] = {}
        self.inserts: list[tuple] = []
        self.advance_past_deadline_after_window = False


class _ReplayTailCursor:
    def __init__(self, db: _ReplayTailDB) -> None:
        self._db = db
        self._row = None
        self.rowcount = 0

    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        return False

    def execute(self, sql: str, params=None) -> None:
        self._row = None
        self.rowcount = 0
        q = " ".join(sql.split())
        if q.startswith("SET TRANSACTION ISOLATION LEVEL"):
            return
        if "SELECT spine.current_tenant()" in q:
            self._row = (TENANT_A,)
            return
        if "FROM spine.operator_roles" in q:
            self._row = (False,)
            return
        if "FROM spine.tenants" in q and "synthetic" in q:
            self._row = (1,) if str(params[0]) == TENANT_A else None
            return
        if "SELECT handle FROM spine.operators" in q:
            handle = self._db.operators.get((str(params[0]), str(params[1])))
            self._row = (handle,) if handle is not None else None
            return
        if "pg_try_advisory_xact_lock" in q:
            self._row = (True,)
            return
        if "FROM spine.operator_command_windows" in q:
            tid, issued_at = str(params[0]), params[1]
            for w_tid, issue_from, issue_until, replay_until in self._db.windows:
                if (
                    w_tid == tid
                    and issue_from <= issued_at < issue_until
                    and issued_at <= self._db.now + timedelta(seconds=1)
                    and self._db.now < replay_until
                ):
                    self._row = (self._db.now < issue_until, replay_until)
                    if self._db.advance_past_deadline_after_window:
                        self._db.now = replay_until + timedelta(seconds=1)
                    return
            self._row = None
            return
        if "FROM spine.operator_commands" in q and q.startswith("SELECT operator_id"):
            tid, cid = str(params[0]), str(params[1])
            self._row = self._db.commands.get((tid, cid))
            return
        if "SELECT clock_timestamp() < %s AND clock_timestamp() < %s" in q:
            deadline, expires_at = params[0], params[1]
            self._row = (self._db.now < deadline and self._db.now < expires_at,)
            return
        if "SELECT c.implicated_refs" in q and "FROM spine.cards c" in q:
            tid, card_id = str(params[0]), str(params[1])
            self._row = self._db.cards.get((tid, card_id))
            return
        if "SELECT 1 FROM spine.cards WHERE tenant_id" in q:
            tid, card_id = str(params[0]), str(params[1])
            self._row = (1,) if (tid, card_id) in self._db.cards else None
            return
        if "FROM spine.escalation_tasks" in q:
            self._row = None
            return
        if "FROM spine.audiences" in q:
            self._row = None
            return
        if "FROM spine.notices" in q:
            self._row = None
            return
        if q.startswith("INSERT INTO spine.operator_commands"):
            self._db.inserts.append(params)
            self.rowcount = 1
            return
        raise AssertionError(f"unexpected SQL in witness: {q}")

    def fetchone(self):
        return self._row


class _ReplayTailConn:
    def __init__(self, db: _ReplayTailDB) -> None:
        self._db = db

    def transaction(self):
        return _Tx()

    def cursor(self):
        return _ReplayTailCursor(self._db)


class OperatorCommandsAttackR4ReplayTailOracle(unittest.TestCase):
    """Proves Ruling 312 / DD-053 replay-tail 404-vs-409 existence oracle."""

    def _op_a(self) -> api_session.WitnessedOperator:
        return api_session.WitnessedOperator(
            operator_id=OP_A_ID,
            handle="dean-rivera",
            display_name="Dean Rivera (fictional)",
            tenant_id=TENANT_A,
            campus="Meridian Ridge",
        )

    def _op_b(self) -> api_session.WitnessedOperator:
        return api_session.WitnessedOperator(
            operator_id=OP_B_ID,
            handle="ops-colleague",
            display_name="Ops Colleague (fictional)",
            tenant_id=TENANT_A,
            campus="Meridian Ridge",
        )

    @contextmanager
    def _client_for(self, db: _ReplayTailDB, operator: api_session.WitnessedOperator):
        @contextmanager
        def _mk_conn():
            yield _ReplayTailConn(db)

        with (
            patch.dict(
                api_app.app.dependency_overrides,
                {api_session.require_operator: lambda: operator},
            ),
            patch.dict(
                os.environ,
                {"SPINE_TENANT_ID": TENANT_A, "SPINE_DATABASE_URL": "dbname=example"},
            ),
            patch.object(console_api, "_conn", _mk_conn),
            patch.object(console_api, "_shield_conn", _mk_conn),
            patch.object(api_oc, "_conn", _mk_conn),
        ):
            with TestClient(api_app.app) as client:
                yield client

    def _seed_command(
        self,
        db: _ReplayTailDB,
        *,
        cmd_id: str,
        owner_id: str,
        card_id: str,
        operation: str,
        target: dict,
        body: dict,
        response_body: dict,
        expires_at: datetime,
    ) -> None:
        digest = store.request_fingerprint(operation, target, body)
        db.commands[(TENANT_A, cmd_id)] = (
            uuid.UUID(owner_id),
            uuid.UUID(card_id),
            operation,
            digest,
            "committed",
            200,
            response_body,
            expires_at,
        )

    def test_replay_tail_cross_operator_command_id_has_no_404_vs_409_existence_oracle_all_six_routes(self):
        """Ruling 312 / DD-053: during a replay-only tail window (`issue_until
        <= now < replay_until`), another operator probing any of the six triage
        POST routes with a nonexistent target must receive the exact same 409
        `REFUSAL_WINDOW_UNAVAILABLE` for another operator's committed command
        ID as for an uncommitted command ID from the same closed issue window."""
        db = _ReplayTailDB()
        issued_at = db.tail_from + timedelta(minutes=30)
        cmd_other_op = _uuidv7_at(issued_at)
        cmd_unused = _uuidv7_at(issued_at)
        self._seed_command(
            db,
            cmd_id=cmd_other_op,
            owner_id=OP_A_ID,
            card_id=CARD_ELEVATED_B,
            operation="not-campus",
            target={"card_id": CARD_ELEVATED_B},
            body={"reason": "Fictional building."},
            response_body={"disposed": "not_campus", "card_id": CARD_ELEVATED_B},
            expires_at=db.tail_replay_until,
        )

        six_routes = (
            ("handoff-confirm", f"/api/console/cards/{DUMMY_TARGET}/handoff-confirmed",
             {"reason": "Fictional handoff."}),
            ("ratify", f"/api/console/cards/{DUMMY_TARGET}/ratify",
             {"issue_class": "access.entrance", "entity_ref": "asset-example-door",
              "urgency": "routine", "safety_adjacent": False, "reason": "Fictional ratify."}),
            ("not-campus", f"/api/console/cards/{DUMMY_TARGET}/not-campus",
             {"reason": "Fictional building."}),
            ("stale-resolve", f"/api/console/stale/{DUMMY_TARGET}/resolve",
             {"reason": "Fictional resolution."}),
            ("audience-discharge", f"/api/console/cards/{DUMMY_TARGET}/audiences/0/discharge",
             {"reason": "Fictional discharge."}),
            ("notice-resolve", f"/api/console/notices/{DUMMY_TARGET}/resolve",
             {"reason": "Fictional resolution."}),
        )

        with self._client_for(db, self._op_b()) as client:
            for op_name, path, payload in six_routes:
                with self.subTest(operation=op_name):
                    r_unused = client.post(
                        path, json=payload, headers={api_oc.COMMAND_ID_HEADER: cmd_unused},
                    )
                    r_other = client.post(
                        path, json=payload, headers={api_oc.COMMAND_ID_HEADER: cmd_other_op},
                    )
                    self.assertEqual(r_unused.status_code, 409, r_unused.text)
                    self.assertEqual(
                        r_unused.json(), {"detail": api_oc.REFUSAL_WINDOW_UNAVAILABLE},
                    )
                    self.assertEqual(r_unused.headers.get("Cache-Control"), "no-store")
                    self.assertEqual(
                        r_other.status_code,
                        r_unused.status_code,
                        f"{op_name} cross-operator existence oracle in replay-tail: "
                        f"unused={r_unused.status_code} ({r_unused.text}) vs "
                        f"other_operator={r_other.status_code} ({r_other.text})",
                    )
                    self.assertEqual(r_other.json(), r_unused.json())
                    self.assertEqual(r_other.headers.get("Cache-Control"), "no-store")

            # GET lookup remains flat 404 for both unused and another operator's ID.
            for label, cid in (("unused", cmd_unused), ("other_op", cmd_other_op)):
                r_get = client.get(f"/api/console/commands/{cid}")
                self.assertEqual(r_get.status_code, 404, f"{label}: {r_get.text}")
                self.assertEqual(r_get.json(), {"detail": api_oc.REFUSAL_UNAVAILABLE})
                self.assertEqual(r_get.headers.get("Cache-Control"), "no-store")

        self.assertEqual(db.inserts, [])

    def test_replay_tail_post_implication_revoked_card_has_no_404_vs_409_lost_ack_oracle(self):
        """Ruling 312 / W6-3: after an operator's card becomes elevated and
        implicates that operator, retrying a lost-ACK command ID during the
        replay-tail window must return 409 `REFUSAL_WINDOW_UNAVAILABLE`,
        indistinguishable from an aborted/uncommitted command ID."""
        db = _ReplayTailDB()
        issued_at = db.tail_from + timedelta(minutes=30)
        cmd_committed = _uuidv7_at(issued_at)
        cmd_aborted = _uuidv7_at(issued_at)
        self._seed_command(
            db,
            cmd_id=cmd_committed,
            owner_id=OP_A_ID,
            card_id=CARD_ELEVATED_A,
            operation="not-campus",
            target={"card_id": CARD_ELEVATED_A},
            body={"reason": "Fictional building."},
            response_body={"disposed": "not_campus", "card_id": CARD_ELEVATED_A},
            expires_at=db.tail_replay_until,
        )

        with self._client_for(db, self._op_a()) as client:
            for target_label, target_card in (
                ("implicated-card", CARD_ELEVATED_A),
                ("dummy-card", DUMMY_TARGET),
            ):
                with self.subTest(target=target_label):
                    r_aborted = client.post(
                        f"/api/console/cards/{target_card}/not-campus",
                        json={"reason": "Fictional building."},
                        headers={api_oc.COMMAND_ID_HEADER: cmd_aborted},
                    )
                    r_committed = client.post(
                        f"/api/console/cards/{target_card}/not-campus",
                        json={"reason": "Fictional building."},
                        headers={api_oc.COMMAND_ID_HEADER: cmd_committed},
                    )
                    self.assertEqual(r_aborted.status_code, 409, r_aborted.text)
                    self.assertEqual(
                        r_aborted.json(), {"detail": api_oc.REFUSAL_WINDOW_UNAVAILABLE},
                    )
                    self.assertEqual(
                        r_committed.status_code,
                        r_aborted.status_code,
                        f"{target_label} W6-3 revoked-card oracle in replay-tail: "
                        f"aborted={r_aborted.status_code} ({r_aborted.text}) vs "
                        f"committed={r_committed.status_code} ({r_committed.text})",
                    )
                    self.assertEqual(r_committed.json(), r_aborted.json())
                    self.assertEqual(r_committed.headers.get("Cache-Control"), "no-store")

            for cid in (cmd_aborted, cmd_committed):
                r_get = client.get(f"/api/console/commands/{cid}")
                self.assertEqual(r_get.status_code, 404, r_get.text)
                self.assertEqual(r_get.json(), {"detail": api_oc.REFUSAL_UNAVAILABLE})

        self.assertEqual(db.inserts, [])

    def test_unscrubbed_expired_row_checks_deadline_before_owner_and_visibility(self):
        """When clock_timestamp() crosses replay_until/expires_at before worker
        scrub (`state <> 'expired'`), `_recorded()` must answer 409
        `REFUSAL_WINDOW_UNAVAILABLE` on POST (matching scrubbed rows) before
        checking owner or card visibility."""
        for label, operator, card_id in (
            ("other-operator", self._op_b(), CARD_ELEVATED_B),
            ("implicated-owner", self._op_a(), CARD_ELEVATED_A),
        ):
            with self.subTest(case=label):
                db = _ReplayTailDB()
                issued_at = db.active_from + timedelta(minutes=5)
                cmd_id = _uuidv7_at(issued_at)
                self._seed_command(
                    db,
                    cmd_id=cmd_id,
                    owner_id=OP_A_ID,
                    card_id=card_id,
                    operation="not-campus",
                    target={"card_id": card_id},
                    body={"reason": "Fictional building."},
                    response_body={"disposed": "not_campus", "card_id": card_id},
                    expires_at=db.active_replay_until,
                )
                db.advance_past_deadline_after_window = True
                with self._client_for(db, operator) as client:
                    r_post = client.post(
                        f"/api/console/cards/{DUMMY_TARGET}/not-campus",
                        json={"reason": "Fictional building."},
                        headers={api_oc.COMMAND_ID_HEADER: cmd_id},
                    )
                self.assertEqual(
                    r_post.status_code,
                    409,
                    f"{label} unscrubbed expired row returned {r_post.status_code} "
                    f"({r_post.text}) instead of 409 REFUSAL_WINDOW_UNAVAILABLE",
                )
                self.assertEqual(
                    r_post.json(), {"detail": api_oc.REFUSAL_WINDOW_UNAVAILABLE},
                )
                self.assertEqual(r_post.headers.get("Cache-Control"), "no-store")

    def test_positive_controls_replay_tail_own_entitled_replay_and_active_window_cross_op_404(self):
        """Negative controls: own still-entitled replay in replay-tail still
        succeeds (200 replay, 409 binding conflict, 200 GET), and active-window
        cross-operator reuse still answers flat 404."""
        db = _ReplayTailDB()
        tail_cmd = _uuidv7_at(db.tail_from + timedelta(minutes=30))
        active_cmd = _uuidv7_at(db.active_from + timedelta(minutes=5))
        body = {"reason": "Fictional building."}
        reply = {"disposed": "not_campus", "card_id": CARD_OK}
        self._seed_command(
            db,
            cmd_id=tail_cmd,
            owner_id=OP_A_ID,
            card_id=CARD_OK,
            operation="not-campus",
            target={"card_id": CARD_OK},
            body=body,
            response_body=reply,
            expires_at=db.tail_replay_until,
        )
        self._seed_command(
            db,
            cmd_id=active_cmd,
            owner_id=OP_A_ID,
            card_id=CARD_OK,
            operation="not-campus",
            target={"card_id": CARD_OK},
            body=body,
            response_body=reply,
            expires_at=db.active_replay_until,
        )

        # Owner replays own still-entitled command in replay-tail -> 200 & 409 binding conflict.
        with self._client_for(db, self._op_a()) as client_a:
            r_replay = client_a.post(
                f"/api/console/cards/{CARD_OK}/not-campus",
                json=body,
                headers={api_oc.COMMAND_ID_HEADER: tail_cmd},
            )
            self.assertEqual(r_replay.status_code, 200, r_replay.text)
            self.assertEqual(r_replay.json(), reply)
            r_conflict = client_a.post(
                f"/api/console/cards/{CARD_OK}/not-campus",
                json={"reason": "Different fictional reason."},
                headers={api_oc.COMMAND_ID_HEADER: tail_cmd},
            )
            self.assertEqual(r_conflict.status_code, 409, r_conflict.text)
            self.assertEqual(
                r_conflict.json(), {"detail": api_oc.REFUSAL_BINDING_CONFLICT},
            )
            r_lookup = client_a.get(f"/api/console/commands/{tail_cmd}")
            self.assertEqual(r_lookup.status_code, 200, r_lookup.text)
            self.assertEqual(r_lookup.json()["state"], "committed")

        # Colleague in ACTIVE window using owner's command_id -> flat 404.
        with self._client_for(db, self._op_b()) as client_b:
            r_active_other = client_b.post(
                f"/api/console/cards/{CARD_OK}/not-campus",
                json=body,
                headers={api_oc.COMMAND_ID_HEADER: active_cmd},
            )
            self.assertEqual(r_active_other.status_code, 404, r_active_other.text)
            self.assertEqual(
                r_active_other.json(), {"detail": api_oc.REFUSAL_UNAVAILABLE},
            )


if __name__ == "__main__":
    unittest.main()
