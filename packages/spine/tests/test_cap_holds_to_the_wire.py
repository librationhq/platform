"""Issue 1100, part A (DD-023): AN APPROVAL'S CAP HOLDS ALL THE WAY TO THE WIRE.

Before a notice reaches a group of people a named human approves it, and the
blast-radius cap (E9.2) travels with that approval: how many people one
signature may reach. An operator lowers it to stop a send. On main the send
path read the cap at the claim and at the recompute, but neither the outbox
fence's own UPDATE (`dispatch.proceed_to_wire`) nor the row's hand-over to a
wire (`send._move`, `queued -> sending`) read it, so a cap lowered in the
instant around the fence, or in the middle of a fan-out, still sent every
message. DD-023 decides: the cap binds at the fence and at each hand-over; the
rows not yet handed over stay `queued`, as a freeze leaves them, and a resume is
refused until the cap admits the send again. The CAS that moves the notice to
`dispatching` reads neither the cap nor the freeze (its item is already
`executed` and nothing re-arms it). The clock half of the issue (part B) is the
founder's question and is not built or asserted here.

Failure modes, named before the code (each witness names the ones it holds):
  C1  a cap lowered between the recompute and the fence's UPDATE: the fence
      matches and every message goes out;
  C2  a cap change that leaves the value admitting (raised, or the version
      alone) slips through the fence although §5.7 says any cap change bumps
      the epoch; the same for a freeze thrown and lifted inside the window
      (global or campus): its version moved and the fence did not look;
  C3  a cap lowered after the fence (before the CAS, or between two rows of
      one fan-out) still hands the next row to a wire;
  C4  the cap read at the hand-over reuses one row's (or one notice's) answer
      for the next;
  C5  the boundary moves: a signed audience EQUAL to the cap is refused, or
      one above it is let through;
  C6  bad policy data: a missing cap row, a non-integer (`1.5`, `150.0`) is
      admitted, or an integer too large for `int` raises a database error out
      of the fence or the hand-over (the claim is then never released), or the
      fence and the hand-over disagree with `current_epoch` and
      `verify_hold_epoch` about the same value;
  C7  a malformed pinned version raises past `_release` instead of refusing;
  C8  another campus's freeze, freeze version or snapshot decides this send;
      an absent campus freeze row (version 0, as the epoch pins it) refuses;
  C9  another approval in the same campus (a second card) decides this send;
  C10 a signed snapshot id that is not a uuid raises at the hand-over;
  C11 a refusal that names the wrong cause: the cap's refusal says "freeze",
      or the freeze's mid-loop sentence changes;
  C12 a refusal at the fence leaves the item claimed, or releases it without
      the `attempt_count` bump a freeze refusal makes, or writes rows;
  C13 a stop that has passed still stops: the next beat (or resume) does not
      send each phone once;
  C14 a confession (whose approval carries its own clock) is not held by the
      same cap.
Round two (the attacker's round one, F1 and its family):
  C15 the hand-over's refusal is named by asking a stop AGAIN after the move
      refused: a stop put back in between reads as admitting and the record
      names another (a freeze that was never thrown);
  C16 two stops refuse at once and the wrong one is named: the cap's "resumes
      once the cap admits it" over a notice whose end withdraws its rows, or
      the cap's sentence over a freeze;
  C17 the cap names itself only in some of the notice's states (a release of
      an ACTIVE notice's rows says "freeze");
  C18 a release sweep reuses one notice's answer for the next (a refusal
      sealed on a notice that was sent, or a sent notice's silence on one
      that was refused);
  C19 a pinned version moved DOWN (the cap row re-seated at a lower version)
      passes the fence.

Every send is driven through a public entry: `worker.beat` as the runtime role
`spine_app` (the receiving side), `run_send` and `resume_send` (the doors the
beat calls). The two hand-over witnesses on forged approvals (C8's snapshot
leg, C10) drive the hand-over's own move, `send._move`, as
`test_console_freeze.py` drives it, because no lawful approval names another
campus's snapshot or a non-uuid one. A window is held by wrapping the REAL
function and acting from a second connection before it returns, as
`test_notify_dispatch.py`'s `_race` does; never by a sleep. The send clock is
the database's own instant, read and passed in. Fixtures are fictional: the
dialable `555 0100` to `0199` register under the product's own area codes.
"""
import contextlib
import json
import os
import pathlib
import sys
import unittest
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.notify import dispatch  # noqa: E402
from packages.spine.notify import send as send_mod  # noqa: E402
from packages.spine.notify.compose import record_approval  # noqa: E402
from packages.spine.notify.confession import (  # noqa: E402
    compose_and_approve_confession, mint_correction_audience)
from packages.spine.notify.dispatch import (  # noqa: E402
    EPOCH_COMPONENTS, EpochStale, current_epoch, verify_hold_epoch)
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.lifecycle import (  # noqa: E402
    withdraw_from_approved_notice)
from packages.spine.notify.provider import SendNotAttempted  # noqa: E402
from packages.spine.notify.send import (  # noqa: E402
    resume_send, run_send, signed_words)
from packages.spine.notify.twilio_shape import (  # noqa: E402
    GEOGRAPHIC_AREA_CODES, is_dialable_fictional_number)
from packages.spine.statespec.model import (  # noqa: E402
    NOTICE_TERMINAL, Notice)
from packages.spine.tests import db_util  # noqa: E402

T = db_util.TENANT
T2 = "00000000-0000-4000-8000-00000000c110"   # a second campus, never frozen
T3 = "00000000-0000-4000-8000-00000000c111"   # a third, whose switch moves
NOW = datetime(2026, 8, 6, 14, 0, tzinfo=timezone.utc)
RELEASE = "cap-holds-graph/v1"
RELEASE_B = "cap-holds-graph/v2"
NAMED = "dean-rivera"
OWNER = "ops-lead"
APP_LOGIN = "cap1100_gate_a"
APP_PASSWORD = "cap1100-fictional"
ROUTED = ("active", "owner_assigned", "impact_assessing")

#: The fence's refusal, unchanged by this change (decision 2: no new sentence).
FENCE_REFUSAL = (
    "outbox {o!r} failed the compare-and-proceed INSIDE the claim: the "
    "authorization moved at some point before the wire, and this fails closed "
    "back to re-validation rather than calling a provider on a comparison that "
    "was true a moment ago")
#: The freeze's mid-loop sentence, exactly as main says it
#: (`test_console_freeze.py` reads it).
FREEZE_MID_LOOP = (
    "the send FREEZE engaged mid-loop: this and every remaining recipient "
    "stays honestly queued for `resume_send` after the thaw — or the notice "
    "ended or reached its own expiry (#483), and no wire handoff occurred; its "
    "end withdraws the queued rows")
#: The cap's own machine sentence at the hand-over (decision 5).
CAP_MID_LOOP = (
    "the blast-radius cap no longer admits this send (E9.2): it was lowered "
    "below the signed audience, or its row is missing or malformed. This and "
    "every remaining recipient stays honestly queued, and the send resumes "
    "only once the cap admits it again")

#: An integer the database's `int` cannot hold (C6).
HUGE = 10 ** 40

#: THE CLAIM about the hand-over's stops (C15, C16): the sentence each one's
#: refusal is named by, and the order in which one is named when several
#: refuse at once. The set of stops is the product's (`send.HANDOFF_STOPS`);
#: these are what the change claims of it, so a stop added later fails the
#: coverage line until its sentence and place are decided.
STOP_SAYS = {"notice_open": FREEZE_MID_LOOP, "unfrozen": FREEZE_MID_LOOP,
             "cap_admits": CAP_MID_LOOP}
STOP_ORDER = ("notice_open", "unfrozen", "cap_admits")


def _phones():
    """The dialable fictional register, under the product's own area codes,
    each number checked by the product's own rule."""
    for area in sorted(GEOGRAPHIC_AREA_CODES):
        for line in range(100, 200):
            number = f"+1{area}5550{line}"
            assert is_dialable_fictional_number(number), number
            yield number


class Carrier:
    """The stand-in SMS seam. `during` maps an endpoint to a callable run
    INSIDE its provider call (the bytes handed over, the answer not back)."""
    wire = "fake"

    def __init__(self, during=None):
        self.during = dict(during or {})
        self.sent = []

    def send(self, *, endpoint, body, client_ref):
        self.sent.append((endpoint, body))
        if endpoint in self.during:
            self.during[endpoint]()
        return f"SM-{client_ref[:12]}"

    def lookup(self, *, client_ref):
        return None


class Unreachable:
    """A seam that opens before it writes (`open_send` on its class, as
    `twilio_shape.TwilioShapedSms` declares it) and can never be reached:
    every row it is asked for stays `queued`, owed, and nothing is written."""
    wire = "fake"

    def __init__(self):
        self.contacted = []

    def open_send(self, **kw):
        self.contacted.append(kw["endpoint"])
        raise SendNotAttempted("not attempted: the provider could not be "
                               "reached")

    def send(self, **kw):
        return self.open_send(**kw)

    def lookup(self, *, client_ref):
        return None


class CapHoldsToTheWire(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        env = mock.patch.dict(os.environ)
        env.start()
        cls.addClassCleanup(env.stop)
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = T
        cls.pool = _phones()
        cls.conn = cls._connect(T, "cap1100-owner")
        cls.addClassCleanup(cls.conn.close)
        # The second hand: the operator's (and the other worker's) acts land
        # here, inside a window the first connection is holding.
        cls.other = cls._connect(T, "cap1100-other")
        cls.addClassCleanup(cls.other.close)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT release_id FROM spine.ontology_types "
                        "WHERE kind='edge' LIMIT 1")
            cls.ontology = cur.fetchone()[0]
            for release in (RELEASE, RELEASE_B):
                cur.execute(
                    "INSERT INTO spine.releases (release_id, kind, "
                    "ratified_by, ratified_at, note) VALUES (%s,'graph',"
                    "'founder (fixture)','2026-08-10','the cap campus')",
                    (release,))
            for tenant, slug in ((T2, "cap-second"), (T3, "cap-third")):
                cur.execute(
                    "INSERT INTO spine.tenants (tenant_id, slug, "
                    "display_name, synthetic, timezone) VALUES (%s,%s,%s,"
                    "true,'America/New_York')",
                    (tenant, slug, f"Campus {slug} (synthetic)"))
            for tenant in (T, T2):
                cur.execute(
                    "INSERT INTO spine.graph_releases (tenant_id, release_id,"
                    " ontology_release, compiled_from) VALUES (%s,%s,%s,%s)",
                    (tenant, RELEASE, cls.ontology,
                     '{"source":"synthetic fixture","ingestion_run":"c1100"}'))
            cur.execute(f"DROP ROLE IF EXISTS {APP_LOGIN}")
            cur.execute(f"CREATE ROLE {APP_LOGIN} LOGIN PASSWORD "
                        f"'{APP_PASSWORD}' NOSUPERUSER NOBYPASSRLS")
            cur.execute(f"GRANT spine_app TO {APP_LOGIN}")
            cur.execute("SELECT value::text, version, ratified_by, "
                        "ratified_at FROM spine.send_policy WHERE "
                        "policy_key = 'blast_radius_cap'")
            cls.saved_cap = cur.fetchone()
        cls.addClassCleanup(cls._drop_login)
        cls.conn2 = cls._connect(T2, "cap1100-second")
        cls.addClassCleanup(cls.conn2.close)

    @classmethod
    def _drop_login(cls):
        with psycopg.connect(db_util.DSN, autocommit=True) as c:
            c.execute("SELECT pg_terminate_backend(pid) FROM "
                      "pg_stat_activity WHERE usename = %s", (APP_LOGIN,))
            c.execute(f"DROP ROLE IF EXISTS {APP_LOGIN}")

    @staticmethod
    def _connect(tenant, name):
        conn = psycopg.connect(db_util.DSN, autocommit=True,
                               application_name=name)
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                        (tenant,))
            # 0083: a switch is never flipped anonymously.
            cur.execute("SELECT set_config('app.freeze_actor','c1100-"
                        "fixture',false), set_config('app.freeze_reason',"
                        "'fixture: the cap and freeze windows',false)")
        return conn

    def _app(self, name):
        """A connection as the product's runtime role (0116)."""
        dsn = db_util.DSN.replace("postgres:test@",
                                  f"{APP_LOGIN}:{APP_PASSWORD}@")
        conn = psycopg.connect(dsn, autocommit=True, application_name=name)
        self.addCleanup(conn.close)
        with conn.cursor() as cur:
            cur.execute("SET ROLE spine_app")
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T,))
            cur.execute("SELECT current_user, "
                        "(SELECT rolsuper OR rolbypassrls FROM pg_roles "
                        " WHERE rolname = current_user)")
            who, privileged = cur.fetchone()
        self.assertEqual((who, privileged), ("spine_app", False))
        return conn

    def setUp(self):
        # Every test starts from the ratified cap, whatever the last left.
        self._restore_cap()
        self.addCleanup(self._restore_cap)

    # ── the world ────────────────────────────────────────────────────────
    _n = 0

    def _clock(self):
        """The send clock, passed in: the database's own instant."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT clock_timestamp()")
            return cur.fetchone()[0]

    def _notice(self, people, *, tenant=T, conn=None, shape=None,
                approve=True):
        """A notice over `people` residents of a fresh hall, each with one
        fictional phone, approved by a named human. Returns
        (notice, card, [phones in drive order], [member refs])."""
        conn = conn or self.conn
        type(self)._n += 1
        tag = f"c{self._n:03d}"
        node = f"space-c1100-{tag}"
        refs, phones = [], []
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, epistemic_class,"
                " provenance) VALUES (%s,%s,%s,%s,'space',%s,'asserted_fact',"
                "'{\"source_document\":\"plan.pdf\"}')",
                (tenant, RELEASE, self.ontology, node, f"Cap Hall {tag}"))
            for i in range(people):
                ref, phone = f"{tag}-{i:02d}", next(self.pool)
                refs.append(ref)
                phones.append(phone)
                cur.execute(
                    "INSERT INTO spine.memberships (tenant_id, member_ref, "
                    "entity_ref, relation, valid_from, source, as_of, "
                    "mirrored_at) VALUES (%s,%s,%s,'residence',%s,"
                    "'sis.housing',%s,%s)",
                    (tenant, ref, node, NOW - timedelta(days=30),
                     NOW - timedelta(hours=1), NOW))
                cur.execute(
                    "INSERT INTO spine.member_contacts (tenant_id, "
                    "member_ref, channel, endpoint, source, as_of, "
                    "mirrored_at, opted_out) VALUES (%s,%s,'sms',%s,"
                    "'sis.contacts',%s,%s,false)",
                    (tenant, ref, phone, NOW - timedelta(hours=1), NOW))
            cur.execute("INSERT INTO spine.cards (tenant_id, base, resolve, "
                        "protect) VALUES (%s,%s,%s,%s) RETURNING "
                        "card_id::text",
                        (tenant, *(shape or ("triaged", "none", "none"))))
            card = cur.fetchone()[0]
        drafted = assess_and_draft(conn, tenant_id=tenant, card_id=card,
                                   entities=[node], owner_ref=OWNER, now=NOW,
                                   urgency="urgent")
        self.assertEqual(drafted["recipient_count"], people)
        notice = str(drafted["notice_id"])
        if approve:
            record_approval(conn, tenant_id=tenant, notice_id=notice,
                            approver_ref=NAMED,
                            reason=f"the outage affects Cap Hall {tag}")
        return notice, card, phones, refs

    def _outbox(self, notice, *, tenant=T, conn=None):
        with (conn or self.conn).cursor() as cur:
            cur.execute(
                "INSERT INTO spine.outbox (tenant_id, side_effect_type, "
                "payload_ref) VALUES (%s,'notice.dispatch',%s) "
                "RETURNING outbox_id::text",
                (tenant, json.dumps({"notice_id": notice})))
            return cur.fetchone()[0]

    def _send(self, outbox, carrier, *, tenant=T, conn=None):
        return run_send(conn or self.conn, tenant_id=tenant, outbox_id=outbox,
                        claimant="c1100-worker", adapter=carrier,
                        send_clock=self._clock())

    # ── the policy, moved by the second hand ─────────────────────────────
    def _cap_now(self):
        with self.other.cursor() as cur:
            cur.execute("SELECT value::text, version FROM spine.send_policy "
                        "WHERE policy_key = 'blast_radius_cap'")
            return cur.fetchone()

    def _set_cap(self, value_text):
        """An ordinary write: 0068's trigger bumps the version."""
        with self.other.cursor() as cur:
            cur.execute("UPDATE spine.send_policy SET value = %s::jsonb "
                        "WHERE policy_key = 'blast_radius_cap'",
                        (value_text,))
            self.assertEqual(cur.rowcount, 1)

    def _cap(self, n):
        self._set_cap(json.dumps({"cap": n}))

    def _replace_cap(self, value_text):
        """The row replaced AT THE SAME VERSION (deleted and re-seated): the
        one change of the cap the version leg cannot see, so the fence's
        cap rule is the only leg that reads it. `None` leaves it missing."""
        with self.other.cursor() as cur:
            cur.execute("SELECT version FROM spine.send_policy WHERE "
                        "policy_key = 'blast_radius_cap'")
            (version,) = cur.fetchone()
            cur.execute("DELETE FROM spine.send_policy WHERE "
                        "policy_key = 'blast_radius_cap'")
            if value_text is not None:
                cur.execute(
                    "INSERT INTO spine.send_policy (policy_key, value, "
                    "version, ratified_by, ratified_at) VALUES "
                    "('blast_radius_cap', %s::jsonb, %s, %s, %s)",
                    (value_text, version, self.saved_cap[2],
                     self.saved_cap[3]))

    @classmethod
    def _restore_cap(cls):
        """SAVE-AND-RESTORE, never a number written by hand
        (`test_epoch_hold.py`): the ratified value comes back as it was read."""
        value, version, ratified_by, ratified_at = cls.saved_cap
        with cls.other.cursor() as cur:
            cur.execute("SELECT value::text FROM spine.send_policy WHERE "
                        "policy_key = 'blast_radius_cap'")
            row = cur.fetchone()
            if row is None:
                cur.execute(
                    "INSERT INTO spine.send_policy (policy_key, value, "
                    "version, ratified_by, ratified_at) VALUES "
                    "('blast_radius_cap', %s::jsonb, %s, %s, %s)",
                    (value, version, ratified_by, ratified_at))
            elif row[0] != value:
                cur.execute("UPDATE spine.send_policy SET value = %s::jsonb "
                            "WHERE policy_key = 'blast_radius_cap'", (value,))

    def _global_flip(self):
        """The platform switch thrown and lifted: its value is back where it
        was, its version two further on."""
        with self.other.cursor() as cur:
            for frozen in ("true", "false"):
                cur.execute("UPDATE spine.send_policy SET value = "
                            "jsonb_set(value,'{frozen}',%s::jsonb) WHERE "
                            "policy_key = 'global_send_freeze'", (frozen,))

    def _campus_flip(self, tenant=T):
        with self.other.cursor() as cur:
            for frozen in (True, False):
                cur.execute(
                    "INSERT INTO spine.tenant_send_freeze (tenant_id, frozen,"
                    " reason) VALUES (%s,%s,'c1100 witness') ON CONFLICT "
                    "(tenant_id) DO UPDATE SET frozen = %s",
                    (tenant, frozen, frozen))

    def _campus_freeze(self, frozen, tenant=T):
        """Put the campus switch at `frozen`, writing only when that moves
        it (0083 refuses a write that moves nothing)."""
        with self.other.cursor() as cur:
            cur.execute("SELECT frozen FROM spine.tenant_send_freeze WHERE "
                        "tenant_id = %s", (tenant,))
            row = cur.fetchone()
            if (row[0] if row else False) == frozen:
                return
            cur.execute(
                "INSERT INTO spine.tenant_send_freeze (tenant_id, frozen, "
                "reason) VALUES (%s,%s,'c1100 witness') ON CONFLICT "
                "(tenant_id) DO UPDATE SET frozen = %s",
                (tenant, frozen, frozen))

    # ── holding a window ─────────────────────────────────────────────────
    @contextlib.contextmanager
    def _at_the_recompute(self, notice, mutate):
        """Act inside the fence window: after `proceed_to_wire`'s recompute
        returns and before its UPDATE runs. The real `current_epoch` runs
        twice for one send (the claim, then the recompute); acting at the
        claim would let main's own Python leg refuse, so only the second
        call of THIS notice acts."""
        real = dispatch.current_epoch
        seen = {"calls": 0, "acted": 0}

        def wrapped(conn, **kw):
            epoch = real(conn, **kw)
            if str(kw.get("notice_id")) == str(notice):
                seen["calls"] += 1
                if seen["calls"] == 2:
                    mutate()
                    seen["acted"] += 1
            return epoch

        with mock.patch.object(dispatch, "current_epoch", wrapped):
            yield seen
        self.assertEqual(seen["acted"], 1, "the fence window was never held")

    @contextlib.contextmanager
    def _after_the_fence(self, mutate):
        """Act between the fence and the CAS: `proceed_to_wire` wrapped under
        the name `send.py` calls it by."""
        real = send_mod.proceed_to_wire
        seen = {"acted": 0}

        def wrapped(conn, **kw):
            out = real(conn, **kw)
            mutate()
            seen["acted"] += 1
            return out

        with mock.patch.object(send_mod, "proceed_to_wire", wrapped):
            yield
        self.assertEqual(seen["acted"], 1, "the window was never held")

    @contextlib.contextmanager
    def _a_stop_for_one_read(self, conn, plan):
        """THE HAND-OVER'S WINDOW (C15). `plan` maps a notice to `(put,
        lift)`. Inside that notice's first move into `sending` on `conn`,
        once the notice's parent lock is taken, the stop is PUT before the
        next statement and LIFTED before the one after it: it stands for
        exactly one statement of the hand-over and is gone before anything
        later reads the world. However the hand-over is built, a refusal must
        then be named by the stop that refused, never by a second look.
        `_move` and `lock_notice_parent` are wrapped under the names
        `send.py` calls them by, and the cursor's real `execute` is wrapped
        to act from the second connection; never a sleep."""
        real_move, real_lock = send_mod._move, send_mod.lock_notice_parent
        real_execute = psycopg.Cursor.execute
        phase, moving = {}, []

        def move(*args, **kw):
            notice = str(kw.get("notice_id"))
            if (kw.get("to") != "sending" or notice not in plan
                    or notice in phase):
                return real_move(*args, **kw)
            phase[notice] = "waiting for the lock"
            moving.append(notice)
            try:
                return real_move(*args, **kw)
            finally:
                moving.remove(notice)

        def lock(*args, **kw):
            out = real_lock(*args, **kw)
            if moving and phase[moving[-1]] == "waiting for the lock":
                phase[moving[-1]] = "put"
            return out

        def execute(cur, *args, **kw):
            if cur.connection is conn:
                for notice, at in phase.items():
                    if at == "put":
                        plan[notice][0]()
                        phase[notice] = "lift"
                        break
                    if at == "lift":
                        plan[notice][1]()
                        phase[notice] = "held"
                        break
            return real_execute(cur, *args, **kw)

        with mock.patch.object(send_mod, "_move", move), \
                mock.patch.object(send_mod, "lock_notice_parent", lock), \
                mock.patch.object(psycopg.Cursor, "execute", execute):
            try:
                yield phase
            finally:
                for notice, at in phase.items():
                    if at == "lift":   # no statement followed: lift it now
                        plan[notice][1]()
                        phase[notice] = "held"
        self.assertEqual(phase, dict.fromkeys(plan, "held"),
                         "the hand-over's window was never held")

    def _global_freeze(self, frozen):
        """Put the platform switch at `frozen`, writing only when that moves
        it."""
        with self.other.cursor() as cur:
            cur.execute("SELECT (value->>'frozen')::boolean FROM "
                        "spine.send_policy WHERE policy_key = "
                        "'global_send_freeze'")
            if cur.fetchone()[0] == frozen:
                return
            cur.execute("UPDATE spine.send_policy SET value = "
                        "jsonb_set(value,'{frozen}',%s::jsonb) WHERE "
                        "policy_key = 'global_send_freeze'",
                        ("true" if frozen else "false",))

    # ── what can be read afterwards ──────────────────────────────────────
    def _outbox_of(self, notice):
        with self.conn.cursor() as cur:
            cur.execute("SELECT outbox_id::text FROM spine.outbox WHERE "
                        "tenant_id = %s AND payload_ref->>'notice_id' = %s",
                        (T, notice))
            (outbox,) = cur.fetchall()
            return outbox[0]

    def _outbox_row(self, outbox):
        with self.conn.cursor() as cur:
            cur.execute("SELECT state, attempt_count, claimant, "
                        "lease_expires_at, claimed_epoch FROM spine.outbox "
                        "WHERE outbox_id = %s", (outbox,))
            return cur.fetchone()

    def _rows(self, notice, tenant=T, conn=None):
        with (conn or self.conn).cursor() as cur:
            cur.execute("SELECT endpoint, state FROM "
                        "spine.delivery_projections WHERE tenant_id = %s AND "
                        "notice_id = %s", (tenant, notice))
            return dict(cur.fetchall())

    def _notice_state(self, notice, tenant=T, conn=None):
        with (conn or self.conn).cursor() as cur:
            cur.execute("SELECT state FROM spine.notices WHERE tenant_id = %s "
                        "AND notice_id = %s", (tenant, notice))
            return cur.fetchone()[0]

    def _dispatched_seals(self, notice, tenant=T, conn=None):
        with (conn or self.conn).cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.event_staging WHERE "
                        "tenant_id = %s AND literal = 'notice.dispatched' "
                        "AND payload->>'notice_id' = %s", (tenant, notice))
            return cur.fetchone()[0]

    def _received(self, carrier, phones):
        """{phone: [bodies]} for these phones only."""
        got = {p: [] for p in phones}
        for endpoint, body in carrier.sent:
            if endpoint in got:
                got[endpoint].append(body)
        return got

    def _assert_signed_words_once(self, carrier, notice, phones, tenant=T,
                                  conn=None):
        """Each phone received exactly one message: the words the named human
        signed, then that person's own page link, and nothing else."""
        conn = conn or self.conn
        with conn.cursor() as cur:
            cur.execute("SELECT a.artifact FROM spine.notices n JOIN "
                        "spine.approvals a ON a.tenant_id = n.tenant_id AND "
                        "a.approval_id = n.approval_id WHERE n.tenant_id = %s "
                        "AND n.notice_id = %s", (tenant, notice))
            signed = signed_words(cur.fetchone()[0])
            cur.execute("SELECT endpoint, page_token FROM "
                        "spine.delivery_projections WHERE tenant_id = %s AND "
                        "notice_id = %s", (tenant, notice))
            tokens = dict(cur.fetchall())
        self.assertTrue(signed)
        got = self._received(carrier, phones)
        for phone in phones:
            self.assertEqual(len(got[phone]), 1,
                             f"{phone} received {len(got[phone])} messages")
            body = got[phone][0]
            self.assertTrue(body.startswith(signed + "\n"), body)
            link = body[len(signed) + 1:]
            self.assertNotIn("\n", link)
            self.assertTrue(link.endswith(f"/n/{tokens[phone]}"), link)

    def _assert_released(self, outbox, attempts=1):
        """The fence's fail-closed release (`_release`): back on `pending`,
        the claim cleared, the attempt counted as a freeze refusal counts it."""
        state, attempt_count, claimant, lease, epoch = self._outbox_row(outbox)
        self.assertEqual((state, attempt_count, claimant, lease, epoch),
                         ("pending", attempts, None, None, None))

    def _assert_refused_at_the_fence(self, outbox, notice, phones, carrier,
                                     caught, attempts=1):
        self.assertEqual(str(caught.exception),
                         FENCE_REFUSAL.format(o=outbox))
        self._assert_released(outbox, attempts)
        self.assertEqual(self._rows(notice), {}, "a refused fence minted rows")
        self.assertEqual(self._dispatched_seals(notice), 0)
        self.assertEqual(self._received(carrier, phones),
                         {p: [] for p in phones})

    # ═════════════════════════════════════════════════════════════════════
    # THE RECEIVING SIDE: worker.beat, the fake SMS seam, the runtime role
    # ═════════════════════════════════════════════════════════════════════
    def _beat(self, app, carrier):
        return worker.beat(app, tenant_id=T, adapter=carrier, now=NOW,
                           send_clock=self._clock())

    def test_r1_a_cap_lowered_in_the_fence_window_reaches_no_phone(self):
        """C1, C12, C13 through the beat: a five-person notice whose cap is
        lowered to 1 after the recompute and before the fence's UPDATE. No
        phone receives anything and the item is back on `pending`; the cap
        restored (the saved value), the next beat delivers the signed words
        to each phone once."""
        app = self._app("c1100-r1")
        notice, _, phones, _ = self._notice(5)
        carrier = Carrier()
        with self._at_the_recompute(notice, lambda: self._cap(1)):
            out = self._beat(app, carrier)
        outbox = [self._outbox_of(notice)]
        refused = {r["outbox_id"]: r.get("refused")
                   for r in out["dispatch"]["refused"]}
        self.assertEqual(refused.get(outbox[0]),
                         FENCE_REFUSAL.format(o=outbox[0]), out["dispatch"])
        self.assertEqual(self._received(carrier, phones),
                         {p: [] for p in phones},
                         "a cap lowered in the fence window still sent")
        self._assert_released(outbox[0])
        self.assertEqual(self._notice_state(notice), "approved")
        self.assertEqual(self._rows(notice), {})
        self.assertEqual(self._dispatched_seals(notice), 0)

        self._restore_cap()
        later = Carrier()
        out = self._beat(app, later)
        self.assertIn(notice, [d["notice_id"]
                               for d in out["dispatch"]["dispatched"]])
        self._assert_signed_words_once(later, notice, phones)
        self.assertEqual(self._outbox_row(outbox[0])[0], "executed")

    def test_r2_a_cap_lowered_after_the_first_phone_stops_the_rest(self):
        """C3, C4, C11, C13 through the beat: notice A (five people) and
        notice B (two) in ONE pass, A first. The cap is lowered to 3 while
        A's first phone is being handed its message. A's other four rows are
        never handed over and stay `queued`, under the cap's own sentence; B,
        whose two people are within 3, is sent whole. A beat with the cap
        still lowered sends nothing more (the resume is refused); the cap
        restored, the next beat delivers A's four, each once."""
        app = self._app("c1100-r2")
        a, _, a_phones, _ = self._notice(5)
        b, _, b_phones, _ = self._notice(2)
        a_box = self._outbox(a)
        b_box = self._outbox(b)   # armed after A: A is first in the pass
        carrier = Carrier({a_phones[0]: lambda: self._cap(3)})
        out = self._beat(app, carrier)
        refused = {r["outbox_id"]: r.get("refused")
                   for r in out["dispatch"]["refused"]}
        self.assertEqual(refused.get(a_box), CAP_MID_LOOP, out["dispatch"])
        self.assertNotIn(b_box, refused)
        got = self._received(carrier, a_phones)
        self.assertEqual([len(got[p]) for p in a_phones], [1, 0, 0, 0, 0],
                         "a cap lowered mid-loop did not stop the next phone")
        self.assertEqual(self._rows(a),
                         {a_phones[0]: "dispatched",
                          **{p: "queued" for p in a_phones[1:]}})
        self.assertEqual(self._notice_state(a), "dispatching")
        self._assert_signed_words_once(carrier, b, b_phones)

        still = Carrier()
        self._beat(app, still)
        self.assertEqual(still.sent, [], "a resume ran under the lowered cap")
        self.assertEqual(self._rows(a),
                         {a_phones[0]: "dispatched",
                          **{p: "queued" for p in a_phones[1:]}})

        self._restore_cap()
        later = Carrier()
        self._beat(app, later)
        self.assertEqual(self._received(later, a_phones[:1]),
                         {a_phones[0]: []}, "the first phone was sent twice")
        self._assert_signed_words_once(later, a, a_phones[1:])

    def test_r3_the_untouched_control_sends_every_phone_once(self):
        """The control: nothing moves, every phone receives the signed words
        once, nothing is refused."""
        app = self._app("c1100-r3")
        notice, _, phones, _ = self._notice(3)
        carrier = Carrier()
        out = self._beat(app, carrier)
        self.assertNotIn(self._outbox_of(notice),
                         [r["outbox_id"] for r in out["dispatch"]["refused"]],
                         out["dispatch"])
        self._assert_signed_words_once(carrier, notice, phones)
        self.assertEqual(set(self._rows(notice).values()), {"dispatched"})

    def _sealed_refusals(self, notice):
        """The reasons sealed on the chain for this notice's refused releases
        (`delivery.release_refused`)."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT payload->>'reason' FROM spine.event_staging "
                        "WHERE tenant_id = %s AND literal = "
                        "'delivery.release_refused' AND payload->>'notice_id'"
                        " = %s ORDER BY staging_seq", (T, notice))
            return [r for (r,) in cur.fetchall()]

    def _details(self, notice):
        with self.conn.cursor() as cur:
            cur.execute("SELECT endpoint, detail FROM "
                        "spine.delivery_projections WHERE tenant_id = %s AND "
                        "notice_id = %s", (T, notice))
            return dict(cur.fetchall())

    def test_r4_the_release_seals_the_stop_that_refused_each_notice(self):
        """C15, C17, C18 through the beat, read where the human who must act
        reads it. Seven ACTIVE notices (a first pass on a wire that could not
        be reached activated each with its rows `queued`), released in ONE
        pass of the next beat. For each but one, a stop stands for exactly
        the one read of its first hand-over and is lifted before anything
        later (the cap lowered below its audience, the platform switch, the
        campus switch); the one in the middle is sent whole. The outcomes run
        cap, platform, campus, sent, campus, platform, cap in the release's
        own order, so every ordered pair of different outcomes meets in the
        pass. Each refused notice's sealed refusal, its rows' detail and the
        beat's entry name ITS stop and nothing else; nothing reaches its
        phones; the sent notice's phones each receive the signed words once
        and nothing is sealed against it."""
        app = self._app("c1100-r4")
        self.addCleanup(self._global_freeze, False)
        self.addCleanup(self._campus_freeze, False)
        made = [self._notice(2) for _ in range(7)]
        dark = Unreachable()
        s1 = self._clock()
        worker.beat(app, tenant_id=T, adapter=dark, now=NOW, send_clock=s1)
        ids = [m[0] for m in made]
        for notice, _, phones, _ in made:
            self.assertEqual(self._notice_state(notice), "notice_active")
            self.assertEqual(self._rows(notice), dict.fromkeys(phones,
                                                               "queued"))
        # The release's own order (oldest due first, then the notice): the
        # outcomes are dealt in it, and the order seen is asserted below.
        with self.conn.cursor() as cur:
            cur.execute("SELECT d.notice_id::text FROM "
                        "spine.delivery_projections d WHERE d.tenant_id = %s "
                        "AND d.notice_id::text = ANY(%s) GROUP BY d.notice_id "
                        "ORDER BY min(d.deferred_until) ASC NULLS FIRST, "
                        "d.notice_id", (T, ids))
            order = [n for (n,) in cur.fetchall()]
        stops = {
            "cap": (lambda: self._cap(1), self._restore_cap),
            "platform": (lambda: self._global_freeze(True),
                         lambda: self._global_freeze(False)),
            "campus": (lambda: self._campus_freeze(True),
                       lambda: self._campus_freeze(False)),
        }
        says = {"cap": CAP_MID_LOOP, "platform": FREEZE_MID_LOOP,
                "campus": FREEZE_MID_LOOP, "sent": None}
        dealt = dict(zip(order, ("cap", "platform", "campus", "sent",
                                 "campus", "platform", "cap")))
        plan = {n: stops[o] for n, o in dealt.items() if o != "sent"}
        carrier = Carrier()
        with self._a_stop_for_one_read(app, plan):
            out = worker.beat(app, tenant_id=T, adapter=carrier, now=NOW,
                              send_clock=s1)
        released = [r for r in out["dispatch"]["released"]
                    if r["notice_id"] in dealt]
        seen = [dealt[r["notice_id"]] for r in released]
        self.assertEqual(len(seen), 7, out["dispatch"])
        self.assertEqual(
            {(a, b) for i, a in enumerate(seen) for b in seen[i + 1:]
             if a != b},
            {(a, b) for a in says for b in says if a != b},
            f"the pass did not meet every ordered pair: {seen}")
        by_notice = {r["notice_id"]: r for r in released}
        for notice, _, phones, _ in made:
            outcome = dealt[notice]
            with self.subTest(notice=order.index(notice), outcome=outcome):
                said = says[outcome]
                if said is None:
                    self.assertNotIn("epoch_refused", by_notice[notice])
                    self.assertEqual(self._sealed_refusals(notice), [])
                    self._assert_signed_words_once(carrier, notice, phones)
                    self.assertEqual(set(self._rows(notice).values()),
                                     {"dispatched"})
                    continue
                self.assertEqual(by_notice[notice].get("epoch_refused"),
                                 said)
                self.assertEqual(self._sealed_refusals(notice), [said])
                self.assertEqual(self._details(notice),
                                 dict.fromkeys(phones,
                                               f"release refused: {said}"))
                self.assertEqual(self._received(carrier, phones),
                                 {p: [] for p in phones})
                self.assertEqual(self._rows(notice),
                                 dict.fromkeys(phones, "queued"))

    # ═════════════════════════════════════════════════════════════════════
    # THE FENCE: one table over the epoch's own components
    # ═════════════════════════════════════════════════════════════════════
    def _withdraw(self, notice):
        withdraw_from_approved_notice(
            self.other, tenant_id=T, notice_id=notice, actor_ref=NAMED,
            reason="the hall reopened before the notice went out")

    def _new_assessment_under_another_release(self, notice):
        """The release is a column of the snapshot (dispatch.py's own note),
        so it cannot move alone: the only way the product moves it is a new
        assessment of the card, sealed under the other release. This seats
        that snapshot (a copy of the signed one, under RELEASE_B)."""
        with self.other.cursor() as cur:
            cur.execute(
                "SELECT column_name FROM information_schema.columns WHERE "
                "table_schema = 'spine' AND table_name = 'impact_snapshots' "
                "AND column_name NOT IN ('snapshot_id','created_at',"
                "'graph_release_ref') ORDER BY ordinal_position")
            cols = ", ".join(c for (c,) in cur.fetchall())
            cur.execute(
                f"INSERT INTO spine.impact_snapshots ({cols}, "
                f"graph_release_ref) SELECT {cols}, %s FROM "
                "spine.impact_snapshots s WHERE s.tenant_id = %s AND "
                "s.snapshot_id::text = (SELECT a.artifact->>'snapshot_id' "
                "FROM spine.notices n JOIN spine.approvals a ON "
                "a.tenant_id = n.tenant_id AND a.approval_id = n.approval_id "
                "WHERE n.tenant_id = %s AND n.notice_id = %s)",
                (RELEASE_B, T, T, notice))
            self.assertEqual(cur.rowcount, 1)

    def test_t1_each_epoch_component_moved_in_the_fence_window_refuses(self):
        """C1, C2, C12, C13: ONE ROW PER COMPONENT the claim pins
        (`dispatch.EPOCH_COMPONENTS`, imported), the freeze split into its
        global and campus versions as the pinned epoch carries them, the cap
        given its value and a version-only change (and a raise). Each row
        moves its component inside the fence window: the fence refuses, the
        claim is back on `pending`, nothing is minted or sent. Where the stop
        is gone the next send re-validates and sends each phone once. A
        component added later fails the coverage line until its row is
        decided."""
        rows = [
            # (component, how it moves, then: None = the stop stands)
            ("approval", "withdrawn by a named human",
             self._withdraw, None),
            ("freeze_state", "global thrown and lifted",
             lambda n: self._global_flip(), "send"),
            ("freeze_state", "campus thrown and lifted",
             lambda n: self._campus_flip(), "send"),
            ("policy_cap", "value lowered below the audience",
             lambda n: self._cap(1), "restore"),
            ("policy_cap", "raised",
             lambda n: self._set_cap(json.dumps(
                 {"cap": json.loads(self.saved_cap[0])["cap"] + 1})),
             "restore"),
            ("policy_cap", "version only (the same value written again)",
             lambda n: self._set_cap(self._cap_now()[0]), "send"),
            ("graph_release", "a new assessment under another release",
             self._new_assessment_under_another_release, None),
        ]
        self.assertEqual({r[0] for r in rows}, set(EPOCH_COMPONENTS),
                         "a component of the epoch has no row: decide it")
        for component, how, move, then in rows:
            with self.subTest(component=component, how=how):
                self._restore_cap()   # each row from the ratified cap
                notice, _, phones, _ = self._notice(3)
                outbox = self._outbox(notice)
                carrier = Carrier()
                with self._at_the_recompute(notice, lambda: move(notice)):
                    with self.assertRaises(EpochStale) as caught:
                        self._send(outbox, carrier)
                self._assert_refused_at_the_fence(outbox, notice, phones,
                                                  carrier, caught)
                if then is None:
                    continue
                if then == "restore":
                    self._restore_cap()
                later = Carrier()
                self._send(outbox, later)
                self._assert_signed_words_once(later, notice, phones)
                self.assertEqual(self._outbox_row(outbox)[0], "executed")

    def test_t2_the_fence_reads_the_cap_itself_and_agrees_with_every_reader(
            self):
        """C1, C5, C6, C9, C12, C13: the cap row REPLACED at the same version
        inside the fence window, so the version leg cannot see it and the
        fence's cap rule is the only leg that reads the value. Each value is
        one row: what the fence does with it, what the hand-over does with it
        (set after the first phone), and what `current_epoch` and
        `verify_hold_epoch` say of it, all four the same. A notice on a
        SECOND card, approved for four people, stands in the campus the whole
        time: its approval never decides this send."""
        bystander, _, _, _ = self._notice(4)
        self.addCleanup(self._withdraw, bystander)
        rows = [
            ("missing", None, "refuse"),
            ("one and a half", json.dumps({"cap": 1.5}), "refuse"),
            ("one hundred fifty point zero", '{"cap": 150.0}', "refuse"),
            ("too large for int", json.dumps({"cap": HUGE}), "send"),
            ("equal to the audience (3)", json.dumps({"cap": 3}), "send"),
            ("one below the audience", json.dumps({"cap": 2}), "refuse"),
        ]
        for label, value, verdict in rows:
            with self.subTest(value=label):
                self._restore_cap()   # each row from the ratified cap
                # THE FENCE
                notice, _, phones, _ = self._notice(3)
                outbox = self._outbox(notice)
                carrier = Carrier()
                with self._at_the_recompute(
                        notice, lambda: self._replace_cap(value)):
                    if verdict == "refuse":
                        with self.assertRaises(EpochStale) as caught:
                            self._send(outbox, carrier)
                        self._assert_refused_at_the_fence(
                            outbox, notice, phones, carrier, caught)
                    else:
                        self._send(outbox, carrier)
                        self._assert_signed_words_once(carrier, notice,
                                                       phones)
                # THE READERS, under the same value
                probe, _, _, _ = self._notice(3)
                self.addCleanup(self._withdraw, probe)
                if verdict == "refuse":
                    with self.assertRaises(EpochStale):
                        current_epoch(self.conn, tenant_id=T, notice_id=probe)
                else:
                    current_epoch(self.conn, tenant_id=T, notice_id=probe)
                self._restore_cap()
                if verdict == "refuse":
                    later = Carrier()
                    self._send(outbox, later)
                    self._assert_signed_words_once(later, notice, phones)
                # THE HAND-OVER
                handed, _, h_phones, _ = self._notice(3)
                h_box = self._outbox(handed)
                carrier = Carrier(
                    {h_phones[0]: lambda: self._replace_cap(value)})
                if verdict == "refuse":
                    with self.assertRaises(EpochStale) as caught:
                        self._send(h_box, carrier)
                    self.assertEqual(str(caught.exception), CAP_MID_LOOP)
                    self.assertEqual(
                        [len(v) for v in
                         self._received(carrier, h_phones).values()],
                        [1, 0, 0])
                    self.assertEqual(self._rows(handed),
                                     {h_phones[0]: "dispatched",
                                      h_phones[1]: "queued",
                                      h_phones[2]: "queued"})
                    with self.assertRaises(EpochStale):
                        verify_hold_epoch(self.conn, tenant_id=T,
                                          notice_id=handed)
                else:
                    self._send(h_box, carrier)
                    self._assert_signed_words_once(carrier, handed, h_phones)
                    verify_hold_epoch(self.conn, tenant_id=T,
                                      notice_id=handed)
                self._restore_cap()
                if verdict == "refuse":
                    later = Carrier()
                    resume_send(self.conn, tenant_id=T, notice_id=handed,
                                adapter=later, send_clock=self._clock())
                    self._assert_signed_words_once(later, handed,
                                                   h_phones[1:])

    def test_t3_a_malformed_pinned_version_refuses_typed(self):
        """C7, C12: the pinned versions are compared as JSON, never cast, so a
        pin that is not a number refuses at the fence with its own sentence
        and the claim is released; no database error escapes `_release`."""
        for path in (("policy_cap", "version"),
                     ("freeze_state", "global", "version"),
                     ("freeze_state", "tenant", "version")):
            with self.subTest(pin="/".join(path)):
                self._restore_cap()   # each row from the ratified cap
                notice, _, phones, _ = self._notice(3)
                outbox = self._outbox(notice)
                carrier = Carrier()

                def spoil():
                    with self.other.cursor() as cur:
                        cur.execute(
                            "UPDATE spine.outbox SET claimed_epoch = "
                            "jsonb_set(claimed_epoch, %s, '\"x\"') WHERE "
                            "tenant_id = %s AND outbox_id = %s",
                            (list(path), T, outbox))
                        self.assertEqual(cur.rowcount, 1)

                with self._at_the_recompute(notice, spoil):
                    with self.assertRaises(EpochStale) as caught:
                        self._send(outbox, carrier)
                self._assert_refused_at_the_fence(outbox, notice, phones,
                                                  carrier, caught)
                later = Carrier()
                self._send(outbox, later)
                self._assert_signed_words_once(later, notice, phones)

    def test_t4_another_campus_switch_never_decides_this_send(self):
        """C8: a third campus's switch thrown and lifted inside the fence
        window (its version moves) does not stop this campus's send, on the
        owner's connection that reads every campus."""
        notice, _, phones, _ = self._notice(3)
        outbox = self._outbox(notice)
        carrier = Carrier()
        with self._at_the_recompute(notice, lambda: self._campus_flip(T3)):
            self._send(outbox, carrier)
        self._assert_signed_words_once(carrier, notice, phones)
        self.assertEqual(self._outbox_row(outbox)[0], "executed")

    def test_t5_an_absent_campus_switch_row_is_version_zero(self):
        """C8: a campus that never had a switch row pins version 0, and the
        fence reads the absent row as 0, so its send goes out."""
        with self.conn2.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.tenant_send_freeze "
                        "WHERE tenant_id = %s", (T2,))
            self.assertEqual(cur.fetchone()[0], 0)
        notice, _, phones, _ = self._notice(3, tenant=T2, conn=self.conn2)
        outbox = self._outbox(notice, tenant=T2, conn=self.conn2)
        carrier = Carrier()
        run_send(self.conn2, tenant_id=T2, outbox_id=outbox,
                 claimant="c1100-worker", adapter=carrier,
                 send_clock=self._clock())
        self._assert_signed_words_once(carrier, notice, phones, tenant=T2,
                                       conn=self.conn2)

    def _cap_version_down(self):
        """The cap row deleted and re-seated ONE VERSION LOWER at the same
        value (a re-insert sets the version; nothing bumps it)."""
        value, version = self._cap_now()
        with self.other.cursor() as cur:
            cur.execute("DELETE FROM spine.send_policy WHERE "
                        "policy_key = 'blast_radius_cap'")
            cur.execute(
                "INSERT INTO spine.send_policy (policy_key, value, version, "
                "ratified_by, ratified_at) VALUES ('blast_radius_cap', "
                "%s::jsonb, %s, %s, %s)",
                (value, version - 1, self.saved_cap[2], self.saved_cap[3]))
        self.assertEqual(self._cap_now(), (value, version - 1))

    def _assert_cannot_go_down(self, table, where, args):
        """A switch's version can never move down: its row cannot be
        deleted (0083) and every write bumps it (0068), even one that names
        a lower version."""
        with self.other.cursor() as cur:
            cur.execute(f"SELECT version FROM spine.{table} WHERE {where}",
                        args)
            (before,) = cur.fetchone()
        with self.assertRaises(psycopg.Error):
            with self.other.cursor() as cur:
                cur.execute(f"DELETE FROM spine.{table} WHERE {where}", args)
        try:
            with self.other.cursor() as cur:
                cur.execute(f"UPDATE spine.{table} SET version = 0 "
                            f"WHERE {where}", args)
        except psycopg.Error:
            pass
        with self.other.cursor() as cur:
            cur.execute(f"SELECT version FROM spine.{table} WHERE {where}",
                        args)
            self.assertGreaterEqual(cur.fetchone()[0], before)

    def test_t6_each_pinned_version_moved_either_way(self):
        """C19 with C2: ONE ROW PER VERSION the claim pins (every `version`
        in `current_epoch`'s answer, read from it, never retyped) and per
        direction. Moved UP inside the fence window, each refuses. Moved
        DOWN: the cap row re-seated one version lower at the same value
        refuses (the fence compares the version for equality, so no order
        can let a lower one through); a switch's version cannot move down at
        all (its row is never deleted and every write bumps it), which the
        row witnesses instead."""
        self.addCleanup(self._campus_freeze, False)
        probe, _, _, _ = self._notice(3)
        self.addCleanup(self._withdraw, probe)
        epoch = current_epoch(self.conn, tenant_id=T, notice_id=probe)

        def versions(node, path=()):
            for key, value in node.items():
                if isinstance(value, dict):
                    yield from versions(value, path + (key,))
                elif key == "version":
                    yield path + (key,)
        self._campus_flip()   # the campus switch has a row to move
        rows = {
            ("policy_cap", "version"): {
                "up": lambda: self._set_cap(self._cap_now()[0]),
                "down": self._cap_version_down},
            ("freeze_state", "global", "version"): {
                "up": self._global_flip,
                "down": ("send_policy", "policy_key = %s",
                         ("global_send_freeze",))},
            ("freeze_state", "tenant", "version"): {
                "up": self._campus_flip,
                "down": ("tenant_send_freeze", "tenant_id = %s", (T,))},
        }
        self.assertEqual(set(rows), set(versions(epoch)),
                         "a pinned version has no row: decide it")
        for path, moves in rows.items():
            for direction, move in moves.items():
                with self.subTest(pin="/".join(path), direction=direction):
                    self._restore_cap()   # each row from the ratified cap
                    if isinstance(move, tuple):
                        self._assert_cannot_go_down(*move)
                        continue
                    # one version up first, so a lower one exists to seat
                    self._set_cap(self._cap_now()[0])
                    notice, _, phones, _ = self._notice(3)
                    outbox = self._outbox(notice)
                    carrier = Carrier()
                    with self._at_the_recompute(notice, move):
                        with self.assertRaises(EpochStale) as caught:
                            self._send(outbox, carrier)
                    self._assert_refused_at_the_fence(outbox, notice, phones,
                                                      carrier, caught)

    # ═════════════════════════════════════════════════════════════════════
    # THE HAND-OVER: after the fence, row by row
    # ═════════════════════════════════════════════════════════════════════
    def test_h1_a_cap_lowered_between_the_fence_and_the_cas(self):
        """C3, C11, C13: the cap lowered after the fence and before the
        notice moves. The CAS does not read it (decision 4): the notice is
        `dispatching`, its rows minted `queued`, and the first hand-over
        refuses under the cap's sentence, so no phone receives anything and
        every row stays `queued`. The cap restored, the resume sends each
        once."""
        notice, _, phones, _ = self._notice(5)
        outbox = self._outbox(notice)
        carrier = Carrier()
        with self._after_the_fence(lambda: self._cap(1)):
            with self.assertRaises(EpochStale) as caught:
                self._send(outbox, carrier)
        self.assertEqual(str(caught.exception), CAP_MID_LOOP)
        self.assertEqual(self._received(carrier, phones),
                         {p: [] for p in phones})
        self.assertEqual(self._rows(notice), {p: "queued" for p in phones})
        self.assertEqual(self._notice_state(notice), "dispatching")
        self.assertEqual(self._outbox_row(outbox)[0], "executed")
        with self.assertRaises(EpochStale):
            resume_send(self.conn, tenant_id=T, notice_id=notice,
                        adapter=Carrier(), send_clock=self._clock())
        self._restore_cap()
        later = Carrier()
        resume_send(self.conn, tenant_id=T, notice_id=notice, adapter=later,
                    send_clock=self._clock())
        self._assert_signed_words_once(later, notice, phones)

    def test_h2_what_does_not_stop_a_send_after_the_fence(self):
        """C2's other side: after the fence, a cap RAISED, or a freeze thrown
        and lifted, leaves nothing that refuses: every phone receives the
        signed words once."""
        raise_cap = (lambda: self._set_cap(json.dumps(
            {"cap": json.loads(self.saved_cap[0])["cap"] + 1})))
        for how, move in (("cap raised", raise_cap),
                          ("global thrown and lifted", self._global_flip),
                          ("campus thrown and lifted", self._campus_flip)):
            with self.subTest(how=how):
                self._restore_cap()   # each row from the ratified cap
                notice, _, phones, _ = self._notice(3)
                outbox = self._outbox(notice)
                carrier = Carrier()
                with self._after_the_fence(move):
                    self._send(outbox, carrier)
                self._assert_signed_words_once(carrier, notice, phones)
                self._restore_cap()

    def test_h3_the_freeze_mid_loop_keeps_its_own_sentence(self):
        """C11: a campus freeze thrown after the first phone stops the rest
        under the freeze's own sentence, byte for byte, never the cap's."""
        notice, _, phones, _ = self._notice(3)
        outbox = self._outbox(notice)
        carrier = Carrier({phones[0]: lambda: self._campus_freeze(True)})
        self.addCleanup(self._campus_freeze, False)
        with self.assertRaises(EpochStale) as caught:
            self._send(outbox, carrier)
        self.assertEqual(str(caught.exception), FREEZE_MID_LOOP)
        self.assertEqual([len(v) for v in
                          self._received(carrier, phones).values()],
                         [1, 0, 0])
        self._campus_freeze(False)
        later = Carrier()
        resume_send(self.conn, tenant_id=T, notice_id=notice, adapter=later,
                    send_clock=self._clock())
        self._assert_signed_words_once(later, notice, phones[1:])

    def _forged(self, snapshot_id):
        """A bare notice and one queued row, its approval naming
        `snapshot_id` in its artifact: the shape no lawful approval has,
        seated only to drive the hand-over's own move."""
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id::text", (T,))
            card = cur.fetchone()[0]
            cur.execute("INSERT INTO spine.audiences (tenant_id, card_id, "
                        "audience_idx) VALUES (%s,%s,0)", (T, card))
            cur.execute(
                "INSERT INTO spine.approvals (tenant_id, card_id, "
                "approver_ref, reason, rendering_hash, artifact) VALUES "
                "(%s,%s,%s,'fixture: a forged seal',%s,%s) "
                "RETURNING approval_id::text",
                (T, card, NAMED, b"\x00",
                 json.dumps({"snapshot_id": snapshot_id})))
            approval = cur.fetchone()[0]
            cur.execute("INSERT INTO spine.notices (tenant_id, card_id, "
                        "audience_idx, owner_ref, approval_id) VALUES "
                        "(%s,%s,0,%s,%s) RETURNING notice_id::text",
                        (T, card, OWNER, approval))
            notice = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.delivery_projections (tenant_id, "
                "notice_id, recipient_ref, channel, state, endpoint) VALUES "
                "(%s,%s,'c1100-forged','sms','queued',%s) "
                "RETURNING delivery_id::text", (T, notice, next(self.pool)))
            return card, notice, cur.fetchone()[0]

    def _hand_over(self, card, notice, delivery):
        send_mod._move(self.conn, tenant_id=T, card_id=card,
                       delivery_id=delivery, expect="queued", to="sending",
                       notice_id=notice, send_clock=self._clock())

    def _row_state(self, delivery):
        with self.conn.cursor() as cur:
            cur.execute("SELECT state FROM spine.delivery_projections WHERE "
                        "tenant_id = %s AND delivery_id = %s", (T, delivery))
            return cur.fetchone()[0]

    def test_h4_another_campus_snapshot_never_decides_the_hand_over(self):
        """C8, C10: an approval in this campus whose artifact names ANOTHER
        campus's snapshot (three people) under a cap of 2: the hand-over
        reads this campus's snapshots only, finds none, and moves the row.
        And a snapshot id that is not a uuid is compared as text: the row
        moves, no database error."""
        other, _, _, _ = self._notice(3, tenant=T2, conn=self.conn2)
        with self.conn2.cursor() as cur:
            cur.execute("SELECT a.artifact->>'snapshot_id' FROM "
                        "spine.notices n JOIN spine.approvals a ON "
                        "a.tenant_id = n.tenant_id AND a.approval_id = "
                        "n.approval_id WHERE n.tenant_id = %s AND "
                        "n.notice_id = %s", (T2, other))
            foreign = cur.fetchone()[0]
        self._cap(2)
        card, notice, delivery = self._forged(foreign)
        self._hand_over(card, notice, delivery)
        self.assertEqual(self._row_state(delivery), "sending")
        self._restore_cap()
        card, notice, delivery = self._forged("not-a-uuid")
        self._hand_over(card, notice, delivery)
        self.assertEqual(self._row_state(delivery), "sending")

    # ── the hand-over's one answer (round two) ───────────────────────────
    def _queued_row(self):
        """A notice approved for three people and one row of it `queued`
        (seated as `test_console_freeze.py` seats its row): the hand-over's
        own move is driven on it."""
        notice, card, phones, refs = self._notice(3)
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.delivery_projections (tenant_id, "
                "notice_id, recipient_ref, channel, state, endpoint) VALUES "
                "(%s,%s,%s,'sms','queued',%s) RETURNING delivery_id::text",
                (T, notice, refs[0], phones[0]))
            return card, notice, cur.fetchone()[0]

    def _seat_state(self, notice, state):
        """The notice put in `state`; a notice in flight carries the clock
        its schema demands of it (`expiry_in_flight`), a week ahead."""
        with self.other.cursor() as cur:
            cur.execute("UPDATE spine.notices SET state = %s, expiry = CASE "
                        "WHEN %s IN ('dispatching','notice_active') THEN "
                        "COALESCE(expiry, clock_timestamp() + interval "
                        "'7 days') ELSE expiry END WHERE tenant_id = %s AND "
                        "notice_id = %s", (state, state, T, notice))
            self.assertEqual(cur.rowcount, 1)

    def _expire(self, notice):
        """Its approver's clock reaches the database's: the expiry put a
        minute behind `clock_timestamp()`, never waited for."""
        with self.other.cursor() as cur:
            cur.execute("UPDATE spine.notices SET expiry = clock_timestamp() "
                        "- interval '1 minute' WHERE tenant_id = %s AND "
                        "notice_id = %s", (T, notice))
            self.assertEqual(cur.rowcount, 1)

    def _stop_ways(self):
        """Every way each of the hand-over's stops is made to refuse, as
        `(kind, put, lift)`, each taking the notice. A stop that can move
        while the hand-over holds the notice's parent lock (the switches,
        the cap) stands for its ONE read only (`_a_stop_for_one_read`); a
        notice's end cannot (the end takes that lock), so it is seated
        before the move and stands."""
        def one_read(put, lift):
            return ("one read", lambda n: put(), lambda n: lift())

        def before(seat):
            return ("before", seat, None)
        return {
            "notice_open": [
                ("its expiry reached the database's clock",
                 before(self._expire)),
                *[(f"ended {s.value}",
                   before(lambda n, s=s: self._seat_state(n, s.value)))
                  for s in sorted(NOTICE_TERMINAL, key=lambda s: s.value)]],
            "unfrozen": [
                ("the platform switch thrown",
                 one_read(lambda: self._global_freeze(True),
                          lambda: self._global_freeze(False))),
                ("the campus switch thrown",
                 one_read(lambda: self._campus_freeze(True),
                          lambda: self._campus_freeze(False)))],
            "cap_admits": [
                ("lowered one below the audience",
                 one_read(lambda: self._cap(2), self._restore_cap)),
                ("missing", one_read(lambda: self._replace_cap(None),
                                     self._restore_cap)),
                ("one and a half",
                 one_read(lambda: self._replace_cap(json.dumps({"cap": 1.5})),
                          self._restore_cap))],
        }

    def _refused_by(self, ways, said):
        """Drive one hand-over with every way in `ways` refusing at once:
        it raises `said` exactly, the row stays `queued` with no attempt
        counted and nothing sealed for it; where every stop stood for one
        read only, the same row then moves (nothing stale is left)."""
        card, notice, row = self._queued_row()
        for kind, put, _ in ways:
            if kind == "before":
                put(notice)
        reads = [(put, lift) for kind, put, lift in ways
                 if kind == "one read"]
        plan = ({notice: (lambda: [p(notice) for p, _ in reads],
                          lambda: [lift(notice) for _, lift in reads])}
                if reads else {})
        with self._a_stop_for_one_read(self.conn, plan):
            with self.assertRaises(EpochStale) as caught:
                self._hand_over(card, notice, row)
        self.assertEqual(str(caught.exception), said)
        with self.conn.cursor() as cur:
            cur.execute("SELECT state, attempt_count FROM "
                        "spine.delivery_projections WHERE tenant_id = %s AND "
                        "delivery_id = %s", (T, row))
            self.assertEqual(cur.fetchone(), ("queued", 0))
            cur.execute("SELECT count(*) FROM spine.event_staging WHERE "
                        "tenant_id = %s AND literal = 'delivery.state_changed'"
                        " AND payload->>'delivery_id' = %s", (T, row))
            self.assertEqual(cur.fetchone()[0], 0)
        if len(reads) == len(ways):
            self._hand_over(card, notice, row)
            self.assertEqual(self._row_state(row), "sending")

    def test_h5_the_hand_over_names_the_stop_its_one_answer_refused(self):
        """C15, C16: ONE ROW PER WAY each of the hand-over's stops refuses
        (`send.HANDOFF_STOPS`, read off the module: the notice's turn, the
        freeze legs, the cap), each standing for the hand-over's one read and
        lifted before anything later: the refusal names that stop's sentence
        exactly, and once lifted the same row moves. Then EVERY PAIR of
        different stops refusing at once: the refusal names the first in the
        claimed order (an ended notice over a freeze or the cap, a freeze
        over the cap), so the cap's promise to resume is never said over a
        notice whose end withdraws its rows. And the control: nothing
        refuses, the row moves."""
        self.addCleanup(self._global_freeze, False)
        self.addCleanup(self._campus_freeze, False)
        declared = [stop for stop, _ in send_mod.HANDOFF_STOPS]
        self.assertEqual(set(declared), set(STOP_SAYS),
                         "a stop of the hand-over has no claimed sentence")
        self.assertEqual(tuple(declared), STOP_ORDER)
        ways = self._stop_ways()
        self.assertEqual(set(ways), set(declared),
                         "a stop of the hand-over has no way to move")
        card, notice, row = self._queued_row()
        self._hand_over(card, notice, row)
        self.assertEqual(self._row_state(row), "sending", "the control")
        for stop in declared:
            for how, way in ways[stop]:
                with self.subTest(stop=stop, how=how):
                    self._refused_by([way], STOP_SAYS[stop])
        for i, first in enumerate(STOP_ORDER):
            for second in STOP_ORDER[i + 1:]:
                for a, b in ((first, second), (second, first)):
                    with self.subTest(pair=(a, b)):
                        self._refused_by([ways[a][0][1], ways[b][0][1]],
                                         STOP_SAYS[first])

    def test_h7_a_row_another_driver_moved_is_never_named_by_a_stop(self):
        """C11 with C15: a row another driver has already handed over (it is
        `sending`) is asked to move again while each declared stop refuses
        (its first way): the refusal says something else moved the row,
        never a stop's sentence, which would tell the operator this row
        stays queued; the row is left where the other driver put it."""
        self.addCleanup(self._global_freeze, False)
        self.addCleanup(self._campus_freeze, False)
        ways = self._stop_ways()
        for stop, _ in send_mod.HANDOFF_STOPS:
            kind, put, lift = ways[stop][0][1]
            with self.subTest(stop=stop):
                card, notice, row = self._queued_row()
                self._hand_over(card, notice, row)   # the other driver
                if kind == "before":
                    put(notice)
                plan = ({notice: (lambda: put(notice), lambda: lift(notice))}
                        if kind == "one read" else {})
                with self._a_stop_for_one_read(self.conn, plan):
                    with self.assertRaises(EpochStale) as caught:
                        self._hand_over(card, notice, row)
                self.assertEqual(
                    str(caught.exception),
                    f"delivery {row!r} was not in 'queued' — something else "
                    "moved it (a concurrent resumer or sweeper), and this "
                    "worker must not write over whatever that was")
                self.assertEqual(self._row_state(row), "sending")

    def test_h6_the_cap_names_itself_in_every_state_of_the_notice(self):
        """C17: over EVERY state of the notice (`statespec.model.Notice`,
        imported), the cap lowered for the hand-over's one read: where the
        notice's turn is open (its state not in `NOTICE_TERMINAL`) the
        refusal is the cap's own sentence, never the freeze's; where it has
        ended, its end's."""
        for state in Notice:
            with self.subTest(state=state.value):
                card, notice, row = self._queued_row()
                if state.value != self._notice_state(notice):
                    self._seat_state(notice, state.value)
                plan = {notice: (lambda: self._cap(2), self._restore_cap)}
                with self._a_stop_for_one_read(self.conn, plan):
                    with self.assertRaises(EpochStale) as caught:
                        self._hand_over(card, notice, row)
                self.assertEqual(
                    str(caught.exception),
                    FREEZE_MID_LOOP if state in NOTICE_TERMINAL
                    else CAP_MID_LOOP)
                self.assertEqual(self._row_state(row), "queued")

    # ═════════════════════════════════════════════════════════════════════
    # A CONFESSION: the same cap, at the fence and at the hand-over
    # ═════════════════════════════════════════════════════════════════════
    def _selector(self):
        with self.conn.cursor() as cur:
            cur.execute("SELECT operator_id::text FROM spine.operators "
                        "WHERE tenant_id = %s AND handle = %s", (T, NAMED))
            return {"operator_id": cur.fetchone()[0], "handle": NAMED}

    def test_c1_a_confession_is_held_by_the_same_cap(self):
        """C14 with C1 and C3: a two-person confession (its approval carries
        its own clock). The cap lowered in the fence window: refused, back on
        `pending`, nothing sent. Restored and sent again, the cap lowered
        while the first harmed person is being texted: the second is not.
        Restored, the resume texts the second once."""
        corrected, card, phones, refs = self._notice(2, shape=ROUTED)
        with self.conn.cursor() as cur:
            for state in ("dispatching", "notice_active"):
                cur.execute("UPDATE spine.notices SET state = %s, expiry = "
                            "COALESCE(expiry, now() + interval '7 days') "
                            "WHERE tenant_id = %s AND notice_id = %s",
                            (state, T, corrected))
        snapshot = mint_correction_audience(
            self.conn, tenant_id=T, card_id=card,
            corrected_notice_id=corrected, harmed_recipients=refs)
        confession = str(compose_and_approve_confession(
            self.conn, tenant_id=T, card_id=card,
            confession_snapshot_id=snapshot, approver_ref=NAMED,
            reason="the notice sent residents toward the closed stair",
            authorizer=self._selector(),
            expiry=self._clock() + timedelta(days=2)))
        outbox = self._outbox(confession)
        carrier = Carrier()
        with self._at_the_recompute(confession, lambda: self._cap(1)):
            with self.assertRaises(EpochStale) as caught:
                self._send(outbox, carrier)
        self._assert_refused_at_the_fence(outbox, confession, phones,
                                          carrier, caught)
        self._restore_cap()
        carrier = Carrier({phones[0]: lambda: self._cap(1)})
        with self.assertRaises(EpochStale) as caught:
            self._send(outbox, carrier)
        self.assertEqual(str(caught.exception), CAP_MID_LOOP)
        self.assertEqual([len(v) for v in
                          self._received(carrier, phones).values()], [1, 0])
        self.assertEqual(self._rows(confession),
                         {phones[0]: "dispatched", phones[1]: "queued"})
        self._restore_cap()
        later = Carrier()
        resume_send(self.conn, tenant_id=T, notice_id=confession,
                    adapter=later, send_clock=self._clock())
        self._assert_signed_words_once(later, confession, phones[1:])


if __name__ == "__main__":
    unittest.main()
