"""The rolling-window cap reads each seal source once, and answers as before.

`check_windowed_aggregate_cap` used to look a delivery's wire handoffs up in
`spine.event_staging` and `spine.events` once PER DELIVERY the campus had ever
sent. It now reads each source once and groups it. This check decides whether a
notice goes out or waits for a second human, so the proof is a comparison: the
statements it replaced are kept here, whole, as the reference, and both must
return the same rows and lead to the same decision over generated histories,
as `spine_app` with row-level security binding and as the superuser.

A comparison that cannot fail proves nothing, so the same comparison is run
against statements broken on purpose, and must notice every one.

Fictional data only.
"""
from __future__ import annotations

import json
import pathlib
import random
import sys
import unittest
import uuid
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.notify import aggregate_cap as agg  # noqa: E402
from packages.spine.notify.compose import record_approval  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests._approver_seed import seed_approver_cur  # noqa: E402

NOW = datetime(2026, 8, 25, 14, 0, tzinfo=timezone.utc)
WINDOW = 86400
CUTOFF = NOW - timedelta(seconds=WINDOW)
US = timedelta(microseconds=1)
SEEDS = range(12)
RELEASE = "aggregate-cap-reads-once/v0"

#: Both edges of the window to the microsecond, then inside, before and after.
INSTANTS = (
    CUTOFF - US, CUTOFF, CUTOFF + US, NOW - US, NOW, NOW + US,
    NOW - timedelta(hours=3), NOW - timedelta(hours=20),
    CUTOFF - timedelta(days=9), CUTOFF - timedelta(hours=1),
    NOW + timedelta(hours=2),
)


# -- the reference: the two statements as they stood before this change ------

def _reference_lateral(bound: bool) -> str:
    es_attempted = agg._safe_jsonb_timestamptz("es.payload->>'attempted_at'")
    ev_attempted = agg._safe_jsonb_timestamptz("ev.payload->>'attempted_at'")
    ts_in_win = agg._in_window_sql("ts", enforce_upper_bound=bound)
    return (
        "LEFT JOIN LATERAL ("
        "    SELECT max(ts) AS attempted_at, "
        f"           max(ts) FILTER (WHERE {ts_in_win}) AS attempted_in_window_at "
        "    FROM ("
        f"        SELECT COALESCE({es_attempted}, es.created_at) AS ts "
        "        FROM spine.event_staging es "
        "        WHERE es.tenant_id = %(t)s "
        "          AND es.literal = 'delivery.state_changed' "
        "          AND es.card_id = n.card_id "
        "          AND es.payload->>'to' = 'sending' "
        "          AND es.payload->>'delivery_id' = d.delivery_id::text "
        "          AND NOT EXISTS ("
        "              SELECT 1 FROM spine.staging_quarantine sq "
        "              WHERE sq.tenant_id = es.tenant_id "
        "                AND sq.staging_row->>'staging_id' = es.staging_id::text"
        "          ) "
        "        UNION ALL "
        f"        SELECT COALESCE({ev_attempted}, ev.recorded_at) AS ts "
        "        FROM spine.events ev "
        "        WHERE ev.tenant_id = %(t)s "
        "          AND ev.literal = 'delivery.state_changed' "
        "          AND ev.card_id = n.card_id "
        "          AND ev.payload->>'to' = 'sending' "
        "          AND ev.payload->>'delivery_id' = d.delivery_id::text"
        "    ) wa_src"
        ") wa ON TRUE"
    )


def _reference_predicates(bound: bool) -> tuple[str, str, str, str]:
    created_in = agg._in_window_sql("d.created_at", enforce_upper_bound=bound)
    accepted_in = (
        f"(d.accepted_at IS NOT NULL AND "
        f"{agg._in_window_sql('d.accepted_at', enforce_upper_bound=bound)})"
    )
    wire_updated_in = (
        f"(d.accepted_at IS NULL "
        f"AND ("
        f"  ((d.state = ANY(%(wire_states)s) "
        f"    OR (d.state = ANY(%(wire_sealed_states)s) AND d.attempt_count > 0)) "
        f"   AND wa.attempted_in_window_at IS NOT NULL) "
        f"  OR (wa.attempted_at IS NULL "
        f"      AND (d.state = ANY(%(wire_states)s) "
        f"           OR (d.state = ANY(%(wire_attempted_states)s) "
        f"               AND d.attempt_count > 0)) "
        f"      AND {agg._in_window_sql('d.updated_at', enforce_upper_bound=bound)})"
        f"))"
    )
    wire_effective_ts = (
        "(CASE WHEN wa.attempted_in_window_at IS NOT NULL "
        "THEN wa.attempted_in_window_at ELSE d.updated_at END)"
    )
    return created_in, accepted_in, wire_updated_in, wire_effective_ts


def _reference_thaw(bound: bool) -> str:
    created_in, accepted_in, wire_updated_in, _ = _reference_predicates(bound)
    return (
        f"SELECT d.recipient_ref, "
        f"       (d.state = 'queued' "
        f"        OR ((d.state = ANY(%(counted_states)s) OR d.attempt_count > 0) "
        f"            AND ({created_in} OR {accepted_in} OR {wire_updated_in}))) "
        f"         AS active_for_thaw, "
        f"       d.delivery_id::text, "
        f"       (d.state = 'queued') AS is_queued "
        f"FROM spine.delivery_projections d "
        f"JOIN spine.notices n "
        f"  ON n.tenant_id = d.tenant_id AND n.notice_id = d.notice_id "
        f"{_reference_lateral(bound)} "
        f"WHERE d.tenant_id = %(t)s AND d.notice_id = %(n)s::uuid"
    )


def _reference_source2(bound: bool) -> str:
    created_in, accepted_in, wire_updated_in, wire_effective_ts = (
        _reference_predicates(bound))
    effective_proj_ts = (
        f"max(GREATEST("
        f"CASE WHEN {created_in} THEN d.created_at ELSE '-infinity'::timestamptz END, "
        f"CASE WHEN {accepted_in} THEN d.accepted_at ELSE '-infinity'::timestamptz END, "
        f"CASE WHEN {wire_updated_in} THEN {wire_effective_ts} ELSE '-infinity'::timestamptz END"
        f"))"
    )
    outbox_hold_notice_uuid = agg._outbox_notice_uuid("o_hold")
    outbox_dc_notice_uuid = agg._outbox_notice_uuid("o_dc")
    return (
        f"SELECT d.notice_id::text, {effective_proj_ts}, "
        f"       a.approver_ref, a.artifact, "
        f"       array_agg(DISTINCT d.recipient_ref), "
        f"       EXISTS ("
        f"           SELECT 1 FROM spine.dual_control_requests dcr "
        f"           WHERE dcr.tenant_id = %(t)s::uuid "
        f"             AND dcr.power_kind = 'over_cap_send' "
        f"             AND dcr.zone IS NULL "
        f"             AND dcr.target_ref = lower(d.notice_id::text) "
        f"             AND dcr.state = 'consumed' "
        f"             AND dcr.second_actor_ref IS NOT NULL "
        f"             AND lower(dcr.second_actor_ref) <> lower(dcr.first_actor_ref) "
        f"             AND dcr.second_operator_id IS NOT NULL "
        f"             AND dcr.second_operator_id <> dcr.first_operator_id "
        f"             AND ("
        f"                 EXISTS ("
        f"                     SELECT 1 FROM spine.outbox o_dc "
        f"                     WHERE o_dc.tenant_id = dcr.tenant_id "
        f"                       AND o_dc.side_effect_type = 'notice.dispatch' "
        f"                       AND o_dc.state IN ('executed', 'acknowledged') "
        f"                       AND {outbox_dc_notice_uuid} = d.notice_id "
        f"                       AND lower(COALESCE(o_dc.claimed_epoch->'policy_cap'->>'dual_control_request_id', '')) = dcr.request_id::text"
        f"                 ) "
        f"                 OR ("
        f"                     s.recipient_count IS NOT NULL "
        f"                     AND a.rendering_hash IS NOT NULL "
        f"                     AND dcr.action_payload->'recipient_count' = to_jsonb(s.recipient_count) "
        f"                     AND dcr.action_payload->>'artifact_hash' = encode(a.rendering_hash, 'hex')"
        f"                 )"
        f"             )"
        f"       ) AS dc_two_human "
        f"FROM spine.delivery_projections d "
        f"JOIN spine.notices n "
        f"  ON n.tenant_id = d.tenant_id AND n.notice_id = d.notice_id "
        f"{_reference_lateral(bound)} "
        f"LEFT JOIN spine.approvals a "
        f"  ON a.tenant_id = n.tenant_id AND a.approval_id = n.approval_id "
        f" AND a.card_id = n.card_id "
        f"LEFT JOIN spine.impact_snapshots s "
        f"  ON s.tenant_id = n.tenant_id "
        f" AND s.card_id = n.card_id "
        f" AND s.snapshot_id = {agg._SNAPSHOT_UUID} "
        f"WHERE d.tenant_id = %(t)s "
        f"  AND d.notice_id <> %(n)s::uuid "
        f"  AND (d.state = ANY(%(counted_states)s) OR d.attempt_count > 0) "
        f"  AND (d.state <> 'queued' OR d.attempt_count > 0 OR NOT EXISTS ("
        f"           SELECT 1 FROM spine.outbox o_hold "
        f"           WHERE o_hold.tenant_id = d.tenant_id "
        f"             AND o_hold.side_effect_type = 'notice.dispatch' "
        f"             AND {outbox_hold_notice_uuid} = d.notice_id "
        f"             AND o_hold.state <> 'dead_letter' "
        f"             AND jsonb_typeof(o_hold.payload_ref->'aggregate_cap_hold') = 'object' "
        f"             AND (o_hold.payload_ref->'aggregate_cap_hold'->'held') = 'true'::jsonb"
        f"       )) "
        f"  AND ({created_in} OR {accepted_in} OR {wire_updated_in}) "
        f"GROUP BY d.notice_id, a.approver_ref, a.artifact, a.rendering_hash, s.recipient_count "
        f"ORDER BY d.notice_id"
    )


# -- running the check with one statement or the other -----------------------

class _Cursor(psycopg.Cursor):
    """Notes the rows of the two statements under test, and can send another
    text in their place: `swap(kind, sql) -> sql`."""

    swap = None
    kind = None

    def execute(self, query, params=None, **kwargs):
        self.kind = None
        if isinstance(query, str):
            if "AS active_for_thaw" in query:
                self.kind = "thaw"
            elif "array_agg(DISTINCT d.recipient_ref)" in query:
                self.kind = "source2"
            if self.kind and self.swap:
                query = self.swap(self.kind, query)
        return super().execute(query, params, **kwargs)

    def fetchall(self):
        rows = super().fetchall()
        if self.kind:
            self.seen.append((self.kind, sorted(rows, key=repr)))
        return rows


def _check(conn, tenant: str, notice: str, *, cap: int, bound: bool,
           thaw: bool, swap=None):
    """`(decision, rows of each statement under test)`. Without `bound` the
    check reads the database's clock; that reading is pinned to NOW so both
    window edges stay exact."""
    conn.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant,))
    with _Cursor(conn) as cur, mock.patch.object(
            agg, "effective_window_clock", lambda _cur, _clock: NOW):
        cur.swap, cur.seen = swap, []
        decision, _ = agg.check_windowed_aggregate_cap(
            cur, tenant_id=tenant, notice_id=notice, cap=cap,
            window_seconds=WINDOW, window_clock=NOW if bound else None,
            thaw_only=thaw, include_live_claims=True)
        return decision, cur.seen


def _to_reference(bound: bool):
    return lambda kind, _sql: (
        _reference_thaw(bound) if kind == "thaw" else _reference_source2(bound))


# -- histories ---------------------------------------------------------------

STATES = ("queued", "sending", "dispatched", "gateway_accepted",
          "carrier_delivered", "outcome_ambiguous", "endpoint_suppressed",
          "failed")
#: Never a time: each must fall back to the row's own instant.
NOT_TIMES = ("", "yesterday", "2026-02-30T00:00:00+00:00", "2026-08-25",
             "2026-08-25T14:00:00", "2026-08-25T24:00:00Z",
             "2026-08-25T13:00:00+16:00", "infinity", "0000-02-29T00:00:00Z",
             "2026-08-25T13:00:00.1234567Z", 1756130400, None, True, {}, [])
#: Times at the very ends of what the grammar admits.
FAR_TIMES = ("0002-01-01T00:00:00+15:59", "9998-12-31T23:59:59.999999-15:59")


def _spelled(rng, instant: datetime) -> str:
    east = instant.astimezone(timezone(timedelta(hours=5, minutes=30)))
    return rng.choice((instant.isoformat(), east.isoformat(),
                       east.isoformat().replace("T", " "),
                       instant.isoformat().replace("+00:00", "z")))


class _History:
    """Writes one campus. Rows go in as the superuser with ordinary triggers
    off: the statements must agree on any row the tables can hold, not only on
    those today's writers make."""

    def __init__(self, conn, rng, tenant: str | None = None):
        self.conn, self.rng = conn, rng
        self.tenant = tenant or self.new_id()
        conn.execute("SELECT set_config('app.tenant_id', %s, false)",
                     (self.tenant,))
        self.notices: list[str] = []
        self.deliveries: list[tuple[str, str]] = []
        self.staged: list[str] = []
        self.seq = 0

    def new_id(self) -> str:
        return str(uuid.UUID(int=self.rng.getrandbits(128), version=4))

    def row(self, table: str, **values) -> None:
        values = {k: json.dumps(v) if isinstance(v, (dict, list)) else v
                  for k, v in values.items()}
        self.conn.execute(
            f"INSERT INTO spine.{table} ({', '.join(values)}) "
            f"VALUES ({', '.join(['%s'] * len(values))})",
            tuple(values.values()))

    def seal(self, card, payload, at, *, chain: bool) -> None:
        if chain:
            self.seq += 1
            self.row("events", tenant_id=self.tenant, seq=self.seq,
                     card_id=card, literal="delivery.state_changed",
                     actor_type="system_job", actor_ref="test",
                     payload=payload, canonical_bytes=b"{}",
                     row_hash=b"0" * 32, recorded_at=at)
        else:
            staging_id = self.new_id()
            self.row("event_staging", tenant_id=self.tenant,
                     staging_id=staging_id, card_id=card,
                     literal="delivery.state_changed", payload=payload,
                     created_at=at, folded=True)
            self.staged.append(staging_id)

    def write(self) -> "_History":
        rng = self.rng
        self.row("tenants", tenant_id=self.tenant, slug="t-" + self.tenant[:13],
                 display_name="Fictional campus", synthetic=True,
                 timezone="America/New_York")
        self.seats = {}
        for handle in ("dean-rivera", "ops-lead"):
            seed_approver_cur(self.conn, self.tenant, handle)
            self.seats[handle] = self.conn.execute(
                "SELECT operator_id FROM spine.operators WHERE tenant_id = %s "
                "AND handle = %s", (self.tenant, handle)).fetchone()[0]
        cards = []
        for index in range(9):
            # Two notices may share a card.
            if not cards or rng.random() < 0.8:
                card = self.new_id()
                cards.append(card)
                self.row("cards", tenant_id=self.tenant, card_id=card,
                         base="triaged")
                self.row("audiences", tenant_id=self.tenant, card_id=card,
                         audience_idx=0)
            self.notice(rng.choice(cards), index, cards)
        for card, delivery in list(self.deliveries):
            self.seals(card, delivery, cards)
        for staging_id in rng.sample(self.staged, len(self.staged) // 4):
            self.quarantine(self.tenant, rng.choice(
                (staging_id, staging_id, staging_id.upper())))
        return self

    def quarantine(self, tenant: str, staging_id: str) -> None:
        self.row("staging_quarantine", tenant_id=tenant,
                 staging_row={"staging_id": staging_id}, reason="test")

    def notice(self, card: str, index: int, cards: list[str]) -> None:
        rng, tenant = self.rng, self.tenant
        notice, approval, snapshot = (self.new_id() for _ in range(3))
        self.notices.append(notice)
        artifact = {"snapshot_id": rng.choice(
            (snapshot, snapshot.upper(), "{" + snapshot + "}", "not-a-uuid"))}
        second = rng.random()
        if second < 0.12:
            artifact["second_approval"] = {"approver_ref": "ops-lead",
                                           "approved": True}
        elif second < 0.2:
            artifact["second_approval"] = {"approver_ref": "dean-rivera"}
        people = rng.randint(1, 4)
        # An approval of another card is not this notice's approval.
        self.row("approvals", tenant_id=tenant, approval_id=approval,
                 card_id=card if rng.random() < 0.9 else rng.choice(cards),
                 approver_ref="dean-rivera", reason="test",
                 rendering_hash=b"\x07" * 32, artifact=artifact)
        self.row("impact_snapshots", tenant_id=tenant, snapshot_id=snapshot,
                 card_id=card, criteria_version="v0", graph_release_ref=RELEASE,
                 memberships_digest=b"0" * 32, threshold_versions={},
                 recipient_count=people)
        self.row("notices", tenant_id=tenant, notice_id=notice, card_id=card,
                 audience_idx=0, state="expired", owner_ref="ops-lead",
                 approval_id=approval)
        if rng.random() < 0.85:
            payload = {
                "notice_id": rng.choice((notice, notice.upper(),
                                         " {" + notice + "} ")),
                "dispatched_at": rng.choice((
                    rng.choice(INSTANTS).isoformat(), CUTOFF.isoformat(),
                    CUTOFF.isoformat(), "yesterday"))}
            hold = rng.random()
            # The candidates (0, 1) are mostly not held: a held candidate is
            # refused before Source 2 is read.
            if hold < (0.05 if index < 2 else 0.4):
                payload["aggregate_cap_hold"] = {
                    "held": rng.choice((True, True, "true"))}
            self.row("outbox", tenant_id=tenant,
                     side_effect_type="notice.dispatch", payload_ref=payload,
                     state=rng.choice(("executed", "executed", "pending",
                                       "dead_letter")),
                     created_at=CUTOFF - timedelta(days=9))
        if rng.random() < 0.15:
            at = NOW - timedelta(hours=1)
            self.row("dual_control_requests", tenant_id=tenant,
                     power_kind="over_cap_send", target_ref=notice,
                     action_commitment=b"0" * 32, action_payload={
                         "recipient_count": rng.choice((people, people + 1)),
                         "artifact_hash": "07" * 32},
                     state="consumed", first_actor_ref="dean-rivera",
                     first_operator_id=self.seats["dean-rivera"], reason="test",
                     created_at=at, ttl_seconds=60,
                     expires_at=at + timedelta(seconds=60),
                     second_actor_ref="ops-lead",
                     second_operator_id=self.seats["ops-lead"],
                     second_reason="test", countersigned_at=at,
                     consumed_at=at, consumed_by_ref="test")
        for person in rng.sample(range(12), people):
            for channel in rng.sample(("sms", "email"), rng.randint(1, 2)):
                self.delivery(card, notice, f"member-{person}", channel)

    def delivery(self, card, notice, person, channel) -> None:
        rng = self.rng
        # Mostly rows whose only way into the window is a handoff.
        state = rng.choice(STATES + ("failed", "queued", "endpoint_suppressed",
                                     "outcome_ambiguous", "sending"))
        old = CUTOFF - timedelta(days=9)
        delivery = self.new_id()
        self.row("delivery_projections", tenant_id=self.tenant,
                 delivery_id=delivery, notice_id=notice, recipient_ref=person,
                 channel=channel, state=state,
                 attempt_count=rng.choice((0, 1, 1, 2)),
                 created_at=old if rng.random() < 0.8 else rng.choice(INSTANTS),
                 updated_at=rng.choice(INSTANTS),
                 accepted_at=(rng.choice(INSTANTS) if rng.random() < 0.25
                              else None))
        self.deliveries.append((card, delivery))

    def seals(self, card: str, delivery: str, cards: list[str]) -> None:
        rng = self.rng
        for _ in range(rng.choice((0, 0, 1, 1, 1, 2, 3))):
            chain = rng.random() < 0.5
            on = rng.choice((card,) * 8 + (rng.choice(cards),)
                            + (() if chain else (None,)))
            payload = {
                "to": rng.choice(("sending",) * 8 + ("failed", "SENDING")),
                "delivery_id": rng.choice(
                    (delivery,) * 9 + (delivery.upper(),
                                       delivery.replace("-", ""),
                                       "{" + delivery + "}"))}
            stamp = rng.random()
            if stamp < 0.6:
                payload["attempted_at"] = _spelled(rng, rng.choice(INSTANTS))
            elif stamp < 0.8:
                payload["attempted_at"] = rng.choice(NOT_TIMES)
            elif stamp < 0.85:
                payload["attempted_at"] = rng.choice(FAR_TIMES)
            at = rng.choice(INSTANTS)
            self.seal(on, payload, at, chain=chain)
            again = rng.random()
            if again < 0.3:      # the same seal, folded into the chain
                self.seal(on or card, payload, at + rng.choice((US, 0 * US)),
                          chain=not chain)
            elif again < 0.4:    # the same seal twice in one source
                self.seal(on, payload, at, chain=chain)
        if rng.random() < 0.05:  # payloads that are no object at all
            for odd in ([], ["sending"], "sending"):
                self.seal(card, json.dumps(odd), NOW - US, chain=False)


class AggregateCapReadsOncePgTest(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.owner = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.owner.close)
        cls.app = psycopg.connect(
            make_conninfo(db_util.DSN, options="-c role=spine_app"),
            autocommit=True)
        cls.addClassCleanup(cls.app.close)
        cls.owner.execute(
            "INSERT INTO spine.releases (release_id, kind, ratified_by, "
            "ratified_at, note) VALUES (%s, 'graph', 'test', '2026-08-16', "
            "'test')", (RELEASE,))
        cls.owner.execute("SET session_replication_role = replica")
        cls.campuses = [
            _History(cls.owner, random.Random(f"cap-{seed}")).write()
            for seed in SEEDS]
        # What one campus says about another's row must not matter.
        for left, right in zip(cls.campuses, cls.campuses[1:]):
            for staging_id in left.staged[:6]:
                right.quarantine(right.tenant, staging_id)
            for card, delivery in left.deliveries[:6]:
                right.seal(card, {"to": "sending", "delivery_id": delivery},
                           NOW - US, chain=False)
        cls.owner.execute("SET session_replication_role = origin")

    def _cases(self):
        for campus in self.campuses:
            for index, notice in enumerate(campus.notices[:3]):
                for bound in (True, False):
                    for thaw in (True, False):
                        yield campus.tenant, notice, (2, 5, 9)[index], bound, thaw

    def test_same_rows_and_same_decision_as_the_statement_it_replaced(self):
        asked = {"allowed": 0, "refused": 0, "source2 rows": 0, "thaw rows": 0}
        for role, conn in (("spine_app", self.app), ("superuser", self.owner)):
            for tenant, notice, cap, bound, thaw in self._cases():
                with self.subTest(role=role, tenant=tenant, notice=notice,
                                  bound=bound, thaw=thaw):
                    how = dict(cap=cap, bound=bound, thaw=thaw)
                    was = _check(conn, tenant, notice, **how,
                                 swap=_to_reference(bound))
                    now = _check(conn, tenant, notice, **how)
                    self.assertEqual(was[1], now[1])
                    self.assertEqual(was[0], now[0])
                    asked["allowed" if now[0].allowed else "refused"] += 1
                    for kind, rows in now[1]:
                        asked[f"{kind} rows"] += len(rows)
        # The histories must reach both answers, or the comparison is empty.
        for what, count in asked.items():
            self.assertGreater(count, 40, (what, asked))

    def test_a_damaged_seal_of_no_delivery_changes_nothing(self):
        """The grouped read parses the time of every handoff on the campus,
        also of one that belongs to no delivery. If one could raise, a single
        damaged record would hold back every notice."""
        damaged = NOT_TIMES + FAR_TIMES + (
            "2026-08-25T13:00:60Z", "2026-08-25T13:00:00+15:60",
            "2026-08-25T13:00:00-15:59:59", "9999-12-31T23:59:59-15:59",
            "0001-01-01T00:00:00+15:59", "1900-02-29T00:00:00Z",
            "2026-08-25T13:00:00Z BC", " 2026-08-25T13:00:00Z",
            "2026-08-25T13:00:00Z\n", "\u0662026-08-25T13:00:00Z", "9" * 5000)
        self.owner.execute("SET session_replication_role = replica")
        self.addCleanup(self.owner.execute,
                        "SET session_replication_role = origin")
        campus = _History(self.owner, random.Random("damaged")).write()

        def answers(swap=lambda _bound: None):
            return [_check(self.app, campus.tenant, notice, cap=5, bound=bound,
                           thaw=thaw, swap=swap(bound))
                    for notice in campus.notices
                    for bound in (True, False) for thaw in (True, False)]

        before = answers()
        self.assertTrue(any(rows for _, seen in before for _, rows in seen))
        cards = [card for card, _delivery in campus.deliveries]
        for value in damaged:
            for chain in (True, False):
                campus.seal(campus.rng.choice(cards),
                            {"to": "sending", "delivery_id": campus.new_id(),
                             "attempted_at": value}, NOW - US, chain=chain)
        self.assertEqual(before, answers())
        self.assertEqual(before, answers(_to_reference))
        # The seals are read: without the grammar the same check raises.
        with self.assertRaises(psycopg.DataError):
            answers(lambda _bound: lambda _kind, sql: sql.replace(
                agg._TIMESTAMPTZ_REGEX, "."))

    #: (what is lost, text in the statement, what it is broken into)
    BROKEN = (
        ("the candidate is not its own prior", "d.notice_id <> %(n)s::uuid",
         "TRUE"),
        ("staged seals are read", "es.payload->>'to' = 'sending'",
         "es.payload->>'to' = 'no'"),
        ("chain seals are read", "ev.payload->>'to' = 'sending'",
         "ev.payload->>'to' = 'no'"),
        ("only a handoff counts", "ev.payload->>'to' = 'sending'", "TRUE"),
        ("a quarantined seal does not count",
         "sq.staging_row->>'staging_id' = es.staging_id::text", "FALSE"),
        ("another campus's quarantine is not ours",
         "sq.tenant_id = es.tenant_id", "TRUE"),
        ("the seal is on the notice's own card (staged)",
         "es.card_id = n.card_id", "TRUE"),
        ("the seal is on the notice's own card (chain)",
         "ev.card_id = n.card_id", "TRUE"),
        ("the delivery id is the canonical spelling",
         "es.payload->>'delivery_id' AS delivery_id",
         "lower(es.payload->>'delivery_id') AS delivery_id"),
        ("a malformed time falls back to the row's own instant",
         "es.created_at) AS ts", "NULL) AS ts"),
        ("the chain's fallback is recorded_at",
         "ev.recorded_at) AS ts", "NULL) AS ts"),
        ("the later source wins", "GREATEST(es.attempted_in_window_at, "
         "ev.attempted_in_window_at)", "COALESCE(es.attempted_in_window_at, "
         "ev.attempted_in_window_at)"),
        ("a seal outside the window still rules out the fallback",
         "GREATEST(es.attempted_at, ev.attempted_at)",
         "GREATEST(es.attempted_in_window_at, ev.attempted_in_window_at)"),
        ("the lower edge is open", "(ts > %(cutoff)s", "(ts >= %(cutoff)s"),
        ("the upper edge is closed", "ts <= %(now)s", "ts < %(now)s"),
    )

    def test_the_comparison_notices_each_condition_that_is_broken(self):
        for conn, role in ((self.app, "spine_app"), (self.owner, "superuser")):
            for what, sound, broken in self.BROKEN:
                # Row-level security hides the other campus from spine_app.
                if role == "spine_app" and "another campus" in what:
                    continue
                with self.subTest(role=role, lost=what):
                    applied = []

                    def swap(_kind, sql):
                        flat = " ".join(sql.split())
                        applied.append(sound in flat)
                        return flat.replace(sound, broken)

                    differs = any(
                        _check(conn, tenant, notice, cap=cap, bound=bound,
                               thaw=thaw, swap=_to_reference(bound))[1]
                        != _check(conn, tenant, notice, cap=cap, bound=bound,
                                  thaw=thaw, swap=swap)[1]
                        for tenant, notice, cap, bound, thaw in self._cases())
                    self.assertTrue(any(applied), "the text is not there")
                    self.assertTrue(differs, "nothing noticed")


def _rows_handled(conn, query, params) -> int:
    """Every row a plan node returned or threw away, over all its loops: the
    work of the statement, whatever else the machine is doing."""
    with psycopg.ClientCursor(conn) as cur:
        cur.execute("EXPLAIN (ANALYZE, FORMAT JSON) " + query, params)
        plan = cur.fetchone()[0][0]["Plan"]

    def walk(node):
        own = node["Actual Rows"] + sum(
            node.get(key, 0) for key in (
                "Rows Removed by Filter", "Rows Removed by Join Filter",
                "Rows Removed by Index Recheck"))
        return own * node["Actual Loops"] + sum(
            walk(child) for child in node.get("Plans", ()))
    return round(walk(plan))


def _bulk_notice(history: _History, *, people: int, at: datetime,
                 state: str) -> str:
    """One notice, every person's text handed over once at `at`: the rows its
    sending leaves, written in bulk because sending them takes minutes."""
    card, notice = history.new_id(), history.new_id()
    tenant, conn = history.tenant, history.conn
    history.row("cards", tenant_id=tenant, card_id=card, base="triaged")
    history.row("audiences", tenant_id=tenant, card_id=card, audience_idx=0)
    history.row("notices", tenant_id=tenant, notice_id=notice, card_id=card,
                audience_idx=0, state="draft", owner_ref="ops-lead")
    conn.execute(
        "INSERT INTO spine.delivery_projections (tenant_id, notice_id, "
        "recipient_ref, channel, state, attempt_count, created_at, "
        "updated_at, accepted_at) "
        "SELECT %s, %s, 'past-' || g, 'sms', %s, %s, %s, %s, %s "
        "FROM generate_series(1, %s) g",
        (tenant, notice, state, 0 if state == "queued" else 1, at, at,
         at if state == "dispatched" else None, people))
    if state != "queued":
        seal = ("jsonb_build_object('to', 'sending', 'delivery_id', "
                "delivery_id, 'attempted_at', created_at) "
                "FROM spine.delivery_projections WHERE notice_id = %s")
        conn.execute(
            "INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
            "created_at, folded, payload) SELECT %s, %s, "
            "'delivery.state_changed', created_at, true, " + seal,
            (tenant, card, notice))
        conn.execute(
            "INSERT INTO spine.events (tenant_id, card_id, literal, seq, "
            "actor_type, actor_ref, canonical_bytes, row_hash, recorded_at, "
            "payload) SELECT %s, %s, 'delivery.state_changed', "
            "%s + row_number() OVER (), 'system_job', 'test', '', "
            "decode(repeat('00', 32), 'hex'), created_at, " + seal,
            (tenant, card, history.seq, notice))
        history.seq += people
    return notice


class AggregateCapWorkPgTest(unittest.TestCase):
    """The work follows the size of the history, not its square."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.owner = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.owner.close)
        cls.app = psycopg.connect(
            make_conninfo(db_util.DSN, options="-c role=spine_app"),
            autocommit=True)
        cls.addClassCleanup(cls.app.close)
        cls.owner.execute("SET session_replication_role = replica")
        # Statistics are set by the test alone.
        for table in ("delivery_projections", "event_staging", "events"):
            cls.owner.execute(
                f"ALTER TABLE spine.{table} SET (autovacuum_enabled = false)")
        cls.history = _History(cls.owner, random.Random("work"))
        cls.history.row("tenants", tenant_id=cls.history.tenant, slug="work",
                        display_name="Fictional campus", synthetic=True,
                        timezone="America/New_York")
        cls.candidate = _bulk_notice(
            cls.history, people=3, at=NOW - timedelta(minutes=1), state="queued")
        _bulk_notice(
            cls.history, people=3, at=NOW - timedelta(hours=1), state="failed")

    def _statement(self, *, thaw: bool, notice: str):
        kept = []

        class Keep(_Cursor):
            def execute(self, query, params=None, **kwargs):
                super().execute(query, params, **kwargs)
                if self.kind == ("thaw" if thaw else "source2"):
                    kept.append((query, params))
                return self

        tenant = self.history.tenant
        self.app.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant,))
        with Keep(self.app) as cur:
            cur.seen = []
            agg.check_windowed_aggregate_cap(
                cur, tenant_id=tenant, notice_id=notice, cap=150,
                window_seconds=WINDOW, window_clock=NOW, thaw_only=thaw)
        return kept[0]

    def _history_rows(self) -> int:
        return self.owner.execute(
            "SELECT (SELECT count(*) FROM spine.delivery_projections) "
            "+ (SELECT count(*) FROM spine.event_staging) "
            "+ (SELECT count(*) FROM spine.events)").fetchone()[0]

    def test_the_work_is_a_few_passes_over_the_history(self):
        # Texts nobody accepted: the rows whose handoffs must be looked up.
        long_ago = CUTOFF - timedelta(days=30)
        for people in (300, 900):
            large = _bulk_notice(self.history, people=people, at=long_ago,
                                 state="failed")
            for statistics in ("absent", "fresh"):
                if statistics == "fresh":
                    self.owner.execute("ANALYZE")
                else:       # as after a restore
                    self.owner.execute(
                        "DELETE FROM pg_statistic WHERE starelid IN (SELECT oid "
                        "FROM pg_class WHERE relnamespace = 'spine'::regnamespace)")
                    self.owner.execute(
                        "UPDATE pg_class SET reltuples = -1, relpages = 0 WHERE "
                        "relnamespace = 'spine'::regnamespace AND relkind = 'r'")
                rows = self._history_rows()
                for which in ({"thaw": False, "notice": self.candidate},
                              {"thaw": True, "notice": large}):
                    with self.subTest(people=people, statistics=statistics,
                                      thaw=which["thaw"]):
                        self.assertLess(_rows_handled(
                            self.app, *self._statement(**which)), 12 * rows)


class OrdinaryNoticeAfterALargeOnePgTest(unittest.TestCase):
    """Weeks after the campus once told very many people, the check before an
    ordinary notice is still small. Driven through the worker's own beat.

    What this proves is the work of the check. At this size the notice went
    out in the first beat with the old lookup too; that it goes out is
    asserted because a small check that lets nothing through is no cure."""

    #: The large notice's people. The old lookup cost them times the campus's
    #: seals, so its rows fall with the square of this number: about three
    #: million a check at 1,000, sixty times the ceiling, and the rows still
    #: take under a second to write.
    PEOPLE = 1000
    #: Rows one check may handle. The grouped read stays under half of it.
    CEILING = 50_000
    #: The ordinary notice's people, in the fictional 555-01xx range.
    PHONES = ("+12015550100", "+12015550101", "+12015550102",
              "+12015550103", "+12015550104", "+12015550105")

    def test_the_check_stays_small_and_the_notice_goes_out(self):
        db_util.start_db()
        self.addCleanup(db_util.stop_db)
        owner = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(owner.close)
        tenant, now = db_util.TENANT, datetime.now(timezone.utc)
        history = _History(owner, random.Random("large"), tenant=tenant)
        owner.execute("SET session_replication_role = replica")
        for days, people in ((60, 6), (45, 6), (30, self.PEOPLE), (15, 6), (5, 6)):
            _bulk_notice(history, people=people, state="dispatched",
                         at=now - timedelta(days=days))
        owner.execute("SET session_replication_role = origin")
        notice = self._approved_notice(owner, tenant, people=6, now=now)
        owner.execute("ANALYZE")

        machine = psycopg.connect(
            make_conninfo(db_util.DSN, options="-c role=spine_app"),
            autocommit=True)
        self.addCleanup(machine.close)
        machine.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant,))
        checks, execute = [], psycopg.Cursor.execute

        def counted(cur, query, params=None, **kwargs):
            if (isinstance(query, str) and not query.startswith("EXPLAIN")
                    and "array_agg(DISTINCT d.recipient_ref)" in query):
                checks.append(_rows_handled(cur.connection, query, params))
            return execute(cur, query, params, **kwargs)

        wire = _Wire()
        with mock.patch.object(psycopg.Cursor, "execute", counted):
            report = worker.beat(machine, tenant_id=tenant, adapter=wire)

        self.assertEqual(len(wire.sent), 6, report)
        self.assertEqual(owner.execute(
            "SELECT state, count(*) FROM spine.delivery_projections "
            "WHERE notice_id = %s GROUP BY state", (notice,)).fetchall(),
            [("dispatched", 6)])
        self.assertTrue(checks, "the beat never asked the rolling-window cap")
        self.assertLess(max(checks), self.CEILING, checks)

    def _approved_notice(self, owner, tenant: str, *, people: int,
                         now: datetime) -> str:
        """Drafted and signed through the product's own writers."""
        space = "space-ordinary-hall"
        ontology = owner.execute("SELECT release_id FROM spine.ontology_types "
                                 "WHERE kind = 'edge' LIMIT 1").fetchone()[0]
        owner.execute(
            "INSERT INTO spine.releases (release_id, kind, ratified_by, "
            "ratified_at, note) VALUES (%s, 'graph', 'test', %s, 'test')",
            (RELEASE, now))
        owner.execute(
            "INSERT INTO spine.graph_releases (tenant_id, release_id, "
            "ontology_release, compiled_from) VALUES (%s, %s, %s, "
            "'{\"source\":\"synthetic\"}')", (tenant, RELEASE, ontology))
        owner.execute(
            "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
            "ontology_release, node_id, node_type, label, epistemic_class, "
            "provenance) VALUES (%s, %s, %s, %s, 'space', 'Ordinary Hall', "
            "'asserted_fact', '{\"source_document\":\"plan.pdf\"}')",
            (tenant, RELEASE, ontology, space))
        card = str(owner.execute(
            "INSERT INTO spine.cards (tenant_id, base) VALUES (%s, 'triaged') "
            "RETURNING card_id", (tenant,)).fetchone()[0])
        for index in range(people):
            owner.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, "
                "entity_ref, relation, valid_from, source, as_of, mirrored_at) "
                "VALUES (%s, %s, %s, 'residence', %s, 'sis.housing', %s, %s)",
                (tenant, f"resident-{index}", space, now - timedelta(days=30),
                 now, now))
            owner.execute(
                "INSERT INTO spine.member_contacts (tenant_id, member_ref, "
                "channel, endpoint, source, as_of, mirrored_at) "
                "VALUES (%s, %s, 'sms', %s, 'sis.contacts', %s, %s)",
                (tenant, f"resident-{index}", self.PHONES[index], now, now))
        notice = assess_and_draft(
            owner, tenant_id=tenant, card_id=card, entities=[space],
            owner_ref="ops-lead", now=now, urgency="urgent")["notice_id"]
        with owner.cursor() as cur:
            seed_approver_cur(cur, tenant, "dean-rivera")
        record_approval(owner, tenant_id=tenant, notice_id=notice,
                        approver_ref="dean-rivera", reason="the water is off")
        return notice


class _Wire:
    wire = "fake"

    def __init__(self):
        self.sent = []

    def send(self, *, endpoint, body, client_ref):
        self.sent.append(endpoint)
        return f"SM-{client_ref[:8]}"


if __name__ == "__main__":
    unittest.main()
