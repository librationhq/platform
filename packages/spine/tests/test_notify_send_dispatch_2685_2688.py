"""Issue #2685 [P0] — `notify/send.py` PG-0075 timezone guard, atomic mint+fence,
and post-claim reassessment safety.

Failure modes enumerated and proven red-first:

  #2685 (notify/send.py):
    1. Activating serious-event mode on a campus whose `spine.tenants.timezone`
       stores a PG-0075-accepted non-IANA timezone abbreviation or numeric UTC
       offset ('EDT', 'PST', 'PDT', 'CST', 'CDT', 'MDT', '-05', '+05:30') must
       NEVER crash or brick `urgent`, `critical`, `safety_adjacent`, or
       `harm_correction` evacuations — on EITHER `fictional_only=True` or
       `fictional_only=False` wires! Every leg must mint immediate delivery
       plans (`refused=False`, `deferred_until=None`) with `serious_event_mode`
       audit metadata sealed on `notice.dispatched`.
    2. Non-held classes (`elevated` per Q-32, unclassified `urgency=None`)
       likewise never consult quiet hours and must not crash under an active
       serious-event mode on a PG-0075 non-IANA timezone.
    3. Ordinary (`routine`, `safety_adjacent=False`, `harm_correction=False`)
       notices MUST preserve quiet-hours semantics:
         - valid IANA timezone at night holds for morning and staggers email;
         - missing (`None`) or non-IANA (`'EDT'`, `'PST'`, `'-05'`) timezone
           refuses loudly (never silently bypasses quiet hours or guesses a
           clock) AND NEVER commits `spine.outbox.state = 'executed'` so
           migration 0097's unique index never permanently bricks the notice;
           fixing the campus timezone lets the SAME outbox item re-claim and
           dispatch cleanly!
    4. Any failure inside `run_send()`'s `_mint()` (on `fictional_only=False`
       as well as `fictional_only=True`) must roll back cleanly and durably
       release `spine.outbox` `claimed -> pending` rather than stranding
       `notices.state = 'approved'` behind a committed `outbox = 'executed'`,
       while preserving the canonical acyclic lock order
       `cards -> notices -> advisory_lock -> outbox [-> tenants FOR SHARE]`.
    5. Concurrent post-claim reassessment (`notices.approval_id = NULL`) on
       `fictional_only=False` must raise typed `EpochStale` (never raw
       `ValueError`) and durably release `outbox.state` back to `'pending'`.

Fictional data only (`example.edu`, `555-01xx` register).
"""
from __future__ import annotations

import json
import pathlib
import sys
import unittest
import uuid
from contextlib import contextmanager, nullcontext
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest.mock import patch
from zoneinfo import ZoneInfoNotFoundError

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from psycopg.pq import TransactionStatus  # noqa: E402

from packages.spine.notify import dispatch as dispatch_mod  # noqa: E402
from packages.spine.notify import send as send_mod  # noqa: E402
from packages.spine.notify import serious_event as se  # noqa: E402
from packages.spine.notify.aggregate_cap import AggregateCapDecision  # noqa: E402
from packages.spine.notify.compose import artifact_hash  # noqa: E402
from packages.spine.notify.send import run_send  # noqa: E402

T = "00000000-0000-4000-8000-000000002685"
CARD = "00000000-0000-4000-8000-000000002681"
NOTICE = "00000000-0000-4000-8000-000000002682"
APPROVAL = "00000000-0000-4000-8000-000000002683"
SNAPSHOT = "00000000-0000-4000-8000-000000002684"
OUTBOX = "00000000-0000-4000-8000-000000002686"
MODE_ID = "00000000-0000-4000-8000-000000002687"
MEMBER_REF_1 = "00000000-0000-4000-8000-000000002688"
RELEASE = "notify-2685-graph/v1"

# 2026-08-07 06:30Z == 02:30 AM EDT (inside 21:00-08:00 quiet hours)
QUIET_NOW = datetime(2026, 8, 7, 6, 30, tzinfo=timezone.utc)
QUIET_HOURS = {"start": "21:00", "end": "08:00"}

PHONE_1 = "+12015550171"
EMAIL_1 = "resident-2685-1@example.edu"

PG_0075_NON_IANA_TZS = ("EDT", "PST", "PDT", "CST", "CDT", "MDT", "-05", "+05:30")


def _signed_artifact() -> tuple[dict, bytes]:
    artifact = {
        "recipient_count": 1,
        "criteria_version": "v1",
        "snapshot_id": SNAPSHOT,
        "criteria_trace": {},
        "sample": [],
        "sample_suppressed": False,
        "k_threshold": 5,
        "template_release": "tmpl/v1",
        "template_id": "t-evac",
        "template_slots": {"place": "Alder Hall"},
        "instruction": "Evacuate Alder Hall immediately via north stairs.",
        "rendered_body": "Campus alert: evacuate Alder Hall immediately via north stairs.",
        "link_rule": "append:{base}/n/{page_token}",
    }
    return artifact, artifact_hash(artifact)


def _live_episode(*, scope_zone: str | None = None) -> se.SeriousEventEpisode:
    return se.SeriousEventEpisode(
        tenant_id=T,
        mode_id=MODE_ID,
        activated_by="dean-rivera",
        reason="Active gas odor in Alder Hall",
        scope_zone=scope_zone,
        activated_at=QUIET_NOW - timedelta(minutes=10),
        ttl_minutes=60,
        expires_at=QUIET_NOW + timedelta(minutes=50),
    )


class _WireAdapter:
    wire = "fake"

    def __init__(self, *, fictional_only: bool = False):
        self.fictional_only = fictional_only
        self.sent: list[tuple[str, str, str]] = []

    def send(self, *, endpoint: str, body: str, client_ref: str, **_extra) -> str:
        self.sent.append((endpoint, body, client_ref))
        return f"MSG-{client_ref[:8]}"


class _SendStore:
    """In-memory PostgreSQL connection double with real tx rollback semantics
    for testing `send.run_send()` end-to-end across `fictional_only=False` and
    `fictional_only=True`."""

    def __init__(
        self,
        *,
        tenant_tz: str | None = "America/New_York",
        urgency: str | None = "urgent",
        safety_adjacent: bool = False,
        harm_correction: bool = False,
        synthetic: bool = True,
        traces_override: list | None = None,
    ):
        self.tenant_tz = tenant_tz
        self.urgency = urgency
        self.safety_adjacent = safety_adjacent
        self.harm_correction = harm_correction
        self.synthetic = synthetic
        self.notice_state = "approved"
        self.outbox_state = "pending"
        self.outbox_claimant: str | None = None
        self.outbox_epoch = {
            "approval": {
                "approval_id": APPROVAL,
                "live_tokens": [],
                "signed_snapshot_id": SNAPSHOT,
            },
            "freeze_state": {"global": False, "tenant": False},
            "policy_cap": {"cap": 150},
            "graph_release": RELEASE,
        }
        self.artifact, self.rendering_hash = _signed_artifact()
        self.traces = (
            traces_override
            if traces_override is not None
            else [{"reason_refs": [MEMBER_REF_1]}]
        )
        self.approval_cleared = False
        self.on_claimed = None
        self.members = ["m-2685-1"]
        self.contacts = [
            ("m-2685-1", "sms", PHONE_1, False),
            ("m-2685-1", "email", EMAIL_1, False),
        ]
        self.deliveries: dict[str, dict] = {}
        self.events: list[tuple[str, dict]] = []
        self.mint_tx_locks: list[str] = []
        self.rows: list[tuple] = []
        self.rowcount = 0
        self.autocommit = True
        self.info = SimpleNamespace(transaction_status=TransactionStatus.IDLE)
        self._tx_snapshot: dict | None = None

    def cursor(self):
        return nullcontext(self)

    @contextmanager
    def transaction(self):
        if self.info.transaction_status == TransactionStatus.INTRANS:
            yield
            return
        self.info.transaction_status = TransactionStatus.INTRANS
        self._tx_snapshot = {
            "notice_state": self.notice_state,
            "outbox_state": self.outbox_state,
            "outbox_claimant": self.outbox_claimant,
            "deliveries": {k: dict(v) for k, v in self.deliveries.items()},
            "events_len": len(self.events),
        }
        try:
            yield
        except BaseException:
            self.notice_state = self._tx_snapshot["notice_state"]
            self.outbox_state = self._tx_snapshot["outbox_state"]
            self.outbox_claimant = self._tx_snapshot["outbox_claimant"]
            self.deliveries = self._tx_snapshot["deliveries"]
            del self.events[self._tx_snapshot["events_len"]:]
            raise
        finally:
            self.info.transaction_status = TransactionStatus.IDLE
            self._tx_snapshot = None

    def execute(self, sql, args=()):
        in_tx = self.info.transaction_status == TransactionStatus.INTRANS
        self.rows = []
        self.rowcount = 0

        if sql == "SELECT spine.current_tenant()":
            self.rows = [(T,)]
        elif sql == "SHOW transaction_isolation":
            self.rows = [("read committed",)]
        elif sql.startswith("SELECT pg_advisory_xact_lock"):
            if in_tx and self.notice_state == "approved":
                self.mint_tx_locks.append("advisory_lock")
            self.rows = [(None,)]
        elif sql.startswith("SELECT synthetic FROM spine.tenants"):
            if in_tx and sql.endswith("FOR SHARE") and self.notice_state == "approved":
                self.mint_tx_locks.append("tenants")
            self.rows = [(self.synthetic,)]
        elif sql.startswith("SELECT timezone FROM spine.tenants"):
            self.rows = [(self.tenant_tz,)]
        elif sql.startswith("SELECT card_id, audience_idx, harm_correction FROM spine.notices"):
            self.rows = [(CARD, 1, self.harm_correction)]
        elif sql.startswith("SELECT base, protect FROM spine.cards"):
            if in_tx and self.notice_state == "approved":
                self.mint_tx_locks.append("cards")
            self.rows = [("triaged", "protect_none")]
        elif sql.startswith("SELECT card_id, audience_idx, harm_correction, state, approval_id"):
            if in_tx and self.notice_state == "approved":
                self.mint_tx_locks.append("notices")
            self.rows = [(CARD, 1, self.harm_correction, self.notice_state, APPROVAL)]
        elif sql.startswith("SELECT state, approval_id FROM spine.notices"):
            self.rows = [(self.notice_state, APPROVAL)]
        elif sql.startswith("SELECT payload_ref, claimed_epoch, state, claimant FROM spine.outbox"):
            self.rows = [
                ({"notice_id": NOTICE}, self.outbox_epoch, self.outbox_state, self.outbox_claimant)
            ]
        elif sql.startswith("UPDATE spine.outbox SET state = 'claimed'"):
            if self.outbox_state == "pending":
                self.outbox_state = "claimed"
                self.outbox_claimant = args[0]
                self.rowcount = 1
                if self.on_claimed is not None:
                    self.on_claimed()
        elif sql.startswith("UPDATE spine.outbox o SET state = 'executed'"):
            if self.outbox_state == "claimed" and self.outbox_claimant == args["c"]:
                if in_tx and self.notice_state == "approved":
                    self.mint_tx_locks.append("outbox")
                self.outbox_state = "executed"
                self.rowcount = 1
        elif sql.startswith("UPDATE spine.outbox SET state = 'pending'"):
            if self.outbox_state == "claimed" and self.outbox_claimant == args[2]:
                self.outbox_state = "pending"
                self.outbox_claimant = None
                self.rowcount = 1
        elif sql.startswith("SELECT payload_ref FROM spine.outbox"):
            self.rows = [({"notice_id": NOTICE},)]
        elif sql.startswith("SELECT n.card_id, s.inclusion_traces, n.urgency"):
            if self.approval_cleared:
                self.rows = []
            else:
                self.rows = [
                    (CARD, self.traces, self.urgency, self.safety_adjacent, self.harm_correction)
                ]
        elif sql.startswith("SELECT DISTINCT member_ref FROM spine.memberships"):
            self.rows = [(m,) for m in self.members]
        elif sql.startswith("SELECT member_ref, membership_id::text FROM spine.memberships"):
            self.rows = [(m, t["reason_refs"][0]) for m, t in zip(self.members, self.traces)]
        elif sql.startswith("SELECT policy_key, value FROM spine.send_policy"):
            self.rows = [
                ("fallback_cascade_window", {"minutes": 15}),
                ("quiet_hours", dict(QUIET_HOURS)),
            ]
        elif sql.startswith("SELECT value, version FROM spine.send_policy"):
            self.rows = [({"cap": 150}, 1)]
        elif sql.startswith("SELECT member_ref, channel, endpoint, opted_out FROM spine.member_contacts"):
            self.rows = list(self.contacts)
        elif sql.startswith("SELECT channel, endpoint FROM spine.channel_suppressions"):
            self.rows = []
        elif sql.startswith("UPDATE spine.notices SET state = 'dispatching'"):
            assert in_tx
            if self.notice_state == "approved":
                self.notice_state = "dispatching"
                self.rowcount = 1
                self.rows = [(QUIET_NOW + timedelta(days=7),)]
        elif sql.startswith("UPDATE spine.notices n SET state = 'notice_active'"):
            assert in_tx
            if self.notice_state == "dispatching":
                self.notice_state = "notice_active"
                self.rowcount = 1
        elif sql.startswith("INSERT INTO spine.event_staging"):
            assert in_tx
            self.events.append((args[2], json.loads(args[3])))
            self.rowcount = 1
        elif sql.startswith("INSERT INTO spine.delivery_projections"):
            assert in_tx
            did = str(uuid.uuid4())
            if "'endpoint_suppressed'" in sql:
                _, nid, member, ch, ep, detail, created_at, updated_at = args
                self.deliveries[did] = {
                    "delivery_id": did,
                    "notice_id": nid,
                    "recipient_ref": member,
                    "channel": ch,
                    "endpoint": ep,
                    "page_token": f"tok-{did[:8]}",
                    "state": "endpoint_suppressed",
                    "deferred_until": None,
                    "detail": detail,
                    "created_at": created_at,
                    "updated_at": updated_at,
                }
            else:
                _, nid, member, ch, ep, deferred_until, detail, created_at, updated_at = args
                self.deliveries[did] = {
                    "delivery_id": did,
                    "notice_id": nid,
                    "recipient_ref": member,
                    "channel": ch,
                    "endpoint": ep,
                    "page_token": f"tok-{did[:8]}",
                    "state": "queued",
                    "deferred_until": deferred_until,
                    "detail": detail,
                    "created_at": created_at,
                    "updated_at": updated_at,
                }
            self.rowcount = 1
        elif sql.startswith("SELECT a.artifact, a.rendering_hash, n.urgency"):
            self.rows = [
                (
                    self.artifact,
                    self.rendering_hash,
                    self.urgency,
                    self.safety_adjacent,
                    self.harm_correction,
                    self.artifact["template_release"],
                    self.artifact["template_id"],
                    self.artifact["template_slots"],
                    self.artifact["instruction"],
                )
            ]
        elif sql.startswith("SELECT inclusion_traces FROM spine.impact_snapshots"):
            self.rows = [(self.traces,)]
        elif sql.startswith("SELECT delivery_id, recipient_ref, endpoint, page_token, channel"):
            clock = args[2]
            self.rows = [
                (
                    d["delivery_id"],
                    d["recipient_ref"],
                    d["endpoint"],
                    d["page_token"],
                    d["channel"],
                    d["deferred_until"] or d["created_at"],
                )
                for d in self.deliveries.values()
                if d["state"] == "queued"
                and (d["deferred_until"] is None or d["deferred_until"] <= clock)
            ]
        elif sql.startswith("SELECT 1 FROM spine.notices n WHERE n.tenant_id = %s"):
            self.rows = [(1,)]
        elif sql.startswith("SELECT 1 FROM spine.delivery_projections") and "FOR NO KEY UPDATE" in sql:
            assert in_tx
            row = self.deliveries.get(str(args["d"]))
            self.rows = [(1,)] if row and row["state"] == args["expect"] else []
        elif sql.startswith("UPDATE spine.delivery_projections SET state = %(to)s"):
            assert in_tx
            did = str(args["d"])
            row = self.deliveries.get(did)
            if row is not None and row["state"] == args["expect"]:
                row["state"] = args["to"]
                if args.get("ref") is not None:
                    row["receipt_ref"] = args["ref"]
                if args.get("detail") is not None:
                    row["detail"] = args["detail"]
                self.rowcount = 1
        elif "HAVING bool_and(state = 'endpoint_suppressed')" in sql:
            by_person: dict[str, list[str]] = {}
            for d in self.deliveries.values():
                by_person.setdefault(d["recipient_ref"], []).append(d["state"])
            suppressed = sum(
                1 for states in by_person.values()
                if states and all(st == "endpoint_suppressed" for st in states)
            )
            self.rows = [(suppressed,)]
        elif "AND state = 'queued' AND deferred_until > %s" in sql:
            clock = args[2]
            deferred = sum(
                1 for d in self.deliveries.values()
                if d["state"] == "queued"
                and d["deferred_until"] is not None
                and d["deferred_until"] > clock
            )
            self.rows = [(deferred,)]
        elif "SELECT count(*) FROM spine.delivery_projections" in sql and "state = 'queued'" in sql:
            queued = sum(
                1 for d in self.deliveries.values()
                if d["state"] == "queued"
            )
            self.rows = [(queued,)]
        elif "SELECT count(*) FROM spine.delivery_projections" in sql and "state = 'sending'" in sql:
            sending = sum(
                1 for d in self.deliveries.values()
                if d["state"] == "sending"
            )
            self.rows = [(sending,)]
        elif "SELECT EXISTS (SELECT 1 FROM spine.delivery_projections" in sql:
            any_open = any(
                d["state"] in ("queued", "sending") for d in self.deliveries.values()
            )
            self.rows = [(any_open,)]
        else:
            raise AssertionError(f"unexpected SQL in _SendStore: {sql!r}")

    def fetchone(self):
        return self.rows[0] if self.rows else None

    def fetchall(self):
        return list(self.rows)


def _allow_agg_cap(*_a, **_kw):
    return (
        AggregateCapDecision(
            allowed=True,
            held_prior=False,
            cap=150,
            window_seconds=3600,
            prior_distinct=0,
            candidate_distinct=1,
            combined_distinct=1,
            in_flight_distinct=0,
        ),
        QUIET_NOW,
    )


class Issue2685SendTimezoneAndStrandingTest(unittest.TestCase):
    """#2685 [P0]: serious-event mode + PG 0075 timezone abbreviations & stranding safety."""

    def _run_with_store(
        self,
        store: _SendStore,
        *,
        fictional_only: bool,
        live_mode: se.SeriousEventEpisode | None,
    ) -> tuple[dict, _WireAdapter, _WireAdapter]:
        sms = _WireAdapter(fictional_only=fictional_only)
        email = _WireAdapter(fictional_only=fictional_only)
        with (
            patch.object(dispatch_mod, "current_epoch", return_value=store.outbox_epoch),
            patch.object(dispatch_mod, "check_windowed_aggregate_cap", side_effect=_allow_agg_cap),
            patch.object(se, "_active_mode_for_notice_on_cursor", return_value=live_mode),
        ):
            out = run_send(
                store,
                tenant_id=T,
                outbox_id=OUTBOX,
                claimant="w-2685",
                adapter=sms,
                email_adapter=email,
                send_clock=QUIET_NOW,
            )
        return out, sms, email

    def test_life_safety_and_harm_correction_never_crash_on_pg_0075_timezones_under_serious_event_mode(self):
        """urgent, critical, safety_adjacent, and harm_correction notices under
        active serious-event mode with PG 0075 non-IANA timezones ('EDT', 'PST',
        'PDT', 'CST', 'CDT', 'MDT', '-05', '+05:30') must NEVER crash and must
        mint immediate parallel delivery plans on BOTH fictional_only=True and
        fictional_only=False wires."""
        mode = _live_episode()
        classes = (
            ("urgent", False, False),
            ("critical", False, False),
            ("routine", True, False),
            ("routine", False, True),
        )
        for tz_name in PG_0075_NON_IANA_TZS:
            for urgency, safety_adjacent, harm_correction in classes:
                for fictional_only in (False, True):
                    with self.subTest(
                        tz=tz_name,
                        urgency=urgency,
                        safety_adjacent=safety_adjacent,
                        harm_correction=harm_correction,
                        fictional_only=fictional_only,
                    ):
                        store = _SendStore(
                            tenant_tz=tz_name,
                            urgency=urgency,
                            safety_adjacent=safety_adjacent,
                            harm_correction=harm_correction,
                        )
                        out, sms, email = self._run_with_store(
                            store, fictional_only=fictional_only, live_mode=mode
                        )
                        self.assertEqual(out["accepted"], 2)
                        self.assertEqual(out["deferred"], 0)
                        self.assertEqual(len(sms.sent), 1)
                        self.assertEqual(len(email.sent), 1)
                        self.assertEqual(store.outbox_state, "executed")
                        self.assertEqual(store.notice_state, "notice_active")
                        self.assertEqual(len(store.deliveries), 2)
                        for row in store.deliveries.values():
                            self.assertIsNone(row["deferred_until"])
                        dispatched_events = [
                            payload for lit, payload in store.events
                            if lit == "notice.dispatched"
                        ]
                        self.assertEqual(len(dispatched_events), 1)
                        se_audit = dispatched_events[0].get("serious_event_mode")
                        self.assertIsInstance(se_audit, dict)
                        self.assertEqual(se_audit["serious_event_mode_id"], MODE_ID)
                        self.assertEqual(se_audit["lane"], se.LANE_SERIOUS_EVENT)

    def test_elevated_and_unclassified_notices_do_not_crash_on_pg_0075_timezones_under_mode(self):
        """Non-held classes (`elevated` per Q-32 and unclassified `urgency=None`)
        do not consult quiet hours and must not crash under active serious-event
        mode on PG 0075 abbreviations."""
        mode = _live_episode()
        for urgency in ("elevated", None):
            for fictional_only in (False, True):
                with self.subTest(urgency=urgency, fictional_only=fictional_only):
                    store = _SendStore(
                        tenant_tz="EDT",
                        urgency=urgency,
                        safety_adjacent=False,
                        harm_correction=False,
                    )
                    out, sms, email = self._run_with_store(
                        store, fictional_only=fictional_only, live_mode=mode
                    )
                    self.assertEqual(out["accepted"], 1)
                    self.assertEqual(out["deferred"], 1)
                    self.assertEqual(len(sms.sent), 1)
                    self.assertEqual(len(email.sent), 0)
                    self.assertEqual(store.outbox_state, "executed")
                    self.assertEqual(store.notice_state, "notice_active")

    def test_routine_notice_preserves_quiet_hours_on_valid_iana_timezone(self):
        """Ordinary routine notices on a valid IANA timezone at 02:30 AM EDT
        remain held until 08:00 AM EDT (12:00Z), both with and without active
        serious-event mode."""
        for live_mode in (None, _live_episode()):
            with self.subTest(mode_active=live_mode is not None):
                store = _SendStore(
                    tenant_tz="America/New_York",
                    urgency="routine",
                    safety_adjacent=False,
                    harm_correction=False,
                )
                out, sms, email = self._run_with_store(
                    store, fictional_only=False, live_mode=live_mode
                )
                self.assertEqual(out["accepted"], 0)
                self.assertEqual(out["deferred"], 2)
                self.assertEqual(sms.sent, [])
                self.assertEqual(email.sent, [])
                by_ch = {d["channel"]: d for d in store.deliveries.values()}
                expected_morning = datetime(2026, 8, 7, 12, 0, tzinfo=timezone.utc)
                self.assertEqual(
                    by_ch["sms"]["deferred_until"].astimezone(timezone.utc),
                    expected_morning,
                )
                self.assertEqual(
                    by_ch["email"]["deferred_until"].astimezone(timezone.utc),
                    expected_morning + timedelta(minutes=15),
                )

    def test_routine_notice_on_non_iana_or_missing_tz_refuses_without_stranding_outbox_executed(self):
        """CRITICAL #2685 stranding invariant: on BOTH `fictional_only=False`
        and `fictional_only=True`, a routine notice with a missing (`None`) or
        non-IANA (`'EDT'`, `'-05'`) timezone must refuse loudly (never silently
        bypass quiet hours), must NOT commit `outbox.state = 'executed'`, must
        release `outbox.state` back to `'pending'`, and must succeed on retry
        with the SAME outbox item once the campus timezone is fixed."""
        cases = (
            (None, None, ValueError),
            (None, _live_episode(), ValueError),
            ("EDT", None, ZoneInfoNotFoundError),
            ("EDT", _live_episode(), se.SeriousEventError),
            ("-05", _live_episode(), se.SeriousEventError),
        )
        for bad_tz, live_mode, expected_exc in cases:
            for fictional_only in (False, True):
                with self.subTest(
                    bad_tz=bad_tz,
                    mode_active=live_mode is not None,
                    fictional_only=fictional_only,
                ):
                    store = _SendStore(
                        tenant_tz=bad_tz,
                        urgency="routine",
                        safety_adjacent=False,
                        harm_correction=False,
                    )
                    with self.assertRaises(expected_exc):
                        self._run_with_store(
                            store, fictional_only=fictional_only, live_mode=live_mode
                        )
                    self.assertEqual(
                        store.outbox_state,
                        "pending",
                        "outbox was stranded instead of released to pending (0097 brick)",
                    )
                    self.assertIsNone(store.outbox_claimant)
                    self.assertEqual(store.notice_state, "approved")
                    self.assertEqual(store.deliveries, {})
                    self.assertEqual(store.events, [])

                    # Fix the campus timezone to a valid IANA zone -> retry on the
                    # EXACT SAME outbox item succeeds cleanly and honors quiet hours!
                    store.tenant_tz = "America/New_York"
                    out, sms, email = self._run_with_store(
                        store, fictional_only=fictional_only, live_mode=live_mode
                    )
                    self.assertEqual(out["deferred"], 2)
                    self.assertEqual(sms.sent, [])
                    self.assertEqual(email.sent, [])
                    self.assertEqual(store.outbox_state, "executed")
                    self.assertEqual(store.notice_state, "notice_active")

    def test_fictional_only_false_mint_failure_never_strands_outbox_executed(self):
        """Even for a non-timezone `_mint()` refusal (e.g. signed-audience
        count-belt mismatch) on a live (`fictional_only=False`) wire,
        `outbox.state` must return to `'pending'`, never committed `'executed'`."""
        store = _SendStore(
            tenant_tz="America/New_York",
            urgency="urgent",
            traces_override=[
                {"reason_refs": [MEMBER_REF_1]},
                {"reason_refs": ["00000000-0000-4000-8000-000000002689"]},
            ],
        )
        with self.assertRaisesRegex(ValueError, "signed snapshot sealed 2 people"):
            self._run_with_store(store, fictional_only=False, live_mode=None)
        self.assertEqual(store.outbox_state, "pending")
        self.assertIsNone(store.outbox_claimant)
        self.assertEqual(store.notice_state, "approved")
        self.assertEqual(store.deliveries, {})

    def test_post_claim_reassessment_raises_typed_epoch_stale_and_releases_outbox(self):
        """[P2-1]: if reassessment clears `notices.approval_id = NULL` between
        `claim_for_send()` and `_mint()` on `fictional_only=False`, `run_send()`
        must raise typed `EpochStale` (never raw `ValueError` from the approval
        JOIN) and durably release `outbox.state` back to `'pending'`."""
        store = _SendStore(
            tenant_tz="America/New_York",
            urgency="urgent",
        )
        def reassess_after_claim():
            # Fires strictly AFTER claim_for_send() commits outbox='claimed'
            # and BEFORE _mint() starts.
            store.approval_cleared = True
            store.notice_state = "pending_approval"

        store.on_claimed = reassess_after_claim
        epoch_calls = 0

        def epoch_then_reassessed(*_a, **_kw):
            nonlocal epoch_calls
            epoch_calls += 1
            if epoch_calls == 1:
                return store.outbox_epoch
            raise dispatch_mod.EpochStale(
                f"notice {NOTICE!r} is 'pending_approval' with approval None"
            )

        sms = _WireAdapter(fictional_only=False)
        email = _WireAdapter(fictional_only=False)
        with (
            patch.object(dispatch_mod, "current_epoch", side_effect=epoch_then_reassessed),
            patch.object(dispatch_mod, "check_windowed_aggregate_cap", side_effect=_allow_agg_cap),
            patch.object(se, "_active_mode_for_notice_on_cursor", return_value=None),
        ):
            with self.assertRaises(dispatch_mod.EpochStale):
                run_send(
                    store,
                    tenant_id=T,
                    outbox_id=OUTBOX,
                    claimant="w-2685-reassess",
                    adapter=sms,
                    email_adapter=email,
                    send_clock=QUIET_NOW,
                )
        self.assertEqual(store.outbox_state, "pending")
        self.assertIsNone(store.outbox_claimant)
        self.assertEqual(store.deliveries, {})
        self.assertEqual(sms.sent, [])
        self.assertEqual(email.sent, [])

    def test_atomic_mint_preserves_canonical_acyclic_lock_order(self):
        """Both `fictional_only=False` and `fictional_only=True` acquire locks
        strictly in canonical acyclic order inside `_mint()`'s atomic tx
        (aligned post-#3149 / #3252 with `ride_back.approve()`):
        `advisory_lock -> [dual_control -> operators -> operator_roles] -> outbox -> cards -> notices [-> tenants]`."""
        for fictional_only in (False, True):
            with self.subTest(fictional_only=fictional_only):
                store = _SendStore(tenant_tz="America/New_York", urgency="urgent")
                self._run_with_store(
                    store, fictional_only=fictional_only, live_mode=None
                )
                # First lock is claim_for_send's advisory_lock; then mint tx locks.
                mint_locks = store.mint_tx_locks[-5:] if fictional_only else store.mint_tx_locks[-4:]
                expected = (
                    ["advisory_lock", "outbox", "cards", "notices", "tenants"]
                    if fictional_only
                    else ["advisory_lock", "outbox", "cards", "notices"]
                )
                self.assertEqual(mint_locks, expected)

    def test_planning_timezone_helper_normalizes_only_non_held_classes(self):
        """`send._planning_timezone_for_notice` normalizes PG-0075 non-IANA
        abbreviations to `None` ONLY for non-held classes while returning
        `tenant_tz` verbatim for held (`routine`) notices and valid IANA zones."""
        for tz_name in PG_0075_NON_IANA_TZS:
            self.assertIsNone(
                send_mod._planning_timezone_for_notice(
                    tz_name, urgency="urgent", safety_adjacent=False, harm_correction=False
                )
            )
            self.assertIsNone(
                send_mod._planning_timezone_for_notice(
                    tz_name, urgency="critical", safety_adjacent=False, harm_correction=False
                )
            )
            self.assertIsNone(
                send_mod._planning_timezone_for_notice(
                    tz_name, urgency="routine", safety_adjacent=True, harm_correction=False
                )
            )
            self.assertIsNone(
                send_mod._planning_timezone_for_notice(
                    tz_name, urgency="routine", safety_adjacent=False, harm_correction=True
                )
            )
            self.assertEqual(
                send_mod._planning_timezone_for_notice(
                    tz_name, urgency="routine", safety_adjacent=False, harm_correction=False
                ),
                tz_name,
            )
        self.assertEqual(
            send_mod._planning_timezone_for_notice(
                "America/New_York", urgency="urgent", safety_adjacent=False, harm_correction=False
            ),
            "America/New_York",
        )


if __name__ == "__main__":
    unittest.main()
